# BracketMotion D3 Blender Handoff — 6 December 2026

## Purpose

This file is the technical handoff for the next assistant. It records the current Blender appliance-geometry work after the founder decided to stop blind script-only iteration and move the next assistant into a local VS Code + Blender MCP workflow.

**D3 is PASSED as of 7 December 2026.**
The one-crown FDI 11 placement, deterministic clean-source replay and crown-relative height-response gates all passed. The next project gate is **D4 — one generic molar buccal-tube asset**.

---

## Project working rules

- Think like a senior SaaS/3D engineer + product thinker, not a documentation bot.
- Work in small gates and stop after the requested gate.
- Prefer the simplest clean fix.
- Do not stack patches on top of bad geometry/math.
- Replace the defective source logic instead of hiding it.
- No `!important`, no inline CSS/JS, no duplicate override blocks.
- Do not redesign unrelated parts of BracketMotion.
- Do not claim a visual/clinical gate passed without founder acceptance.
- BracketMotion is a visual/research orthodontic planning product, not a manufacturer prescription, force simulator, indirect-bonding manufacturing system, or validated clinical CAD system.

GitHub repository:
- `omariwest/dentaistudy-site`
- active branch: `bracketmotion`
- DentAIstudy `main` must remain untouched unless explicitly requested
- current project tracker: `BracketMotion-Master-Project-Plan-v123.md`

Repository isolation:
- BracketMotion work remains on the dedicated `bracketmotion` branch.
- DentAIstudy `main` must remain untouched unless explicitly requested.
- Verify live branch divergence when needed instead of relying on a frozen ahead/behind count in this handoff.

---

## Why Blender was introduced

The browser/Three.js appliance geometry was rejected because it looked toy-like compared with realistic conventional brackets. The founder explicitly refused to continue with cheap repeated box geometry.

The new route is:
1. build high-quality generic bracket assets in Blender,
2. prove one real bracket can seat correctly on one real BracketMotion reconstructed crown,
3. then create controlled tooth-family variants / buccal tube,
4. integrate the accepted assets into the BracketMotion viewer.

The reference quality target is realistic conventional twin-bracket morphology, not a copied commercial product.

---

## D1 — PASSED

Local founder folder:
`Desktop/BracketMotion_D1`

Founder-approved outputs included:
- `BracketMotion_D1_Master.blend`
- `BracketMotion_Twin_Standard_D1.glb`
- `BracketMotion_Twin_Hooked_D1.glb`
- `D1_mesh_QA.txt`

D1 result:
- clean reusable twin-bracket master
- standard and hooked forms
- believable metallic bracket proportions
- true slot geometry
- founder visual acceptance

Do not redesign D1.

---

## D2 — PASSED

Local founder folder:
`Desktop/BracketMotion_D2`

Founder-approved outputs included:
- `BracketMotion_D2_Master.blend`
- `BracketMotion_Twin_Standard_D2.glb`
- `BracketMotion_Twin_HookLeft_D2.glb`
- `BracketMotion_Twin_HookRight_D2.glb`
- `D2_mesh_QA.txt`

D2 improvements:
- retained the accepted D1 geometry
- added a shallow physical crosshatch bonding mesh to the bracket base
- deterministic left/right hook variants
- topology QA passed
- founder accepted the appearance

D2 is the bracket source for D3. Do not rebuild it unless live Blender inspection proves the asset itself is defective.

---

## The real tooth used in D3

D3 uses the real BracketMotion public case-1 reconstructed crown:

- FDI 11
- object name: `upper-right-central-incisor`
- source model: `NEW-photo-fit-case1.glb`
- produced by the verified BracketMotion five-photo reconstruction workflow
- not a stock Blender tooth
- not clinically calibrated in millimeters
- approximate photo-derived research geometry

The crown is visually usable for placement proof, but it is not an intraoral-scan-accurate manufacturing model.

---

## D3 goal

Prove that the passed D2 standard bracket can be placed on FDI 11 with:

1. believable scale,
2. bonding base contacting the facial surface,
3. stable labial orientation,
4. bracket orientation following the crown long axis,
5. controllable bracket height,
6. no flip / sign ambiguity,
7. fixed review camera so height movement is visually observable.

Only after this one-crown proof passes should the project continue to full prescription/tooth-family mapping.

---

## D3 history — important failures and what they taught us

### Original D3 / v1
Good result:
- bracket contacted the facial tooth surface surprisingly well.
- founder considered the contact/scale promising.

Problem:
- vertical height and long-axis orientation were not clinically convincing.

This original contact behavior is worth preserving conceptually.

### v2
Attempted to derive more crown-specific long-axis/FACC placement.

Failure:
- bracket became badly tilted.
- worse than v1.

Lesson:
- the crown frame was overcorrected.

### v3
Returned to stable v1 contact and allowed only conservative in-plane correction.

Result:
- much better.
- bracket stable and seated.
- still too high / not centered enough.

### v4 and v5
Changed target crown-height fractions.

Observed result:
- almost no visible movement.

Root issue later discovered:
- the review cameras/lights were anchored to the placement `hit_point`, so when the bracket moved, the review rig moved with it.
- additionally, prior neighborhood averaging could drag the anchor toward the same region.

### v6
Rebuilt placement around explicit crown-height target + ray cast to the tooth.

Still appeared unchanged because the review camera continued to follow the placement point.

### Agent-group review
Five independent agents were asked to inspect the D3 placement bug.

Most useful conclusions:

**Agent De — strongest diagnosis**
- traced the v6 flow and identified that cameras/lights were anchored to `hit_point`
- therefore requested bracket movement was partially hidden because the camera re-centered on the bracket
- recommended a fixed crown reference such as `world_center(tooth)`
- recommended a 0.30 vs 0.70 diagnostic with the same fixed camera

**Agent Ge**
- independently identified the same camera-lock problem
- also warned that crown-local long-axis sign/polarity could invert and flip the bracket

**Agent CL**
- flagged the use of a global `max_w` / closest-point fallback
- if ray-cast falls back, multiple requested heights can collapse toward the same facial bulge
- useful secondary concern, but not the first proven bug

**Agent Gr**
- recommended a proper crown-local coordinate/FACC frame instead of continued global/arch-axis patching
- conceptually strong recommendation

**Agent Per**
- did not receive the script and therefore gave mostly hypothetical guidance
- do not prioritize this response

### v6A fixed-camera diagnostic
One script automatically compared height 0.30 vs 0.70 with a fixed crown-centered review anchor.

Important result:
- bracket movement became visibly obvious
- therefore the camera-lock diagnosis was real

But:
- one placement appeared effectively flipped / wrong orientation
- proved a second independent bug: crown-frame polarity / orientation instability

### v7 crown-local rewrite
Attempted:
- crown-local FACC frame
- explicit incisal→gingival polarity
- geometric facial-axis centerline
- smoothed local facial normal
- fixed midpoint camera
- ray cast in the crown-local frame

Result:
- orientation/contact became structurally more stable
- founder considered it the first structurally good version
- bracket still remained too gingival/high relative to desired central placement

### v8
Only changed the height fraction from 0.50 to 0.44.

Result:
- founder reported the same problem again
- no useful visual improvement
- at this point blind script-only iteration was stopped

**Do not continue with v9 by merely changing another percentage.**

---

## Why the workflow is changing now

The previous assistant could write Blender Python but could not inspect/control the live Blender scene.

That meant:
1. write script,
2. founder runs it,
3. founder sends screenshots,
4. assistant guesses,
5. repeat.

For spatial geometry debugging this is too indirect.

The next assistant should work through **Blender MCP** so it can directly:
- inspect scene objects,
- inspect transforms,
- select the tooth/bracket,
- move/rotate/scale the bracket,
- run `bpy`,
- render views,
- inspect results,
- iterate immediately,
- save the accepted `.blend`.

The founder should not have to act as the manual bridge for every geometry experiment.

---

## Recommended local workspace

Use VS Code as the main workspace.

Open a multi-root VS Code workspace containing:

1. local clone of `dentaistudy-site` checked out to branch `bracketmotion`
2. `Desktop/BracketMotion_D1`
3. `Desktop/BracketMotion_D2`
4. `Desktop/BracketMotion_D3`
5. founder's local `chats` folder containing all previous BracketMotion conversation exports

The new assistant should read the chats and tracker before editing anything.

Do NOT move Blender binary assets into DentAIstudy `main` merely for convenience.

---

## First live-Blender task for the next assistant

Do not immediately write another full placement script.

Open the current D3 proof `.blend` and inspect the live scene.

Minimum live investigation:

1. identify FDI 11 and the D2 standard bracket objects
2. inspect object/world matrices and parent relationships
3. confirm which local bracket axis corresponds to slot direction / facial direction / occlusogingival direction
4. visually establish the crown's incisal edge, gingival direction and facial surface
5. manually move the bracket to a founder-acceptable height while preserving good contact
6. record the exact transform difference from the current scripted result
7. inspect from frontal, profile and occlusal views
8. only then decide whether the scripted crown frame is wrong, the axis contract is wrong, or the target-height mapping is wrong
9. encode the observed correct transform rule back into a clean reusable placement method
10. rerun the same method at a deliberately different height to prove the parameter responds predictably

The key change is: **measure the correct transform from the live scene first, then encode it. Do not keep guessing the math blind.**

---

## Clinical/product boundary for bracket height

Do not pretend there is one universal millimeter bracket height for every system.

For the current D3 visual proof:
- use crown-relative placement
- align with the long axis / facial axis concept
- keep the placement clinician-editable
- exact MBT/Roth/manufacturer prescription offsets belong to a later dedicated prescription/strap-up task

The future Strap-Up workspace is expected to map FDI teeth to tooth-specific bracket definitions / variants, but the launch architecture should avoid hand-modelling 28 unique meshes unless geometry genuinely requires it.

---

## Current status

- D1: **PASSED**
- D2: **PASSED**
- D3: **ACTIVE / UNRESOLVED**
- full-arch prescription/strap-up mapping: later task
- buccal tube: later after bracket placement proof
- Three.js integration: blocked until D3 visual placement is accepted

The next assistant must not mark D3 complete until the founder visually accepts the one-crown placement.



---

## Continuation update — 6 December 2026, founder-approved live Blender reference

This section supersedes the earlier "D3 ACTIVE / UNRESOLVED" placement state above while preserving the failure history for context.

### Local toolchain is now working

The founder completed the local live-Blender workflow:

- VS Code multi-root workspace contains:
  - local `dentaistudy-site` clone on branch `bracketmotion`
  - `Desktop/BracketMotion_D1`
  - `Desktop/BracketMotion_D2`
  - `Desktop/BracketMotion_D3`
  - local BracketMotion `chats` folder
- Blender 5.3 has **MCP for Blender** installed and enabled.
- Blender MCP server is connected on `localhost:9876`.
- Codex in VS Code can inspect and modify the live Blender scene through MCP.
- The connection was proven by Codex enumerating the real D3 scene: **91 objects** (83 meshes, 4 cameras, 3 lights, 1 empty).

For the next assistant: do not return to screenshot-only Blender scripting. The intended workflow is now **Codex = live Blender operator; ChatGPT project assistant = monitor/reviewer/product/clinical guardrail**.

### Live diagnosis that resolved the blind-placement loop

Codex inspected the real `h70` D3 scene directly and found:

- the approved D2 bracket geometry itself was correct;
- the defect was in the placement transform, not the bracket mesh;
- the h70 bracket was too gingival and slightly distal;
- the bonding pad already penetrated enamel;
- the crown object origin was not a valid crown-center landmark because crown geometry is offset from that origin;
- the old percentile/end-band placement logic produced the bad high/distal seat;
- previous script-only work was therefore solving the wrong problem indirectly.

This confirmed the decision to stop percentage-guessing versions such as v9/v10 and establish a manual geometric reference first.

### Founder-approved FDI 11 manual reference pose — PASSED

The founder visually approved the new live manual reference pose in front, oblique, profile and occlusal review views.

**This gate is PASSED. D3 as a whole is still OPEN.**

Approved bracket:
- object: `BM_D3_FDI11_StandardBracket`
- tooth: FDI 11 / `upper-right-central-incisor`
- geometry: frozen D2 standard twin bracket; do not redesign
- scale: `0.126330`

Approved world / tooth-relative transform:
- location: `(-4.37843, -16.94044, 0.81598)`
- XYZ Euler rotation: `(167.971°, -0.057°, 0.673°)`
- uniform scale: `0.126330`

Movement from the h70 diagnostic:
- origin delta: `(+0.62117, -0.60215, -1.78946)`
- rotation change: `8.51°`
- slot center moved approximately `1.847` reconstruction units incisally
- slot center moved approximately `0.655` reconstruction units mesially

Pad-contact sampling at the approved pose:
- samples: `9,232`
- median gap: `0.034` reconstruction units
- maximum sampled penetration: `0.148`
- largest sampled gap: `0.102`
- profile review showed a visually seated bonding pad

These are **uncalibrated reconstruction units**, not millimeters. Do not convert them into a manufacturer/clinical bracket-height claim.

### Frozen local reference assets

Codex preserved the approved pose without overwriting the h70 diagnostic.

Local folder:
`C:\Users\HP Elitebook 830 G7\Desktop\BracketMotion_D3`

Founder-approved reference:
- `BracketMotion_D3_FDI11_Founder_Approved_Manual_Reference.blend`
- `BracketMotion_D3_FDI11_Founder_Approved_Manual_Reference.json`

Codex reported that:
- the original h70 file's SHA-256 hash was unchanged before vs after saving;
- the saved reference copy was reopened independently;
- tooth-relative/world transforms, scale, slot center, orientation axes, pad-contact measurements, and all four fixed review-camera transforms were verified;
- the reference record is also embedded in the approved `.blend`.

Treat these local files as the current gold reference for D3.

### Exact status at handoff

- D1: **PASSED**
- D2: **PASSED**
- D3 manual FDI 11 reference placement gate: **PASSED**
- D3 reusable automatic placement logic: **NOT YET PASSED**
- D3 overall: **OPEN**
- full-arch tooth-specific prescription/strap-up mapping: later
- buccal tube: later
- Three.js integration: still blocked until D3 reproducibility is proven

### Next task — do not skip this

The next assistant should remain the monitor/reviewer while Codex continues as the Blender operator.

Do **not** manually hunt for another good pose. The target pose now exists.

Next engineering gate:

1. open/use the founder-approved FDI 11 reference as the target;
2. start from the original real FDI 11 crown + frozen D2 bracket state, not from accumulated v1-v8 patch logic;
3. derive the cleanest deterministic tooth-relative placement method that reproduces the approved pose;
4. preserve fixed crown-referenced review cameras;
5. prove the method reproduces the approved transform/contact within a small explicit tolerance;
6. deliberately change the height parameter once and prove movement is predictable and visible;
7. return to the approved reference setting and prove it reproduces again;
8. stop for founder visual approval before marking D3 complete.

Do not encode manufacturer-specific MBT/Roth torque/angulation or millimeter heights into this gate. Those belong to the later prescription/strap-up system.

### Critical rule for the next assistant

Do not restart D3 from scratch, do not redesign the bracket, and do not continue blind script-version churn.

**The placement target has been found and approved. The remaining D3 problem is reproducibility.**


---

## Completion update — 7 December 2026 · D3 CLOSED

This section supersedes all earlier open-D3 continuation instructions while preserving the failure history above.

### Final accepted bracket family

After D3 placement validation, the founder approved the restrained D2R2 contour refinement:

- final reusable family: standard twin, left-hook twin and right-hook twin;
- gingival silhouette remains softly contoured/tapered;
- incisal silhouette is comparatively flatter;
- slot, bonding base, crosshatch, depth, hooks, material language and placement geometry remain unchanged;
- standard: **14,374 triangles**; each hook variant: **15,938 triangles**;
- mesh/export QA passed with zero non-manifold edges, loose vertices or inconsistent winding;
- D2R2 FDI 11 seating matched the approved D3 placement exactly across transform, slot center and all **9,232** paired pad-gap samples.

**D2R2 is now the frozen bracket family.**

### D3B deterministic replay — PASSED

Two fresh Blender runs reproduced the founder-approved FDI 11 pose from the original case GLB and frozen bracket source.

- maximum tooth-relative/world matrix-entry difference: **1.16 × 10⁻¹⁰**;
- scale difference: **0**;
- slot-floor-center displacement: **0**;
- orientation-axis differences: effectively zero;
- maximum paired pad-gap difference: **1.96 × 10⁻⁶ reconstruction units**;
- all four fixed crown-referenced views matched visually.

### D3C clinician-editable height response — PASSED

The FDI 11 crown-relative height parameter was tested around the approved zero state.

- **+0.60** produced **0.5999999** reconstruction units of incisal slot travel;
- **−0.60** produced **0.5999998** reconstruction units of gingival slot travel;
- orientation and scale remained unchanged;
- fixed review-camera matrices remained unchanged;
- returning to **0.00** reproduced every matrix entry, slot center, orientation axis, scale and all **9,232** pad-gap measurements exactly.

These are reconstruction-space measurements, not clinical millimeters.

### Final status

- D1: **PASSED**
- D2 / D2R2 final bracket family: **PASSED / FROZEN**
- D3 manual FDI 11 reference: **PASSED**
- D3B deterministic replay: **PASSED**
- D3C height-response / return-to-gold: **PASSED**
- D3 overall: **PASSED**
- Current tracker: `BracketMotion-Master-Project-Plan-v123.md`
- Next gate: **D4 — generic molar buccal tube**
- D5 mixed-family placement: later
- D6 full-arch application integration: later

For the next assistant: do not reopen D3 unless a later downstream integration exposes a concrete regression. Continue from D4.
