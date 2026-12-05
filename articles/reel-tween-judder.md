# Why chained reel tweens judder, and the fix: one motion curve per reel

Slot and reel games spin a vertical strip of symbols: wind up, accelerate, cruise, decelerate, bounce, land. The
obvious way to write that is one tween per phase, awaited in sequence, with the cruise as a loop of short tweens
until the result is known. It reads well in code review, it looks fine in a screenshot, and it judders. This
article explains why, shows a fix that is a page of code, and gives a way to measure it so you know it is fixed.

Runnable demo: [`examples/reel-judder.html`](../examples/reel-judder.html) (open it in a browser; no build step).
Reference code: [`examples/reel-plan.ts`](../examples/reel-plan.ts).

## The symptom

A reel that should move at a flat speed instead holds still for a frame and then jumps, or takes a short step every
few frames. On one production reel set, the strip travel per drawn frame during the cruise ranged from **0.8 to 133
units** where a flat **~57** was expected. You cannot see this in a screenshot or in a code review. Players and
reviewers see it as "the animation feels cheap" or "glitchy" without being able to say why.

## Why it happens

A typical chained spin:

```ts
async function spin(reel) {
  await reel.tweenTo(reel.y - lift, windupMs, sineOut);
  await reel.tweenTo(reel.y + accelDistance, accelMs, quadIn);
  while (!resultArrived) await reel.tweenTo(reel.y + 3 * rowHeight, chunkMs, linear);
  await reel.tweenTo(landing + overshoot, decelMs, quadOut);
  await reel.tweenTo(landing, settleMs, sineInOut);
}
```

Every `await` is a hand-off between two clocks, and each hand-off loses time:

1. **The last frame of a tween is clamped.** A tween ends when `elapsed >= duration`. The frame on which that happens
   moves the reel only to the tween's end point, even if the frame's time ran past it. The rest of that frame's time
   is thrown away, so that frame shows a short step.
2. **The next tween starts on a different clock reading.** The promise continuation runs after the frame callback,
   so the next tween either reads `performance.now()` at creation (a few ms after the frame's timestamp, so its
   first step is short) or starts its clock on its first update (so its first frame moves **zero**: a hold).
3. **Anything slow at a hand-off adds a jump.** Rebuilding the symbol list, a `setTimeout`, a state update that
   triggers layout: the tween clock keeps running while that happens, so the next drawn frame jumps to catch up.
4. **Phase speeds rarely match exactly.** If the acceleration easing does not leave at exactly the cruise speed, or
   the deceleration does not enter at it, there is a visible kink on top of the lost frames.

The cruise loop makes it worse: one hand-off per chunk means a short step or a hold every few frames, all the way
through the most visible part of the spin.

The demo measures this in a headless Chromium at 60 Hz, cruise speed 2.4 px/ms, one tween per 3 rows of 90 px:

| Reel | Travel per cruise frame, as a fraction of speed x frame time | Holds per 1.6 s spin |
|---|---|---|
| Chained, tween clock read at creation | min 0.77, max 1.00 | 0 (but a 23% short step at every hand-off) |
| Chained, tween clock starts on first frame | min 0.00, max 1.00 | 8 |
| One continuous curve | min 1.00, max 1.00 (to 13 decimal places) | 0 |

The exact numbers depend on the browser, the refresh rate and the tween helper. The pattern does not.

## The fix: position is a function of time

Plan the whole spin as one curve, `y = f(t)`, and evaluate it once per frame with **that frame's timestamp**:

- The curve is built from phases whose position *and velocity* match at every boundary: a wind-up whose speed
  returns to zero, constant acceleration up to the cruise speed, a constant cruise, constant deceleration to a stop
  just past the landing row, and a smoothstep settle back onto it.
- Nothing is awaited between phases. A phase boundary is just a different branch of the same function.
- The cruise is open-ended. When the result arrives, compute where the reel can land (the first whole row it can
  still reach with the planned deceleration, plus any extra rows for staggering or anticipation) and set the time
  the cruise ends. The curve stays continuous because the cruise is linear: ending it later only moves the
  deceleration further down the strip.
- Every reel is stepped from **one** `requestAnimationFrame` loop, with the timestamp the browser passed to that
  frame. Do not call `performance.now()` again inside the frame: two reels sampled at slightly different times
  drift apart.

The core of [`reel-plan.ts`](../examples/reel-plan.ts):

```ts
export function requestStop(plan: SpinPlan, now: number, extraRows = 0): number {
  const { speed: v, decelMs, overshootPx, settleMs, symbolHeight: h } = plan.p;
  const cs = cruiseStart(plan);
  const earliest = Math.max(now, cs);
  const yNow = cruiseStartY(plan) + v * (earliest - cs);
  const decelDistance = (v * decelMs) / 2;
  // the first row we can still reach with the planned deceleration, then any extra rows
  const target = (Math.ceil((yNow + decelDistance - overshootPx) / h) + extraRows) * h;
  const decelStartY = target + overshootPx - decelDistance;
  plan.target = target;
  plan.cruiseEnd = cs + (decelStartY - cruiseStartY(plan)) / v;
  return plan.cruiseEnd + decelMs + settleMs;
}

export function positionAt(plan: SpinPlan, time: number): number {
  const { speed: v, windupMs: w, windupPx: lift, accelMs: a, decelMs: d, settleMs: s } = plan.p;
  let t = time - plan.t0;
  if (t <= 0) return plan.y0;
  if (t < w) return plan.y0 - (lift * (1 - Math.cos((2 * Math.PI * t) / w))) / 2; // wind-up, ends at rest
  t -= w;
  if (t < a) return plan.y0 + (v * t * t) / (2 * a);                              // accelerate to v
  t -= a;
  const yCruise = cruiseStartY(plan);
  const cruiseMs = plan.cruiseEnd - cruiseStart(plan);                            // Infinity until requestStop
  if (t < cruiseMs) return yCruise + v * t;                                       // cruise
  t -= cruiseMs;
  const yDecel = yCruise + v * cruiseMs;
  if (t < d) return yDecel + v * (t - (t * t) / (2 * d));                         // decelerate to rest
  t -= d;
  const ySettle = yDecel + (v * d) / 2;                                           // = target + overshoot
  if (t < s) {
    const u = t / s;
    return ySettle + (plan.target - ySettle) * u * u * (3 - 2 * u);               // settle onto the row
  }
  return plan.target;
}
```

Driving it:

```ts
const reels = [0, 1, 2, 3, 4].map(() => ({ plan: startSpin(params, performance.now(), 0) }));

function frame(now: number) {
  for (const reel of reels) drawStrip(reel, positionAt(reel.plan, now)); // same `now` for every reel
  if (!reels.every((r) => isAtRest(r.plan, now))) requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

// later, when the server result is in: stagger the stops by row count, not by timers
reels.forEach((reel, i) => requestStop(reel.plan, performance.now(), i * 2));
```

Two practical details:

- **Which symbols land** is a separate concern from **how the strip moves**. Choose the strip contents so that the
  result symbols sit at `plan.target` (for example by writing them into the strip a known number of rows ahead of
  the current position when `requestStop` is called). The motion code only needs to land on a whole row.
- **Hidden tabs and throttled iframes stop sending frames.** If game logic waits for the reels to come to rest, add
  a watchdog (for example a `setInterval` every 250 ms that steps the reels with `performance.now()` when no frame
  has arrived for 300 ms), so a round can never wait forever. Never let the frame time run backwards when the
  watchdog and the real frames interleave.

## Measure it

Judder is invisible to code review, so measure the thing the player sees: how far the strip moved on each frame
that was actually drawn.

```ts
const probe = createTravelProbe();
// inside the frame loop, after drawing:
probe.record(drawnY, now);
// after the spin, over the frames you know were cruise frames:
console.table(probe.cruiseSummary(params.speed, firstCruiseFrame, lastCruiseFrame));
// -> { frames, min, max, holds }: min and max should both be about 1.00, holds 0
```

What to look for:

- **During the cruise, travel / (speed x frame time) should be flat at 1.0.** Anything below about 0.25 is a hold;
  short steps and catch-up jumps show up as min and max away from 1.
- **Divide by the frame time,** not by a fixed 16.7 ms. On a 120 Hz display or under load, the raw per-frame travel
  changes, but the ratio should not.
- **Measure in a real browser,** in the build you ship, with the rest of the game running. A tween library update,
  a state-management change or a heavier symbol rebuild can bring the judder back.
- **Check the phase boundaries.** Plot the raw per-frame travel through a whole spin: it should rise smoothly,
  stay flat and fall smoothly, without notches where one phase hands over to the next.

## What else this fixes

Because position is a pure function of time:

- Reels started on the same frame with the same parameters stay in exact lock-step.
- Turbo and quick-stop are parameter changes (a shorter cruise, a sooner `requestStop`), not new code paths.
- Tests can call `positionAt` with synthetic timestamps and assert the curve: continuous position, continuous
  velocity, landing on a whole row.
- The spin looks the same at 30, 60 or 144 Hz, because the curve does not depend on how often it is sampled.
