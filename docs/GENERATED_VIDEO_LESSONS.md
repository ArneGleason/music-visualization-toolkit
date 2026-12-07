# Generated-video lessons and solutions

A living production record, started 2026-12-06 from *Open Up the Secret Room*.
Consult relevant entries before drafting a starter, motion prompt or retry.
Add a short entry when a failure reveals a useful constraint or a reviewed take
solves a recurring problem. Keep the exact prompts and receipts in the project;
this guide explains what to reuse and when.

These are observations, not guaranteed model behavior. Prompt, reference,
composition and sampling changes can occur together. A successful take does not
establish which change caused the improvement. Provider behavior can change.

## Working conventions agreed with the user

- Review the animatic before paid footage. The user must approve the starter
  before submitting its animation.
- Supply identity references for every visible named character, including those
  initially facing away. Turns reveal information absent from the starter.
- Verify **all uploads have finished before Generate**. In the current Kling UI,
  a local blob thumbnail is not enough: check loaded provider thumbnails.
- Assign reference roles explicitly: opening composition, character identity,
  object geometry, or environment. Do not imply all images are sequential frames.
- Preserve original takes and exact prompts, reference order, model/mode,
  settings, provider result, source checksum and user verdict. Retain useful
  partial takes even when the full take fails.
- Generate moving handles, normally about a second on either side. Select actual
  action in frame counts afterward; prompt timestamps are targets, not a clock.
- Read the entries relevant to the next shot; do not paste this entire guide into
  a prompt. Use the smallest useful set of constraints.

## 1. Hands intersecting projected moons: depth, bounded gestures, separate roles

**Problem:** Shot43's acting worked, but Harper's cross-display point passed the
blue moon incorrectly. Giving the blue gesture only to Taffy fixed Harper's reach,
but Taffy's hand then appeared in front of a moon intended to be foreground.

**Successful attempt:** Take3 stated the spatial relationship and constrained the
body motion, rather than merely requesting a more accurate point:

> The projected moons float in the FOREGROUND between the camera and BOTH people.
> Any accidental silhouette overlap is occluded by the moon: the moon must cover
> the hand, never the hand covering the moon. Prefer NO silhouette overlap at all.

Taffy was directed to indicate upward from a distance, elbow bent, hand close to
his chest and below his chin, leaving a visible gap below the blue sphere. Harper
indicated only the ant moon, then lowered her hand. Taffy owned the destination
appeal. The camera remained locked; cloud/shimmer motion stayed within spheres.

**Observed result:** User called take3 a great shot. Kling did not follow every
constraint: Taffy's hand rose higher than requested, and Omni enlarged/moved the
moons forward. It found an acceptable composition rather than reproducing the
starter exactly. Preserve that tradeoff in the record.

**Reuse:** Describe (1) what is in front, (2) what occludes what, (3) a comfortable
joint/gesture envelope and visible clearance, (4) one clear action per performer.
Favor indication from a distance over touching a precisely placed foreground prop.
If exact geometry is essential, this approach still needs review.

**Evidence:** One user-approved retry; causal confidence limited because several
constraints changed together. Compare exact prompts and receipts:
[take1](../projects/open-up-the-secret-room/production/council-explanation-kling-v001/receipt.json),
[take2](../projects/open-up-the-secret-room/production/council-explanation-kling-v002/receipt.json),
[take3 prompt](../projects/open-up-the-secret-room/production/council-explanation-kling-v003/motion.prompt.txt),
[take3 receipt](../projects/open-up-the-secret-room/production/council-explanation-kling-v003/receipt.json).
Take2's first approximately three seconds are a user-identified salvage option,
not a replacement edit already installed.

## 2. Starter/reference defects amplified by motion

**Problem:** Ambiguous antenna roots, obscured arms, fused hands and incorrect
head geometry can become conspicuous when characters turn or gesture. References
can contain the same defect as the starter, reinforcing it.

**Approach:** Inspect both starter and identity sheets at useful size. Trace each
foreground limb to its body, check hand orientation, antenna attachment and head
orientation. Give extra arms simple separate jobs when useful, such as lower
hands on controls while upper hands gesture. Keep important silhouettes clear.
After repeated patching degrades coherence, regenerate a coherent composition
rather than stacking more local fixes.

**Evidence:** Repeated project experience, with a successful cooperation retry;
not proof that explicit anatomy instructions alone solve limb persistence.
[Cooperation take3 prompt](../projects/open-up-the-secret-room/production/cooperation-kling-v003/motion.prompt.txt),
[receipt](../projects/open-up-the-secret-room/production/cooperation-kling-v003/receipt.json).
Background figures may be simplified; do not demand equal detail everywhere.

## 3. Character turns and ambiguous off-screen directions

**Problem:** A walking character can turn its head backward implausibly, or a
reaction can face the wrong door because “turn toward the door” is underspecified.

**Approach:** State the actual on-screen geography: e.g. doorway immediately
**off frame right beside the terminal**, not behind the pair. For departure,
head, shoulders, torso and feet turn together toward the existing corridor, away
from camera; after the turn, keep gaze aligned with travel. Avoid unnecessary
look-backs. Include identity references even for back-facing characters.

**Evidence:** Corrected shot40 eyeline and approved shot41 departure.
[Shot40 corrected prompt](../projects/open-up-the-secret-room/production/terminal-interruption-kling-v002/motion.prompt.txt),
[shot41 prompt](../projects/open-up-the-secret-room/production/historian-summons-kling-v001/motion.prompt.txt).
This reduces ambiguity; it does not guarantee anatomically correct turns.

## 4. Omni can rebuild rather than honor the starter exactly

**Problem:** References can influence composition, object scale or camera position,
and a request for depth may be satisfied by moving the objects themselves.

**Approach:** Name image1 as the starting composition; identify other references
as identity/geometry only, not later frames. Decide which geometry must remain
fixed. A rigid platform may need an explicit stationary instruction. A camera
pull can expose starter perspective errors previously hidden by framing.

**Evidence:** Disk-descent experiments and shot43 take3. Omni flexibility can
rescue a difficult scene, but it must be judged as a new take, not assumed to be
pixel-faithful image-to-video.
[Disk take1](../projects/open-up-the-secret-room/production/disk-descent-kling-v001/receipt.json),
[take4](../projects/open-up-the-secret-room/production/disk-descent-kling-v004/receipt.json).

## 5. Get a performance, then edit its useful phases

**Problem:** Short slots can become dead air; a model may delay action or finish
it outside the planned window. A long continuous take need not play continuously
across intervening reaction shots.

**Approach:** Ask for living lead-in, a compact action and a living tail. Describe
emotional changes, not just “looks worried.” Split usable phases and move them
independently in the edit. Judge actual frames rather than trusting requested
second marks. Keep transitions inside available handles or explicitly choose a
hold; avoid silently freezing an exhausted source.

**Evidence:** Council greeting take had nearly two seconds of low activity. The
approved edit starts at source2s, includes a half-second incoming dissolve, then
runs to the end with a hard outgoing cut. Source motion remains natural speed.
[Greeting receipt](../projects/open-up-the-secret-room/production/council-greeting-kling-v001/receipt.json),
[v075 shotlist](../projects/open-up-the-secret-room/production/story-stills-v075/shotlist.json).

## 6. Multiple scene references can produce unwanted tweening

**Problem:** In the terminal discovery take, the terminal moved up the wall during
the push, apparently reconciling differing reference layouts.

**Approach:** Clarify reference roles and avoid supplying conflicting layouts as
implicit destinations. If strong footage exists on either side, remove the
incoherent interval with a deliberate coverage cut rather than discard the take.

**Evidence:** User accepted source segments before3s and from5s onward, cutting
out the sliding-terminal interval while preserving musical timing.
[Source receipt](../projects/open-up-the-secret-room/production/terminal-discovery-kling-v001/receipt.json),
[v069 edit](../projects/open-up-the-secret-room/production/story-stills-v069/shotlist.json).
This is a salvage/edit solution, not a proven prevention method.

## 7. Let camera movement serve the geometry and the story

**Problem:** Foreground objects amplify parallax demands; moving a camera can
expose uncertain perspective or contact points. Constant gentle moves also become
repetitive, while static shots can feel lifeless without acting.

**Approach:** Lock the camera when precise foreground interaction is the main
read, and put movement into faces, gestures or contained surface detail. Use
pullbacks for travel/reveals when the environment can tolerate invention. Do not
force every shot to move. Evaluate transitions in the animatic, not in isolation.

**Evidence:** Locked shot43 was a deliberate risk reduction, not a controlled
comparison with an orbit. Conversely, an unexpected hallway pullback/angle change
was approved in context because it made the journey feel varied.
[Hallway result](../projects/open-up-the-secret-room/production/escape-follow-kling-v001/receipt.json).

## 8. Darkening luma alone can make warm shadows oversaturated

**Problem:** Shot40's initial night grade reduced luma without reducing chroma.
Sampled warm regions clipped a channel and became unnaturally orange/red.

**Approach:** Couple color-intensity reduction to the same shadow/midtone mask.
The accepted correction scales RGB channels proportionally to the target luma,
preserving their relationship and tapering to no change in highlights. Keep the
grade reversible and compare neighboring shots and relevant material regions.

**Evidence:** User approved v074. Sampled wall/tunic/scarf saturation rose to1.0
in v073 and returned near original values after correction. Regions differ in
angle/lighting, so their samples are diagnostics, not exact color-match targets.
[Reproducible grade](../projects/open-up-the-secret-room/production/story-stills-v074/build_grade.py),
[before measurements](../projects/open-up-the-secret-room/production/story-stills-v074/color-samples.json),
[corrected measurements](../projects/open-up-the-secret-room/production/story-stills-v074/corrected-color-samples.json).

## Adding the next lesson

Record: **problem → attempted change → observed result/user verdict → reusable
instruction → limits/confidence → exact prompt/receipt/edit links**. Include a
failed comparison where useful. Update existing entries when later evidence
contradicts them. Separate user workflow requirements from model hypotheses.
Do not silently promote an unreviewed take or a one-off success to a reliable rule.
