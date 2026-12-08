# BracketMotion — Next Assistant Handoff — 8 December 2026

## Read this first

You are taking over BracketMotion immediately after the appliance geometry phase was completed.

The authoritative tracker is:

`BracketMotion-Master-Project-Plan-v132.md`

Branch:

`bracketmotion` in `omariwest/dentaistudy-site`

Do not restart geometry exploration. Do not reopen passed gates without a concrete defect.

## Founder working style

Act as a senior SaaS engineer + product thinker + clinically aware technical lead.

- Think first; work more, talk less.
- No checklist dumping or generic best-practice essays.
- Push back on unnecessary/risky work.
- Prefer the simplest clean solution.
- Edit existing source blocks rather than appending competing overrides.
- No inline CSS/JS.
- No `!important`.
- Do not hide broken source with CSS; replace/delete the real source.
- Protect responsive behavior and avoid overflow/horizontal gaps.
- Do not move to the next gate until founder visual review passes the current one.

For Codex prompts, choose the model/power before the prompt. Use smaller focused gates rather than one giant task.

## What just passed

### Canine
`D2R3A-R7` PASSED / FROZEN.

The long refinement history R1–R7 is over. The final design uses:
- dedicated rhomboidal canine body;
- 5.5° long-edge/slot relationship;
- compound-contoured base;
- torque-in-base architecture;
- final mushroom-button hook;
- handed right/left variants;
- accepted FDI 13 proof.

### Premolar
`D2R3B-R1` PASSED / FROZEN.

The final small triangular bridge dent was repaired. The premolar:
- remains straight, not rhomboidal;
- is one common geometry family for first and second premolars;
- uses the final substantial post/button hook language in the straight premolar frame;
- has handed right/left variants;
- has accepted FDI 14 and FDI 15 proofs;
- passes export/mesh QA.

### Molar tube
`D4B` PASSED / FROZEN.

One handed tube family serves first and second molars.

### Standard twin
`D2R2` remains the frozen standard twin reference.

## Local asset root

`D:\Business\BracketMotion\BracketMotion\`

Important final folders:

`BracketMotion_D2\D2R3A-R7_Canine\`

`BracketMotion_D2\D2R3B-R1_Premolar\`

Molar work is under:

`BracketMotion_D4\`

Placement/reference work is under:

`BracketMotion_D3\`

## App repository

`C:\Users\HP Elitebook 830 G7\Documents\GitHub\dentaistudy-site\`

Use branch:

`bracketmotion`

The GitHub repository and D-drive Blender assets are intentionally separate.

## Next task — D6B

Integrate the final frozen appliance families into the real clinical viewer.

Do not send one giant speculative prompt. First inspect the existing `ClinicalViewer.tsx`, the latest D6A findings, and the actual final GLB files, then make the smallest coherent D6B implementation.

Final family mapping concept:

- incisors → standard twin family;
- canines → dedicated R7 canine;
- first + second premolars → common R1 premolar family;
- first + second molars → common D4B molar tube family.

Lower incisor sizing was intentionally left for D6 visual calibration; do not invent a percentage without inspecting the full-arch result.

The old D6A mapping that grouped canine + first premolar is obsolete.

## Important D6A engineering finding

The viewer currently contains procedural appliance geometry in `ClinicalViewer.tsx`. The prior inspection identified the replacement boundary around the procedural geometry block, appliance placement logic and family dispatch.

Preserve the working tooth traversal, absent-tooth filtering, arch grouping, neighbor tangent/outward direction logic and UI toggles, but replace the procedural appliance construction with frozen GLB loading/instances.

The slot/lumen landmark — not a bounding-box approximation — must become the appliance/wire reference.

Be careful with tooth edits: do not cache a stale world-space point that stops following the edited tooth.

## Founder review gate

D6B is not complete merely because the app compiles.

The founder needs visual proof that:
- final geometry looks correct in the real viewer;
- handedness is correct;
- upper/lower orientation is correct;
- wire path runs through the real slot/lumen landmarks;
- appliances follow teeth when teeth are edited/moved;
- no old procedural appliance is still rendering.

Stop there for review.

## Current GitHub state

v132 and this handoff were written specifically for takeover.

The next assistant should continue from D6B, not recreate D1–D5.
