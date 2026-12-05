// A reel spin as ONE motion curve: the strip position is a pure function of time.
//
// Phases: wind-up (a small lift against the spin direction) -> accelerate -> cruise -> decelerate past the landing
// row -> settle back onto it. Velocity is continuous at every phase boundary, and nothing is awaited between
// phases, so no frame is lost at a hand-off. The cruise is open-ended until requestStop() is called (for example
// when the server's result arrives); that call picks the landing row and closes the curve.
//
// Units: px and ms. `y` grows in the spin direction. Framework-agnostic: sample positionAt() with the frame's own
// timestamp and draw.
//
// SPDX-License-Identifier: Apache-2.0

export interface SpinParams {
	/** distance between two symbol rows on the strip, px */
	symbolHeight: number;
	/** cruise speed, px per ms */
	speed: number;
	/** duration and size of the lift against the spin direction before the reel starts; 0 to skip */
	windupMs: number;
	windupPx: number;
	/** time to reach cruise speed from rest (constant acceleration) */
	accelMs: number;
	/** time to go from cruise speed to rest (constant deceleration) */
	decelMs: number;
	/** how far past the landing row the reel stops before settling back, px; 0 for a dead stop */
	overshootPx: number;
	settleMs: number;
}

export interface SpinPlan {
	readonly p: SpinParams;
	/** start time (same clock as the frame timestamps you will sample with) */
	readonly t0: number;
	/** position at t0 */
	readonly y0: number;
	/** when the cruise ends; Infinity until requestStop() */
	cruiseEnd: number;
	/** landing position, a whole number of rows; NaN until requestStop() */
	target: number;
}

const cruiseStart = (plan: SpinPlan) => plan.t0 + plan.p.windupMs + plan.p.accelMs;
const cruiseStartY = (plan: SpinPlan) => plan.y0 + (plan.p.speed * plan.p.accelMs) / 2;

export function startSpin(p: SpinParams, t0: number, y0: number): SpinPlan {
	return { p, t0, y0, cruiseEnd: Infinity, target: NaN };
}

/**
 * Close the curve: the reel keeps cruising until it can decelerate onto a whole row, at least `extraRows` rows
 * later than the earliest possible one (use this to stagger reels or to add anticipation).
 * Call it at most once per spin, before the cruise has ended. Returns the time the reel comes to rest.
 */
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

/** Strip position at time t. Pure: the same t always gives the same position. */
export function positionAt(plan: SpinPlan, time: number): number {
	const { speed: v, windupMs: w, windupPx: lift, accelMs: a, decelMs: d, settleMs: s } = plan.p;
	let t = time - plan.t0;
	if (t <= 0) return plan.y0;
	if (t < w) return plan.y0 - (lift * (1 - Math.cos((2 * Math.PI * t) / w))) / 2;
	t -= w;
	if (t < a) return plan.y0 + (v * t * t) / (2 * a);
	t -= a;
	const yCruise = cruiseStartY(plan);
	const cruiseMs = plan.cruiseEnd - cruiseStart(plan);
	if (t < cruiseMs) return yCruise + v * t;
	t -= cruiseMs;
	const yDecel = yCruise + v * cruiseMs;
	if (t < d) return yDecel + v * (t - (t * t) / (2 * d));
	t -= d;
	const ySettle = yDecel + (v * d) / 2; // = target + overshoot
	if (t < s) {
		const u = t / s;
		return ySettle + (plan.target - ySettle) * u * u * (3 - 2 * u);
	}
	return plan.target;
}

export const isAtRest = (plan: SpinPlan, time: number) =>
	Number.isFinite(plan.cruiseEnd) && time >= plan.cruiseEnd + plan.p.decelMs + plan.p.settleMs;

/**
 * Records how far a reel travelled on each drawn frame. Feed it the position you actually drew.
 * A "hold" is a frame that moved less than `holdRatio` of the expected cruise travel while the reel was cruising.
 */
export function createTravelProbe(holdRatio = 0.25) {
	let last: number | undefined;
	let lastT: number | undefined;
	const travel: number[] = [];
	const frameMs: number[] = [];
	return {
		travel,
		frameMs,
		record(y: number, frameTime: number) {
			if (last !== undefined && lastT !== undefined) {
				travel.push(y - last);
				frameMs.push(frameTime - lastT);
			}
			last = y;
			lastT = frameTime;
		},
		/** stats over a slice of frames you know were cruise frames */
		cruiseSummary(speed: number, from = 0, to = travel.length) {
			const ratios = travel.slice(from, to).map((d, i) => d / (speed * frameMs[from + i]));
			return {
				frames: ratios.length,
				min: Math.min(...ratios),
				max: Math.max(...ratios),
				holds: ratios.filter((r) => r < holdRatio).length,
			};
		},
	};
}
