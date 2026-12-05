# Cheaper alternatives to Kling for game and UI animation (late 2026)

A merged write-up of three rounds of desk research done between 27 November and 2 December 2026 for a small 2D
HTML5 game team that was paying for Kling image-to-video. The question was simple: is there something cheaper, or
better, for the clips a 2D game actually needs?

The jobs in scope:

- **(a) Background loops:** first frame = last frame, locked camera, 10 s, 1080p, the painted background must not
  be redrawn.
- **(b) Small in-scene screens** (a billboard, a TV, a window): 720p, 5-10 s.
- **(c) Edits to still art** (relighting, small changes) at 2K-4K.
- **(d) Short effect and UI clips**, 3-5 s, often on black.
- **(e) Skeletal rigs** for characters and icons (Spine and similar).

**Prices are as of the date given in each section (27 November or 2 December 2026)** and change often, sometimes
every couple of weeks. Model names and leaderboard positions are a snapshot of that week. Nothing here is legal
advice; where licence wording is quoted, read the original before relying on it.

Source grades used below, where it matters: **[vendor page]** read first-hand on the vendor's site;
**[independent test]** same input side by side with no visible sponsor; **[vendor or affiliate]** a vendor's own
post or a sponsored review; **[single post]** one low-engagement post; **[Reddit, relayed]** a summary of Reddit
threads by another tool, not read directly, so unverified.

## Contents

- [Summary](#summary)
- [What a Kling clip actually costs](#what-a-kling-clip-actually-costs)
- [Quality: what the leaderboards do and do not tell you](#quality-what-the-leaderboards-do-and-do-not-tell-you)
- [Older Kling models are close to the flagship on calm shots](#older-kling-models-are-close-to-the-flagship-on-calm-shots)
- [Hosted alternatives, priced per 10 s clip](#hosted-alternatives-priced-per-10-s-clip)
- [Other tools for the rest of the art pipeline](#other-tools-for-the-rest-of-the-art-pipeline)
- [The free local route](#the-free-local-route)
- [Loop techniques, by strength of evidence](#loop-techniques-by-strength-of-evidence)
- [Licence and terms traps](#licence-and-terms-traps)
- [If your game involves real-money gambling](#if-your-game-involves-real-money-gambling)
- [Cheap tests before you switch](#cheap-tests-before-you-switch)
- [Still untested](#still-untested)

## Summary

- **No hosted model was shown to be both cheaper than Kling 4.0 and proven on a locked-camera, first = last loop.**
  The cheapest proven move is inside Kling: Kling 3.0 (about 80 credits per 10 s 1080p clip) or Kling 2.6 / 2.5
  Turbo (about 50) instead of Kling 4.0 (150). Independent same-image tests found 3.0 and 2.6 close to 4.0.
- **Kling 4.0 can insert cuts nobody asked for** (multi-shot on by default in the web app). A hard cut destroys a
  loop, so check every take.
- **Several cheap rivals in Kling 4.0's quality tier carry licence conditions** that matter for a shipped game: a
  territorial ban that follows MiniMax H3 outputs (including hosted fine-tunes), a non-commercial default on
  MAGI-2's API, membership-bound commercial rights on several services.
- **A free local model (Wan 2.2) is useful for previews, small screens, effects and region-only motion**, not as a
  drop-in replacement for a native 1080p hero film on a 12 GB card. See the companion article on
  [running Wan 2.2 on an RTX 5070](wan-2.2-local-video-rtx-5070.md).
- **Waste is usually a bigger bill than the per-clip price.** Footage that never ships, re-rolls of loops that
  almost closed, and paid takes that fail for reasons a free preview would have shown. Preview free, draft on a
  cheaper model, and repair loops instead of re-rolling them.

## What a Kling clip actually costs

*Prices as of 27 November 2026.*

Kling's official rate card charges Kling 4.0 at 1.5 API units per second at 1080p
([Kling API video pricing](https://kling.ai/document-api/pricing/base/video.md)). One API unit maps to 10 web
credits, so a 10 s 1080p clip is 150 web credits. That conversion is derived, not published, but it matches Kling's
own "30 credits per second" figure for 4K ([Kling blog](https://kling.ai/blog/kling-video-3-0-credit-cost-guide)),
and a practitioner's priced Kling 4.0 Flash clip ([@gillesguerraz](https://x.com/gillesguerraz/status/2105196502104580254))
**[single post]**.

What a credit costs depends on how you buy it (Kling's membership page, read logged out, so these are
new-subscriber prices: [Kling membership](https://kling.ai/app/membership/membership-plan)) **[vendor page]**:

| How the credit is bought | $ per credit | Kling 4.0, 10 s 1080p (150 cr) | Kling 3.0 (~80 cr) | Kling 2.6 / 2.5 Turbo (~50 cr) |
|---|---|---|---|---|
| Top-up pack ($10 = 660) | $0.01515 | $2.27 | $1.21 | $0.76 |
| Pro monthly ($32.56 = 3,000) | $0.01085 | $1.63 | $0.87 | $0.54 |
| Pro annual ($293.04 a year) | $0.00814 | $1.22 | $0.65 | $0.41 |

The 80 and 50 figures for the older models are derived from the API rate card; confirm the in-app quote before a
run. Caveats:

- Monthly plan credits expire after 31 days, so a month in which you use only part of the allowance costs more per
  credit in practice.
- Commercial rights and watermark removal come with an **active paid membership**, not with credits: "Owning
  Credits does not grant Subscription benefits" ([Kling membership](https://kling.ai/app/membership/membership-plan))
  **[vendor page]**. Living on leftover top-up credits on the free tier gives watermarked, non-commercial output.
- Kling's paid terms say that, after a membership expires, "you will not be able to continue to have the
  corresponding membership benefits". No sentence says whether rights in clips made while subscribed survive a
  lapse. Some competitors say it outright (Higgsfield: rights "survive cancellation"; Midjourney: "If you have
  subscribed at any point"). Kling does not ([Kling Terms of Paid Service](https://kling.ai/docs/payment-policy))
  **[vendor page]**.
- Buying Kling 4.0 anywhere else costs more: the official API, fal and Replicate all charged $0.235 per second at
  1080p, $2.35 per 10 s clip ([fal Kling 4.0](https://fal.ai/models/kling/v4/image-to-video/llms.txt),
  [Replicate](https://replicate.com/kwaivgi/kling-v4.0)).
- Kling's official MCP connector spends the same credits as the web app, and bonus credits and off-peak free
  generation do not apply through it ([Kling MCP & CLI guide](https://kling.ai/app/mcp/guide)).
- One Kling-affiliated video quotes 18 credits per second for Kling 4.0 at 1080p instead of 15; the 3-credit gap
  equals the rate card's HDR add-on, but the video does not say what was switched on
  ([video](https://www.youtube.com/watch?v=PaDFM23THsM)) **[vendor or affiliate]**. Trust your own in-app meter.

## Quality: what the leaderboards do and do not tell you

Use the **silent** image-to-video board for background work: a background film has no audio. On Artificial
Analysis's silent board (27 November 2026), Kling 4.0 scored **1132 ±16** (rank 3, statistical range 2-8)
([Artificial Analysis, silent I2V](https://artificialanalysis.ai/video/leaderboard/image-to-video?audio-output=false)).
The with-audio board gives different numbers for the same models (Kling 4.0 1139, MiniMax H3 1135 instead of
1108), which is why write-ups disagree.

Other scores on the silent board that week: MAGI-2 1153 ±14 (provisional, days old), Seedance 2.5 1128, MiniMax H3
Max 1123, MiniMax H3 1108, four H3 fine-tunes 1096-1117, Wan 3.0 1086, Gemini Omni 1.2 Flash 1050, Kling 3.0 Omni
1010, LTX-2.5 Fast 909. The confidence intervals of the top group overlap, so blind voters barely separate them.

What the board does not measure: the benchmark runs at 1080p, 24 fps, 10 s, but contains **no locked-camera test
and no loop-seam test** ([AA methodology](https://artificialanalysis.ai/methodology/video)). Ratings are recomputed
hourly. A rival arena ranks Gemini Omni 1.2 Flash first for image-to-video
([Arena](https://arena.ai/en/leaderboard/image-to-video)), with public voters and audio-capable output.

The top of the board changed hands three times in five weeks in late 2026. Keep your pipeline model-agnostic
(still in, clip out) and re-check monthly.

One research paper documents "static collapse", a near-frozen clip, when first/last-frame models are given
identical endpoints ([Loopy paper](https://arxiv.org/html/2608.23090)), and a loop guide notes the last frame "is a
target rather than a guarantee" ([Prompt Architects](https://prompt-architects.com/blog/294-ai-video-loop-prompts-and-cinemagraphs)).
Leaderboard rank predicts neither.

## Older Kling models are close to the flagship on calm shots

The strongest evidence is two threads by one practitioner who ran Kling 4.0 against 3.0 on the same image and
prompt at 10 s and 1080p, taking the first result with no re-rolls. On the landscape and weather test, "Both are
strong"; across eight tests 4.0 won on multi-step actions and smooth camera moves, and her conclusion was that
newer versions are an improvement "but not necessarily worth the increased credits, unless you have a specific
need" ([@HBCoop_, 20 Oct](https://x.com/HBCoop_/status/2112635806045421843)) **[independent test]**. Kling 2.6 vs
4.0 at 5 s: 2.6 held the subject as directed while 4.0 turned her toward the camera and added extra motion; "the
gap is smaller than I expected" ([@HBCoop_, 28 Oct](https://x.com/HBCoop_/status/2115443263427731827))
**[independent test]**.

A sponsored six-round test reached the same split: 4.0 won four and drew two, with the advice to pay for 4.0 for
long takes, references, readable text or a camera that "really moves", and stay on 3.0 for short clips
([Tool Brawl](https://www.youtube.com/watch?v=YgILRSGCsI4)) **[vendor or affiliate]**. An agency that tested Kling
3.0 recommends it for "locked-off frames" ([Neogen Media](https://neogenmedia.com/blog/ai-video-generation)).

Two cautions:

- In the snow-scene test Kling 3.0's subject "stays mostly still" and reacted late. An under-animating model given
  identical first and last frames is the recipe for a frozen clip.
- Neither model is clean on small details: 3.0 invented a desk lamp and slid a sign out of frame; 4.0 melted two
  crowd members together and multiplied gulls.

**Unrequested cuts.** The same practitioner reports that Kling 4.0 "has multi-shot turned on by default (there's
no toggle in the web app)", which inserted a cut about four seconds into a 10 s clip, and that the API she used had
no switch either ([@HBCoop_, 28 Oct](https://x.com/HBCoop_/status/2115443263427731827)) **[independent test]**. A
sponsored review saw "a sudden cut" in a 4.0 start-and-end-frame clip ([Roboverse](https://www.youtube.com/watch?v=PfaWGZtVY88))
**[vendor or affiliate]**, and a Reddit thread describes cuts on 4.0 Flash despite asking for a continuous shot
([r/KlingAI_Videos](https://www.reddit.com/r/KlingAI_Videos/comments/1wtglz1/kling_40_impressions_so_far/))
**[Reddit, relayed]**. Put "single continuous shot, no cuts" in the prompt and run a scene-cut check on every take.
The older models default to audio on (which adds about 50% to the price) and Kling 3.0 to multi-shot on; switch
both off.

**Which Kling models take an end frame.** Kling 4.0 does. Per Kling's connector spec, so do Kling 3.0, 3.0 Omni, O1,
2.6 (1080p only) and 2.5 Turbo; **4.0 Flash and 3.0 Turbo do not** ([Kling MCP & CLI guide](https://kling.ai/app/mcp/guide)).
Kling 4.0 Flash (0.6 units per second, 720p only) was rated "excellent quality for a turbo model" and "much better
in image-to-video than text-to-video" at about 90 s per 5 s clip
([@gillesguerraz](https://x.com/gillesguerraz/status/2105196502104580254)) **[single post]**, so it suits small
screens and short clips (jobs b and d), not loops. No Kling video model exposes a seed, so a cheap draft cannot be
"upgraded" to the same take on a better model.

## Hosted alternatives, priced per 10 s clip

*Prices as of 27 November 2026, per 10 s attempt, before retakes.*

| Route | Per 10 s clip | Quality (silent board) | Notes |
|---|---|---|---|
| Kling 4.0 (Pro-monthly credits) | $1.63 | 1132 | Baseline |
| Kling 3.0 / 3.0 Omni, audio and multi-shot off | ~$0.87 | ~1000-1010 | End frame supported; close to 4.0 in same-image pairs |
| Kling 2.6 / 2.5 Turbo | ~$0.54 | Not on the current board | End frame supported (2.6: 1080p only) |
| MiniMax H3, MiniMax's own API | $0.80 (768p) / $1.30 (2K) | 1108 | No 1080p tier ([MiniMax pricing](https://platform.minimax.io/docs/guides/pricing-video)) |
| MiniMax H3 Max on fal, 1080p | $1.60 | 1123 | Promotions ended 15 Nov; 1080p is "latent refinement from a native 768P source" ([fal H3 Max](https://fal.ai/models/minimax/h3-max/image-to-video)); see the licence section |
| H3 fine-tunes (Boreal-H3, Agnes-Video-2.5, Pika H3 Flex, HeyGen Video 1) | $0.35-0.40 list | 1096-1117 | Leaderboard list prices only; resolution and end-frame support unverified; see the licence section |
| MAGI-2 | $0.80 | 1153, provisional | 25 fps only; first + last frame for 4-30 s at 1080p ([Sand.ai docs](https://platform.sand.ai/docs/ark-generations/)); "Top-up is not supported for the time being" ([Sand.ai pricing](https://platform.sand.ai/docs/model-pricing/)) |
| Gemini Omni 1.2 Flash | ~$1.04 by API, ~$0.60 in Google Flow on AI Pro | 1050 | Generates at 720p then upscales; 10 s cap with both frames ([Gemini API Omni docs](https://aistudio.google.com/docs/omni.md.txt), [Flow credits](https://support.google.com/flow/answer/16526234?hl=en)); every Flow account gets 50 credits a day, enough for one 10 s 720p clip |
| Wan 3.0 (hosted) | $2.00 | 1086 | No saving ([Alibaba Model Studio pricing](https://www.alibabacloud.com/help/en/model-studio/model-pricing)) |
| Seedance 2.5 | $5.69 | 1128 | $0.569 per second at 1080p ([Runware docs](https://runware.ai/docs/models/bytedance-seedance-2-5.md)) |
| Kling 4.0 via API, fal or Replicate | $2.35 | 1132 | Same model, dearer |

Also out for this job: Runway Gen-4.5 took a first frame only (keyframes "coming"), Veo tops out at 8 s, and
OpenAI shut the Sora API on 24 September 2026 ([OpenAI deprecations](https://developers.openai.com/api/docs/deprecations)).

**"Unlimited" plans and below-list resellers.** Higgsfield's unlimited video was a 7-day, web-only window for
"personal, human use only" and excluded Kling 4.0 ([Higgsfield pricing](https://higgsfield.ai/pricing.md)).
Resellers priced under Kling's own list (kie.ai, PiAPI, UnificAlly) do not explain their sourcing; PiAPI calls its
service unofficial and sells a product that fronts customers' own Kling accounts, which Kling's paid terms prohibit
([PiAPI](https://piapi.ai/kling-api), [Kling Terms of Paid Service](https://kling.ai/docs/payment-policy)). A
roughly 10% discount is not worth that exposure for shipped assets.

Third-party Kling 4.0 discounts (Runway, Higgsfield, Krea, OpenArt, PixVerse) appeared and expired within weeks
around late November 2026. None confirmed start-and-end-frame support at 10 s through those integrations, and each
needs its own subscription.

## Other tools for the rest of the art pipeline

*Research date 2 December 2026; entry prices as listed then, several from third-party pages (marked).*

Two common complaints about 2D game art, "the animation looks glitchy" and "the assets look low quality", are
mostly not fixed by a better video generator. Glitchy motion usually comes from how things move in the game
(whole-sprite tweens, code-drawn glows, low-fps video, pops at loop seams). Low quality usually means soft art, or a
set of assets that does not read as one style.

| Tool | What it is | Entry price | Commercial use of outputs | Best for |
|---|---|---|---|---|
| **Higgsfield** | Mostly an aggregator (Kling, Seedance, Nano Banana Pro, GPT Image) plus its own Soul models | Starter $19/mo (270 cr) | Not restricted (terms s.4.4, 23 Oct 2026); Higgsfield may train on your inputs and outputs | Topaz / ByteDance upscaling in one place; camera presets are the opposite of a locked plate |
| **Runway** | Gen-4.5, Aleph 2.0 (video edit), Act-Two | Standard ~$12/mo annual; Gen-4.5 = 60 cr / 5 s; API $0.01/credit | Not restricted (s.4.4, 23 Oct 2026) | Possibly adding weather or relighting to an existing loop with Aleph (untested; may repaint) |
| **Luma Ray3.2** | Own model (June 2026) | Plus/Pro/Ultra $30/$90/$300 (third-party figures) | Only for outputs made during an active paid subscription (ToS s.4.9) | **Native `loop` flag**: start image only, 5 s, SDR, no end frame ([fal Ray3.2](https://fal.ai/models/luma/agent/ray/v3.2/image-to-video/api)) |
| **Google Veo 3.1** | Own model | ~$0.40/s standard, ~$0.10-0.12/s Fast (third-party) | API: Google "won't claim ownership" | First + last frame, max 8 s ([Google blog](https://developers.googleblog.com/en/introducing-veo-3-1-and-new-creative-capabilities-in-the-gemini-api/)) |
| **Midjourney video** | Own model | ~$10-120/mo | Yes; Pro or Mega required above $1M/yr company revenue | Loop button and `--loop` / `--end` ([docs](https://docs.midjourney.com/docs/video)); **no public API** |
| **Scenario** | Game-asset platform: trained style models, apps, resold models | Creator ~$12/mo | "You own your Generated Assets", any lawful purpose (terms v2.1.1, 16 Jul 2026) | **A consistent icon or symbol set** from a style model trained on your approved art; a "2D Animation Rigging Sheet" app that splits a concept into parts for Spine / Live2D / Moho (output format unstated) |
| **Layer.ai** | Game-asset platform for studios | Sales quote | "Full commercial rights" (marketing page) | Consistent sets; a "Create Spine Components" template ([Layer](https://www.layer.ai/tools/layer--create-spine-components)) |
| **Recraft V4** | Own model, icons and vectors | ~$10-12/mo; API ~$0.04/image (third-party) | Paid plans | Flat or vector UI icons |
| **Magnific** (Freepik until 28 Apr 2026) | Aggregator plus upscaler | ~$34/mo annual (third-party) | Paid plans | **Precision** upscaling mode keeps the source; Creative mode invents detail ([Magnific](https://www.magnific.com/blog/ai-image-upscaler/)) |
| **Topaz** Gigapixel / Video | Upscalers | Gigapixel ~$29/mo; Studio $79/mo or $399/yr | Standard licence under $1M revenue | "CG Art & Game Assets" model for faithful upscaling; Starlight for video ([pricing](https://www.topazlabs.com/pricing)) |
| **Adobe Firefly video** | Own model | Adobe plan | Adobe says commercially safe (not re-read) | **Transparent-background video** (foreground plus alpha matte) ([Adobe help](https://helpx.adobe.com/firefly/mobile/work-with-audio-and-video/work-with-video/generate-videos-with-transparent-backgrounds.html)) |
| **EmberGen** (not AI) | Real-time fire and smoke simulator | Indie ~$300 first year (third-party figure) | Yes | Fire, ember, smoke and snow-puff flipbooks, on black or with alpha ([JangaFX](https://jangafx.com/embergen/)) |
| **Wan-Alpha** (local, open) | RGBA video model on Wan 2.1 14B | Free, Apache-2.0 | Yes | True alpha video, text-to-video only; fit on a 12 GB card unverified ([model](https://huggingface.co/htdong/wan-alpha-v2.0)) |
| **Moonvalley Marey** | Model trained on licensed data | ~$1.50 per 5 s via API (2025 figures) | Yes; indemnity scope unclear | Lowest IP-risk story |

Notes that did not fit the table:

- **Effects on black into a flipbook** is the cheapest route to textured effects: one FFmpeg command turns a 5 s
  clip into an 8x8, 64-frame sheet, and additive blending removes the black
  ([Atlas Cloud blog](https://www.atlascloud.ai/blog/tips/video-to-sprite-sheet)) **[vendor or affiliate]**.
- **Faithful upscaling check:** whichever upscaler you use, lay the result over the original at 100% and
  difference-blend it to see what was redrawn.
- **Skeletal rigs:** no AI auto-rigger that outputs a finished Spine rig was found. Esoteric staff said auto-rigging
  is "not yet on our roadmap" ([Spine forum](https://ar.esotericsoftware.com/forum/d/24270-auto-rig-ai-)).
  Partial helpers: the open-source [spine-animation-ai](https://github.com/GenielabsOpenSource/spine-animation-ai)
  (places separated parts against a reference, writes Spine JSON; quality untested), research code
  [SpriteToMesh](https://arxiv.org/abs/2602.21153), and the Scenario and Layer parts tools above. The workable
  approach is AI for the **parts sheet** (separate jaw, eyes, limbs, props) and Spine for the motion. Spine 4.3 has
  been stable since 14 May 2026, with breaking runtime API changes, so pin the runtime to the editor version
  ([Spine 4.3](https://en.esotericsoftware.com/blog/Spine-4.3-released)). For rigid materials (wood, metal, stone),
  animate rigid parts on bones and avoid mesh deformation: rubbery wood reads as cheap.
- **Player reception:** on X, "AI slop" is the label players and rival developers reach for when a game looks
  generic or derivative; one developer says his first game "looks like AI slop" while later ones "look beautiful"
  and that "using AI does not always mean slop" ([@imEnjayy](https://x.com/imEnjayy/status/2098080728239968314))
  **[single post]**. 2026 saw repeated backlash when players spotted AI art in games; visible tells (warping,
  repainting, mismatched style), not AI use as such, triggered it.

## The free local route

Wan 2.2 is the last open Wan release (Alibaba's Hugging Face organisation held no weights for Wan 2.5-3.0:
[Wan-AI listing](https://huggingface.co/api/models?author=Wan-AI&sort=createdAt&direction=-1&limit=100)). It is
Apache-2.0 and ComfyUI ships a native first-last-frame template for it
([ComfyUI docs](https://docs.comfy.org/tutorials/video/wan/wan2_2)).

Measured and reported numbers on 12 GB cards:

- RTX 5070, Wan 2.2 Fun Inpaint **5B**, 1280x704, 121 frames, 20 steps: about 9 minutes per 5 s clip; 640x640 at 49
  frames about 1 minute. Measured first-hand; details in the [companion article](wan-2.2-local-video-rtx-5070.md).
- RTX 5070, Wan 2.2 I2V **14B**: a 12-clip commercial in 4 h 03 min total, about 20 minutes a clip, 11.5 GB peak
  VRAM ([@Adamdesgns, 16 Sep](https://x.com/Adamdesgns/status/2100432164898635826)); later with a GGUF build and the
  Lightx2v 4-step LoRA, "each shot renders in about 5 minutes"
  ([@Adamdesgns, 26 Nov](https://x.com/Adamdesgns/status/2125999076340555791)) **[single post, measured]**. He found
  the 5B model "terrible. Subjects drifted" for his (character) work, and even on 14B "Fine details drift".
- RTX 4070 with 64 GB RAM: a 129-frame 480x848 same-image loop in about five minutes
  ([yanchen.app](https://yanchen.app/blog/rtx-4070-wan22-i2v-loop)).
- One benchmark had every 12 GB card run out of memory at 1280x704 with the 14B model, and measured 64 GB of system
  RAM as 2.3 times faster than 32 GB ([chimolog](https://chimolog.co/bto-gpu-wan22-specs/)).

To get a native-looking 1080p film from a 480p-720p local clip you need a chain: generate, interpolate to 24 fps,
upscale (SeedVR2 is Apache-2.0 and runs on 12-16 GB with its FP8 model:
[SeedVR2](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler)), then composite the original still over
everything that does not move. The upscaling leg is the unmeasured and discouraging part: ComfyUI's own table has
SeedVR2 at about 312 s on an RTX 5090 for a 10 s 720p clip to 1080p
([Comfy docs](https://docs.comfy.org/tutorials/utility/video-upscale)), and users report long runs and flicker. The
companion article describes a cheaper alternative for backgrounds: take only the clip's motion and add it to the
full-resolution still.

Where local generation earns its place:

1. **Free previews.** If the local model drifts the camera or animates the wrong region, the still or the prompt
   is likely at fault, and a paid take would likely fail the same way.
2. **Loop repair.** ComfyUI publishes a template that generates a bridge between a clip's last and first frames
   ([Comfy loop converter](https://comfy.org/hub/workflows/video-to-seamless-loop-converter-31ea7d2d9224/)).
3. **Small in-scene screens** (job b), where 720p is plenty.
4. **Region-only motion and effects on black.**
5. **Still edits:** Qwen-Image-Edit-2511 is Apache-2.0 with lighting control, though its Q4 file is 12.84 GB and
   needs offloading on 12 GB ([Qwen-Image-Edit-2511](https://huggingface.co/Qwen/Qwen-Image-Edit-2511)).

Other open models: LTX-2.5 matches the spec natively but officially needs 32 GB of VRAM
([willitrunai](https://willitrunai.com/blog/ltx-2-5-vram-requirements)) and is free for commercial use under $10M
revenue ([LTX-2.5 card](https://huggingface.co/Lightricks/LTX-2.5)). MiniMax H3's open weights reportedly run 1080p
in under 8 GB through [Wan2GP](https://github.com/deepbeepmeep/Wan2GP), but see the licence section.

## Loop techniques, by strength of evidence

1. **Same image in both keyframe slots** has the most demonstrations. A creator looped a fireplace cleanly this way
   on Kling 1.6 at 10 s with a "fixed on a tripod" prompt ([AI2Play, Jan 2025](https://www.youtube.com/watch?v=gjAokpfeaSM));
   an app developer's recipe is "Use the PNG as the first and last frame, so it loops" and "Describe only the
   motion, never the character" ([@paulo_kombucha](https://x.com/paulo_kombucha/status/2123793489112506504))
   **[single post]**. Its documented failure is partial freeze: on a temple scene the candle and reflections moved
   while the waterfall and mist did not, and the creator observed the model animates about two or three elements
   at once. Name no more than two or three moving things in the prompt.
2. **Composite separately animated elements over the still.** The best-supported repair and the only technique that
   also protects the art. The same creator ran a second generation for the frozen element and masked the two
   together. A Reddit commenter reportedly chased loops across models for weeks before switching to compositing,
   "which also saved credits" ([r/KlingAI_Videos](https://www.reddit.com/r/KlingAI_Videos/comments/1wwdsb1/cant_loop_videos_effectively/))
   **[Reddit, relayed]**. Free acceptance check from the developer above: "Lay the PNG over frame 1 to check
   nothing was redrawn."
3. **A native loop mode.** Luma Ray3.2's `loop` flag (start image only, 5 s, SDR) and Midjourney's Loop button.
   Untested here; watch for redraw of the still.
4. **Swapped second clip** (A to B, then B to A), demonstrated on Kling 2.5 Turbo
   ([AI2Play, Nov 2025](https://www.youtube.com/watch?v=onzqsatD2pc)). Works, costs two generations and needs a
   second still, so it suits a scene that changes state rather than an ambient loop.
5. **Self-crossfade** (crossfade the clip's end into its start). Standard editor technique; hides well on rain,
   snow, fog and flicker, ghosts on cars and signs ([Stack Overflow](https://stackoverflow.com/questions/60043174/cross-fade-video-to-itself-with-ffmpeg-for-seamless-looping)).
   Try it free on a rejected take before buying another.
6. **Ping-pong** (play forward then backward) fails on directional motion: rain, snow, traffic, smoke.

A rule of thumb from the research: motion that is local and naturally periodic (flicker, ripple, sway, drifting
mist) closes into a loop; linear displacement (a car crossing, a beam sweeping one way) does not.

## Licence and terms traps

- **MiniMax H3 open weights:** the community licence excludes "the European Union, the United Kingdom, the Republic
  of Korea and the United States of America" and says "You may not use, reproduce, modify, distribute, or display
  the MiniMax H3 Works or any of their Outputs or results outside the Applicable Territory"; it also requires
  "MiniMax H3" to be prominently displayed ([MiniMax-H3 LICENSE](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE))
  **[vendor page]**. "Output" covers "any result of operating or otherwise using MiniMax H3 or any Model Derivatives
  (including through Hosted Services)", and fal describes H3 Max as "a post-trained variant of MiniMax H3". Reading:
  unless a host holds a separate licence (none disclosed), clips from H3 Max, H3 Max Turbo or the open-weight
  fine-tunes carry the territorial ban. **MiniMax's own hosted platform** says "you retain your ownership rights in
  Client input and generated content" with no such territory clause
  ([MiniMax Open Platform Terms](https://platform.minimax.io/protocol/terms-of-service)) **[vendor page]**. fal's
  "Commercial use" badge is a product label; its terms make breach of "any third party terms" a breach of fal's own
  ([fal Acceptable Use Policy](https://fal.ai/legal/acceptable-use-policy)).
- **MAGI-2 / Sand.ai:** "You are permitted to use the Services solely for your personal, non-commercial use, unless
  your subscription plan specifically allows for commercial use", plus a perpetual, sublicensable licence to
  Sand.ai over inputs and outputs for training ([Sand.ai Terms](https://sand.ai/terms-of-service/)) **[vendor page]**.
  The pay-per-second API has no plan, so commercial rights for API output are not clearly granted.
- **Kling base terms s.4.5** ask you to "prominently indicate that the Output is generated by 'Kling AI'" unless
  Kling gives written permission. The paid terms say commercial use is "not restricted" but do not clearly waive the
  label. The base terms also say that without written consent you may not use the Services for a "commercial
  purpose"; the paid terms, which prevail on conflict, grant commercial use of Output but re-import that conduct
  section ([Kling Terms of Service](https://kling.ai/docs/user-policy), [Kling Terms of Paid Service](https://kling.ai/docs/payment-policy)).
  Uploaded images fall under a training and promotional licence to Kling unless you ask support to revoke it.
  Worth a written question to Kling support if your use is commercial.
- **Luma:** commercial use only for outputs "produced during an active Subscription Term" ([Luma ToS](https://lumalabs.ai/legal/tos)).
- **Higgsfield:** may use your inputs and outputs to train its models ([Higgsfield terms](https://higgsfield.ai/terms)).
- **Wan 2.2:** unmodified Apache-2.0, authors claim no rights over generated content
  ([Wan-Video/Wan2.2](https://github.com/Wan-Video/Wan2.2)). The cleanest licence of any video model in this survey.
- **Supporting tools:** GIMM-VFI (frame interpolation) is non-commercial
  ([LICENSE](https://raw.githubusercontent.com/GSeanCDAT/GIMM-VFI/main/LICENSE)), so check RIFE or FILM instead.
  FlashVSR is Apache-2.0 upstream but GPL-3.0 on some mirrors. FLUX.1 Kontext dev allows commercial use of outputs
  but restricts running the model to non-commercial purposes
  ([licence](https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev/blob/main/LICENSE.md)).

Treat vendor terms as a pipeline dependency with a version and a date, the same as a model. Several of the terms
above were revised in September-October 2026. Keep a dated log of what was generated where, under which plan and
which terms.

## If your game involves real-money gambling

This applies to slot, casino and other real-money games, including studios that only supply assets to operators.

- **ElevenLabs** (voice, sound effects, music, and image/video through its flows): the Prohibited Use Policy
  ("Last Updated: 09 October 2026") says you may not use the Services to "engage in or contribute to" restricted
  activities, including "Operating or facilitating real-money gambling or exploiting or targeting individuals in a
  real-money gambling or predatory lending context". The policy "covers what you submit to our Services ("Input"),
  what you create with them ("Output"), and how you use our Services, Input, or Output", and the Terms of Service
  make commercial use of output "always subject to these Terms and our Prohibited Use Policy"
  ([ElevenLabs Prohibited Use Policy](https://elevenlabs.io/use-policy), [ElevenLabs Terms](https://elevenlabs.io/terms-of-use))
  **[vendor page]**. Reading (not legal advice): it is a rule about purpose, not content, and the text carves out
  neither licensed operators nor suppliers. The policy adds that "we may require prior approval or additional
  safeguards for such uses". Ask ElevenLabs in writing before shipping its output in a real-money game.
- **Kling** mentions gambling in two places: an India-only supplement to the Terms of Service, and the global
  Community Guidelines (effective 8 September 2026), which prohibit content that abuses the platform "to deceive
  users and cause personal or financial harm, including fraud schemes or asset theft, or promoting gambling
  services" ([Kling Community Guidelines](https://kling.ai/docs/community-policy)) **[vendor page]**. Whether a
  neutral background clip inside a gambling product "promotes gambling services" is not answered.
- **Google** generative AI policy and Gemini API terms: no gambling wording found
  ([policy](https://policies.google.com/terms/generative-ai/use-policy), [Gemini API terms](https://aistudio.google.com/docs/terms?hl=en)).
  All Google video carries an invisible SynthID watermark.
- **fal:** no gambling word; the nearest line, "The creation of any illegal or regulated goods and activities",
  sits under "Criminality" and reads either way for licensed gambling.
- **Runway, Luma, Higgsfield, Scenario:** no gambling wording found in the terms read (versions dated May to October
  2026).
- **Not read** (pages blocked or not fetched): Midjourney, Leonardo, Layer, Magnific, Krea, Pika, BytePlus
  (Seedance), Moonvalley, Recraft, Topaz, Adobe.
- No source addressed how operators, regulators or test labs treat AI-made assets, and no vendor indemnity covering
  this use was found.

## Cheap tests before you switch

1. **Kling model A/B (about 130-180 credits).** Take a still whose Kling 4.0 loop you already approved. Generate the
   same first = last, 10 s, 1080p, locked-camera clip on Kling 3.0 (~80 credits), 2.5 Turbo (~50) and optionally
   2.6 (~50), audio and multi-shot off. Prompt only the motion, name two or three moving elements, state a
   tripod-fixed camera and a single continuous shot. Score each take on: a hard cut anywhere, a near-frozen result,
   elements that never move, redraw of the still (overlay frame 1), colour shift against the still, and a pop at the
   wrap. Judge at your shipped bitrate.
2. **Free repair test.** On a rejected take already on disk, composite the original still over everything that
   should not move, and try a self-crossfade. This tells you how many past rejections were repairable.
3. **Local preview test.** Run the same still through a local first/last-frame model and measure drift (see the
   [companion article](wan-2.2-local-video-rtx-5070.md)). If a 5 s shot takes much longer than the times above,
   suspect RAM paging or a shared GPU.
4. **Written questions** to the vendors whose terms are ambiguous for your use (Kling on the attribution clause,
   consent and post-lapse rights; ElevenLabs if your game is real-money).

## Still untested

As of early December 2026, nobody in any source read had published:

- identical first and last frames on Kling 3.0, 2.6, 2.5 Turbo or 4.0 with a locked camera and weather;
- how far the older Kling models drift from the input still;
- whether multi-shot can be switched off on Kling 4.0 through the API or connector;
- MAGI-2 on a same-image loop;
- the full local chain to 1080p (generate, interpolate, upscale) on a 12 GB card, with timings and flicker checks;
- the "cut in the middle, swap the halves, blend the join" loop method (suggested often, demonstrated nowhere).
