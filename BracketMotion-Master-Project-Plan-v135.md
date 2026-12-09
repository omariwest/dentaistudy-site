# BracketMotion — Master Project Plan v135

> **Current gate:** D6B-2 — provisional appliance scale, facial direction and central pad seating corrected. **GitHub CI + Vercel build PASS; founder browser visual approval PENDING.**
>
> **Branch:** `bracketmotion` in `omariwest/dentaistudy-site`; DentAIstudy `main` untouched.
>
> **Previous tracker:** [Master Plan v134](BracketMotion-Master-Project-Plan-v134.md).

## D6B-2 — in-place full-arch provisional placement correction · 10 December 2026

### Problem confirmed from the actual source and frozen-assets records

- Old provisional sizing used `abs(localX.x) * worldAabb.width + abs(localX.z) * worldAabb.depth`, which systematically overestimates a **rotated** tooth's mesiodistal dimension and inflates some appliances.
- Old facial orientation used the direction from the whole-arch centroid to an individual tooth. This is not the same as the local tangent/normal of the adjacent teeth, particularly posteriorly.
- Old enamel seat used the GLB **backmost rim bounding-box Z**, not the actual **central bonding pad**. In the frozen meshes the rim is materially deeper than the central pad; using the rim as the central contact reference leaves visible space beneath the pad.
- Accepted case-1 FDI 11, 13, 14, 15, 16 matrices are still the exact frozen matrices; no Blender GLB or accepted proof was modified.

### Clean change in existing source

- Replaced provisional tooth width with the actual 3D crown vertex projections onto the local mesiodistal axis.
- Calculated local facial direction perpendicular to the **neighbor-to-neighbor tangent**, oriented toward the buccal arch side; existing upper/lower body-frame and handedness rules remain in place.
- Measured each frozen asset's central pad-depth from its own geometry and placed that central pad against the raycast enamel surface instead of seating by the remote rim.
- Updated the four proportional width ratios to the measured values of the accepted case-1 placement proofs (approximately 0.392 standard, 0.382 canine, 0.404 premolar, 0.425 molar). **These are uncalibrated illustration ratios, not manufacturer prescriptions**.
- Kept the tooth-relative matrix, actual slot/lumen wire anchors, absent-tooth handling, approved FDI ordering, existing materials and UI; no CSS/JS overrides, no new renderer, no secondary scene logic.
- Code commit `36745087bb9bc70f4a0ed765b4c5be1d2d4c9656`; regression validator commit `588bec65be67090ca254e64391d6dac18c7a2641`.

### Independent scale audit and verified build

- Cross-checked the actual 28-tooth public case-1 GLB vertex coordinates against the old and new provisional size equations. **27 of 28 fallback-sized positions become smaller** (approximately 9–28% on those 27); FDI 41 would be about 4% larger. These are calculated placement widths, **not screenshots or patient calibration**. The five explicitly approved FDI 11/13/14/15/16 positions still use their unchanged saved matrices, not these fallback sizes.
- GitHub Actions [run 48345238014](https://github.com/omariwest/dentaistudy-site/actions/runs/48345238014) **PASS**: existing V1 validator/TypeScript and saved public research geometry checks.
- Protected isolated Vercel preview `dpl_CvNMETXKPFfK5awV78gmpM5YUBrL` **READY**, built from commit `58f767ca4539054afbd6099e5ed98fc1f21b17f4`, with `validate:v1`, `tsc -b`, CephViT model checksum and Vite build all successful.
- [Review D6B-2 in the real appliance viewer](https://bracketmotion-preview-5qfmpjbu2-amarsaaliomer-6121.vercel.app/appliance-preview). No production promotion. Visual/functional browser review is still required.

### Acceptance / remaining issues

- **Do not declare D6B passed** based on these source changes alone. Use real browser views to inspect both arches, rotated incisors, premolar/contact margins, molar handedness and dynamic tooth corrections. Frozen 5-tooth case-1 poses must remain visually correct.
- Research crown geometry is visibly faceted, appliance metal looks too dark under existing lighting, the wire is still only a simple round spline, and final archwire/material look and 3D viewer scale are outstanding. These are future bounded D6B visual corrections.
- D6C and auxiliary appliances remain blocked until the founder passes the complete D6B visual gate.

---

## Earlier project history through v134

# BracketMotion — Master Project Plan v134

> **Current gate:** D6B visual correction — **anatomical wire ordering corrected in source; founder visual acceptance still PENDING**.
>
> **Branch:** `bracketmotion` in `omariwest/dentaistudy-site`. DentAIstudy `main` untouched.
>
> **Previous tracker:** [Master Plan v133](BracketMotion-Master-Project-Plan-v133.md).

## D6B-1 — live wire anatomical sequence · 9 December 2026

**Founder review rejected the current viewer appearance. D6B remains OPEN.**

### Verified defect and in-place correction

- Source in `bracketmotion-site/src/ClinicalViewer.tsx` sorted the upper and lower wire attachment points by global world `X` (`a.pos.x - b.pos.x`), not by dental arch order. In crowded or edited arrangements, this can connect bracket slots in the wrong sequence and make the wire double back.
- Replaced only that sort block with anatomical **FDI** ordering: maxillary 18→11→21→28, mandibular 48→41→31→38, limited to teeth actually present.
- Slot points are still attached to each tooth's live relative pose. Existing dynamic wire rebuild, absent-tooth exclusion, GLB family mapping, materials, JSX, CSS, and clinical controls are unchanged.
- Added a fail-fast regression guard in the **existing** `scripts/validate-v1.mjs` to prohibit a return to world-X sorting.
- Tested the FDI comparator against mixed-order upper/lower arrays, including absent teeth. Results matched anatomical order.
- Code commit: `1ee4f4654d2abf59e39548212f68efb3307e9181`. Validator commit: `354be08a01a7df7f2b0634dbe1702bec19b64a97`.
- GitHub Actions run [`48340327072`](https://github.com/omariwest/dentaistudy-site/actions/runs/48340327072) completed its viewer/source TypeScript and public-research-geometry jobs successfully against the code-change commit.
- **Protected Vercel preview READY** for the subsequent code + validator + v134 source commit `1215350`: deployment `dpl_Fgc5VCwEwxg7YabvydkcT2XDam5g`; [direct appliance review](https://bracketmotion-preview-csbto2m5f-amarsaaliomer-6121.vercel.app/appliance-preview). Build ran the updated `validate:v1` successfully, passed TypeScript, verified the cephalometry asset and completed Vite. No production promotion.
- No founder visual approval or mechanical/clinical fidelity claim: this subtask only corrects anatomical ordering, not NiTi geometry or bracket placement.

### Explicit visual limitations, still unresolved

- The current `CatmullRomCurve3` + round `TubeGeometry` wire is a thin **illustrative spline through actual slot anchors**. It is **not** a calibrated preformed ovoid NiTi archwire, nor does it simulate superelastic material response or detailed wire deformation. Do not call it a finished wire.
- Founder screenshots show oversized/inconsistent attachment appearance, provisional tooth seating, dark/black-looking metal materials, faceted source crowns, and wire disappearing or appearing misaligned in some crowded segments. These are not accepted.
- Frozen Blender geometry assets themselves remain protected. Fix verified issues at the viewer integration/placement/rendering boundary before reconsidering any frozen asset geometry.
- The black appearance is not a selected design language and is not accepted as the final clinical metal rendering.

### Next bounded task

**D6B-2 — inspect and correct provisional appliance scale, facial seating and actual slot/lumen alignment in the existing viewer**, beginning with visibly defective non-reference teeth and maintaining the accepted FDI 11/13/14/15/16 canonical pose proofs. Do not change asset geometry or advance to D6C.

Then independently review the material/lighting response and realistic NiTi wire presentation once the attachment positions are sound. Stop for actual browser visual proof; a TypeScript pass alone does not close D6B.

---

## Earlier project history through v133

# BracketMotion — Master Project Plan v133

> **Current gate:** D6B founder visual review — implementation and protected preview build COMPLETE; visual acceptance PENDING.
>
> **Working branch:** `bracketmotion` in `omariwest/dentaistudy-site`. DentAIstudy `main` untouched.
>
> **Previous tracker:** [Master Plan v132](BracketMotion-Master-Project-Plan-v132.md).

## D6B integration implementation — 9 December 2026

**Source integration complete / static QA and Vercel build passed. Founder visual review still required.**

- Replaced the old procedural twin-bracket, hook and molar-tube construction in the existing `bracketmotion-site/src/ClinicalViewer.tsx` instead of appending a competing rendering system.
- Reused exactly seven frozen production-family GLBs under `bracketmotion-site/public/appliances/`: D2R2 standard twin; D2R3A-R7 handed canines; D2R3B-R1 handed common premolars; and D4B handed molar tubes.
- Added a V1 validator comparing **each of the seven served GLB files byte-for-byte with the frozen original** in `bracketmotion-site/folder/`. It also rejects the old procedural appliance construction.
- The existing GLTFLoader and React Three Fiber viewer load the GLB sources once, clone their scene groups, and keep appliances outside the clinical tooth-model hierarchy so they do not interfere with tooth selection.
- Confirmed the real GLB asset coordinate frames from their embedded glTF headers. Blender is Z-up; the exported GLBs use Y-up. The viewer converts approved Blender 4×4 world matrices by the appropriate axis-conversion similarity transform.
- The canonical public case-1 saved placement positions are used on the **matching canonical case-1 reconstruction only**: FDI 11 D2R2 standard, FDI 13 final R7 canine, FDI 14/15 final R1 premolars, FDI 16 D4B tube. Do not treat these as universal patient-specific transforms.
- The correct local slot/lumen centers drive the wire (4.8 bracket-local units for twins, 6.8 for the D4B tube). Wire curves update when teeth move; each appliance stores a **tooth-relative** placement rather than a stale world-space position.
- All remaining teeth receive provisional arch-derived geometry placement with enamel ray-cast seating; upper/lower and left/right variants are dispatched by tooth frame. The D4B tube's local `+X mesial, +Z occlusal` convention is distinct from the twin bracket family's local frame and is handled separately.
- Preserved the existing five camera views, tooth-selection and edit controls, absent-tooth filtering, clinical layout, and CSS. No inline CSS/JS, no `!important`, no second renderer, and no manufacturing/force predictions.
- Reused the **existing** `/appliance-preview` route for proof: it now opens the canonical public case-1 GLB directly, shows final appliances and wire, and enables interactive tooth corrections in the same viewer. Research preview gating is unchanged.
- Added a public-case-1 GLB copy under `bracketmotion-site/public/appliances/` for this protected reference proof. It is a publicly sourced research reconstruction, not a clinical scan.

### Technical evidence

- Final viewer/source implementation commit: `4af664dea82407cbc0a45c0c55a77410daa07b67`; preceding code/QA commits `d95072a`, `3c967cc`, `a9dba7d`.
- Vercel isolated project: `bracketmotion-preview`. Final preview deployment `dpl_4AM5RFPVaKh1cni2NftQXZTJ3etq`, **READY**.
- Review URL: https://bracketmotion-preview-85qcvbhgz-amarsaaliomer-6121.vercel.app/appliance-preview
- Vercel output confirms `npm run validate:v1` passed, TypeScript `tsc -b` completed without errors, CephViT asset verification passed, and Vite built successfully. Chunk-size advisory is nonblocking.
- Source and build PASS do not prove rendered clinical quality or dynamic appliance clearance; no automated browser screenshot or real interactive browser QA has been performed in this gate.

### Next founder visual gate

Review the *actual browser preview*, not a recreated Blender proof:

1. FDI 11 / 13 / 14 / 15 / 16 correct final families, scale and contact in frontal, oblique and occlusal views.
2. Right/left handedness, upper/lower orientation and appropriate lower-incisor visual size.
3. Wire continuity through the actual slot/lumen centers.
4. Moving/rotating a tooth moves its bracket and its wire point; absent-tooth state removes the corresponding appliance and slot anchor.
5. Check the other teeth's provisional placements. If wrong, correct the specific placement computation; do not redesign frozen assets or silently accept floating brackets.

**Gate status: D6B IMPLEMENTED / BUILD PASSED / FOUNDER VISUAL APPROVAL PENDING.**
No claim of full-arch visual acceptance has been made. Do not advance to D6C or auxiliaries until approved.

### Remaining sequence

After D6B founder acceptance, D6C full-arch visual calibration and correction; then archwire material/size controls, O-ties and steel ligatures, elastomeric power chain, coils, interarch elastics, and final existing-workspace integration/regression. Maintain one approved gate at a time; preserve BracketMotion's photo-guided illustrative / clinician-review boundary.

---

## Earlier project history through v132

# BracketMotion — Master Project Plan v132

> **Current task:** D6B — integrate the frozen appliance family into the real BracketMotion clinical viewer.
>
> **Status:** appliance geometry phase COMPLETE.
>
> **Working branch:** `bracketmotion` in `omariwest/dentaistudy-site`.
>
> **Previous tracker:** [Master Plan v131](BracketMotion-Master-Project-Plan-v131.md).

## D2R3B-R1 premolar family · PASSED / FROZEN · 8 December 2026

Founder review accepts D2R3B-R1 as the final common premolar family.

The small triangular inner-bridge dent seen in D2R3B was removed cleanly from both upper and lower inner bridge surfaces. The repair replaced the affected recess faces with continuous surfaces while preserving the approved slot, outer body, hook, base, scale and FDI 14/15 placement references.

### Final premolar family

- one common geometry family serves **both first and second premolars**;
- body remains straight / **0.00° departure from square**;
- same right-hand GLB and scale are used for FDI 14 and FDI 15; only placement changes;
- patient-left variant is the exact handed mirror;
- final body bounds remain:
  - width **22.2950**
  - height **24.0240**
  - depth **15.7166** bracket-local units;
- final hook language carried from the approved canine family but follows the straight premolar frame:
  - shaft diameter **2.36**
  - cylindrical length **4.07**
  - deck-to-apex **6.66**
  - button/cap **4.68 × 4.04 × 2.04**
  - hook axis **90.00° to the slot**;
- gingival side remains softly contoured and the incisal/occlusal side comparatively flatter;
- slot dimensions/position changed by at most **2.38 × 10⁻⁷** bracket-local units during the dent repair;
- FDI 14 and FDI 15 use the saved D2R3B placement matrices with reconstruction error ≤ **1.49 × 10⁻⁸** per matrix entry.

### Export QA

Each final GLB:
- one connected shell;
- **18,450 triangles**;
- zero non-manifold edges;
- zero winding errors;
- zero loose vertices;
- zero non-adjacent crossings;
- oriented triangles preserved after GLB re-import.

**D2R3B-R1 status: FROZEN / PASSED.**

## Frozen appliance inventory

The geometry phase is now closed. Do not redesign these families unless a concrete defect is later demonstrated.

### 1. Standard twin bracket — D2R2

Use for standard non-hooked twin assignments and as the frozen base visual language.

### 2. Canine family — D2R3A-R7

Dedicated handed canine family.

Frozen defining features:
- **5.50° rhomboidal** canine body / FACC relationship;
- compound-contoured bonding base;
- restrained torque-in-base architecture;
- gingival-soft / incisal-flatter contour polarity;
- final mushroom-button hook:
  - stem length **7.90**
  - stem diameter **2.36**
  - cap **4.68 mesiodistal × 4.04 facial**
  - hook axis **84.50° to slot**, aligned to the canine long tie-wing reference;
- patient-right and patient-left variants;
- FDI 13 proof accepted.

### 3. Premolar family — D2R3B-R1

One straight handed family for **both first and second premolars**.

Do not carry the canine rhomboid into this family.

### 4. Molar buccal tube — D4B

Handed right/left molar tube family, shared by first and second molars.

No separate first-molar / second-molar geometry.

## Canonical local paths

### Blender / appliance research assets

`D:\Business\BracketMotion\BracketMotion\`

Contains:
- `BracketMotion_D1`
- `BracketMotion_D2`
- `BracketMotion_D3`
- `BracketMotion_D4`

Final new premolar family:
`D:\Business\BracketMotion\BracketMotion\BracketMotion_D2\D2R3B-R1_Premolar\`

Final canine family:
`D:\Business\BracketMotion\BracketMotion\BracketMotion_D2\D2R3A-R7_Canine\`

### Application repository

`C:\Users\HP Elitebook 830 G7\Documents\GitHub\dentaistudy-site\`

Branch:
`bracketmotion`

Master trackers and application code belong in the GitHub repository, not in the D-drive Blender asset folders.

## D6 state

D6A inspection was completed before the final canine/premolar revisions. Its purpose was to inspect the existing viewer coordinate system and establish the replacement boundary for the old procedural appliances.

The old procedural viewer must now be replaced with the **final frozen GLB families above**.

Important: D6A's earlier proposed FDI mapping is superseded where it merged canine with first premolar. The final family model is:

- incisors: standard twin family, with lower-incisor size handling still to be finalized during D6 visual calibration;
- canines: dedicated D2R3A-R7 canine family;
- premolars: common D2R3B-R1 premolar family for both first and second premolars;
- molars: common D4B tube family for both first and second molars.

## D6B — next gate

The next assistant must begin by reading:
1. this v132 tracker;
2. the most recent D6A inspection/history in earlier trackers;
3. `ClinicalViewer.tsx` on the `bracketmotion` branch;
4. the final local GLB assets.

Then perform **D6B only**:

- replace the existing procedural bracket/tube geometry in `ClinicalViewer.tsx` with the frozen GLB assets;
- load each asset source once and instance/reuse it;
- use explicit FDI family mapping;
- preserve existing tooth traversal, missing-tooth behavior, upper/lower grouping, tooth editing/movement, bracket/wire toggles and clinical viewer responsiveness;
- use the seated slot/lumen landmark as the appliance/wire reference rather than the old approximate bounding-box point;
- do not leave stale world-space placement cached across tooth edits;
- do not retain procedural fallback geometry after the final GLB mapping is proven;
- do not redesign any frozen appliance during application integration.

### Engineering rules remain active

- edit the real existing blocks; do not append competing overrides;
- no inline CSS/JS;
- no `!important`;
- no hiding old/broken behavior with CSS;
- delete/replace obsolete source cleanly;
- protect current responsive behavior and avoid overflow or horizontal-gap regressions;
- simplest clean implementation that achieves the gate.

## D6B founder-review output

Before proceeding beyond D6B, produce:
- viewer screenshots of a representative upper/right set using final incisor/canine/premolar/molar assets;
- left/right handedness proof;
- upper/lower orientation proof;
- wire-path continuity proof through slot/lumen landmarks;
- proof that moving/editing a tooth keeps its appliance/wire reference attached correctly;
- confirmation that procedural appliance geometry is no longer being used;
- build/typecheck/runtime result.

Stop for founder review before any further gate.

---

## Earlier project history through v131

# BracketMotion — Master Project Plan v131

> **Current task** D2R3B — build the final common premolar bracket family for both first and second premolars.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Previous tracker** [Master Plan v130](BracketMotion-Master-Project-Plan-v130.md).

## D2R3A-R7 canine family · PASSED · 8 December 2026

Founder review accepts R7 as the final canine bracket family.

### Frozen canine architecture

- R3/R5 body architecture retained:
  - restrained **5.5° rhomboidal** canine form;
  - compound-contoured bonding base;
  - restrained torque-in-base architecture;
  - gingival silhouette softly contoured;
  - incisal silhouette comparatively flatter;
  - recessed slot and BracketMotion satin-steel family language.
- Final R7 hook:
  - stem length **7.90 local units**;
  - stem diameter **2.36**;
  - mushroom/button cap **4.68 mesiodistal × 4.04 facial**;
  - hook axis **84.5° to the slot**, i.e. aligned with the approved canine body/FACC reference rather than a 90° vertical post;
  - remains distal and gingival to the slot center for the appropriate handed variant.
- Patient-right and patient-left canine GLBs exported successfully.
- Both variants re-import as one connected shell with:
  - zero non-manifold edges;
  - zero winding errors;
  - zero loose vertices;
  - no non-adjacent triangle crossings.
- **43,158 non-hook body triangles per hand remained unchanged** from the approved body baseline.
- FDI 13 proof:
  - facial-axis target preserved;
  - slot-to-arch angle **5.65°**;
  - **6,728** pad samples;
  - **0 penetrations**;
  - **6,391 / 6,728 (~95.0%)** within 0.10 reconstruction units;
  - median signed gap **0.0522** reconstruction units.

**D2R3A canine family status: FROZEN / PASSED.**

## Premolar family rule carried forward

D2R3B now creates one common premolar geometry family for **both first and second premolars**.

Required differences from the canine family:

- premolar body remains **straight / non-rhomboidal**; do not carry the canine 5.5° rhomboid into premolars;
- first and second premolars share the same physical premolar body geometry;
- use a compact/deeper premolar twin form consistent with the established D2R2 visual language;
- preserve gingival-soft / incisal-flatter contour polarity;
- preserve recessed slot, satin-steel material and bonding-base quality;
- use the **R7 hook language** for the hooked premolar variant:
  - same substantial integrated post/button visual presence;
  - same general stem/cap proportion language;
  - hook orientation follows the premolar body's own straight prescription frame, not the canine rhomboid;
  - distal + gingival for the selected hand.
- do not make separate first-premolar and second-premolar meshes merely to change hook position or prescription.
- create only the minimum standard/hooked handed variants actually required for full-arch mapping.

D6 application integration remains blocked until the premolar family passes founder review.

---

## Earlier project history through v130

# BracketMotion — Master Project Plan v130

> **Current task** D2R3A-R4 — final canine hook refinement before premolar-family work and D6 integration.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Previous tracker** [Master Plan v129](BracketMotion-Master-Project-Plan-v129.md).

## D2R3A-R3 founder review · BODY APPROVED, HOOK NOT YET APPROVED · 7 December 2026

The R3 canine bracket body is accepted as the correct baseline.

R3 achieved the intended canine-specific architecture while preserving BracketMotion family language:

- measured departure from square / rhomboid relationship: **5.50°**;
- compound-contoured bonding base retained;
- restrained torque-in-base architecture retained;
- gingival silhouette remains softer/contoured;
- incisal silhouette remains comparatively flatter;
- FDI 13 facial-axis centering preserved;
- no sampled enamel penetrations in the current proof;
- mesh/export QA passed for both handed variants.

Do **not** redesign the R3 body again unless a later concrete defect appears.

### R4 required correction — hook only

The remaining founder-rejected detail is the canine hook.

Current R3 hook dimensions are too visually timid:
- stem length: **6.2 local units**;
- stem diameter: **1.68**;
- terminal button diameter: **3.04**.

The hook also reads too close to a straight 90° vertical post relative to the rhomboidal bracket body.

R4 must:
- increase overall hook visual presence;
- lengthen the gingival stem;
- increase stem thickness modestly;
- increase terminal button diameter modestly;
- angle the hook stem so its visual axis follows the same restrained rhomboidal / built-in-tip direction as the canine bracket rather than reading as a vertical 90° post;
- keep the hook distal and gingival to the slot center;
- preserve the R3 bracket body, slot, base, pad contour, scale language and FDI 13 centering.

The desired result is a clearly visible canine hook comparable in visual presence to conventional fixed-appliance reference imagery, but not an oversized molar-style swept hook.

## Premolar hook rule

The future common premolar family for first and second premolars must **not** inherit the undersized R2/R3 hook treatment.

When D2R3B premolar geometry is created:
- both first and second premolars use the same premolar geometry family;
- the hooked premolar variant should use a clearly visible gingival-distal hook with visual presence consistent with the final approved canine R4 hook;
- premolar hook orientation must follow the premolar bracket's own final body/prescription orientation rather than remaining an arbitrary vertical post;
- do not create separate first-premolar and second-premolar mesh families merely to change the hook.

D6 remains blocked until the canine and premolar families are founder-approved.

---

## Earlier project history through v129

# BracketMotion — Master Project Plan v129

> **Current task** D2R3A-R1 — redesign the dedicated canine bracket as a true canine straight-wire family before D6 integration.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Previous tracker** [Master Plan v128](BracketMotion-Master-Project-Plan-v128.md).

## D2R3A founder review · REJECTED · 7 December 2026

The first dedicated canine revision is rejected.

It corrected the earlier gingival/incisal contour conflict and preserved the FDI 13 placement reference, but the standalone form still reads as a rectangular hooked twin rather than a true canine-specific straight-wire bracket.

The founder requires the canine family to express the characteristic canine architecture before D6:

### Canine form requirements

- **Rhomboidal facial silhouette:** the overall tie-wing/body silhouette should read as a restrained slanted parallelogram rather than a true rectangle.
- **Long-axis/FACC logic:** the vertical tie-wing reference edges should be visually alignable with the canine clinical-crown long axis while the horizontal slot carries a restrained built-in mesiodistal tip relationship.
- **Compound-contoured/anatomically contoured bonding base:** the pad must curve in both the mesiodistal and occlusogingival directions to seat on the prominent canine facial ridge without behaving like a flat incisor pad.
- **Generic torque-in-base style architecture:** use restrained base/body thickness variation to express canine buccolingual prescription geometry while keeping the facial slot/tie-wing face visually coherent. Do not encode or claim manufacturer-specific torque values.
- **Correct contour polarity:** gingival silhouette remains softer/contoured; incisal silhouette remains comparatively flatter.
- **Hook:** distal and gingival for the selected hand.
- **Family distinction:** canine must remain visibly distinct from the future premolar family.

The exact numerical tip/torque values remain uncalibrated/generic. BracketMotion is not claiming MBT, Roth, Andrews, Damon or any other manufacturer-specific prescription.

### Placement consequence

The old D5B proof remains the reference for:
- FDI 13 facial-axis center;
- long-axis orientation concept;
- slot/arch relationship;
- scale language;
- distal/gingival hook direction.

However, the new compound-contoured base may change pad contact. Do **not** freeze the old D5B bonding-pad vertices or force the exact old world matrix if that would prevent anatomical seating.

For the redesigned canine proof:
- preserve the approved slot-center/facial-axis target;
- preserve the intended slot path and hook handedness;
- re-seat the new base against FDI 13 as needed;
- re-measure contact after geometry changes.

D6 integration remains blocked until founder approval.

## Local root

Canonical local work root is now:

`D:\Business\BracketMotion\`

The moved project folders D1–D4 live under this root. Future local references must use this path. No Desktop paths should be reintroduced.

---

## Earlier project history through v128

# BracketMotion — Master Project Plan v128

> **Current task** D6A-R1 — resolve the frozen-family mapping/contour conflict before application integration.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Previous tracker** [Master Plan v127](BracketMotion-Master-Project-Plan-v127.md).

## D6A review decision · NOT PASSED YET · 7 December 2026

D6A correctly inspected the old procedural viewer and the five frozen GLBs, but the proposed family mapping is not accepted yet.

Two issues must be resolved before D6B:

### 1. Canine and premolar must remain distinct appliance families

The durable family rule from the earlier approved plan remains authoritative:

- **Incisor:** standard twin family.
- **Canine:** distinct canine twin family, visually slightly taller/narrower with a gingival hook; upper/lower and left/right clinical differences are then completed through handedness and per-FDI placement/prescription transforms.
- **Premolar:** one common premolar twin geometry for both first and second premolars. Do not make first premolar one family and second premolar another. A restrained common premolar form should be compact/deeper than the canine form.
- **Molar:** one handed buccal-tube geometry per patient side; first and second molars reuse the same tube family.

Therefore the rejected D6A proposal:
- 13/14 = Hooked
- 15 = Standard

is not the final mapping.

FDI 13 is an approved **placement proof**, not proof that the final canine and premolar meshes must be the same physical geometry.

### 2. Hooked-family gingival/incisal contour conflict must be corrected in geometry

D6A found a real orientation conflict in the current hooked D2R2 GLBs:

- the revised flatter incisal edge and the hook occupy the same local side;
- the approved D5B transform correctly puts the hook gingivally;
- that transform therefore puts the flatter edge gingivally as well.

Do not solve this by flipping the whole bracket or accepting an inverted morphology.

The final family rule remains:
- **gingival silhouette:** softly contoured/rounded;
- **incisal/occlusal silhouette:** comparatively flatter;
- **hook:** gingival and distal where clinically assigned.

The geometry must satisfy all three simultaneously.

### Required bridge before D6B

Create a small frozen-family refinement gate before integration:

- preserve the approved D2R2 standard incisor geometry unchanged;
- derive a dedicated **canine** family from the approved D5B visual direction, with the correct gingival hook and correct gingival/incisal contour relationship;
- derive one common **premolar** family for both first and second premolars, visually distinct from the canine family but consistent with the same D2R2 material/slot/base language;
- create only the handed variants genuinely required for distal hook placement;
- preserve approved scale language and seating landmarks;
- prove each revised family on one representative crown before full-arch use.

This is a geometry-family correction, not a return to manufacturer-specific prescription modelling.

## Local project organization rule

The active Blender research folders should no longer live on Desktop.

Move the complete working folders, preserving their exact names and contents:

- `C:\Users\HP Elitebook 830 G7\Desktop\BracketMotion_D1`
- `C:\Users\HP Elitebook 830 G7\Desktop\BracketMotion_D2`
- `C:\Users\HP Elitebook 830 G7\Desktop\BracketMotion_D3`
- `C:\Users\HP Elitebook 830 G7\Desktop\BracketMotion_D4`

into:

`D:\Business\BracketMotion\`

Final paths:

- `D:\Business\BracketMotion\BracketMotion_D1`
- `D:\Business\BracketMotion\BracketMotion_D2`
- `D:\Business\BracketMotion\BracketMotion_D3`
- `D:\Business\BracketMotion\BracketMotion_D4`

Do not flatten, rename, or discard files. Verify copied/moved contents before deleting the Desktop originals. Update future local path references to the D-drive locations.

## D6 remains blocked

Do not replace the application's procedural appliance path with frozen GLBs until the family/contour bridge above passes founder review.

---

## Earlier project history through v127

# BracketMotion — Master Project Plan v127

> **Current task** D6 — full-arch application integration using the frozen Blender appliance family and the existing React Three Fiber / Three.js placement architecture.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v126](BracketMotion-Master-Project-Plan-v126.md).

## D5 PASSED · representative mixed-family placement proof · 7 December 2026

The founder approved D5C without further correction.

The corrected public case-1 upper arch reproduced the three accepted reference placements exactly:

- **FDI 11:** frozen D2R2 standard bracket using the approved D3 transform.
- **FDI 13:** frozen D2R2 HookRight bracket using the approved D5B transform.
- **FDI 16:** frozen patient-right D4B molar tube using the approved centered D5A R1 transform.

Verification:

- all three source meshes matched their approved proof sources;
- all three transforms/scales reproduced exactly;
- bracket widths remain coherent at ~3.10 reconstruction units, while the molar tube spans ~4.72;
- both hooks remain distal and gingival;
- all three pads appear seated;
- the slot/lumen landmarks follow the arch in anterior-to-posterior order 11 → 13 → 16;
- total vertical landmark spread across the three accepted references is ~0.86 reconstruction units;
- founder visually approved frontal/buccal, upper-right oblique, occlusal and close relationship views.

**D5A: PASSED.**
**D5B: PASSED.**
**D5C: PASSED.**
**D5 overall: PASSED.**

## Lower-incisor and tooth-family visual rule

A separate lower-incisor mesh has **not** been created and is **not required** at this stage.

The frozen D2R2 geometry family remains the reusable source. Tooth-family differences that do not require genuinely different hardware geometry should be expressed through controlled per-family/per-FDI placement, scale and prescription transforms.

For D6/full-arch mapping:

- lower incisors should use the same approved standard twin geometry with a restrained smaller visual scale than upper incisors where the reconstructed crown proportions require it;
- do not copy the upper-incisor size blindly onto lower incisors;
- upper/lower canine differences remain prescription/placement transforms on the correct handed hooked geometry;
- first/second premolars reuse the hooked/standard family as clinically appropriate and may use restrained scale/placement differences rather than duplicated meshes;
- first/second molars reuse the approved handed D4B tube family at the same geometry; only placement/scale changes are allowed if full-arch review shows a real need;
- preserve the final D2R2 morphology rule: **gingival silhouette softly contoured, incisal/occlusal silhouette comparatively flatter**. Do not invert that contour on lower brackets.

No manufacturer-specific prescription or calibrated millimeter dimensions are claimed.

## D6 ACTIVE · full-arch application integration

The original durable D6 definition remains in force:

- replace the rejected old P2 appliance-geometry path with the frozen Blender GLB family inside the existing React Three Fiber / Three.js viewer;
- reuse the existing placement/correction architecture;
- remove obsolete rejected geometry at the source rather than hiding it;
- introduce a clean tooth-family mapping layer for asset choice, handedness, controlled scale and later prescription transforms;
- preserve clinician-editable illustrative placement and the existing BracketMotion product boundaries;
- after the frozen family is integrated and founder-approved across the full arch, continue archwire, O-ties, power chain, coil spring and elastics in the previously planned order.

### D6 sub-gates

- **D6A — source/integration contract:** inspect the current viewer appliance path, obsolete P2 geometry, asset loading, tooth mapping and placement correction architecture; define the minimal exact replacement path and tooth-family mapping, including lower-incisor scaling. No broad UI redesign.
- **D6B — frozen family integration:** replace the obsolete geometry path with D2R2 standard/hooked and D4B handed tube assets in the existing viewer, preserving current controls and responsiveness.
- **D6C — full-arch placement review:** populate the representative full arch through the existing placement architecture, visually inspect upper/lower family sizing, handedness and orientation, then founder-review before mechanics are added.

---

## Earlier project history through v126

# BracketMotion — Master Project Plan v126

> **Current task** D5C — inspect the representative upper-right appliance set together before D6 full-arch integration.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v125](BracketMotion-Master-Project-Plan-v125.md).

## D5B PASSED · FDI 13 hooked canine bracket placement · 7 December 2026

The founder approved the D5B placement of the frozen D2R2 HookRight twin bracket on corrected public case-1 FDI 13.

- Exact mesh source: `BracketMotion_Twin_HookRight_D2R2.glb` from the frozen D2R2 family.
- HookRight was selected after inspecting both handed meshes; with the pad against enamel and bracket +Z gingival, its hook tip lands distal and gingival to the slot center.
- Slot center is on the measured canine facial-axis midpoint.
- Final slot-to-local-arch angle: **4.28°**.
- Uniform scale remains **0.126330056**.
- Pad contact: **98.90%** of 6,444 samples within ±0.10 reconstruction units and **100%** within ±0.20; median signed gap **+0.0300**.
- The founder approved the facial, oblique, occlusal and distal-profile views.

**D5B status: PASSED.**

## Canine / premolar family rule · geometry vs prescription

Do not create four separate canine GLB meshes.

The frozen D2R2 geometry family remains:
- standard twin;
- HookRight twin;
- HookLeft twin.

Right/left hook handedness is a real geometry distinction and is already represented by the two hooked meshes. Upper/lower and tooth-specific canine angulation are **placement/prescription transforms**, not new mesh geometry.

Later strap-up/prescription mapping may assign FDI-specific transform values for UR3/UL3/LR3/LL3 (and premolars where needed), including tip/torque/in-out/rotation conventions, while reusing the same frozen hooked geometry. Do not duplicate geometry merely to encode angulation.

For the current visual product, first/second premolars may reuse the same bracket geometry family and differ through placement/scale/prescription only if later full-arch review justifies it.

## D5C ACTIVE · representative mixed-family proof

Assemble one small upper-right representative set from already approved placements/assets:

- FDI 11 — standard D2R2 bracket using the approved D3 placement;
- FDI 13 — HookRight D2R2 bracket using the approved D5B placement;
- FDI 16 — patient-right D4B molar tube using the approved centered D5A R1 placement.

Review them together on the corrected public case-1 model for coherent facial orientation, relative scale, hook direction and a plausible continuous slot/lumen path before D6.

Do not create full-arch duplication or application integration until this mixed-family proof is approved.

---

## Earlier project history through v125

# BracketMotion — Master Project Plan v125

> **Current task** D5B — prove one handed hooked bracket on a representative real canine/premolar crown before mixed-family review.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v124](BracketMotion-Master-Project-Plan-v124.md).

## D5A PASSED · FDI 16 molar-tube placement · 7 December 2026

The founder approved the centered D5A R1 placement of the patient-right D4B molar tube on the corrected public case-1 FDI 16 crown.

- First D5A candidate was rejected because it favored the best-fitting distal buccal patch rather than the crown facial-axis center.
- R1 corrected that by moving the lumen center to the measured buccal silhouette midpoint and reducing the lumen-to-arch yaw.
- Final crown-frame lumen mesiodistal position: **+0.115**, versus measured buccal silhouette midpoint **+0.110** reconstruction units.
- Final lumen angle from the local FDI 17→15 arch direction: **4.25°**, reduced from the rejected candidate's **11.62°**.
- Uniform tube scale remains **0.126330056**, matching the approved D2R2/D3 family scale convention.
- Hook remains distal and gingival.
- Pad contact on the centered seat: **65.54%** of samples within ±0.10 and **97.25%** within ±0.20 reconstruction units; no enamel sample extended beyond the outer facial metal.
- The founder accepted the small contact-uniformity tradeoff because the centered facial-axis placement is visually and clinically more coherent than the rejected distal seat.

**D5A status: PASSED.**

## D5B ACTIVE · representative hooked bracket placement

Next gate:

- Select one representative corrected public case-1 canine or premolar crown.
- Use the correct handed D2R2 hooked bracket.
- Establish one founder-reviewable facial-axis placement using the D3/D5A discipline: center first, then solve contact; do not choose an off-center patch merely because it seats more uniformly.
- Preserve the frozen bracket mesh.
- Record slot center, axes, transform, crown-relative center position and pad-contact measurements.
- Stop for founder review before assembling the mixed D5C set.

---

## Earlier project history through v124

# BracketMotion — Master Project Plan v124

> **Current task** D5 — prove the approved appliance family on representative real reconstructed teeth before full-arch integration.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v123](BracketMotion-Master-Project-Plan-v123.md).

## D4 PASSED · generic handed molar buccal-tube family · 7 December 2026

The founder approved the standalone D4A molar buccal-tube design and the D4B handed family.

- Generic direct-bond molar buccal tube with one rectangular main lumen, integrated distal-gingival hook, contoured bonding pad and physical retention relief.
- Same generic geometry serves both first and second molars for the current visual product; no separate 6/7 meshes.
- No headgear tube, extra auxiliary tube, manufacturer branding or manufacturer-specific prescription geometry.
- D4B provides deterministic **patient-right** and **patient-left** variants from the same approved master.
- Hook handedness mirrors correctly while preserving gingival height.
- Both lumens measure **6.32 × 5.60 visual units** and passed all **81** clearance probes from each end.
- `D5_Lumen_Center` reimported at Blender local `(0, 6.8, 0)` in both handed variants.
- Each reimported GLB has one connected mesh and **23,500 triangles** with **0 nonmanifold edges, 0 winding errors, 0 loose vertices, 0 degenerate triangles and 0 detected nonadjacent self-intersections**.
- A second reproducible build from the approved D4A master reproduced both handed GLBs byte-for-byte.

**D4 status: PASSED.**

## D5 ACTIVE · representative tooth placement set

D5 expands placement carefully before any full-arch duplication.

Planned sub-gates:

- **D5A:** place the approved patient-right molar tube on the real corrected public case-1 FDI 16 crown and establish one founder-approved molar reference pose / contact proof.
- **D5B:** place the correct handed hooked bracket on one representative canine/premolar crown using the same placement discipline.
- **D5C:** inspect a small representative upper-right appliance set together — standard incisor bracket, hooked canine/premolar bracket and molar tube — and verify coherent facial orientation and slot/lumen path before D6.

Do not jump directly to full-arch duplication or application integration. The purpose of D5 is to expose any tooth-family placement problem while the review set is still small.

---

## Earlier project history through v123

# BracketMotion — Master Project Plan v123

> **Current task** D4 — build and founder-approve one generic molar buccal-tube asset in Blender before mixed-family placement.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v122](BracketMotion-Master-Project-Plan-v122.md).

## D2R2 FINAL · founder-approved frozen bracket family · 7 December 2026

The founder approved the final D2R2 contour refinement after D3 placement validation.

- Final family: standard twin, left-hook twin and right-hook twin.
- D2R1 added a restrained gingival contour/taper.
- D2R2 retained that gingival contour and reduced the incisal center-to-shoulder drop from **0.91 to 0.41 bracket-local units**, producing the approved flatter-incisal / softer-gingival silhouette.
- Slot geometry and slot center, bonding base, crosshatch retention surface, bracket depth, hook geometry, material language and D3 placement geometry were preserved.
- Standard remains **14,374 triangles**; each hook variant remains **15,938 triangles**.
- Blender QA: **0 non-manifold edges, 0 loose vertices, 0 inconsistent edge winding**. Each GLB retains the same two pre-existing zero-area export triangles at their original locations.
- All three GLBs reimported successfully.
- The refined standard bracket reproduced the approved FDI 11 seating with **zero placement-matrix difference, zero slot-center displacement and zero difference across all 9,232 paired pad-to-enamel gap samples**.

**D2R2 is the frozen bracket family for subsequent BracketMotion work.**

## D3 PASSED · one-crown placement and reproducibility proof · 7 December 2026

D3 is complete for the corrected public case-1 FDI 11 crown.

- **Manual reference gate PASSED:** founder approved the FDI 11 bracket pose in fixed front, oblique, profile and occlusal views.
- **D3B deterministic replay PASSED:** two clean-source runs from the original crown and frozen bracket reproduced the approved pose. Maximum matrix-entry difference was **1.16 × 10⁻¹⁰**; slot-floor-center displacement was **0**; maximum paired pad-gap difference was **1.96 × 10⁻⁶ reconstruction units**.
- **D3C height-response PASSED:** a crown-relative signed height parameter moved the slot center predictably **+0.60 incisally** and **−0.60 gingivally** while preserving orientation, scale and facial-depth setting. Returning the parameter to zero reproduced every matrix entry, slot center, orientation axis, scale and all **9,232** pad-gap measurements exactly.
- Fixed crown-referenced cameras were preserved; review cameras do not follow the bracket.
- D3 establishes a reproducible placement proof for this FDI 11 source pair. It does **not** yet prove a universal automatic placement rule for every tooth.
- All placement distances remain **uncalibrated reconstruction units**, not millimeters. No manufacturer-specific MBT/Roth height, torque, tip, in-out or indirect-bonding claim is made.

**D3 status: PASSED.**

## D4 ACTIVE · generic molar buccal tube

Next gate:

- Build one original, generic molar buccal-tube asset in Blender.
- Match the approved D2R2 material language and general scale convention.
- Keep the form visually and mechanically recognizable but brand-neutral and non-manufacturer-specific.
- Validate mesh/export health and side/profile silhouette.
- Stop for founder visual approval before any mixed-family placement.
- D5 mixed-family placement and D6 full-arch viewer integration remain blocked until D4 passes.

---

## Earlier project history through v122

# BracketMotion — Master Project Plan v122

> **Current task** D3 — prove one frozen D2 standard bracket on the corrected public case-1 FDI 11 crown with real surface contact, scale registration and orientation.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v121](BracketMotion-Master-Project-Plan-v121.md).

## D2 PASS · bracket variants + bonding mesh · 6 December 2026

Founder visually approved the D2 family and authorized D3.

- Standard twin, right-hook twin and left-hook twin generated from the frozen D1 master.
- Added a shallow physical crosshatch retention texture to the lingual bonding surface. This is a visual retention-mesh detail only; it is not a manufacturing base specification.
- D2 Blender QA: standard **14,374 triangles**, right hook **15,938**, left hook **15,938**; all three report **0 non-manifold edges** and **0 loose vertices**.
- Left/right hook variants preserve the same master geometry and differ only in the asymmetric hook side.
- D1/D2 remain generic visual archetypes. Tooth-specific prescription variation (tip, torque, in-out, base geometry and hook rules by FDI) will be implemented later as a dedicated prescription/strap-up asset layer after placement/scale are proven. Do not create redundant tooth-specific assets before that gate.

**D2 status: PASSED.**

## D3 ACTIVE · one-crown placement proof

- Target crown: corrected public case-1 **FDI 11** from the existing five-photo research workflow.
- Target appliance: frozen **D2 standard twin bracket**.
- The original fitted case-1 GLB was a short-retention research artifact and is no longer a durable project asset. Re-run the same verified v111 public-case workflow with unchanged inputs/parameters to recover the identical workflow product; do not invent a replacement tooth.
- Once recovered, isolate FDI 11, establish crown-relative scale and a local facial surface frame, seat the bracket base against that surface, and verify front/oblique/profile/occlusal views.
- No molar tube, full-arch duplication, wire, O-ties, app integration or prescription library until this one-crown contact/orientation proof is approved.

---

## Earlier project history through v121

> **Current task** D2 local verification of the frozen Blender bracket family variants: standard, right-hook and left-hook, now with a shallow physical crosshatch bonding-base detail.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v120](BracketMotion-Master-Project-Plan-v120.md).

## D1 — Final master-bracket refinement and freeze — PASSED · 5 December 2026

Founder visually approved the D1 Blender result and explicitly authorized progression to D2.

Verified D1 outputs supplied back from Blender 5.3:
- `BracketMotion_Twin_Standard_D1.glb`
- `BracketMotion_Twin_Hooked_D1.glb`
- `BracketMotion_D1_Master.blend`
- `D1_mesh_QA.txt`

Blender mesh QA:
- Standard: 4,543 vertices, 9,082 triangles, 0 non-manifold edges, 0 loose vertices.
- Hooked: 5,325 vertices, 10,646 triangles, 0 non-manifold edges, 0 loose vertices.

Founder visual verdict: **PASS**. The rejected CadQuery v1-v11 family remains retired.

A separate GLB reader showed export vertex-split seams despite Blender's zero-non-manifold result. This is not being treated as a visual rejection; D2 source adds a small pre-export weld and face-normal recalculation so the issue is not knowingly carried forward.

## D2 — Mirror / variant preparation + bonding-base mesh — SOURCE COMPLETE; LOCAL BLENDER GATE PENDING

Founder requested one small detail before/with D2: replace the plain polished bonding face with a realistic-looking retention mesh. Keep this lightweight because it will be largely hidden once bonded to the crown.

D2 implementation:
- Preserves the frozen D1 facial geometry and true archwire slot.
- Adds a **shallow physical crosshatch/diamond retention relief directly into the curved lingual bonding surface**. It is geometry, not an image texture, and remains explicitly visual/non-manufacturing.
- Generates exactly three reusable assets from one source:
  1. standard twin, no hook;
  2. right-hook twin;
  3. left-hook twin.
- Left/right hook placement is deterministic from the same master parameters. No redundant maxillary/mandibular copies.
- Adds a small pre-export coincident-vertex weld and face-normal recalculation.
- Output target: `~/Desktop/BracketMotion_D2/` with three GLBs, `BracketMotion_D2_Master.blend` and `D2_mesh_QA.txt`.
- Source artifact produced in conversation: `BracketMotion_D2_Blender_Variants.py`.

**D2 gate:** founder runs the D2 script in Blender 5.3, reviews all three variants plus the bonding-face mesh, and returns the QA file/screenshots. Do not start D3 until this gate passes.

---

## Earlier project history through v120

> **Current task** Freeze the founder-approved Blender twin-bracket visual family, create only the minimum reusable bracket variants, then prove placement on one corrected case-1 crown before building the molar tube or expanding to a full arch.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v119](BracketMotion-Master-Project-Plan-v119.md).

## P1R-D · Blender bracket family pivot and integration plan · 5 December 2026

**Founder decision:** standalone CadQuery bracket v11 is REJECTED. Stop refining the v1-v11 CadQuery visual family. The founder independently tested Blender 5.3 procedural hard-surface generation with a side AI assistant and produced a materially better twin-bracket form that is much closer to the established Sketchfab visual benchmark. This becomes the new visual asset direction.

### What is accepted now

- The **Blender v3 twin-bracket visual direction is founder-approved for continuation** and replaces the rejected CadQuery visual family.
- The result has the important visual language the founder wanted: four distinct tie wings, central recessed window/slot structure, curved compact base, machined bevels, stainless-steel appearance and an integrated mushroom-style hook variant.
- This acceptance is **visual / asset-direction approval**, not a claim of manufacturer prescription, verified 0.022-inch physical calibration, exact tip/torque/in-out values, indirect-bonding accuracy or clinical manufacturing suitability.
- The external Sketchfab model remains a **visual benchmark only**. No proprietary mesh is copied, imported or redistributed.

### Minimum asset family — do not overbuild tooth-specific copies

For the current BracketMotion photo-guided visualization role, do **not** create separate upper/lower/right/left meshes merely by duplicating the same geometry. Use transforms and mirroring for orientation where geometry is unchanged.

Create and freeze only these reusable visual assets first:

1. **Standard twin bracket** — no hook.
2. **Hooked twin bracket — right** — canine/premolar visual variant.
3. **Hooked twin bracket — left** — mirrored hook placement where required.
4. **Molar buccal tube** — separate original Blender asset.

Maxillary/mandibular and individual-tooth orientation are handled by placement transforms on the crown. Tooth-specific prescription values, exact torque/tip and manufacturer families remain outside this visual-asset gate unless a later clinical requirement justifies them.

### Sequential task plan

#### D1 — Final master-bracket refinement and freeze
- Start from the current Blender v3 result.
- Make only final geometry/material corrections needed for consistent front, oblique and profile appearance.
- Produce the **standard no-hook** and **hooked** versions from the same source script, not separate hand-built geometry systems.
- Verify clean exportable mesh, real slot opening/negative space, no obvious self-intersection or floating components, sensible normals and a web-appropriate polygon count.
- Export GLB(s) and preserve the exact Blender Python source used to generate them.
- **Gate:** founder reviews one concise board / screenshots and explicitly freezes the master bracket family.

#### D2 — Mirror / variant preparation
- Generate left/right hook variants from the frozen hooked master using deterministic mirroring/orientation.
- Do not create redundant upper/lower copies.
- Verify that mirroring does not invert normals, break the hook, slot or shading.
- **Gate:** variants are visually equivalent and export correctly.

#### D3 — One-crown integration proof
- Use the **real corrected public case-1 crown** from the existing BracketMotion five-photo research workflow.
- Place exactly **one frozen standard bracket** on one crown before spending more time on other appliance geometry.
- Use the crown surface / normal and local facial patch for contact and orientation; do not return to the rejected bounding-box placement shortcut.
- Establish a single documented scene-scale conversion / crown-relative scale rule before placement.
- Show front, oblique and occlusal/profile proof.
- **Gate:** bracket looks bonded to enamel, not floating, clipping, oversized or gingival.

#### D4 — Molar buccal tube
- Only after D3 proves the scale/contact/orientation path, build one original molar buccal-tube asset in Blender with the same material language and scale convention.
- Keep this visual and mechanically recognizable, not manufacturer-specific.
- Validate export and side/profile silhouette.
- **Gate:** founder approves the tube before mixed-family placement.

#### D5 — Small appliance placement set
- After D4 passes, place a small representative set: one incisor bracket, one hooked canine/premolar bracket and one molar tube on the corrected case-1 model.
- Verify common slot height/orientation and arch continuity.
- No full-arch duplication until this mixed-family proof looks professional.
- **Gate:** founder approval.

#### D6 — Full-arch integration
- Only after D5 passes, replace the rejected old P2 appliance geometry path with the frozen Blender GLB family inside the existing React Three Fiber / Three.js viewer.
- Reuse existing placement/correction architecture; remove obsolete rejected geometry at the source rather than hiding it.
- Then continue archwire, O-ties, power chain, coil spring and elastics in the previously planned order.

### Why this order

The expensive mistake in the rejected P2.4 attempt was scaling bad geometry across the whole arch before proving one asset and one tooth contact. This plan prevents repeating that failure. Freeze the bracket family, prove **one real crown contact immediately**, then build the tube and expand gradually.

**Current gate:** D1. No application, Supabase, Gemini, Vercel or full-arch changes until the Blender master bracket family is frozen.

---

## Earlier project history through v119

> **Current task** Founder visual review of the standalone upper-central twin bracket v11. The founder rejected v10 on 5 December 2026.
> **Working branch** `bracketmotion` in `omariwest/dentaistudy-site`.
> **Product charter** [BracketMotion Product Identity](BracketMotion-Product-Identity.md).
> **Previous tracker** [Master Plan v118](BracketMotion-Master-Project-Plan-v118.md).

## P1R-C · Upper-central twin bracket v11 · 5 December 2026

The founder rejected v10’s appearance and asked the assistant to repeat the self-directed CAD, render and critique cycle. The reference was the founder’s three saved screenshots of the [Sketchfab model](https://sketchfab.com/3d-models/teeth-3d-print-model-dcca1cb3f5b6466695a90547c3074bfb). The frontal close-up made the design difference visible. Broad tie wings fill the four corners and sit against the slotted body. The four raised caps in v10 stood apart on long posts.

- **First CAD pass.** Replaced the separate caps and posts with four swept tie wings, paired shoulders and a curved bonding pad fused into one metal body. Cut the archwire channel through both ends. A short demonstration wire remains a separate mesh.
- **Second CAD pass.** Front and oblique inspection showed over-rounded wing faces and an undivided inner shoulder. Lowered and flattened the broad wing faces, tapered the tips, thinned the pad and divided the two inner bearing lands with a shallow central relief. Finished the four exposed slot-mouth edges with a small geometric radius. The four swept-back lips have open undercuts.
- **Export verification.** The GLB contains a bracket body of 49,425 triangles and a removable wire of 3,748 triangles in two mesh primitives. An underside support face was missing from an intermediate tessellation. Replacing its multi-section neck with a two-section taper produced a closed export. Both final meshes have zero open or non-manifold edges after coincident positions are welded for the check. The CAD body and wire are valid solids with no intersecting volume. An independent check of the exported triangles passed 49 longitudinal clearance probes inside the wire envelope, solid wall and floor controls, and a surface/empty-space check beneath all four wings. With the wire excluded, the exported depth-to-width ratio is 0.444, compared with 0.718 in v10. These are prototype proportions.
- **Visual proof.** Blender imported the final GLB for all three images on the review board. The oblique view shows the archwire. The facial and profile views expose the slot and undercuts. The board carries the current study number.

**Durable files.** `/BracketMotion/Prototypes/UpperCentral/v11/` contains `build_v11.py`, `render_v11.py`, `board_v11.py`, `BracketMotion_UCI_v11_visual.glb`, `BracketMotion_UCI_v11_anchors.json` and `BracketMotion_v11_review.png`.

- GLB SHA-256 `5d0e7967d056c45ee480f0801b71587f5d58c31777c42054aab2dd92a4bb3c2c`
- Review PNG SHA-256 `83b6fe8f85579320b4359472486d8601ef0e2c611214c4f79f41139eb09b854a`

**Founder decision pending.** If the silhouette falls short, revise this standalone CAD and render it again. Only explicit founder approval opens the next proof of contact and orientation on one corrected public case-1 crown. The full-arch P2.4 result remains rejected. App integration, clinical placement and physical calibration are outside this completed prototype iteration.

---

## Earlier project history through v118

## Task P1R-C — founder rejection of v8; self-prompted redesign through v10 (4 December 2026)

**Founder decision:** v8 REJECTED. Do not place any bracket on a reconstructed crown until the standalone shape is good enough on its own. Continue the established post-agent method: assistant self-prompts as critic/designer, isolates the dominant geometry defect, edits actual CAD, renders, compares, and repeats.

### Benchmark diagnosis

The supplied Sketchfab model remains the visual quality benchmark. Additional current twin-bracket references were inspected only to understand generic manufactured form: compact one-piece body, true open slot, narrow mushroom pylons, generous tie-wing undercuts, broad rounded heads and deliberate slot-wall transitions. No external geometry was copied or imported.

### v9 — architecture correction, INTERMEDIATE

- Removed the long full-width facial rails that made v7/v8 read as a generic H-shaped assembly.
- Replaced them with one compact slotted core and four sculpted tie wings growing from local root blends.
- Slot became an actual Boolean opening in the core rather than a dark strip between stacked bars.
- 20 valid positive-volume CAD solids; 20 named GLB geometries; **22,181 triangles**.
- v9 was intentionally treated as an internal architecture study, not a founder-approval candidate.

Persistent files: **`/BracketMotion/Prototypes/UpperCentral/v9/`**.

### v10 — historical standalone candidate (founder rejected on 5 December 2026)

- Built a deeper one-piece core with **true cut slot plus wider shallow mouth** to create deliberate slot-entry transition instead of a flat groove.
- Four **narrow mushroom pylons** support four much broader rounded tie-wing heads; the head-to-pylon width difference creates genuine visible ligature undercut rather than a decorative cap.
- Added compact polished slot lips only near the slot; did **not** restore the rejected long H rails.
- Reduced demonstration wire again to **0.26** in the same unverified CAD proportion system so wire no longer dominates the bracket face.
- 24/24 CAD solids valid with positive volume; 24 named GLB geometries; **24,373 triangles**.
- GLB SHA256: `f7135b78de85c229ac8e1cfca510c23c6c9fab2b82e3851f2792dfb6154ab658`.
- Review PNG SHA256: `3cf4454c66a109da38badcb5bdb87eaf694d4d44408538afb12fca6b9f7f65d0`.
- Persistent files: **`/BracketMotion/Prototypes/UpperCentral/v10/`**.

**Boundary:** v10 is still only a generic visual CAD prototype. No manufacturer prescription, dimensional calibration, clinical bonding position or tooth placement is claimed. The founder may reject it and request another geometry iteration.

**Hard gate:** **NO crown placement until explicit standalone bracket approval.**

---

## Task P1R-C — original bracket geometry study v8 (4 December 2026)

**Founder authorization:** Continue directly from the verified v116 handoff; preserve v7 as rollback; no application/backend work during standalone bracket refinement.

### v8 change — narrow geometry correction, not a new engine

- **Actual CAD changed:** copied the verified v7 CadQuery source and edited the responsible geometry functions in place for the new prototype. No image-generation geometry, imported commercial mesh, procedural second engine or CSS/UI workaround.
- **Silhouette correction:** reduced visible bonding-pad/body bulk, narrowed the upper/lower facial rails, reduced the rail/shoulder mass that visually merged into a slab, opened the central slot negative space, and changed all four wing stems/heads into narrower, more outward hook-like forms so the twin tie wings read separately.
- **Wire:** demonstration round wire reduced from v7 visual diameter **0.30 → 0.28** in the same unverified CAD proportion system and remains seated through the same slot-anchor logic.
- **Validation:** **24/24 CadQuery solids** are valid with positive volume. Exported GLB has **24 named geometry nodes**, **17,629 triangles**, **333,840 bytes**. GLB SHA256: `fd70ce7d7f753d853d666ddcfabc9cabe98bfd01d7a58f152388a5dfb4bb47a4`. Review PNG SHA256: `c1b9ca6a0ef40e96592221b1ac5e7e1dd0bd588c7521a61c336c3390912664d5`.
- **Honesty boundary:** v8 is a standalone visual prototype only. It is **not** a calibrated clinical bracket, manufacturer prescription, bonding guide or validated tooth placement. Founder visual acceptance is still required.
- **No product changes:** BracketMotion React source, CSS, Supabase client, clinical Edge Function, database, Vercel and DentAIstudy `main` were not modified.

### Persistent v8 source preservation

Saved in the user's personal Library at **`/BracketMotion/Prototypes/UpperCentral/v8/`**:

- `build_v8.py` — Library file `libfile_3642cfc648548191a355cc77d877385e`
- `render_v8.py` — `libfile_6e233a9677e081919daa575dc4053997`
- `board_v8.py` — `libfile_9d0e989fd3ec8191b324d60db885ac51`
- `BracketMotion_UCI_v8_visual.glb` — `libfile_e98534a1b1848191908c3ba2a8414395`
- `BracketMotion_UCI_v8_anchors.json` — `libfile_25bc7eba7a4081918917896ca3a9c317`
- `BracketMotion_v8_review.png` — `libfile_82fafc2fe6408191a71f884efbc461e8`

**Next gate:** founder visually reviews v8 at normal zoom. Do not proceed to full-arch appliances. If accepted, the next proof is exactly **one v8 bracket on one corrected case-1 crown with real surface contact/orientation**. If rejected, change the dominant remaining geometry defect only.

---

## Task P1R-C — original bracket geometry studies v1–v7 (3 December 2026)

**Founder direction:** Stop the six-agent model comparison and create original bracket geometry directly. Keep small iterations; the founder reviews a single image of a real rendered model rather than long writeups, ZIPs or a new website. Blender is NOT required; select the most practical CAD/render software. Keep all application code unchanged until the standalone asset is visually approved. Sketchfab screenshots supplied by founder are **visual references only**, not geometry or asset rights.

### Verified iteration history

- **v1–v2:** First CAD twins and render boards, showed bulky pad / too-large rounded wing structures. v1 rejected internally; v2 an encouraging starting point but not approved.
- **v3:** Slimmer appearance but still visibly rounded blocks.
- **v4:** Added narrow projecting tie-wing posts and more recessed horizontal structure. The design still lacked the reference's refined machined silhouette. Founder encouraged iterative improvement.
- **v5:** Reduced slab-like metal body and thick surface rails; visually not yet acceptable as a finished part.
- **v6:** Separated lower carrier/support from front metal work, smaller bonding pad, slimmer retention wing heads. Rendered frontal/three-quarter/profile review board; founder approved **continuation**, NOT final model acceptance.
- **v7 (CURRENT STANDALONE STUDY):** Re-authored actual CAD with subtly **crowned longitudinal facial bars**, tapered/staggered four tie-wing heads, narrow recessed slot trim, reduced overall pad silhouette and thinner demonstration wire (`WIRE_D=.30` in nominal unverified CAD design units). Generated **24 separate valid positive-volume CAD solids**; Trimesh `.glb` has **24 uniquely named geometry nodes and 21,747 triangles** after a separate reduced-tessellation export pass. This poly count is for one prototype with the demo wire, **not** a proven optimized 28-tooth runtime benchmark. Five VTK offscreen renders and a 1600×1040 PIL review board were created. **Visual acceptance is pending**; full 3D tooth placement and clinical calibration are not tested.
- **Do not imply a finished visual product** just because a screenshot is closer to the benchmark. The reference's silhouette, four wings and metallic look remain the review standard; the next iteration can change geometry, not only lighting.

### Exact working method for future assistants

1. Reopen the three founder-provided Sketchfab screenshots (front, angled close-up and full dental model) and inspect the last approved-for-continuation **v6/v7 review board**, not the rejected full-arch Vercel screenshot. The benchmark is recognizable four-winged twin bracket with authentic negative space, small tie-wing overhangs, rounded machined transitions, genuinely recessed mesiodistal slot and seated continuous slender metal wire.
2. Use **local Python + CadQuery 2.8** to build original lofted analytic solids, not image generation. An `rr_xy(x,y,z,width,height,radius)` rounded-rectangle wire helper feeds `cq.Solid.makeLoft` for base, stem, slot floor and narrow wing posts. A second rounded cross-section helper in the **YZ** plane feeds `cq.Solid.makeLoft` along **X**, producing deliberately crowned horizontal facial bars with tapered ends. Parameter edits go into the original functions, no stacked patches or second engines.
3. Validate every CadQuery shape with `isValid()` and positive `Volume()`. Tessellate (current tested **linear .065, angular .25**) via CadQuery, convert vertices from CAD nominal millimetre-style units to metres (`*0.001`), export uniquely named parts to local GLB with `trimesh.Scene`; `TextureVisuals` + glTF PBR material for satin steel, recessed darker slot, polished trim and silver wire. v7 export produced 24 named meshes and **21,747 triangles** (prior excessive tessellation was corrected). Local GLB is an asset, not a clinical scan or approved commercial attachment.
4. Independently render the original *CAD solids* (not an illustrative AI image) with **VTK 9.6 offscreen**: convert tessellated vertices/faces to vtkPolyData with consistent normals; PBR metallic/roughness, simple authored studio reflection environment and directional lights; parallel camera front (0,0,14), oblique (6.8,4.3,9.0), profile (14,1.8,4). Save PNG images. Composite oblique/front/profile using Pillow into one simple **1600×1040** review board. Present **only the review image** and short informed assessment to the founder unless source is specifically requested.
5. Review geometry at normal zoom, not just a flattering oblique. Compare size and placement of wing heads, plate thickness, curved horizontal rail, real slot negative space and wire diameter. If one weakness dominates, alter that real shape before generating another prototype (v8 etc.). Do not present a CAD render as a validated bracket; user can accept/reject or ask another iteration.
6. **After standalone geometry acceptance**, create one-bracket-on-crown proof on the **real, public-case-1 28-FDI photo-reconstructed GLB** from Task 18, using a local facial patch, actual tooth surface contact + normal, clinician-revisable placement, measured mesh-relative scale (NOT inventing verified mm). Never default to OrganUI model. Only then review wire slot-alignment / full-arch placement and restart full P2/P3 work.

**Durable prototype source preservation (uploaded and verified on 3 December 2026):** The actual v7 working files were saved to the user's persistent personal Library at **`/BracketMotion/Prototypes/UpperCentral/v7/`**. This is separate from GitHub; do not claim v7 CAD source or GLB are committed to the GitHub repository. In a new conversation, retrieve the Library files with `files__list({surface:"library",library_path:"/BracketMotion/Prototypes/UpperCentral/v7"})` or `files__search` scoped to the Library; materialize the exact file when CAD execution is needed. Source files: `build_v7.py`, `render_v7.py`, `board_v7.py`, `BracketMotion_UCI_v7_visual.glb`, `BracketMotion_UCI_v7_anchors.json`, `BracketMotion_v7_review.png`. Their Library uploads succeeded. Saved library IDs: builder `libfile_226fc9a35d3081919d9211ac2d836162`, GLB `libfile_584bb8ed2d548191a5d7b183be67a3cb`, review image `libfile_68160f499dd881919ede5e62a086c85f`. **Do not ask the user to reattach sources before searching this Library folder.**

**Exact local paths from producing container (not guaranteed present in a fresh session):**
- `/mnt/data/BracketMotion_UpperCentral_v7/build_v7.py` — complete original CAD builder + GLB/anchors export; SHA256 `9f3ea16638cc81e79d4ed91f52991e3f78900832c7abf103811a667528c58818`.
- `/mnt/data/BracketMotion_UpperCentral_v7/render_v7.py` — offscreen CAD render pipeline.
- `/mnt/data/BracketMotion_UpperCentral_v7/board_v7.py` — review board assembly.
- `/mnt/data/BracketMotion_UpperCentral_v7/BracketMotion_UCI_v7_visual.glb` — 24-node rendered prototype, SHA256 `67fd93c39f0bf11fb31da134e43ab6bb66a94adad264437109893629d12ab8f0`.
- `/mnt/data/BracketMotion_UpperCentral_v7/BracketMotion_v7_review.png` — three-angle review board. Conversation attachment: `sandbox:/mnt/data/BracketMotion_UpperCentral_v7/BracketMotion_v7_review.png`.
- Earlier design folders exist in this current container at `/mnt/data/BracketMotion_UpperCentral_v1` through `v6`. If unavailable in a fresh session, ask user for the most recent generated source or reconstruct the geometry using this handoff; **never pretend a local file is in GitHub**.

**Current status/gate:** **v7 created and ready for founder review; no standalone bracket geometry accepted yet**. The bracket prototype has not been placed onto BracketMotion's photo-reconstructed case 1. Do not update production UI, shared DentAIstudy main, Supabase, AI or Vercel. P2.4 REJECTED remains true; downstream P3+ BLOCKED.

**Next handoff:** receive founder's assessment of v7, then make a geometrically improved v8 if needed, continuing the same practical CAD render-and-review approach. Avoid reopening the discarded candidate library/free asset debate and avoid agent teams.

---

## P1R — Appliance asset and placement research REOPENED (3 December 2026)

**Founder decision: P2.4 REJECTED.** The five-view browser screenshot showed basic-looking brackets/wires outside tooth enamel, across gingival tissue and visible crown/root anatomy. The quality reference is the founder-supplied Sketchfab 2015-era braces render; it sets professional proportions, tooth-face placement and lighting goals but is not a mesh license. Prior automated CI proved only code/geometry contracts; it did not establish acceptable visual quality. **P2.1 and P2.2 were advanced before P2.1 founder visual acceptance, contrary to the gated plan.** Do not advance to P3.

### P1R confirmed source-of-truth findings

- **Wrong 3D model in prior shortcut:** `App.tsx` `ApplianceQuickPreview` supplies no `modelUrl`; `ClinicalViewer.tsx` therefore fetches pinned public OrganUI/BodyParts3D `teeth.glb` (`MODEL_URL`), **not** the five-photo BracketMotion research reconstruction. `/research-correction` already supports locally selected research GLB and exported corrections. Do not represent either as a clinically validated scan.
- **Actual error in attachment coordinate choice:** `ApplianceIllustration` calls `new Box3().setFromObject(object)`, uses `entry.center` and an axis-aligned projected half-extent to place each bracket along an arch-derived outward direction, with no enamel-only mesh hit or real facial surface normal. The current generic model includes roots/gingiva; bounding-box-derived heights and depth are unsuitable as bonded bracket coordinates. The wire is then interpolated through these incorrect anchor points.
- **Separate geometry problem:** `TwinBracketBody` and `MolarBuccalTube` are composed mainly of generic rounded blocks and cylinders. Four code-selected families alone are not professional appliance topology. Metallic shading cannot fix missing anatomical form or wrong placement.
- **Our actual research achievement is preserved:** the pinned SJTU five-photo reconstruction workflow exported 28 independently FDI-named crown meshes for two public cases; case 1 received a real clinician correction review (FDI 31/41 rotations, 65 seconds, 'Usable after corrections'). This establishes one-case correction feasibility, not scan quality, 3D clinical accuracy, crown enamel completeness, patient generalization, reliable mm scale or gingiva.
- **Research GLB physical dimensions:** `reconstruction/export_emopt.py` expressly sets `units: unverified`; it exports tooth crowns without gingiva and applies the fitted lower-jaw pose for new five-photo results. A true-size bracket GLB in meters cannot simply be dropped onto native research units. A common scene frame and crown-relative size normalization are required for visual trials.
- **Preserve architecture:** keep existing React Three Fiber/Three.js `ClinicalViewer`, selectable FDI teeth, existing correction JSON and existing photo rail. No new 3D engine, CAD, STL-first workflow, simulation claims or patient-data upload. Do not turn an illustrative surface-placement method into autonomous bonding guidance.

### Rechecked external research / usage rights (3 December 2026)

1. **Candidate A — Innerscene single stainless twin bracket**, 194 KB GLB, listed CC0, nominal bracket head about 3.4×3.1 mm with four tie wings, base, slot, sample wire and elastomeric ring; listed overall extents about 9×2.41×4.36 mm including extra parts. [Source](https://www.innerscene.com/tools/library/3d-parts/twin-bracket-with-archwire-and-ligature-true-size-73fb5f7d) · [Terms](https://www.innerscene.com/tools/library/terms). Candidate for a reusable **bracket mesh alone**, not proof of professional render quality.
2. **Candidate B — Innerscene metal-braces typodont**, ~4 MB CC0 GLB, advertised separable brackets, wires, molar bands/tubes, blue ligatures and dental arches. [Source](https://www.innerscene.com/tools/library/3d-parts/upper-and-lower-arches-with-metal-braces-typodont-6b9e543d). Candidate for bracket/buccal-tube inspection and topology, **not a replacement patient model**.
3. **Candidate C — Innerscene molar band with buccal tube**, listed CC0. [Source](https://www.innerscene.com/tools/library/3d-parts/molar-band-with-buccal-tube-76e94633). A band is not a direct-bond buccal tube; do not silently substitute it without evaluating the visible hardware use case.
4. **Excluded — MarcosGraf Blender indirect-bracket-bonding project:** open-source GPLv3 script, but accompanying *Morelli* bracket/tube meshes explicitly require manufacturer permission for commercial redistribution/modification. [Author README](https://github.com/MarcosGraf/blender-indirect-bracket-bonding). Neither that mesh nor the GPL tool is approved for incorporation.
5. **Excluded — paid Sketchfab model:** visual benchmark only; written permission described in v114 does not provide free downloadable source geometry. No geometric copying or purchase.

**Verification boundary:** Verified accessible public candidate **listing descriptions/claimed CC0 status** and legal terms. In this environment the actual Innerscene GLB **binary downloads were not accessible**; no node list, geometry fidelity, triangle count, base mesh topology, surface normals, visual renders, file SHA256 or dependency licensing was independently checked. Therefore **NONE of A/B/C is approved for code integration yet**, and the earlier v114 'hybrid preferred' asset choice is superseded. A listing is not a usable tested mesh.

### Architecture decision — P1R research complete, asset acceptance open

**Use an inspected, license-cleared, high-quality editable 3D appliance asset if one passes; do not recreate high-detail twin brackets from a pile of Three.js boxes.** Reuse existing Three.js only for positioning and dynamic wires/auxiliaries. First proof must use the **real public-case-1 corrected-crown GLB** and exactly **one maxillary central-incisor bracket**, with no gingiva fabricated and with the photo reference available.

The existing placement path must be **replaced in place**, not appended/overridden: establish the research-model coordinate frame; choose a crown-local intended mid-facial candidate region; raycast/inspect actual triangle surface and normal for contact; orient bracket *base* to that surface, with mesiodistal direction from local arch tangent; derive slot center from the actual bracket asset relative to that base. The eventual wire follows confirmed slot anchors, not tooth centers or root-inclusive bounds. Unknown orientation, holes or implausible crown surface should return an explicit unplaced/review state rather than a floating appliance. Relative geometry scale is for an **illustration**, not clinical mm placement. A clinician can adjust position/rotation.

**Next execution gate P1R-A (not started):** Obtain the genuine candidate GLB bytes, record source URL/terms + SHA256; inspect meshes/nodes, separate bracket from example wire/ring, distinguish ligature/tie wings and slot, inspect material response and front/oblique/occlusal render at normal user zoom. If visually crude, **reject**, do not compensate with duplicate procedural geometry. Evaluate candidate B as fallback before considering a dedicated original Blender-authored generic bracket. No image from a competitor is a license to reuse mesh.

**Then P1R-B (not started):** One bracket on the **real case-1 research crown** with scale registration and actual surface contact, front/right/occlusal screenshots, founder visual approval. Until then P2 full-arch build, P3 ligatures, P4–P6 **BLOCKED**. No deployment, source changes or production exposure during P1R research.

**Work performed in v115:** Research and code-path audit only; new tracker, no app/source, Supabase, Vercel, authentication, patient data, DentAIstudy `main`, CSS or JS changes. Original v114 retained unmodified.

---

## Task 18C3 — four reviewable research gates (30 November 2026)

**Founder direction:** execute sequentially and stop for review at each verified gate. The approved product is AI-assisted, five-photo-first conventional bracket visualization; it is **not** an STL/PLY/CAD product. The retired scan importer mentioned in historical trackers is not to be reintroduced. Do not modify the clinical frontend, server, Supabase, Vercel or DentAIstudy main during isolated research.

1. **18C3A — Stage-0 compatibility** (PASS): run the original bounded M-step on public case 0 using actual 18C1 inferred edges; verify finite M/E losses and nonzero camera/relative-arch parameter change, with zero tooth-coordinate change. This proves optimizer execution, **not** tooth fitting.
2. **18C3B — Tooth pose fitting:** **PASS** — bounded original stage-1/2 pose/scale steps executed, record genuine FDI-specific displacement, bounded numerical behavior and failure causes; no manufactured geometry or accuracy claims.
3. **18C3C — Tooth shape + actual export:** **PASS** on the original published five-photo case; newly calculated H5 and 28 named watertight GLB teeth with verified lower-row relative pose. Research-only, uncalibrated and not clinically validated.
4. **18C3D — Visual/projection assessment:** **COMPLETE as measurement; photo-fidelity gate HELD**. Five published photo overlays inspected: acceptable broad positioning in occlusal view, but significant buccal/posterior discrepancies. Approximate convex-hull contours are not evidence of validated dental geometry; next diagnosis must distinguish renderer artifact from actual model fit.

### Restored preferred-run audit (v110)

- [x] Existing workflow restored to source default **z=0**, **three** original camera E/M passes, **zero** additional pose/shape cycles, original public case 0. [GitHub run 46469798724](https://github.com/omariwest/dentaistudy-site/actions/runs/46469798724) **SUCCESS** for fitting, newly generated H5/GLB and **28/28 watertight teeth**, verified fitted lower-jaw transform.
- [x] **Exact numerical/byte reproducibility is NOT proven:** v110 rollback H5 SHA256 `692c8e6b0dd0a18fff72bd561f51f290af5dab7c1d0f7cd151947905f1f48fcb` versus preserved v108 H5 SHA256 `688178776c6e17ed7cfdf14e2316efcfe12a62b364661aec96ccdd3f8c04931e`. Original z=0 v110 source P_pred F1(4px) **upper 0.56265, lower 0.71181, left 0.38495, right 0.29755, frontal 0.47972** versus selected saved v108 **0.58521, 0.70440, 0.38937, 0.29022, 0.42404**. Both run successfully, but outputs differ; note small camera-stage loss fluctuations can amplify in nonlinear fitting. The reason for run-to-run variation has **not** been proven.
- [x] **Do not silently replace the selected v108 model.** Keep its original already verified H5 and five-source score vector as the protected research reference. The current workflow has source/default z=0 and passes geometry QA but does not guarantee identical numerical output under repeated runs; deterministic production reconstruction remains a **future release gate**, not a reason to add premature optimizer machinery.
- [x] Research artifact: `bracketmotion-preferred-3pass-v110-regression`, ID **15403455560** (3-day retention). No real patient material, Vercel, Supabase, DentAIstudy main or clinical app changes.

## Task 18C4C — persist and restore approved clinician corrections (1 December 2026)

**Product decision:** the founder, an orthodontic resident, reviewed the actual v111 reconstructed **public case 1** in the v112 browser correction workspace. The exported file `bracketmotion-case1-correction-review.json` records **65 seconds**, **2 adjusted teeth** (FDI **31** and **41**), **rotations only**, no translations, and judgment **"Usable after corrections"** with note **"it was so easy and good i approve it"**. This proves one clinician could correct this specific public research model quickly; it does **NOT** establish scan-equivalent accuracy, real-patient generalization, bracket-placement correctness, or independent clinical validation. Keep `clinical_validation=NOT_ESTABLISHED`.

- [x] **v112 clinical-usability acceptance recorded** from the uploaded exported JSON; no invented findings or unobserved tooth changes. The saved original v108 case-0 model remains selected for research-reference comparisons.
- [x] **v113 minimal edit:** changed only the existing `App.tsx` developer-only `ResearchCorrectionReview` route to accept previously exported review JSON after the matching case-1 GLB is selected. It checks case number, source model filename, review-only status, 28 FDI keys, finite 3D offset/rotation tuples, edit counts and basic bounds. It restores the two edited teeth, user notes, clinician assessment and elapsed review time into the existing `PhotoMatchState` and **same existing** `ClinicalViewer`; no new code module, frontend style, route, database table, or cloud upload.
- [x] **Automated V1/TypeScript and existing two-case geometry CI PASS:** [run 46485339414](https://github.com/omariwest/dentaistudy-site/actions/runs/46485339414) both jobs SUCCESS. Import validates case number, original model filename, two FDI keys and finite offset triplets; refuses unmatched files with a visible error. **Actual mouse/browser replay of user-uploaded JSON remains a separate hands-on check**; do not infer that from CI. Other 26 teeth should remain unchanged; verify during manual replay.
- [ ] **Founder browser replay gate:** in the isolated Vercel research preview select original `NEW-photo-fit-case1.glb` and the existing correction JSON, verify FDI 31/41 rotations restored; reset one tooth, export again and confirm only one edit remains. Browser validation is a human check, distinct from passing CI. No need to claim it automatically.
- [ ] **STOP before v114, as founder requested.** After verified Vercel preview and founder correction replay, discuss the bracket/wire visualization plan rather than implementing it now. No Sketchfab/Blender appliance integration, biomechanics, backend, or optimizer modifications.

## Task 18C4B — real case-1 clinician correction feasibility (1 December 2026)

**Question:** Can a clinician select, translate and rotate the approximate photo-derived crowns rapidly enough to make lower anterior spacing/crowding recognizable and prepare a useful *illustration*? This is not a blinded clinical validation, a simulation of treatment movement or an F1 optimization task.

- [x] Inspected existing `ClinicalViewer.tsx`, `PhotoMatchWorkspace.tsx` and `photoMatch.ts`. The real product already has selectable FDI teeth, Move / Rotate / Reset, stateful edits and five-photo references. **Critical incompatibility identified:** it loads an OrganUI generic GLB and limits every move to **0.24 model units** while the new research GLB's tooth dimensions are many source units; research tooth mesh vertices are in arch coordinates, so raw rotation around mesh origin swings entire teeth around the arch origin.
- [x] Modified the EXISTING ClinicalViewer to accept an optional local research `modelUrl` while preserving generic default for all live product paths. For **research GLB only**, clone and recenter each tooth's *own geometry* to put rotation around its actual crown center, retain the fitted jaw node transform, and allow per-tooth translation limits scaled to **40% of that tooth's native bounding extent** (source native units, NOT mm); rotation cap 0.55 rad. Clamp actual displayed positions and persisted offsets consistently. Validate that 28 FDI tooth meshes are identifiable. Do not touch patient model sources, force models or general appliance mechanics.
- [x] Reused EXISTING PhotoMatchWorkspace controls and photo reference rail; added optional research-only gating to hide unused gingiva/bracket/archwire and approval/generation controls that would mislead. Added a **development-only** route `/research-correction` in the existing App. It lets the clinician choose the extracted local case-1 GLB, review original published five photos (source-pinned public URLs), edit tooth positions, reset edits and export a **local JSON** with FDI correction offsets, elapsed review time and qualitative assessment. No new CSS/JS files, styles/classes, model-copy Git commits, or production upload/storage services.
- [x] Extended EXISTING 18B CI workflow with a frontend-only TypeScript/contract job alongside geometry regression; GitHub Actions run must be checked before declaring the probe ready.
- [x] **Code/geometry contract QA PASS, not a browser clinician trial:** [GitHub Actions 46476662345](https://github.com/omariwest/dentaistudy-site/actions/runs/46476662345) passed the existing V1 app contracts, TypeScript compile and both original 18B geometry regressions. The research GLB `NEW-photo-fit-case1.glb` from v111 (SHA256 `ad2152a752b931f10537d26787ae8ba5e0e5eab5d0ab2a1e112f8b0a276bf674`) was independently opened locally: 28 exact FDI nodes checked, lower incisors FDI **31, 32, 41, 42** underwent bounded translation and local Y rotation using each tooth's own pivot, **all other 24 tooth nodes remained geometrically unchanged**; native-unit limits ~2.77–3.12. These are NOT mm. Research QA report `case1-correction-geometry-QA.json` preserved as a conversation artifact, not added to the repository. Also corrected reset logic in the EXISTING `PhotoMatchWorkspace`: a zero transform now removes the FDI edit key instead of falsely counting a reset as a correction. Final [GitHub Actions run 46477008520](https://github.com/omariwest/dentaistudy-site/actions/runs/46477008520) completed SUCCESS for both TypeScript/V1 and both saved research-model geometry jobs.
- [x] **Real browser/clinician workflow user test PASS for one published research case:** founder/orthodontic resident performed mouse-driven correction of FDI 31 and 41 (rotations only), exported local JSON in **65 seconds**, marked **"Usable after corrections"**, and explicitly approved. Do not infer general clinical accuracy or multi-clinician validation.
- [x] **Clinician review completed on public case 1 (limited-scope usability acceptance):** submitted exported correction JSON confirms 65 s, 2 rotations, FDI 31 and 41, assessment usable after corrections. This is one resident’s review, not general clinical validity or verified attachment/biomechanics.
- [x] Remain on `bracketmotion` research branch. No Supabase, Vercel, DentAIstudy `main`, or production Photo Match data flow modifications; no STL/PLY/CAD, no F1 chasing and no optimizer tuning. The `modelUrl` is optional and unset for all existing app consumers, and the review route is guarded by Vite `import.meta.env.DEV`.

## Task 18C4A — second public-case practical 3D usefulness (1 December 2026)

**Purpose:** BracketMotion is a photo-first **clinician-reviewed illustration** for conventional fixed-appliance treatment discussions, not an STL/CAD product, scan-equivalent result or 100%-accurate 3D dentition. v110 closed the uncontrolled hyperparameter search; this is a different published patient/demo record, not another F1 optimization.

- [x] Confirmed the pinned research authors' case **1** has its own five supplied intraoral photographs and a 28-tooth all-present mask, matching our existing source contract. This is a new case relative to BracketMotion's earlier case-0 tuning, **not proven independently held-out** from the researchers' AI development. We must not advertise clinical generalization based on two research demos.
- [x] Edited only the **existing isolated research GitHub workflow** to process `--case 1`, `--public-case 1`, and clearly labelled **case1** artifact filenames. Exact original model, learned mask network, source statistical teeth, pre-existing 3 camera E/M passes, 20 bounded tooth steps, GLB exporter, and five-photo QA are unchanged. No new Python/CSS/JS, no production site or patient data.
- [x] **Technical pipeline PASS:** [GitHub run 46472837029](https://github.com/omariwest/dentaistudy-site/actions/runs/46472837029) completed using pinned research public **case 1**. Five original photos → learned masks → original EMOpt5Views (3 camera E/M passes) → fresh `NEW-photo-fit-case1.h5` → fresh 28 individually FDI-named GLB teeth, **28/28 watertight**, **158,750 triangles**, verified upper/lower relative-jaw transform, finite meshes, five public photo overlays and three-view point-cloud preview. Original 28 FDI pose states changed; 27 tooth shape surfaces had nonzero additional Stage-3 displacement. Research artifact `bracketmotion-v111-second-public-case-evaluation` **15402189707**, three-day retention. No case-0 H5 used as shortcut and no source/optimizer hyperparameters changed.
- [x] **Engineering visual review performed (NOT clinician acceptance):** five case-1 original public photo overlays inspected. Overall upper arch outlines, central-incisor spacing and most frontal/left/right buccal visible tooth arrangements resemble the photographs enough for an *approximate illustration concept*. **Lower occlusal is the clear weakness**: lower anterior tooth contours are shifted/overlapping relative to visible crowded teeth and posterior edges partly extend beyond the image boundary. Direct source predicted contour F1 at 4px for lower view **0.18810** (exported GLB hull **0.21012**) versus roughly **0.51–0.59** on other source views. These figures describe one same-case research contour check, NOT clinical accuracy. Existing native 3D QA view is a point-cloud orientation snapshot, not a tested interactive bracket-placement viewer. The mesh has no gingiva or roots. Need a clinician to judge whether manual corrections are fast enough.
- [x] **Decision: research demonstration PASS; clinician-ready automatic matching NOT PASS.** Case 1 supports the technical feasibility of creating editable dental-crown geometry from photos, with recognizable arrangements but a material lower-anterior mismatch. Do not release it as patient-matched or bracket-placement-ready. The shortest useful next gate is to test a **minimal clinician correction interaction** using existing viewer controls on a copied *public* model in an isolated context, with five photos available as references, without new clinical mechanics, backend, CSS frameworks, or AI optimization. If that correction is too slow or ambiguous, reassess the product hypothesis rather than add endless fitting stages.
- [ ] **Founder/orthodontist review still required:** inspect case-1 overlays and sample 3D model, especially lower occlusal anterior fit, then decide whether correction time is acceptable for the intended conventional-brackets visualization task. No UI replacement, backend, Vercel/Supabase integration or private-patient uploads authorized by this engineering test. Saved selected v108 case-0 H5 and its nondeterministic-repeat caveat remain unchanged.

## Task 18C3J — one original relative-jaw initial depth candidate (1 December 2026)

**Goal:** a narrow, controlled test of whether the original author's relative-jaw initialization choices could improve buccal/posterior projection without changing the reconstruction engine. This is **not** a full reproduction of camera extrinsic + relative pose grid searches. No 100% accuracy ambition or premature platform integration.

- [x] Inspected the pinned author's `EMOpt5Views.searchDefaultRelativePoseParams()`: the original initial `rela.t.z` candidate values are **0, 3, 6**; default initial value is **0**. Choosing 3 is an **original-author candidate**, not a new guessed dental dimension. The full author's grid searches separately involve 2D rigid registration; do not import them unless a small trial justifies it.
- [x] Added optional `--initial-relative-z` to EXISTING `preflight_parametric_fit.py` with choices `0,3,6` and default `0`. Apply `3` using original source `assignValue2RelaPoseParamByName` before initial E-step. Unset flag keeps exact v108/v109 default path, no new module, pipeline, model or front-end.
- [x] Updated EXISTING public-only workflow to try `3` with original five photo masks, source statistical tooth priors, Stage-0 3 camera E/M passes, stages 1/2/3 inner iterations 20 and zero extra pose/shape cycles. Save 28 FDI tooth H5/GLB and five source/GLB overlay reports.
- [x] **Research experiment executed and measured (1 December 2026):** [GitHub Actions run 46469009603](https://github.com/omariwest/dentaistudy-site/actions/runs/46469009603) successful using published original z=3 candidate, 3 camera E/M passes and same five masks. P_pred F1(4px) **upper 0.58521→0.52240, lower 0.70440→0.65482, left 0.38937→0.38234, right 0.29022→0.28801, frontal 0.42404→0.43811** versus v108; **four of five regressed**. Mean contour distances z=3: **upper 4.755, lower 3.557, left 8.563, right 12.274, frontal 6.297px**. Original final Stage-3 E loss **34.41206** (v108 ~34.04570); 28/28 named, watertight meshes passed and original lower-jaw relative pose verified. Visual source overlays inspected; no material posterior-buccal improvement. Research artifact `bracketmotion-18c3j-original-jaw-depth-3-probe` ID **15402657762** (short retention).
- [x] **Engineering decision: REJECT z=3**, retain selected v108 z=0. Reverted existing public research CI to the original default z=0 with three camera E/M passes and no extra pose-shape cycles. The single optional `--initial-relative-z` flag retains its source-backed values for reproducibility, but is **not** active in the preferred workflow. No new grid searches: the user explicitly prioritizes a workable approximate product over endless numerical tuning. Never splice competing photo-specific geometries into a physically inconsistent model. The next strategic gate is assessing intended clinical *visualization usefulness* and minimum acceptable fidelity with independent research/public examples and clinician input, not striving for perfect contours; preserve data/clinical deployment restrictions.

## Task 18C3I — original alternating tooth pose and shape E/M experiment (1 December 2026)

**Scope:** Precisely one isolated research test, keeping the v108 selected three-pass camera *initialization*. The original research M-steps may jointly adjust cameras while fitting tooth parameters; they are not artificially frozen. No Vercel, Supabase, frontend, 3D editor, or patient material.

- [x] Edited the **existing** `preflight_parametric_fit.py` with opt-in `--pose-shape-cycles 1/2` (default **0** guarantees legacy v108 behavior). After the already proven stage-3 fit, run up to two extra original-source alternating cycles: `stage2 rotation → stage2 scale → stage3 shape → stage2 translation → stage3 E-step`. Uses the original bounded optimizer and original learned public-photo masks.
- [x] At each outer cycle, require finite accepted 28-tooth geometry/positive scale and strictly improved **original** E loss, otherwise restore best full E-step source state. Record proposed/accepted steps, baseline and selected objective. This protects geometry stability but **does not** guarantee better photo contours, anatomy or clinical fit.
- [x] Edited existing research CI workflow to run the same pinned public five-photograph case and v108 camera 3-pass initialization, inner maxiter=20 and two extra pose/shape cycles. Preserve actual new H5, GLB, five direct P_pred overlays, original inferred-edge metrics, 28-FDI mesh QA, and short-lived research artifact.
- [x] **Research execution PASS, selection REJECTED:** [GitHub Actions run 46465872831](https://github.com/omariwest/dentaistudy-site/actions/runs/46465872831) completed. Original second-stage E-loss dropped from **34.51861 → 30.52521 → 29.74549** through two accepted original alternating cycles (rotation, scale, shape, translation). All 28 FDI meshes remained individually named, watertight and lower relative-jaw pose verified. Direct original source `P_pred` F1(4px) vs preferred v108: **upper 0.58521→0.62783**, **lower 0.70440→0.69110**, **left 0.38937→0.38512**, **right 0.29022→0.26311**, **frontal 0.42404→0.46410**. Despite lower internal E objective, **three of five source contour scores worsened**, including right buccal. Source-to-photo mean contour distance improved for upper (4.273→3.956px), left (8.685→8.417px), right (12.339→11.230px), frontal (6.507→6.329px), but worsened lower (3.312→3.504px). Mixed metrics and persistent posterior mismatch are not sufficient to select this more complex run. Artifact `bracketmotion-18c3i-alternating-pose-shape-research` ID **15401401324** (short retention).
- [x] **Engineering selection:** keep the verified three-pass v108 model as preferred until there is stronger all-view visual/contour evidence. Restored existing research workflow's no-extra-cycles configuration, leaving `--pose-shape-cycles` opt-in and default `0` for scientific repeatability. [Rollback CI 46466858453](https://github.com/omariwest/dentaistudy-site/actions/runs/46466858453) PASS with v108 byte-identical H5, original five 4px F1 scores **0.58521 / 0.70440 / 0.38937 / 0.29022 / 0.42404**, 28/28 FDI named watertight tooth meshes and fitted lower-jaw alignment; artifact **15402080593** (3-day retention). No new modules. The actual pinned author's alternating order is functional, but increased E-loss fit alone does not solve posterior buccal mismatch. Next candidate is the author's original camera/grid and relative-jaw initialization search, in a separate controlled public-case gate. **18C4, 18D and 18E remain blocked** pending independent anatomy/photo quality review.

## Task 18C3H — six original Stage-0 camera E/M passes (1 December 2026)

**Purpose:** v107 demonstrated that repeating original E/M camera fitting materially improves all five same-case photo contours. Test one additional small, controlled budget before any source-level grid search or clinical integration.

- [x] Edited only the existing `--stage0-passes` allowed values `(1, 3, 6)`; old default `1` and earlier `3` remain usable. The exact original optimizer code and best-state-on-loss-improvement rollback remain unchanged. No new research modules.
- [x] Edited existing public-only CI workflow to use `--stage0-passes 6` with identical learned five-view masks, original source statistical teeth, fixed random seed and prior Stage-1/2/3 inner iteration caps. Produce the same H5, GLB, five source `P_pred` point sets and photo overlays.
- [x] **Measured public research comparison:** [v108 six-pass run 46461927466](https://github.com/omariwest/dentaistudy-site/actions/runs/46461927466) completed SUCCESS, all 6 camera E/M passes accepted by original Stage-0 E loss (camera loss **158.875→68.800** vs three-pass model), but final Stage-3 E loss **worsened 34.046→34.618** and original source contour **F1(4px) fell in four of five views**: upper **0.58521→0.56716**, lower **0.70440→0.63048**, left **0.38937→0.34945**, right **0.29022→0.27643**; only frontal **0.42404→0.48486** improved. GLB F1 likewise fell in four views; all 28 named meshes remain watertight and lower-jaw pose intact. Source and five photo overlays archived as `task18c3h-six-camera-outer-em-public-benchmark`, artifact **15397864173** (expires 3 December 2026).
- [x] **Senior engineering decision:** six-pass configuration is **not the preferred model** because it reduced original camera E objective but worsened four of five direct photo contour F1s and slightly worsened the full fitted Stage-3 E loss. **Restored the existing research GitHub workflow from six to three camera passes** in place. [Preferred three-pass rerun 46462797328](https://github.com/omariwest/dentaistudy-site/actions/runs/46462797328) PASS, research artifact **15398559986**: the newly generated H5 is **byte-identical** to the previous selected v107 H5 and all five original source F1 scores are identical (**0.58521, 0.70440, 0.38937, 0.29022, 0.42404**). The Poisson-generated GLB binary differed slightly across runners but remains 28/28 watertight/named with fitted relative jaw transform verified; do not conflate nondeterministic mesh tessellation with optimizer output. The CLI's six-pass option remains solely for reproducible research, not default. We must not choose models using only SLSQP E loss or a single frontal view. The residual posterior mismatch persists at three passes, so full original camera-grid initialization and alternating pose/shape loops need separate bounded/validated study before any 18C4/18D/18E deployment.

## Task 18C3G — original stage-0 repeated camera E/M benchmark (1 December 2026)

**Reason:** v105 ruled out GLB rendering as principal mismatch; v106 improved every source F1(4px) with longer single-pass inner SLSQP but did not fix buccal alignment. The authors' pinned `run_emopt` uses repeated E/M with best-loss checkpoints. Test this missing ingredient in a small, reproducible gate before expensive full grid searches.

- [x] Edited the EXISTING `preflight_parametric_fit.py` Stage-0 section to optionally attempt **three** original camera E/M passes (15 inner SLSQP iterations per pass), with a fresh original E-step after each and rollback to the best previously saved source state if loss does not improve. Default remains exactly one pass, preserving earlier 18C2/18C3A contracts.
- [x] Updated the EXISTING research CI workflow to use `--stage0-passes 3` with the same original case 0 public five images, 20 inner stage-1/2/3 SLSQP iterations, original fitted 28-tooth GLB, five direct source P_pred contours and five overlays. No new module, second model, CAD source, Supabase, Vercel or production processing.
- [x] **Research CI PASS (1 December 2026):** [run 46460997577](https://github.com/omariwest/dentaistudy-site/actions/runs/46460997577), exact five public photos, original source pinned. All three bounded camera E/M passes accepted as source E-loss improvement: **393.72178→286.24708→158.87535** (first pass 393.72 from original 549.41). Final source Stage-3 E objective **59.58445→34.04570** vs v106. **Original P_pred F1(4px)** upper **0.45824→0.58521**, lower **0.59149→0.70440**, left **0.36585→0.38937**, right **0.22917→0.29022**, frontal **0.40749→0.42404**. All five source contour mean distances improved (right **16.168→12.339px**). New H5/GLB retained 28 FDI-named watertight teeth and fitted lower relative jaw pose. Research artifact **15398413082** (3-day retention).
- [x] **Interpretation:** repeating the original camera E/M stage, not replacing geometry or the boundary detector, produced clear improvement in both fit loss and photo contour measurements. Occlusal fit is now materially better, but both buccal projections retain posterior mismatch (right source F1 only **0.29022**). This is evidence to extend the same rollback-safe camera stage modestly, not yet to assert patient-matched clinical reconstruction. Original full upstream schedule includes up to ten Stage-0 cycles and camera-grid initialization; next experiment can test **six** of the same Stage-0 E/M passes without new code architecture.

## Task 18C3F — bounded original optimizer iteration-budget benchmark (1 December 2026)

**Objective:** Find whether weak upstream P_pred-to-photo alignment was partly caused by the deliberately minimal 18C3A/B/C optimization budgets. This is one controlled experiment, not a second 3D engine or new product feature.

- [x] Edited existing `preflight_parametric_fit.py` SLSQP iteration option allow-lists only: permit 15 iterations for stage 0 and 20 for original stage 1/2/3, retaining older 3/5/5 settings and default E-only operation. All original upstream algorithms, priors, objective functions, consistency checks, FDI labelling and photo inputs unchanged.
- [x] Edited existing public-only workflow to run original stage 0=15, original stage 1/2=20, original stage 3=20; keep exactly the same H5, GLB, P_pred export, five-view inferred-mask QA metrics and five red/green photo overlays.
- [x] **CI PASS, comparison evaluated:** [run 46459907376](https://github.com/omariwest/dentaistudy-site/actions/runs/46459907376), public original case 0, 15 camera / 20 pose-scale-shape inner SLSQP iterations. **Original P_pred F1(4px)** vs source-inferred network increased **upper 0.41759→0.45824, lower 0.50392→0.59149, left 0.24994→0.36585, right 0.18110→0.22917, frontal 0.31592→0.40749.** Internal final EM E objective 62.35350→59.58445, but that loss alone is not evidence of clinical fidelity. **Right buccal symmetric mean distance worsened 15.117→16.168px** even though its tolerance F1 rose; visually posterior buccal teeth remain displaced. The 28 labelled and 28 watertight teeth and fitted lower-jaw pose QA remain PASS (157,724 triangles). Exact research artifact `task18c3f-extended-original-optimizer-public-benchmark` ID **15398536199** (3-day retention).
- [x] **Fidelity gate HOLD despite experiment improvement.** The extended optimizer gives higher 4px F1 in all views but **does not resolve** lateral/posterior mismatch and even worsens right-buccal mean contour displacement. Upstream network edge segmentation is strong on the same public case versus author-labelled contours (**right buccal F1(4px) 0.95893; left 0.98556**), making input mask prediction alone an unlikely dominant cause here. Inspection of upstream pinned `main.py` reveals the ORIGINAL `run_emopt` procedure uses `searchDefaultRelativePoseParams`, `gridSearchExtrinsicParams`, `gridSearchRelativePoseParams` plus 10 camera, 5 row-scale and 10 alternating pose/shape outer E/M cycles at 20 SLSQP iterations each. BracketMotion research has so far run **one outer pass**, even with extended inner iterations. Next bounded experiment should test a SMALL number of original repeated E/M cycles with rollback on worsening E loss before expensive camera grid search. No new engine or patient use.

## Task 18C3E — diagnose source-model contour versus GLB overlay (1 December 2026)

**Goal:** Diagnose the v104 buccal/posterior mismatch with the smallest original-research-only change, before attempting optimizer tuning or broader clinical tests. The founder explicitly authorized engineering diagnosis and further corrections. 18C4/18D/18E remain blocked by unproven photo fidelity.

- [x] Extended the EXISTING `preflight_parametric_fit.py`: optionally save all five of the original pinned `EMOpt5Views.P_pred` visible tooth contour point sets immediately after actual Stage-3 photo-based fitting, in a short-lived numeric NPZ. No alternative tooth reconstruction and no substitute saved demo model.
- [x] Extended the EXISTING `verify_saved_cases.py`: compare the original optimizer contours directly with the inferred five-photo edges and separately with v104's approximate GLB convex-hull contours. Output side-by-side direct-source contour overlays (green) vs original inferred boundaries (cyan) alongside the existing GLB (red) overlays and the same 4/8 px tolerance metrics.
- [x] Updated the EXISTING isolated research CI workflow and archival paths; only public original five-view images and temporary artifacts, no Vercel, Supabase, DentAIstudy main or clinical application changes.
- [x] **Research execution PASS:** [run 46459017594](https://github.com/omariwest/dentaistudy-site/actions/runs/46459017594) produced five original 2D `P_pred` arrays (1,302; 1,322; 1,014; 1,004; 1,362 points), five additional direct source overlays, original point archive and quantitative JSON. Prior saved-model/geometry regression [run 46459017610](https://github.com/omariwest/dentaistudy-site/actions/runs/46459017610) PASS. Artifact `task18c3e-upstream-contour-diagnosis`, ID **15398505262**, short retention through 3 Dec 2026. Direct original-vs-GLB 4px F1 was **0.9898, 0.9880, 0.9738, 0.9708, 0.9998**, respectively. No patient photos used.
- [x] **Diagnosis: principal visible mismatch already exists in upstream P_pred and original five-photo fitting.** Original P_pred F1(4px) against inferred public contours **upper 0.4176, lower 0.5039, left 0.2499, right 0.1811, frontal 0.3159**. The separate exported-GLB F1s in the same new run are **0.4330, 0.5622, 0.2680, 0.1940, 0.3550**; GLB is similar or slightly higher on all five, and original-vs-GLB P_pred 4px F1 ranges 0.971–1.000. Original point density vs GLB dense raster makes absolute F1 not directly interchangeable, but source-to-GLB mean contour differences are only **0.8–1.3 pixels**. The right buccal error exists upstream (mean original-vs-inferred distance **15.1px**); replacing the GLB renderer would not address this. **Next proposed gate:** controlled larger SLSQP iteration-budget experiment using the same original `EMOpt5Views`, same five source photos and independent 18C3E metrics; if insufficient, investigate the original camera/pose search and input edge quality. No accuracy claim yet.

### Task 18C3D — five-photo GLB projection and quality review (30 November 2026)

- [x] Founder accepted 18C3C and approved executing original-public-case five-view model-vs-photo validation before any backend work.
- [x] Extended the existing `verify_saved_cases.py` rather than creating a parallel renderer: take the **actual newly exported GLB** and fitted H5 camera parameters; reuse original source `const.py` view-specific tooth visibility and FDI order; undo fitted lower-jaw pose **only** for the lower occlusal camera as the upstream original does. Preserve original fitted lower-row pose for buccal/frontal views.
- [x] Added independently computed **approximate** per-tooth, depth-ordered 2D silhouette overlays on the original five public photographs, compared to actual 18C1 inferred contours and original author's labelled edges. Record tolerance-4px/8px F1, symmetric pixel distances, per-view visibility and five overlays/montage. A per-tooth convex-hull silhouette is *not* an exact 3D renderer or biological tooth validation; the input photos are reused from fitting, so comparisons are not out-of-sample.
- [x] Updated only the existing 18C2–3 research GitHub workflow and existing source-only regression tests; retains archived H5/GLB and 3-day photo-overlay research artifacts. Fixed a stale log field incorrectly implying 3D research output had not been generated.
- [x] **Numerical and CI QA DONE (30 November 2026):** [research run 46452124079](https://github.com/omariwest/dentaistudy-site/actions/runs/46452124079) completed SUCCESS; old 18B research/regression [run 46452124184](https://github.com/omariwest/dentaistudy-site/actions/runs/46452124184) completed SUCCESS. Exact public research artifact **15395550033**, expires **3 December 2026**. All five images produced, H5/GLB retained and independently projected using correct saved camera/relative-arch parameters. Scores below use 4-px tolerance F1 against the **inferred edge network**, not clinically annotated dimensions: upper occlusal **0.39757**, lower occlusal **0.54135**, left buccal **0.27932**, right buccal **0.19524**, frontal **0.34586**; median **0.34586**. For 8-px tolerance, scores **0.67849, 0.80119, 0.50238, 0.40429, 0.59021**, respectively. Mean boundary displacement in pixels **6.695, 4.897, 11.513, 14.558, 8.154**. All GLB projected vertices remained in image frames (no invisible/out-of-frame workaround). These are approximate 2D silhouette metrics, not volumetric or clinically validated measures.
- [x] **Five-photo overlays inspected; QA outcome = HOLD for fidelity.** Upper and lower occlusal overlays broadly follow observed arch/tooth contours (lower best), frontal is partially aligned; both lateral buccal views show tooth outlines and posterior limits outside the network-inferred/anatomical contours, with **right buccal worst**. Convex-hull rasterization itself can exaggerate tooth edges, so this must NOT be called definitive 3D reconstruction failure or clinical accuracy; the current output is insufficient to establish a dependable patient-matched model. Relative jaw position, crown shape, rotations and occlusion still need closer examination.
- [ ] **Proposed next isolated correction (new gate after founder approval, before 18C4):** independently compare the original EMOpt concave visible-contour prediction from the same fitted H5 with the simplified GLB convex-hull outlines. If the underlying model still mismatches, test the original upstream camera/relative-pose search and a carefully bounded optimizer refinement, with exactly the same five-photo metrics. Do not introduce a second 3D engine or change the clinical app. Founder acceptance required before this follow-up.

### Task 18C3C — bounded original tooth shapes and newly computed GLB (30 November 2026)

- [x] Extended existing `preflight_parametric_fit.py` in place: optional Stage 3 M-step (bounded five iterations) after passed camera/tooth-pose fitting, re-runs original E-step, rejects nonfinite or unimproved fit, and proves nonzero individual-tooth deformation and FDI-specific 10-mode coefficients before saving **new** H5 with the original research writer. Previously saved upstream H5 cases are never read as a shortcut.
- [x] Reused existing `export_emopt.py` and `verify_saved_cases.py` with an explicit new-photo-fit provenance option (backwards-compatible for Task 18B) to export 28 separately named GLB teeth, check topology/finite bounds and create research native-axis images. No new application/CAD/STL/PLY import functionality.
- [x] Updated the existing read-only GitHub research workflow to run original predicted public edge masks, bounded Stage 0/1/2/3 steps, export the generated H5→GLB and upload a **3-day research artifact** with model, manifest, audit report and geometric preview; zero real patient or production services.
- [x] **Original five-photo research export PASS:** final [GitHub Actions run 46449391158](https://github.com/omariwest/dentaistudy-site/actions/runs/46449391158) successfully generated NEW H5 (2,032,320 bytes, SHA256 `52b94a7b7a4d9ad98992eea909c8fb877cd8e0b1b06796333a67787d2cee15ae`) and named GLB (3,089,252 bytes, SHA256 `954b02d37102ec74bd1e291b14bcca5937cb68e9057d257cddcf6911b82bdce2`). Bound shape step changed all 28 FDI tooth surfaces; five-view objective **72.818234 → 62.353502** in original, uncalibrated optimizer units. The independent geometry report verified **28/28 separate nodes, 28/28 watertight meshes and 158,556 triangles**. Model, manifest, measured reports and native-view QA image are in short-lived artifact **15394285703**. This is NOT unseen-patient validation, photo overlay or an assessment of clinically accurate crowns. 
- [x] **Bug caught and corrected before acceptance:** original EMOpt H5 stores `RELA_R/RELA_T` separately, and the initial GLB exporter omitted the fitted lower-arch pose, causing arch overlap in native previews. The existing exporter now applies those matrices to lower FDI *node transforms*, and the existing verifier reads H5 and checks each 4×4 node transform, preserving 28 individually editable teeth. Final commit `cf4cedc188cf24fb15eed482d5d0bcd378265f73`, correct 18C3C CI PASS. A triggered 18B regression initially exposed a pre-existing test-order problem (NumPy tests ran before NumPy install); fixed by moving the existing test below the existing dependency step, without new scripts/deps; corrected 18B [run 46449391048](https://github.com/omariwest/dentaistudy-site/actions/runs/46449391048) PASS. 
- [x] Validated the downloaded research ZIP locally: actual 28-tooth H5 `FEATURE_VEC`, GLB node geometry and saved interarch relative transform match the machine QA report. The three-view preview is **native-coordinate geometry only**, not a photograph-to-model resemblance assessment.
- [ ] Founder accepts verified 18C3C before independent photographic projection/appearance review in 18C3D.

### Task 18C3B — original bounded tooth pose test (30 November 2026)

- [x] Edited the existing `preflight_parametric_fit.py` (no duplicate optimizer): optional `--stage2-maxiter` preserves 18C2/18C3A defaults. Executes original stage-0 result, bounded stage-1 row scaling (reverted if five-view fit worsens), then the author's stage-2 translation, rotation and scale M-steps with E-step acceptance/reversion.
- [x] Separate original FDI tooth poses from camera alignment: compare exactly 28 independent 1,500-point teeth immediately before and after stage-2; report per-FDI centroid changes, maximum point displacement, rotation and scale. Accept only finite coordinates, positive tooth scales, unchanged shape coefficients, genuine FDI displacement, and reduced E objective. All units labeled uncalibrated native research coordinates.
- [x] Edited the **existing** isolated GitHub Actions workflow to run the five public case-0 inferred masks with a three-iteration stage-0 M-step and five-iteration upper bound for each stage-1/2 M-step. The job uses read-only permissions and temporary research artifacts, not live patient data, APIs or database changes.
- [x] **Empirical 18C3B CI PASS (30 November 2026):** [run 46446137142](https://github.com/omariwest/dentaistudy-site/actions/runs/46446137142), exact public five-photo case 0, original 28 FDI tooth priors. After accepted stage-1 scale fit, stage-2 baseline E loss **281.2167680026659**; bounded 5-iteration translation M-step accepted at E loss **133.83398638357252**, rotation at **83.47187929994058**, scale at **72.8182343652081**. All **28/28** independent tooth coordinate sets changed, with all 28 rotation and scale parameters nonzero; maximum centroid displacement **1.157747** and maximum surface-point displacement **1.335106** in *unverified original coordinate units* (not mm). All five views and shape invariance checks passed; no shape deformation, exported geometry or unseen-case validation. Machine report `task18c3b-public-tooth-pose-report` artifact **15392990099** (short-retention research artifact). No claimed full convergence or patient-specific clinical accuracy.
- [x] Founder accepted 18C3B and authorized 18C3C.

## Task 18C3A — bounded original camera-optimization probe

- [x] Edited existing `bracketmotion-site/reconstruction/preflight_parametric_fit.py` in place, preserving its previous default (E-step only). Added optional `--stage0-maxiter` bounded at 2–5 iterations, invoking **original** `EMOpt5Views.maximization_step_5Views(stage=0,step=-1)` followed by the original E-step.
- [x] Guarded the new report against non-finite M/E losses, unchanged camera/relative-pose parameters and unintended tooth-geometry mutation. Reports exact pre/post loss and parameter deltas; no H5/GLB or patient-shaped teeth are claimed.
- [x] Updated existing research-only GitHub workflow in place to use three maximum SLSQP iterations, public original case 0, pinned upstream commit and existing isolated scientific dependencies; no new app module, paid runtime, secrets, production calls or private data. Source commit `0d3685e4d8374ae6bd7b744798a7d4b764545d9c`; workflow commit `ab0161a6e15eb6a851e8fda185b5489faf56cecf`.
- [x] **Empirical CI PASS (30 November 2026):** [run 46444326046](https://github.com/omariwest/dentaistudy-site/actions/runs/46444326046) completed successfully. Original pre-M-step E objective **549.40819696368**, 28 tooth priors, end-to-end preflight segment 6.555 seconds. Stage-0 three-iteration-bounded SLSQP returned finite post-M/E objectives, nonzero camera/arch pose delta and verified **zero altered 3D tooth coordinates**; machine JSON report `task18c3a-public-stage0-report` artifact 15391312020 (expires 2026-12-03). Exact post-loss and parameter deltas are recorded in the artifact; no clinical accuracy or convergence is inferred. The separate original 18C2 E-only CI [run 46444297741](https://github.com/omariwest/dentaistudy-site/actions/runs/46444297741) also PASS, preserving baseline behavior. Updated research README in-place in commit `fc4c2aa313d46c2e19d1c721d1f32a6acaf028c5`.
- [x] Founder accepted 18C3A and authorized 18C3B.

**Unchanged boundaries:** no Vercel build/preview or Supabase changes for Task 18; public research photos only; 18D/18E require appropriate privacy, clinician validation and review before any real patient images. The separately authorized Sketchfab Blender package is requested only once appliance integration is ready.


## Task 18C2 — original model genuinely initializes from five-photo predicted contours (30 November 2026)

**Goal:** Confirm whether the 2023 research team's *actual* parametric 28-tooth optimizer can accept the trained U-Net's real output, rather than merely converting their existing 3D H5 results. This is essential before attempting a patient-matched 3D model.

- [x] Added `bracketmotion-site/reconstruction/preflight_parametric_fit.py`: reads all five **inferred** case-0 edge masks from the verified 18C1 network, validates each 800-px mask, loads 28 FDI-indexed original statistical means `(28,1500,3)`, ten-mode eigenvalues/bases, tooth-pose and scale covariance priors, computes model surface normals with the original `EMOpt5Views.computePointNormals`, and instantiates the pinned original class. The script executes the real `em.expectation_step_5Views(-1,verbose=False)` and validates five finite per-view objectives and finite nonzero total loss. Does not read demo-tag=0/1 H5; does not quietly manufacture a mesh. Commit `9ad0e8a9aeaeeccd20d004dff409200ff6a365ee`.
- [x] Added dedicated read-only-permission research CI `.github/workflows/bracketmotion-18c2-optimizer-preflight.yml`. Runner pins and clones the original public SJTU commit, installs CPU-only TensorFlow/scikit-image with isolated Open3D 0.19.0, Ray 2.20.0, cycpd 0.28, Shapely 2.0.7, recomputes original ten image boundary masks and runs C2 preflight on public case 0. No patient photos, production calls, Vercel deploy, browser changes, real endpoints or secrets. Commit `59e1fc7aee2a5f4428a3fe79a6100ab72f363337`.
- [x] **Actual empirical PASS**: [GitHub Actions run 46436353547](https://github.com/omariwest/dentaistudy-site/actions/runs/46436353547), job `original-five-view-optimizer-preflight`. Original five views accepted and **28 actual statistical tooth models loaded**. Initial expectation total loss **549.40819696368** (internal objective—not clinical accuracy or geometric matching threshold); preflight compute time **4.939 seconds** after prerequisite inference. Original result reports `FULL_3D_RECONSTRUCTION: NOT_YET_RUN`; no reconstructed H5/GLB produced. Research JSON-only artifact name `task18c2-public-optimizer-preflight`, ID `15386889035`, short-lived until 2026-12-03.
- [x] Updated research `README.md` in place to clearly mark 18C1 and 18C2 substeps, actual source dependencies and results, and the next bounded optimizer gate. Commit `ed461ecbae78cbf52725b24c5d7b9e12beaf671e`.
- [ ] **18C3 next:** execute a small real optimizer M-step/stage sequence and verify whether the five-photo evidence actually moves/deforms tooth geometry; save *newly computed*, clearly uncalibrated 28-tooth H5/GLB and run genuine mesh/projection QA. The existing source `run_emopt` includes Ray-supported camera/relative-pose grid searches and ~25 iterations, which may need bounded runtimes and careful compatibility tests. Never assert the first finite loss equals convergence or an accurate patient match.
- [ ] **18C4 then:** stage trustworthy tooth-presence input for missing/unerupted teeth rather than hardcoded all-present; run out-of-sample authorized images (public research demos cannot establish generalization); validate geometry, orientation, occlusion, runtime and human clinician review before proposing a secure production integration.

**Do not request OJIMBA's photos yet.** They were offered by the founder but public labeled samples remain sufficient to establish repeatability and protect patient data while engineering. The Sketchfab creator permission remains valid; request the existing Blender package when appliance modeling begins, not during the reconstruction optimizer. No Vercel preview until Stage 18E.

## Task 18C1 — original five-photo network inference reproduced (30 November 2026)

**Founder direction:** Continue Task 18 from saved 28-tooth mesh exports to a real five-photograph reconstruction engine. Founder offered OJIMBA's clinical photos but authorized starting from public research; intentionally used the original two **public, labeled research demonstration cases** instead. Do not use personal/patient records in GitHub Actions. Sketchfab license request is resolved by direct author permission; founder has a Blender package but will supply it only when we start bracket/wire/ligature integration. **Do not request it yet. No Vercel deployment before end of Task 18.**

- [x] Confirmed primary SJTU upstream repository pinned SHA `4754279119ae871579b31877b2b24a308c73fc6d` includes original `seg/seg_model.py`, `seg/utils.py`, **10,558,048-byte pretrained H5**, ten original RGB photos `seg/valid/image/{0,1}-{0..4}.png`, and ten manual `seg/valid/label/` masks. Independently checked optimizer's `main.py` and `emopt5views.py`. Upstream original code warns segmentation generalization is imperfect. Its published demo cases 0 and 1 are not guaranteed held-out from model training; do not imply clinically validated accuracy.
- [x] Implemented `bracketmotion-site/reconstruction/evaluate_public_boundaries.py`: imports and runs the **original** TF/Keras ASPP U-Net and `predict_teeth_contour` from a **pinned external checkout**. Validates the five view keys via existing `source_contract.UPSTREAM_PHOTO_SLOTS`, input RGB images, 800 px target width, finite 8-bit edge output and nonzero edge pixels. Writes ephemeral ten edge masks and JSON numerical QA; does not touch saved-H5 exporter, clinical application or production data. Uses symmetric 4-pixel tolerance boundary F1 against author's publicly provided labels, not a clinical Dice score. Commit `8c9150bcf5c1c5e7aaf1ec8eb799b20e3e82b685`.
- [x] Added `test_boundary_evaluation.py` synthetic-only source/metric tests. No TensorFlow/photo dependency for source syntax tests; scientific environment is used for numeric metric tests. Commit `0f8dcba06bbdb7133e4d4476819637fc24a461d8`.
- [x] Added separate `.github/workflows/bracketmotion-18c-photo-boundaries.yml`, permission `contents: read`, Python 3.11 and pinned CPU-only TensorFlow 2.15.1 plus NumPy/SciPy/scikit-image/Pillow. Checks out the original fixed upstream commit and verifies actual H5 weight presence. Tests+inference+output QA execute only under `bracketmotion` changes to reconstruction code; no build/deploy of frontend, no Supabase credentials, no external patient imagery and no generation costs. Commit `3077294bd00b45f3949ea24d36cf0584587d4897`.
- [x] **Real CI PASS:** [Actions run 46435509495](https://github.com/omariwest/dentaistudy-site/actions/runs/46435509495), job `public-five-view-segmentation`, succeeded at both source/metric tests and actual pretrained-model forward pass on ten originals. Generated predicted edge pixel counts: case0 **3553, 3735, 3075, 2812, 3048** and case1 **3513, 3398, 2921, 3336, 4217**, in upstream view order upper, lower, left, right, frontal. Four-pixel tolerant edge F1s: case0 **0.98701, 0.99740, 0.98556, 0.95893, 0.99684**; case1 **0.98025, 0.99371, 0.96448, 0.97096, 0.91027**; arithmetic mean **0.97454**. **This is within-public-demo annotated boundary agreement, NOT clinical/reconstruction accuracy.** All ten masks are nonempty; short-lived artifact `task18c1-public-boundary-report`, ID `15386793721`, expires 2026-12-03. Log also explicitly reports `photo_to_3d: NOT_YET_RUN`.
- [x] Updated existing `reconstruction/README.md` in place to document actual inference success, reproducibility, exact public tests, scientific dependency compatibility and separate next gates. Commit `27c5fa3341d493eb1162a0eb8307436ec92ed6a9`.
- [ ] **18C2 NEXT:** Run genuine original `EMOpt5Views` parametric fitting on newly predicted five-view edge masks for one public case, load 28-tooth SSM mean/eigen/pose priors and validate a newly computed H5/GLB rather than treating an upstream saved demo as new work. Handle old `cycpd`/Ray/SciPy/Shapely/Open3D APIs and costly 5-camera grid search in isolated compute. Document time, fit and failure reasons; do not invent automatic missing-tooth detection (upstream `TOOTH_EXIST_MASK` hardcodes 28 teeth present for demo cases).
- [ ] **18C3 NEXT:** Only after 18C2 optimizer proof, remove demo-case assumptions, devise conservative clinician-supplied tooth-presence mask for missing/unerupted teeth, run unseen authorized cases and measure photo-projection/clinical review, then decide isolated secured 18D runtime. No patient photos, pretrained models or reconstruction GLBs should be committed to public repository.
- [ ] **18D/18E** remain as previously agreed; hold 3D source integration and all Vercel deployment until technical runtime and clinical safety are demonstrated.

## Task 18B — actual published geometry cases tested (30 November 2026)

**Founder input:** While Task 18 was progressing, the founder supplied the private message from Sketchfab creator **CriisMora**, author of the public [Teeth 3D Print Model](https://sketchfab.com/3d-models/teeth-3d-print-model-dcca1cb3f5b6466695a90547c3074bfb), explicitly authorizing use and modification of the model for BracketMotion. This is a direct creator permission, **independent of the MIT-licensed research reconstruction source**. No private correspondence has been uploaded to GitHub. Actual Blender asset contents, distinct bracket/wire/ligature meshes, download rights/workflow and suitability for a web-optimized asset **remain uninspected**; do not claim that its exact appliance geometry is already available or bundled. The public listing indicates a model of about 1 million triangles/522,400 vertices, so web simplification/LOD will be necessary if those numbers apply to the delivered package. Do not present a new appliance feature prematurely.

**Implementation and automated research evidence:**

- [x] Added `bracketmotion-site/reconstruction/verify_saved_cases.py`, an independent research-only check that reopens the real `EMOPT/UPPER_PRED` and `LOWER_PRED` samples, reads the exported GLB via trimesh, enforces exactly 28 separate named nodes with existing FDI/tooth labels, checks finite nondegenerate 3D geometry, bounding extents and per-tooth topology, and saves one native-coordinate three-view mesh-only plot per demo. It deliberately labels axes as **native source orientation** rather than falsely declaring clinical front/right/upper views. Commit `4c617433ec473af0cba008c6e25bbe7c7b357894`.
- [x] Added a dedicated, isolated `.github/workflows/bracketmotion-18b-reconstruction-qa.yml`, triggered only on `bracketmotion` pushes affecting reconstruction sources or its own workflow. Permissions `contents: read`, Python 3.11, pinned isolated scientific conversion tools; it downloads only the two already-public upstream HDF5s at commit `4754279119ae871579b31877b2b24a308c73fc6d`, never pulls any patient photos, never builds/deploys the frontend and never edits production services. Commit `670b68549b7a0c9d1a1194086fa3910f6fd84780`.
- [x] The actual GitHub Actions [run 46430876204](https://github.com/omariwest/dentaistudy-site/actions/runs/46430876204), job `141889995677`, **COMPLETED SUCCESS**. The source/photo order standard-library unit tests passed, Open3D 0.19.0, h5py 3.11.0, NumPy 1.26.4, trimesh 4.5.3 and matplotlib 3.9.2 installed on Python 3.11; both files passed pinned size/hash download checks, exported meshes, FDI node verification, positive finite geometry, and geometry-only QA image generation. No original patient photos or GLB model files were published in the report artifact.
- [x] **Measured real demo outcomes:**

  | Saved public demo | Individual tooth nodes | Triangles total | Watertight crowns | GLB bytes |
  |---|---:|---:|---:|---:|
  | `demo-tag=0.h5` | 28/28 | 159,900 | 28/28 | 3,124,144 |
  | `demo-tag=1.h5` | 28/28 | 159,780 | 28/28 | 3,121,052 |

  Logs show roughly 25 seconds per *saved-result* mesh export on the shared runner, excluding scientific environment setup. This is **not five-photo reconstruction runtime**.
- [x] GitHub Actions generated and uploaded a `task18b-public-demo-mesh-qa` zip (artifact ID `15382829571`) with four files: two per-case summary JSONs and two geometry-only PNGs (short retention, three days). It was downloaded through the connected GitHub tools, but local container/image inspection was unavailable; **do not claim the visual resemblance or clinical axis orientation is independently approved**.
- [x] Updated `reconstruction/README.md` with the actual pass metrics, sample HDF5 SHA256 values, original MIT license distinction, the owner's permission scope and the remaining engineering gates; commit `fd9dc37769a3c53566f3f89f250040ffcec15513`.
- [ ] **Still open to close 18B fully:** visually assess the artifact montages against the published example (including correct arch orientation, row separation, defects, tooth proportions, Poisson mesh quality) and calibrate how source coordinates correspond to BracketMotion's R3F viewport. Both demo result files are **outputs of prior upstream inference**; we have **not** run the original five-photo segmentation or optimizer with new images.
- [ ] **Next engineering gate 18C:** remove hard-coded demo tags/reference mesh dependencies, isolate old TensorFlow 2.6 weight conversion and cross-platform inference, run genuine five-photo segmentation + iterative reconstruction with synthetic or consented research images and independently measure fit/failed-case behavior before modifying active ClinicalViewer. Preserve generic editor fallback and avoid adding PII/clinical data to GitHub.

**No Vercel created, no Supabase Edge deployments, no production schema or frontend changes in 18B.** Next tracker version after founder review or actual next stage.

## Task 18A — research source lock and FDI-separated geometry bridge (30 November 2026)

**Founder-approved direction:** Use Yizhou Chen et al.'s publicly available [Five Intra-oral Images 3D Teeth Reconstruction](https://github.com/SJTUzhou/3D-Teeth-Reconstruction-from-Five-Intra-oral-Images) as the primary starting method for photo-matched 3D dental geometry, preserve BracketMotion's existing clinician-correctable model/editor and approval gates, and pursue realistic brackets/wires/ligatures independently or with express permission from the Sketchfab owner. The founder has **not** authorized Vercel preview deployments before the end of Task 18. Approval of the approach is **not** proof that it works on arbitrary clinical cases.

### Five sequential task gates

1. **18A — RESEARCH/OUTPUT ADAPTER:** Pin actual upstream code and license, map existing five-photo keys and FDI teeth exactly, implement HDF5-to-GLB test adapter and source regression checks; no production change. **Source code committed; runtime still pending.**
2. **18B — REAL DEMO VERIFICATION:** Execute the converter on the **actual** published `demo-tag=0.h5` and `demo-tag=1.h5`, verify tooth-specific mesh node names and generated geometry in a real 3D viewer, dimensions/coordinates and performance. No clinician photos and no browser integration until valid.
3. **18C — GENERAL FIVE-PHOTO RECONSTRUCTION:** Isolate and repair the source's dated Python/TensorFlow/Open3D/Ray environment, Windows-only weights path, demonstration-only ground truth dependencies and default demo tag. Run its actual boundary segmentation + statistical shape/pose optimization on authorized five-view samples and measure reproducibility/failure rates. **Do not falsely substitute Gemini's qualitative tooth observations for the paper's geometric reconstruction.**
4. **18D — BRACKETMOTION INTEGRATION:** In a secure isolated backend, explicitly invoke the proven geometry engine and pass per-tooth meshes/coordinate transforms to the existing `ClinicalViewer`; preserve missing-tooth review, corrections, source provenance, safety and explicit clinician approval. Keep existing generic reference as fallback until genuine accuracy is proven. No patient files committed or moved into public frontend assets.
5. **18E — MULTICASE CLINICAL/UX QA, THEN FINAL DEPLOY:** Compare matched crown outlines and arch positions against five original photos across independent crowding/spacing/missing/rotated cases, test all screen sizes and clinical editing. Review license/consent/privacy and runtime costs. **Only after passing this gate create the Vercel preview**, submit for founder approval. The requested Sketchfab geometry is outside this license until the owner authorizes it; no third-party proprietary copies.

### Source inspection and actual Stage 18A work

- [x] Checked the original `readme.md`, `LICENSE`, `const.py`, `main.py`, `pcd_mesh_utils.py`, `seg/seg_model.py`, `seg/utils.py` and the repository tree, **not merely screenshots**. Pin upstream SHA `4754279119ae871579b31877b2b24a308c73fc6d` (8 June 2024), MIT copyright `(c) 2023 CHEN Yizhou`. MIT text preserved as `reconstruction/UPSTREAM-MIT-LICENSE.txt` byte-for-byte.
- [x] **Real original assets verified:** segmentation weights `seg/weights/weights-teeth-boundary-model.h5`, 85 files of statistical-model priors (`ssm/eigValVec/`), both sample H5 reconstruction outputs `demo/h5/demo-tag=0.h5` and `demo/h5/demo-tag=1.h5` (~2.03 MB each) and published five-view sample imagery. These assets were **not** copied into the BracketMotion codebase or committed with patient data.
- [x] Inspected the upstream's explicit `PHOTO.UPPER=0, LOWER=1, LEFT=2, RIGHT=3, FRONTAL=4`. Created `reconstruction/source_contract.py` mapping to existing BracketMotion `upperOcclusal,lowerOcclusal,leftBuccal,rightBuccal,frontal` keys in correct order; mapping asserts all five and rejects extras/missing views. Defines the exact 28 published tooth FDI order and BracketMotion's current viewer tooth-node labels (example `upper-right-central-incisor`). No need to rewrite `ClinicalViewer` yet.
- [x] Implemented `reconstruction/export_emopt.py` as a **saved-result adapter**, not a fabricated inference engine. Reads real upstream `EMOPT/UPPER_PRED` and `LOWER_PRED` from HDF5, validates 14 per arch × 1,500 surface points × 3 finite coordinates, reconstructs each crown with the source's Open3D normal orientation/Poisson approach, creates 28 separately named `trimesh` GLB nodes, and writes a sidecar manifest with exact FDIs, source commit, unverified measurement units and `clinical_approval=false`. Uses independent Python/scientific dependencies; none added to the Vite/browser bundle.
- [x] Added `reconstruction/test_source_contract.py` with Python standard-library unit tests for source pin length, 28 unique FDI nodes, coordinate-independent label mapping, exact five-view enum order, partial/extra view rejection and exporter AST syntax. Tests **authored, not executed** due to unavailable local Python scientific runtime; do not claim passing tests.
- [x] `reconstruction/README.md` records exact pinned clone and research demo conversion commands, no-patient-data policy, reproducibility notes, stage gates and license scope; `bracketmotion-site/.gitignore` now excludes research model outputs, isolated environment and upstream clone paths. No new application style, auth, Supabase schema, model endpoint or Vercel changes.
- [x] Static source readback confirms scripts, license, docs and ignore rules all committed. Upstream license compared and corrected to match **byte for byte**; loader field names and 28 tooth numbering cross-checked against actual original code. Static inspections are **not Python runtime tests**.
- [ ] **Scientific runtime gate outstanding:** execute sample H5 export; inspect GLB in actual viewer, quality, orientation, per-tooth mesh naming, optimizer dependencies and performance. Research photos alone are not automatically sufficient to produce accurate real clinical tooth surfaces. Do not claim 18B done from code inspection.
- [ ] **Three identified upstream implementation blockers:** `main.py` defaults to unsupported tag `3` although `TOOTH_EXIST_MASK` and assets cover tags `0`/`1`; uses literal Windows path to `seg/weights/...`; and loads demo-case reference `Ref_Mesh_..._FDI` during `main(tag)`, which is not available for arbitrary new patients and must be excised from production inference. Its segmentation model is explicitly described by its own README as inaccurate; ordinary patient photos require independent performance testing. Scientific packages pinned to an older TensorFlow/Python stack and a CPU-heavy optimization process must not be pushed into Vercel or the shared DentAIstudy/Supabase Edge.
- [ ] **Output limitations:** exported demo geometry is crowns only (not roots/gingiva), has unverified source scale and coordinate frame, has not yet been displayed in our R3F app, and does not imply a clinical digital impression or measured teeth positions. A correct GUI look alone is not clinical accuracy.

### Current exact state

**18A source/contract/conversion code committed to the isolated `bracketmotion` branch. 18B is the next task. No Vercel now.** The previously deployed v96 frontend remains as-is; no released reconstruction option has been presented to clinicians. No change to DentAIstudy `main` or existing working AI/CephViT components.

## Founder review — complete clinical records, structured diagnosis and alignment (30 November 2026)

**Important correction to v95:** The founder demonstrated that a case could enter Diagnosis despite blank **facial photographs** and incomplete Patient and clinical history. v95 checked five intraoral and two radiographic views but left the facial set and essential case details outside `planningReady`. That was a failure of applying the overarching "complete clinical record" rule, not an intended clinician exception. The visual blank gutters beneath the short intraoral/facial and Oral + periodontal sections were also unnecessary. The new approval status remains **pending founder testing**, not a claim of validated clinical AI.

### Clinical record and navigation gate

- [x] `App.tsx` computes `missingCount` for five intraoral, `facialMissing` for frontal/smile/profile and `radiographsMissing` for panorama/lateral ceph. `caseDetailsReady` requires a **patient label/case ID, age 12–110, specified patient stage and nonblank chief complaint**. The explicitly optional sex field is still optional; unknown/“Not provided” medical, dental and allergy details can be documented honestly and are not invented. `planningReady` now requires all **10/10 clinical images**, core case details and no scope issue.
- [x] The same real gate is used by Continue to Diagnosis, ribbon navigation, status, AI diagnosis, Treatment Plans, cephalometric approval and 3D progression. Removing *any* required image returns to Clinical Records; previously only removing pano/ceph did. The readiness line gives the actual `5/5 · 3/3 · 2/2` completion counts and states which core details remain. Actual patient label is not sent to Gemini. The pre-existing CephViT modality and landmark approvals still operate inside Diagnosis, and remain required before treatment planning.
- [x] `src/styles.css` updates the actual record-grid row allocation, makes the existing photo cards expand into the short-card blank spaces and shows the whole panoramics inside their preview area with `object-fit:contain`. Diagnosis's left Oral + periodontal card now stretches to the opposite two-card column height instead of leaving a separate gray gutter. Old responsive grid breakpoints remain intact and nothing is hidden using CSS tricks.

### Diagnosis AI and treatment planning

- [x] `src/App.tsx` requests the clinician's complete **five intraoral + three facial + two radiographic** image set only when the authenticated user explicitly clicks **Prepare diagnosis**, using the existing canvas JPEG conversion and tab-local originals. The response now contains `structured_findings`; matching present form fields in **Oral + periodontal**, **Occlusion** and **Facial + soft tissue** are populated as editable strings/enums/numeric approximations when supported. Already-entered clinician values are preserved. The source record images remain unsaved to Supabase.
- [x] The same Edge function, `bracketmotion-clinical-reasoning`, had exact live/source parity at v14 before change. In v15 it adds a whitelist-bound `additional_photos` contract, validates exactly three facial and two radiographic views, rejects missing essential clinical details, and attaches labeled image parts to Gemini separately from text. It does **not** accidentally send raw base64 inside the text prompt.
- [x] New bounded `diagnosisSchema.structured_findings` covers the 13 existing selectors, 14 text fields and five numeric fields. Output is normalized against the actual allowed selector strings, bounded clinician-readable free text and limited numeric ranges. Occlusal numerical suggestions are rough, not falsely labeled measured facts; uncertain values are empty or `Not assessed`. Missing/impacted teeth may be suspected from the supplied panoramic but must not be asserted without visible support. **Critical medical safeguard:** panoramic/photographs cannot establish a healthy periodontium or exclude caries, so the backend cannot fill `Healthy` periodontal or `No` active caries solely from the AI draft. No cephalometric numerical values are invented without clinician-verified tracing.
- [x] **Prepare options** now sends the existing complete approved diagnosis, current oral/periodontal/occlusal/facial record text, actual clinician-verified cephalometric values and all **three facial + two radiographic image records** again to the same dedicated endpoint, where the prompt explicitly instructs evidence-grounded plans and distinct fixed-appliance alternatives. Current five intraoral findings are incorporated through the approved diagnosis and structured clinical findings, not invented from a 3D target. This feature remains **clinician-controlled**, with explicit approval and no autonomous treatment or predicted movement.
- [x] Updated the existing privacy/clinical upload copy to accurately disclose the newly sent facial/radiographic images. No new field explanations, AI labels, notes, helper text, CSS files, Supabase schema, DB table or authentication change was added.
- [x] The pre-existing problem/goals card receives `aria-busy={suggestionsLoading}`: its heading, “Clinical problem list”, “Treatment objectives” labels, and both text areas shimmer with the existing `clinical-action-shimmer` keyframes while Prepare/Regenerate options runs.
- [x] Patient photograph `5 / 5` in Setup and Mechanics now has `white-space:nowrap`, so the count does not stack in the narrow left rail.

### Verification and untested boundaries

- [x] Changed exactly **four existing files** in the BracketMotion tree: `src/App.tsx`, `src/styles.css`, `scripts/validate-v1.mjs`, and `supabase/functions/bracketmotion-clinical-reasoning/index.ts`. No DentAIstudy `main` change; no hidden scanner controls or new UI system. Historical tracker v95 preserved and this new v96 records the round.
- [x] Production build/source validator and typecheck passed on Vercel: 6/6 existing clinical family static contracts, 10-image completion contracts, source-only AI fields, application TypeScript and verified CephViT ONNX artifact. Final committed application SHA `3969ba30ed6b77fa3faf8d6ded675d8c3022ef90`; protected deployment `dpl_F4sSmrNf53u4RQqARYxb3s7GuteC`, READY. No production merge.
- [x] Dedicated Supabase function v15 deployed ACTIVE on the currently shared Supabase project, preserving existing `auth.getUser(token)` user authentication and `verify_jwt=false` function setting as v14. Live `index.ts` read back **byte-for-byte** equal to GitHub committed source. Other DentAIstudy functions, database and signing keys remain untouched.
- [ ] **Not yet proven:** A real signed-in, ten-image request successfully returns a complete `structured_findings` object from Gemini and a clinically useful full-record plan within its runtime budget. Active deployment and static build are **not** runtime or medical validation. The model may decline unsupported estimates; do not force false numeric measurements. Must be checked with synthetic or lawfully authorized de-identified clinical imagery.
- [ ] **Visual QA pending founder:** At desktop/tablet/320–390px, compare five intraoral and facial/radiograph card heights, loaded image previews, the enlarged Oral + periodontal card and absence of horizontal overflow. Confirm all three facial images required before Diagnosis, required core details truly gate navigation, both source photos and physician edits retained, 5/5 remains one line in Setup/Mechanics, both treatment objective inputs animate during requests, and failed AI generation never overwrites an approved plan.
- [ ] The actual generic 3D arch remains an illustrative clinician-adjusted model, not patient-specific accurate reconstruction or mechanical force prediction. Dental/periodontal findings require direct clinician verification despite fuller drafts.

## Founder review — mandatory radiographs and minimalist model-first UI (30 November 2026)

**Source review:** Developer re-opened **all 88 currently published master trackers v7–v94** plus the stable `BracketMotion-Product-Identity.md`. The older v30–35 UI corrections and v36–42 pivot explicitly favored low-density, context-dependent controls, dominant clinical visualization and no fabricated patient-specific clinical outputs. v80 had intentionally allowed five-photo-only diagnosis without a ceph; **this latest founder instruction supersedes that intake gate**, requiring the radiographic record to be uploaded before Diagnosis. Previous masters remain unmodified for historical accuracy.

- [x] **Required records enforced in code.** `App.tsx` now calculates `radiographsMissing` from the actual `pano` and `ceph` photo slots. `planningReady` requires **all five intraoral views, panoramic upload and lateral cephalogram upload**, plus no scope block. Diagnosis button, readiness text, direct ribbon navigation, AI diagnosis request and downstream approval/plan access consistently reuse that gate. Removing either radiograph returns to Clinical Records. Readiness banner reports `5/5 intraoral` and `2/2 radiographs` rather than falsely reporting Ready with missing X-rays. Radiographs are required **as uploaded records**, not as full interpreted ceph measurements before entering Diagnosis (the latter runs within that screen). The AI diagnosis request continues to send only the explicit five intraoral photos; no radiographic file is silently transmitted. Branch commit `d82c49bb792b5be2a4c77c4f16bf9a30ff883afe`.
- [x] **Diagnosis card separation.** Moved the confirmation panel away from the preceding Information to confirm textarea via a scoped margin on the existing `case-content-grid .case-section > .plan-approval-panel` rule, next to the existing layout CSS. Avoided an unrelated global gap. Commit `f83605341e6cda877fc7d411e29acb68272f2cf6`.
- [x] **Ceph selection ring removed, keyboard access preserved.** Existing transparent large SVG hit target remains available for mouse/touch pointer capture and accessible keyboard focus. Removed its large white `:focus-visible` stroke. The small true landmark `ceph-tracing__point.is-selected` switches to silver with darker narrow border to indicate selection. No change to point movement, AI quality review, 29 landmark positions or 16 cephalometric calculations. Same commit `f83605341e6cda877fc7d411e29acb68272f2cf6`.
- [x] **Simplified active photo-first 3D page.** `PhotoMatchWorkspace.tsx` removes explanatory subtitle, duplicate model heading/badge/footer, four numbered progress cards, lengthy full-width caveat paragraph, redundant thumbnail checkmarks and redundant initial reference card; moves single purpose FDI tooth selection to the top of the inspector, places bracket/archwire/gingiva switches as compact chips, and collapses optional AI observations under `Photo findings (N)`. Clinician regeneration confirmation, model correction/absence, photo sources and explicit fit approval are retained. The existing licensing credit remains visible via `ClinicalViewer`, while clinical biomechanics limitations remain in Mechanics as a short statement. Commits `d0729d3b60d92ed7684c6cbe4b6fe08516455bd5` and `0adb9bcadce73d0e2ded5531c987d15821d59f2b`, reorder `2129623ad12498525494403a5be6077652168eb9`.
- [x] **Model-first viewer and controlled magnification.** `ClinicalViewer.tsx` now puts the starting camera at `2.55 ×` the same already computed reference model bounding radius, instead of `3.15 ×`, making the existing licensed tooth/gingiva geometry visually larger without changing mesh positions. Removes always-visible on-canvas hint and duplicated tooth name bar; compact Move/Rotate/Reset controls now mount only after tooth selection and only outside read-only Mechanics mode. Camera-view buttons, real orbit/zoom, original model assets and license attribution remain. Commit `57beb390b9b55e7996c993b27caaaac740253149`.
- [x] **Responsive CSS edited in place.** The existing photo-match studio grows from `clamp(455px,68dvh,745px)` to `clamp(525px,78dvh,850px)`, reduces left photo/right control width, fits more of the five source thumbnails on screen, fixes previously full-width `app-primary-action` button in studio header, and removes dead model heading/footer, progress card, help bubble and selection chrome rules. Retina/wide and phone breakpoints kept with no `!important`, no hidden CSS substitution or inline styles. Commits `5b65146d13e39173518f52e851ff9b2ea94e17b3`, `8428fa3c910b04cf704b69eda1a72d26bf0b7c68`, `ab7efee1d39ed4e08a23172f482f658ce426e35f`.
- [x] **Validator refreshed for changed UI and true radiograph gate.** `scripts/validate-v1.mjs` now requires both radiographic slots and blocks direct Diagnosis without required records; checks for compact model view, silver marker, separate approval spacing and absence of redundant UI. Its original CSS width check accidentally matched the new nested confirmation rule; corrected the validator to inspect top-level selectors rather than weakening width requirements. Older reference label checks were updated after removing "Photographic findings" and "Model adjustments" headings. Commits `9650ec28115bfe362d35faf815d5598e47fa4334`, `04caf49fc8d70b69739e405c610fae672e7c37a3`, `a4b7cc108504481bbb08791a20d39d815605c4d4`.
- [x] **Protected Vercel build READY** at source commit `a4b7cc108504481bbb08791a20d39d815605c4d4`, deployment `dpl_8eo8ZAH3iSdC8cLZLH4d3Vmy8djz`, URL `https://bracketmotion-preview-g0we6wafb-amarsaaliomer-6121.vercel.app/app`. Release validator passed six static clinical-guidance coverage families, TypeScript passed, CephViT artifact SHA verified, Vite compiled 105 modules. Large Three.js bundle warning remains, but build succeeded.
- [ ] **Real browser/clinician acceptance pending.** Test that Diagnosis nav and both buttons are locked until all 7 images upload (facial images remain optional); open/close the actual new Diagnosis and Treatment controls; select and drag silver ceph markers with mouse and keyboard; confirm mobile 320/390px and tablet no overflow, five photos are visible/scrollable, central tooth model is not cropped or microscopic, Move/Rotate/Reset only shows on tooth selection, AI matching/regeneration/approval still work. No signed-in end-to-end clinical or real-device screenshot run was performed by this code/build-only release. Do not claim independent clinical accuracy or true patient 3D matching.
- [ ] **Non-blocking roadmap**: photo persistence, independent patient-free clinical ground-truth for the five-photo model and viable mechanics-aware fixed-appliance staging are still open; do not generate a fabricated treatment timeline or use radiographic predicted Class II/III values to move ceph landmarks. The legal/safety caveats remain binding even though verbose canvas copy was removed.

## Founder correction — photo-only identity and three-column 3D studio (29 November 2026)

**Direct instruction superseding earlier engineering retention advice:** The founder explicitly rejected **all STL/PLY functionality** in BracketMotion, including the "Advanced STL/PLY" tab that prior handoffs had incorrectly retained. The active product is **five intraoral photographs → AI-assisted qualitative match on a generic 28-tooth/gingiva reference → clinician edit and approval → illustrative fixed-appliance mechanics**. Never re-add STL/PLY import, scan segmentation or a concealed legacy fallback. Previous historical trackers record the evolution but are not active requirements.

- [x] **Removed the scanner path in place** from `src/App.tsx`, including the entire alternate `ScanWorkflow` routing branch, old type imports, scan state, stage engine state, saved-case restoration to the old editor and scan-derived mechanics payload. New `SetupWorkspace` renders only `PhotoMatchWorkspace`. Original 139,359-character `src/ScanWorkflow.tsx` was **deleted** in branch commit `50bb22eb6e5e3813636deb2d0525203d088a280b`. App commit `10ec48e2ed82c6b36ce62cbf7e7554e3b89b6202`. No `STL` or `PLY` terms are left in the active App component.
- [x] **Removed scan-storage client methods** (`uploadBracketMotionScan`, `downloadBracketMotionScan`, `removeBracketMotionScan`) from `src/supabase.ts`: commit `addd9b45a5f3296441440cd6d148b83981348043`. The historical `scan_state` and `stage_state` JSON database columns are **not dropped or destructively purged**; the photo-only autosave no longer sends those fields, preserving historical records safely. Save contract made optional in `e6cc9750dd13a67752c2614ed0695b7f36b38eb9`; no changes to Supabase schema, shared Auth, signing keys or DentAIstudy `main`.
- [x] **Rebuilt the 3D screen to follow the founder-provided reference screenshot’s structure:** `src/PhotoMatchWorkspace.tsx` now uses an always-visible three-column workspace — left **five patient photo thumbnails** with proper "available" semantics rather than falsely claiming "matched"; center **interactive 3D reference dentition** with selectable crowns and actual five-angle camera buttons; right **clinician adjustment and layer inspector** with FDI tooth selection, move/rotate/reset, absence/restore, observation list and explicit fit approval. The default reference appears *before* Prepare 3D match, removing the large empty card. View-only Mechanics mode displays the approved photo match with non-prescriptive bracket/archwire visuals. Added a compact four-step state footer; **no invented biomechanics timeline or claimed simulated tooth movement**. Commit `e56df3f0f1381ab73c355cbb8861434ac31d81fd`.
- [x] `ClinicalViewer.tsx` retains the existing licensed BodyParts3D/OrganUI generic crown/gingiva model and adds five real camera-orientation buttons (Front, Right, Left, Upper, Lower), optional gingiva visibility and **visual-only** bracket/archwire geometry derived from the generic crown surfaces, not patient-specific bracket placement, force data, archwire choice or material properties. Selection/move/rotate remains clinician-controlled; post-approval stage stays read-only. Commit `88801fb0a0ae650e4508a97b68accf767e7e96e2`.
- [x] **Deleted legacy scanner/segmentation/previous appliance/staging CSS blocks**, replaced with the actual three-column responsive photo, model and inspector layout, then removed obsolete tablet/mobile scanner selectors and placed active view-button styles next to the existing viewer styles. Commits `9a79893a7489d60eb74d3f67859b1ad62e0a6c18`, `280acaebcfa3fc96af59dc20dfe5e8c20c4fe196`, `78915e1d4ee2cf6190ad1bf033f44405219a1cce`. Responsive handling: desktop 3 columns; tablet photo/model with inspector below; small phone single column and internally scrollable photo thumbnails. No new `!important` or inline CSS. Eliminated the obsolete second toolbar/grid row that previously produced a large empty gray strip before the photo-match area.
- [x] **Proffit reference tag hygiene now covers old and new plans:** previous Edge v14 already strips machine-only `[PROFFIT_2025_…]` codes from newly generated narrative fields while preserving `source_ids` metadata. `App.tsx` now also cleans **loaded saved option fields and live rendered inputs** (including problem list, goals, mechanics, checks), so older displayed recommendations no longer require regeneration to hide these internal tokens. Commit `34d4c66ca9885e204053d8f3978b33c2c298af6d`. Treatment plan medical substance is not rewritten by the string cleanup.
- [x] Updated `scripts/validate-v1.mjs` to **fail if the deleted scanner module, route, obsolete CSS or upload API returns**; replaced scan-engine assertions with valid photo-3D control, clinical case, 6 conceptual fixed-appliance guidance and source metadata tests. Static guard checks do not claim six cases were clinically simulated or validated. Commit `aed71bc6f3c8bf08154b3524d64fd5fba3348423`.
- [x] **Protected Vercel deployment READY** at commit `e6cc9750dd13a67752c2614ed0695b7f36b38eb9`, deployment ID `dpl_HgqAwa4DsBDooV4FLd3dQReDR5Ag`, link `https://bracketmotion-preview-qloz8xynn-amarsaaliomer-6121.vercel.app/app`. Existing `validate:v1` passed, TypeScript build passed, CephViT ONNX model integrity verified and Vite compiled 105 modules. Initial build exposed an obsolete save contract requiring scan columns; fixed without DB migration. No browser-tested claim is made beyond build readiness.
- [ ] **Founder review pending:** visually compare central dental model with provided design example (its original labels and patient-specific match are *conceptual design reference*, not verified current features), check dental model asset loads on protected preview, mobile/tablet overflow, all five camera angles, selection and correction, optional bracket/archwire toggles and successful signed-in photo-match. AI-assisted 3D geometry remains generic and approximate; there is no validated patient-specific surface reconstruction, archwire-force computation, root movement or staging timeline.
- [ ] Important product gap: photos and the photo-fit draft remain in active browser state rather than fully persisted across sessions. Solve after founder approves visual concept; do not reintroduce 3D scanning under that pretext.

## Founder review follow-up — 29 November 2026, after combined R1–R5 preview

**Founder screenshots and specific corrections.** Founder showed an unchanged, nonanimated Measurements empty panel during CephViT work; ambiguous "Use arrow keys" instruction; visually oversized plan empty-state "No treatment options prepared yet"; and internal machine reference tokens embedded in generated treatment mechanics such as `[PROFFIT_2025_CH15_ALIGNMENT]`. The last sentence of feedback was unfinished ("then in the ai answer … it say"); do not invent an additional request.

- [x] **Ceph whole-panel loading shimmer:** `CephAnalysis.tsx` adds `is-loading` and `aria-busy` to the existing right Measurements empty panel **only during active tracing/review and only before a trace exists**. The existing CSS block gains a subtle full-surface animated gradient using the existing shimmer keyframe and honors reduced-motion preference. Once results exist, the normal measured-results content takes its place. No ceph geometry, 29 points, 16 angular formulas or model weights changed. Source commits `119e6d8e9c26fb79e15d88a2cabf546e77ff14c0`, `bc7b4ce726a7a0cf3a0fb188572eb8ed86fe0e8c`.
- [x] **Keyboard interaction made explicit:** Clicking a trace's SVG point now gives the actual focusable landmark hit target keyboard focus; the inline help describes **keyboard arrow keys** for single-step image-coordinate adjustment, Shift+arrow for larger steps, and dragging as an alternative. This is keyboard input on desktop/laptop rather than an on-screen arrow UI. Source commit `119e6d8e9c26fb79e15d88a2cabf546e77ff14c0`.
- [x] **Treatment empty-state typography:** Replaced the unstyled top-level paragraph with a compact context-specific `plan-options-empty` layout; aligned the subdued description and manual-entry button with existing card typography, flex/wrap on narrow widths. Existing fully editable treatment options and approval conditions left unchanged. Source commits `45df837ed5e9826fec7787f4c77390cc8acce83e`, `bc7b4ce726a7a0cf3a0fb188572eb8ed86fe0e8c`.
- [x] **Keep internal Proffit reference IDs out of human prose:** the AI endpoint prompt instructs the model to put matching reference identifiers **only** into the separate structured `source_ids` field. The existing treatment-suggestion normalizer strips exact inline `[PROFFIT_2025_…]` tokens from generated narrative fields, preserving genuine text and source metadata. `App.tsx` repeats a targeted stripping guard for incoming generated options, problem list, goals and missing-information narratives. No changes to allowed source catalog or clinical logic. Backend code commit `d8c9096828756d8c9d1459d5c7184f4a188697e3`; **Edge v14 ACTIVE**; frontend `45df837ed5e9826fec7787f4c77390cc8acce83e`.
- [x] Updated existing release validator for the new `is-loading` markup (removing an obsolete exact-markup check that caused the first build failure), and added guards for loading panel, keyboard focus, treatment empty-state style and source normalization. Validator commits `3d68a09b8bd3c3902811954f007662327745024b`, `054d0b7c240611fff993c289b517d3db04056acf`. First preview build failed **only** an obsolete markup assertion; corrected and rerun.
- [x] **Final Vercel protected build READY**, commit `054d0b7c240611fff993c289b517d3db04056acf`, deployment ID `dpl_58pm9beyLZbAovyHjHfkeHWX994E`, URL `https://bracketmotion-preview-1c6rgub7i-amarsaaliomer-6121.vercel.app/app`. Release validator, TypeScript, CephViT hash and Vite build passed. No source changes to DentAIstudy `main` or shared account settings.
- [ ] **Final browser/clinical confirmation pending:** new shimmer appearance, focus behavior and responsive plan typography require founder review on actual devices. Existing already-generated user editable narratives won't be overwritten merely by upgrading code; regenerate suggestions to see stripped source tags in a new AI response. R3 modality, R4 quality flags, R5 3D approximation need independent clinical testing; they are not accepted or proven by these code/build checks.

## Founder screenshot review and new five-release queue — 29 November 2026

The founder provided screenshots showing generated **diagnostic summary, clinical interpretation, information gaps**, and **treatment options** following the dedicated Edge v10 change. This satisfies the prior practical failure-to-generate gate for this test path, though it does **not** prove all auth/persistence cases or scientific diagnosis quality. Do not repeat speculative JWT troubleshooting. New screenshot review found thick scrollbar tracks/arrows, generic helper text, unpolished empty ceph state, account-chip border, treatment-planning panel background/alignment/state defects, **panoramic radiographs erroneously accepted as lateral cephalograms**, anatomically questionable automatic landmarks, and scan-first remnants at 3D Setup.

| Release | Scope | State |
| --- | --- | --- |
| **R1** | Shared surface polish: narrow native scrolling in workspace, inspector and text fields; remove clinician name-chip border; make empty ceph Measurements panel centered/subdued; shorten most prominent diagnosis/readiness helper text | **DONE (code + build)**; batch visual review after R5 |
| **R2** | Treatment Plans: unify page background/cards with Clinical Records/Diagnosis, correct alternative-button/Information-to-confirm grouping, contextual Prepare options / Regenerate options state, revise treatment helper text, retain editable and clinician-approved option gates | **DONE (code + build)**; batch visual review after R5 |
| **R3** | **Mandatory clinical image gate:** accept only recognizable lateral cephalograms before running CephViT. Panoramic and other views rejected by AI with clear feedback; uncertain and failed checks stop tracing. Reuses existing signed-in endpoint without new public access | **DONE (code, Edge v11, build)**; true-positive/false-positive clinical QA deferred to post-R5 batch review |
| **R4** | Ceph quality assurance: maintain NIH/NLM CephViT, 29 points/16 computed angles, add experimental Gemini image-grounded eight-key-landmark flags without point movement; explicit recheck after manual edits and aligned headings/status | **DONE (code, Edge v12, build)**; landmark QA clinical validity deferred to post-R5 review |
| **R5 / Task 18** | Photo-first 3D approximation from five existing images on generic licensed tooth/gingiva reference; AI-assisted qualitative observations; FDI tooth selection/edit/missing toggles, reference rail, explicit fit review; old STL/PLY remains advanced | **ALPHA IMPLEMENTATION READY + BUILD PASS**; final visual/human feasibility acceptance **PENDING**, precise reconstruction and photo-based mechanics **NOT CLAIMED** |

**Clinical constraint:** Do not nudge SNA/SNB/ANB or points toward the values expected from a presumptive Class II/III diagnosis. That would introduce circular confirmation bias; landmarks follow radiographic anatomy. An AI layer can assess modality, point uncertainty or anatomical plausibility but should never silently force a numerical or diagnostic result. Since generative models cannot guarantee precise coordinates, any unvalidated correction remains a visible suggestion for clinician review.

### Release 5 / Task 18 — photo-first 3D reference matching alpha (29 November 2026)

**What was actually built.** BracketMotion now defaults 3D Setup to **Five-photo model**, reusing the five intraoral photographs already entered in Clinical Records; the former mandatory visible **Patient scans** path is replaced with **Advanced STL/PLY** as an optional separate tab. The existing `ScanWorkflow.tsx`, segmented scan engine and mechanical interactions are preserved without changes, not hidden by CSS.

- [x] **Existing anatomical asset reused rather than a fake primitive model.** `ClinicalViewer.tsx` already loads 28 individual permanent-tooth meshes and upper/lower gingiva from OrganUI's adapted BodyParts3D/DBCLS model. This asset is **CC BY-SA 2.1 JP**, pinned to source revision `f2cfe96f19dba7ec3982f2b06e6a34a1f6670450` (instead of mutable `main` URL); the viewer keeps a visible license/attribution link. No new asset license was invented, no separate mesh generation engine created, and existing interactive Three.js navigation is reused. A separate commercial redistribution/legal-license check is still needed.
- [x] **Authenticated Gemini photo observation mode:** `photo_3d_match` added within the same `bracketmotion-clinical-reasoning` Edge. It requires a signed-in authenticated user, an approved clinical plan and exactly five sanitized, labeled intraoral JPEG images. Only an explicit Prepare 3D match click sends downscaled, metadata-stripped images. Output is tightly structured: approximate upper/lower arch form plus at most 10 conservatively identifiable FDI tooth observations (`rotated`, `labial_displacement`, `lingual_displacement`, `spacing`, `crowding`, `possible_absent`), certainty, comments and limitations. Output never contains tooth meshes, scan data, metric coordinates, precise movements, root claims, treatment duration or predicted biology.
- [x] **Server hardening** permits only FDI 11–17,21–27,31–37,41–47 and a small appearance enum; unknown identifiers, duplicates and excessive text are removed. No AI-commanded tooth deletions. Backend commit `2a47f4c1ab331439ed3ffd2b0fdcaae4ea578036`. Dedicated Supabase Edge **v13 ACTIVE**, deployed index source verified identical to GitHub, existing JWT validation preserved; no schema changes, new secrets or DentAIstudy `main` edits.
- [x] New `src/photoMatch.ts` gives a typed FDI-to-model-object map, local correction state, arch/observation summary and tiny bounded labiolingual **illustrative offsets only for clear observations**. It deliberately does **not** infer exact rotations, positions, arch dimensions or automatic confirmed absence from five 2D photos. The patient sees the generic crown/gingiva asset as a reference, not a scan. Commit `4226057368aed987387dd1b99ea9b8ca3db14daf`.
- [x] New `src/PhotoMatchWorkspace.tsx` provides a 3D hero view, individual tooth selection with FDI numbers, editable move/rotate via existing `ClinicalViewer`/TransformControls, per-tooth reset, **clinician-only Mark tooth absent / Restore**, compact photo observation rail, original five-view photos in a collapsible strip, and explicit clinician review checkbox before Approve 3D fit. A generic-reference fallback exists if AI is unavailable, plainly labeled as unmodified; a photo/reference fit cannot be auto-approved without user review. Regeneration asks to **Cancel / Replace fit** before replacing manual changes. Contributions include `1a7b0a65e3fb4131283c8586318444aac8d3d4c1` and `0f302b110b64db7de85b88a6d4d23c8750cdfddf`.
- [x] `ClinicalViewer` is the shared existing Three.js/OrganUI generic renderer, extended in place to apply per-FDI visual corrections and report bounded positional/rotational edits. The approved photo-model Mechanics view is intentionally **read-only** so transformations cannot be silently lost; photo-based force/bonded-appliance mechanics are **not** implemented and the UI explicitly says so. Commits `0709effce957781ee7104fe6fb1d125366a0b596`, `bae4966d96b431850c931d0b5bcfbff9cdf5aae6`, `138bbca36d16cd147e59f2fd0b4dcb19258aed89`. No new rendering dependency.
- [x] `App.tsx` uses a photo-first `SetupWorkspace` with explicit legacy scan tab; stores model state locally in the active case tab; cancels stale image requests on case/photo change; withdraws 3D approval on upstream plan edits; retains existing explicit approved-diagnosis/treatment gates. Commit `055a77f22e04d9164b672eef19972530bb4ac97e` plus upstream invalidation `7329251d7cd0748aa9fc1887a55a95ba6fc18360`. No change to existing DB persistence schema.
- [x] New CSS is added **next to the existing 3D Setup rules** in `src/styles.css`, not as bottom overrides. A viewport-fitted 3D hero/model-inspector split becomes a single column at 1000px and a restrained mobile layout at 640px; responsive photo thumbnails and a guarded regeneration panel. Commits `f1dcf64fcb4f570211e1b6b37a0e9cac0a465f45` and `06f264f9785222bd328c5e9c3002bf868dff4826`. No `!important`, inline CSS/JS, or replacement of polished legacy breakpoints.
- [x] Added code-level invariants to `scripts/validate-v1.mjs`: photo-first default/tab, typed FDI mapping, five-image AI mode and clinical gate, clinician-only tooth absence/approval, non-mutating generic viewer, original scan path, explicit regenerate confirmation, read-only approved stage, pinned license asset, and responsive CSS. Final validator commit `ae52619452d2f94c0166f47b1ba2ec48aa734cc4` (earlier guard commits `70b370ea9eb8fa437e7f97ca605670464313ced5`, `77d65c5e92041cda6942478c2bac799c580b1092`, `203f0a03e81e11bbf20adcbdaed37c063d0528a6`).
- [x] Final protected Vercel preview **READY** for exact frontend commit `ae52619452d2f94c0166f47b1ba2ec48aa734cc4`, deployment ID `dpl_4tDbio2q7f1SAfQwxzKExCtda9rr`, URL `https://bracketmotion-preview-9usfjkfnf-amarsaaliomer-6121.vercel.app/app`. The release validator passed 6/6 reference clinical families; TypeScript `tsc -b` compiled; CephViT ONNX asset SHA verified; Vite built the photo model, legacy scan modules and all 108 modules. This is **build evidence**, not proof of end-to-end authenticated image inference or layout on a real phone.
- [ ] **Clinical/technical feasibility open:** No known-ground-truth five-view patient dataset was available to measure how recognizably the qualitative/limited-offset reference matches the patient's real teeth. This is **NOT** actual photogrammetric 3D surface reconstruction, scanned morphology, or an accurate simulation. Missing-tooth observations are only suggestions. All model coordinates and geometry remain generic and clinician-editable.
- [ ] **Cross-session photos and photo-fit restoration not yet implemented.** The existing five patient photos are local to the active browser tab and are not automatically saved/rehydrated; case switching/refresh resets the photo fit and explicit approvals. Do not claim "upload once forever" or full patient persistence. This is a new alpha feasibility gap to prioritize if founder approves the concept.
- [ ] **Photo-based appliance/mechanics integration is not implemented**. The original working STL/PLY mechanics engine remains intact and available via advanced scanning, but photo-model Mechanics presently shows a view-only reference with an explicit "predictive mechanics not available" boundary. No brackets, archwire forces, timings, clinical calculations, movement predictions or manufacturing outputs are inferred from the photo model.
- [ ] **Founder combined acceptance** still required: verify R1 scrollbar/account/helper polish; R2 plan background/Regenerate confirmation; R3 correctly rejects panoramic and accepts genuine lateral ceph; R4 image-grounded Go/other landmark flags vs actual manual positions; and R5 patient-like visible arch, tooth selection/drag/rotation, no hidden tooth automatic deletion, regenerate cancellation, no overflow at phone/tablet/desktop and advanced scan path. Correct individual rejected releases after review. No changes to DentAIstudy main, shared auth keys or production domains.

### Release 4 — image-grounded landmark review and cephalometric polish (29 November 2026)

**Goal:** Identify probable CephViT landmark misplacements, especially gonion (Go), before showing measurements. **Strict boundary:** An independent generative model can flag visible anatomical discrepancies, **not** auto-shift positions toward a preferred Class I/II/III interpretation, alter angles, or certify clinical accuracy.

- [x] Added a separate `ceph_landmark_review` **mode within the same already authenticated** `bracketmotion-clinical-reasoning` Supabase Edge Function. It accepts one size-bounded JPEG radiograph with eight labeled key-point overlays. The system instruction compares **actual labeled point/anatomy correspondence** for S, N, A, B, Po, Or, Go and Me, rejects guessed precision/diagnostic expectations, and requests short concerns only. Structured output has `assessment` and zero-to-eight `flags` each with `landmark` + `reason`. Backend sanitizes point IDs to its exact eight-label allowlist, truncates descriptions, removes duplicate labels, and never returns/accepts coordinates for modification. Existing Gemini fallback/timeout, session verification, R3 modality check, and other AI modes remain in place.
- [x] Endpoint `bracketmotion-clinical-reasoning` **Edge v12 ACTIVE**, committed source `edab974e78f20a26cd09226dbde6599804e76a86` matches the deployed source. No schema, signing-key or DentAIstudy auth changes.
- [x] `App.tsx` prepares an **on-device metadata-stripped, at-most-960px annotated JPEG**, overlaying eight *actual* CephViT estimated positions on the original radiograph; attaches no case ID, name, medical history, treatment class or age. A new signed-in review call processes this image with `mode: "ceph_landmark_review"`. Returned flags are filtered again to the eight known labels. Commit `e0e792f475da5bcd6add4f6e93317c352c0b45d1`.
- [x] `CephAnalysis.tsx` completes **modality check → local CephViT 29-point inference → AI image-review attempt** before presenting a new set of measurements. On failed AI review, measurements remain explicitly labeled **AI review unavailable**, retaining clinician control instead of falsely indicating review passed. New results are never auto-adjusted; manual drag/keyboard corrections mark the earlier AI review `stale`, invalidate approval and permit an explicit Recheck. The compact panel lists individual flags and point-selection buttons. Commit `fe1ba8c317138b08f6fca2a67a1e0cd15d6579c0`.
- [x] Added **optional** `CephTrace.aiReview` status and flags to the existing local trace shape, with no migration or new persistent table. All originally approved CephViT geometry, full 29-point manual controls and 16 angular formulas remain unchanged. Commit `3d3a1e8f160b2a4550d6c4cbc8435a5e4ebc3ed1`.
- [x] Moved the **clinician approval status chip next to Skeletal analysis** at the top of the results, aligned group headings and introduced a restrained, responsive landmark quality panel in the existing Ceph CSS section; no bottom overrides, CSS file split, or `!important`. Commit `59a43be4f3ba194ad0145e24f1e1f89acd13353f`.
- [x] Extended the existing `scripts/validate-v1.mjs` with R4 invariants: authenticated mode, labeled image overlay, AI review-before-display order, no model-point replacement, stale invalidation on clinician edits, recheck controls and approval UI preservation. Commit `fa4df8771a467e5cc8f8acf1844c79e5e6e261b8`.
- [x] Vercel `bracketmotion-preview` **protected preview build READY** for exactly `fa4df8771a467e5cc8f8acf1844c79e5e6e261b8` (deployment ID `dpl_7yujmmyhpYzGMMFStaCXNd1t92EL`); project V1 validation passed, TypeScript `tsc -b` passed, CephViT ONNX asset SHA verified, Vite built 106 modules.
- [ ] **Not validated clinically**: no ground-truth lateral cephalogram images with expert annotated Go/other points or signed-in R4 Gemini inference were tested. Generative review may miss or falsely flag points; no claim that any landmark error or accuracy metric improved. Final batch testing after R5 must check clear and deliberately offset point(s), landmark selection and edit/recheck invalidation. Manual clinical review remains mandatory.
- [ ] User's requested **one combined final preview/approval** remains deferred until R5; this R4 release passed code/build gating only, not browser layout or human clinical acceptance.

### Release 3 — modality safety gate implemented (29 November 2026)

**Defect:** The browser-only CephViT worker accepted any valid image file, including the founder's panoramic radiograph, and produced ungrounded landmark positions/angles. The existing upload labels described the correct file type but did not actually enforce it.

- [x] Added an explicit **`ceph_modality_check` mode to the existing authenticated `bracketmotion-clinical-reasoning` Supabase Edge Function**, rather than a new backend or any modified auth configuration. Its in-function `auth.getUser(token)` gate remains in front of every POST, including the classifier. One JPEG radiograph is validated for MIME, bounded base64 size and schema before calling Gemini; no treatment history, clinical profile, patient name or filename is included in the classifier request. The client reuses the existing canvas JPEG preparation that downsizes and strips file metadata.
- [x] Model prompt checks **lateral profile anatomy vs panoramic bilateral dental-arch overview** (and other/uncertain). Structured responses require `view` and `confidence`. Only **`lateral_cephalogram` + `high`** is exposed as an accepted view; model uncertainty, malformed responses and errors fail closed. No SNA/SNB/ANB/landmark correction attempted.
- [x] Frontend `CephAnalysis.tsx` now requires an explicit signed-in **Verify image & trace** action. It verifies view **before initializing the unmodified local CephViT worker**; panoramic/other/uncertain gives a clinician-facing error with no artificial measurements. Failed cloud verification also halts tracing. Any prior trace is cleared before rechecking, and logout invalidates any pending run. Image transmission and browser-local model roles are explained next to the action.
- [x] Added `modalityVerified: boolean` to `CephTrace`, set only on new worker results following accepted classification. Legacy/unverified traces cannot be displayed as approved measurements or satisfy the downstream Treatment Plans gate. All **29 NIH/NLM landmarks**, 16 deterministic angle calculations, editable points and explicit clinician approval stay in place.
- [x] Backend source commit `b65f3198daf17213bcf13e40cf66b67cbbf7f4dd`. Supabase Edge **v11 ACTIVE**, read-back source identical to GitHub; `verify_jwt=false` unchanged from v10 and mandatory verified user authentication retained inside function. Existing Gemini diagnosis/treatment/stage modes retain their response shape and prompt.
- [x] Frontend source commits: `2485e2dfa7054561fbb0f8c8ae6fcca5ec153b49` (App wiring and clinical gate), `8c6105bf23ed2e1a2b4047da5d9dd88cfba477c3` (CephAnalysis view verification), `19e334d32dcf4eae2d5b20c0eeccd06046af05af` (trace modality marker). Existing `scripts/validate-v1.mjs` updated to assert explicit signed-in check, server high-confidence normalization, mandatory order before Worker creation, approval gating and previously intended reset behavior; final validator commit `3c6b44ebcd2fb0e68be62cd5fcbab6c16e2b94ca`.
- [x] Verified protected Vercel Git build on exact commit `3c6b44ebcd2fb0e68be62cd5fcbab6c16e2b94ca`: deployment `dpl_4ekfZ8oGMmTi5zfit8JtFEFTEvMd` **READY**; `validate:v1` passed, `tsc -b` passed, local CephViT model SHA verified, `vite build` passed (106 modules). Two earlier builds exposed outdated/incorrect validator text and were repaired; do not misrepresent the intermediate failures as clinical execution failures.
- [ ] **Not yet clinically validated:** No real signed-in lateral-vs-panoramic test set, modality sensitivity/specificity, or AI image-classification response was available to this assistant. A successful build proves code linkage, not classifier accuracy. The classifier is a **safety-oriented preliminary gate**, not an independently validated radiology image-classification device. Founder-requested final batch test must include a true lateral and a panoramic; reject/regress R3 if either fails. Clinical diagnosis and ceph outputs still require clinician confirmation.
- [ ] When disconnected or unauthenticated, automatic tracing is intentionally blocked (fail closed) until a signed-in image check succeeds. This is a deliberate safety/access tradeoff; do not silently revert to running CephViT on arbitrary uploads.
- **Next:** R4 investigates an anatomy-grounded, uncertainty-aware landmark review that flags suspicious points (including Go), never coerces measurements toward a suggested class diagnosis, and keeps all clinician editing.

### Release 2 — completed source corrections and guarded preview build

- [x] Corrected a **real parent-state omission**: `activeSection === "Plan"` was excluded from `.app-workspace.is-clinical-form` even though Records and Diagnosis were included. This exposed the default 3D workspace's `#c9cbd2` gray background around planning cards. Added Plan to the **existing class condition**, retaining the same form background and scroll behavior.
- [x] Applied a single scoped modifier to the Treatment Plans root (`.case-workflow-page--plan`) and placed its direct `.case-section` panels under the same restrained border/radius as other clinical pages. CSS is placed immediately after the existing `.case-section` block, not as a last-minute override; no new CSS file or `!important`.
- [x] Moved **Add an alternative manually** inside its own normal clinical card, so it no longer touches the following **Information to confirm** section. Preserved the existing manual option state, 3-option structure, clinician edits and approval gates.
- [x] The AI action now reads **Prepare options** before a draft exists and **Regenerate options** when options exist. Regeneration triggers an explicit inline **Cancel / Replace options** confirmation explaining that edits are overwritten and plan approval withdrawn, instead of silently replacing clinician work. Existing `generateTreatmentSuggestions` state update, auth, error handling and previously approved guard remain unchanged.
- [x] Reworded the main plan action helper contextually and shortened the empty-options placeholder. Did not create new AI prompts or modify the shared Supabase backend.
- [x] Source commits `bbad0dea900c0c7e53294285f6ddb88763c2efda` (existing App.tsx logic/layout) and `9241a6301c50b54c1f809ab013a2e0fed40846e2` (existing CSS). Exact GitHub postcommit readback matched both source files.
- [x] Vercel restricted preview build on **exact commit `9241a6301c50b54c1f809ab013a2e0fed40846e2` returned READY** (deployment ID `dpl_9ytsqYopFp4VtaEzyr21kTooBBFF`). Build included `validate:v1` **PASS** (6/6 representative family profiles), TypeScript `tsc -b` **PASS**, verified CephViT ONNX SHA and Vite 106 transformed modules.
- [ ] Founder visual QA and real signed-in R2 regeneration/approval flow will happen **only in the final combined review after R5**, as explicitly requested; do not call these browser checks passed prematurely. R2 code and build work is completed.
- **Next:** R3 rejects panoramics and other unsupported imaging **before** CephViT runs. Use an actual modality gate, not arbitrary image dimension checks or classification from diagnostic labels. Preserve patient privacy and fail closed.

### Release cadence — revised by founder

Founder explicitly canceled the per-release preview/approval cycle. Implement **R1, R2, R3, R4, R5 in separate approved turns**, report only when a release's source/build gate is complete, and **do not send interim preview links**. After R5, deliver the one final protected combined preview. Founder will accept/reject individual releases then; fix only rejected items. This supersedes the earlier R1 acceptance-before-R2 wording in v88. Do not begin R4/R5 before R3's clinical safety gate is implemented.

### Release 1 — code and preview checks

- [x] In the **existing** `src/styles.css` universal rule, added standards-based `scrollbar-width: thin` and a neutral `scrollbar-color` to replace the visually heavy native scrollbars in supported browsers. No new CSS file or bottom-of-file overrides. Browser/platform may render native thin scrollbars slightly differently.
- [x] Edited `.app-account-button` **in place** to remove its outer border while retaining portrait, padding and keyboard focus-visible outline.
- [x] Added a single state-specific **existing-class** `.ceph-tracing__empty-result` layout adjacent to existing ceph rules, with centered subdued Measurements heading and instruction. The container disappears on real landmark results; measured data layouts were not restyled.
- [x] Clarified readiness text using actual completed-view count and corrected diagnosis helper language; replaced empty measurements placeholder phrase in `CephAnalysis.tsx`. Kept all clinical values, state persistence, model, auth, AI backend and approvals unchanged.
- [x] Source commits: `e698ca8b43c0cfa16a89b7a653fc8f1833f1d5fc` (CSS), `53069228a38e1a1235227249d72b09fd6a95820d` (readiness + helper), `8396abf3ae9e368321418a5fbce71fe8e67cb9f3` (ceph empty helper). Post-commit GitHub readback matched source for all three.
- [x] Vercel `bracketmotion-preview` Git deployment for exact code commit `8396abf3ae9e368321418a5fbce71fe8e67cb9f3` reported **READY**. Build output: `validate:v1` passed six representative families, `tsc -b` passed, model SHA verified, Vite build compiled 106 modules.
- [ ] **Browser layout QA/founder acceptance** for Windows native scrollbar rendering, mobile overflow, empty ceph panel and icon-chip appearance is outstanding due to protected login; successful build is not visual proof.
- Preview: https://bracketmotion-preview-f43wfredz-amarsaaliomer-6121.vercel.app/app (branch alias: https://bracketmotion-preview-git-bracketmotion-amarsaaliomer-6121.vercel.app/app).


## Authenticated AI correction — 29 November 2026

- [x] Confirmed previous v9 `BM_AUTH_REJECT` contained `INVALID_JWT`, and code was using `@supabase/server@1.9.2`. Its published auth-modes documentation explicitly rejects legacy HS256-signed user JWTs. The earlier founder debugging identified HS256 in the active session. Supabase's documented compatibility path for legacy sessions is `supabase.auth.getUser(jwt)`, which validates remotely.
- [x] Replaced **only the existing authentication import and authentication handler** in `bracketmotion-site/supabase/functions/bracketmotion-clinical-reasoning/index.ts`. The request still must carry a bearer user token; `getUser(token)` must return a verified user ID before body parsing, photograph transmission or Gemini. Missing/invalid tokens return 401, verifier unavailability returns 503. The existing 12-second auth deadline is preserved. No email-based bypass, secret exposure, altered patient data gates, additional AI endpoint or new CSS.
- [x] GitHub source before edit matched live v9 exactly. Reversing the import and handler replacement restored the previous code byte-for-byte; all non-auth source stayed unchanged. Source committed on isolated `bracketmotion` as `e4d835cd8c4fc6ae36dde80f16a15c406dd94974`. Dedicated `bracketmotion-clinical-reasoning` **v10 ACTIVE**, `verify_jwt=false` remains coupled with mandatory in-function verified user authentication. Post-deploy readback equals GitHub byte-for-byte.
- [ ] No genuine signed-in browser call or unauthenticated HTTP response test was possible from the connected test environment. Deployment/readback and static regression do not prove successful Gemini output. Previous Edge v9 POST 504 at 2026-11-28 16:52:39 UTC and separate `INVALID_JWT` stage log are **not** presumed to be one cause. Keep minimal stage logs until the next signed-in call distinguishes auth, body read, and Gemini.
- [ ] In the existing protected preview, founder opens an already prepared five-photo case and clicks **Prepare diagnosis** once. If it fails, inspect HTTP status and function stages; ask only for Network status/response (redact authorization, tokens, patient names, photos). No new Vercel frontend build needed. When the 401/504 is resolved and actual AI output works, remove temporary diagnostic logs and then verify treatment suggestions.


## Product direction (unchanged)
Photo-first, clinician-controlled visual fixed-appliance planning; five intraoral photos; editable AI draft diagnosis and up to three editable treatment suggestions; approximate clinician-reviewed 3D crown/gingiva representation; illustrative mechanics, not biological prediction. No domain purchase, paid service, uncontrolled patient-photo upload or removal of the working STL/PLY engine until photo matching is proven.

## Approved implementation queue

| Task | Scope | Current status |
| --- | --- | --- |
| 1–9 | Existing photo-first workflow, 3D mechanics prototype, responsive improvements and Patients workspace | **Founder approved** — details in v52 |
| 10 | Settings, clinician profile, private circular avatar, subtle focus work | **Implemented** in deployed preview; founder final visual approval / authenticated behavior pending |
| 11 | Separate Supabase backend, owner-scoped cases/buckets and AI function | **Deferred by founder** — stay on the existing DentAIstudy backend for now; migration source prepared but not activated |
| 12 | BracketMotion-specific auth, professional danger-zone account deletion modeled on DentAIstudy; real authenticated profile and patient persistence QA | **Pending** — independent deletion must not affect a shared DentAIstudy account; do not claim signed-in tests passed |
| 13 | Focus/border/button refinements; subtle single-focus outline, selectively darker 1px borders and compact text-fitting buttons, including public pages | **Approved by founder 26 Nov 2026** |
| 14 | Header/wordmark: `bracket` light and **motion** bold across app, public site, legal pages, footer; Patients/Settings right; circular clinician portrait/name | **Approved by founder 26 Nov 2026** |
| 15 | Five compact icon-plus-label clinical workflow steps on existing horizontal ribbon; contextual tools stay in side panel; avoid duplicating LightForce | **Approved by founder 26 Nov 2026** |
| 16 | Reduce surrounding chrome/padding, remove Diagnosis trailing blank scroll, rebalance section columns; responsive dropdown QA and clinical regression | **Approved by founder 26 Nov 2026** |
| 16B | Center ribbon, rename Clinical Records, restyle sign-in popup, dark Settings save, single Patients heading, light numeric arrows | **Superseded visual defects corrected in Task 16C; founder review pending** |
| 16C | Put mm/% before far-right steppers, compact login/signup vertically to avoid standard-height popup scrolling, use existing transparent black standalone icon without circular badge | **Founder approved; frontend refinements completed** |
| 17 | Clinician-editable cephalometric landmarks and deterministic measurements from legally reusable code **and weights** | **Development integration deployed and browser-tested; Ojimba comparison and founder clinical visual acceptance outstanding** |
| P1–P5 | Founder correction round: clean case state/flow, professional ceph UI, additional supported ceph measurements, one image-aware Gemini assistant, final UI/clinical regression | **P1–P4 founder approved; P5 build + anonymous Chromium workflow + ceph QA PASS, signed-in Gemini and persistence QA pending** |
| 18 | Five-photo approximate 3D reconstruction, corrections, measured feasibility and integrated clinician alpha | Pending / heaviest and last |

## Founder-requested simplification round — 27 November 2026

The founder tested the protected final preview with Nathaniel and found excessive records UI, dead space under ceph and unauthenticated AI testing blocked by the current DentAIstudy account link. Continue using small founder-approved tasks; update the master after each. **Never publish an unprotected pay-per-use Gemini endpoint** simply because its URL is little known. The preview can remain usable without login for local forms, but real AI requests need a controlled testing access solution. No new agent or migration. **Task 18 remains last, not part of this round.**

| Task | Scope | Status |
| --- | --- | --- |
| **T1** | Simplify Clinical Records: blank patient label instead of “Local Case”; editable short sample complaint; neutral unconfirmed histories; delete redundant Additional clinical records checklist, underlying obsolete state and CSS | **DONE — founder approved; guard and TypeScript passed** |
| **T2** | Fit whole lateral cephalogram within visible viewer without inner image scrolling; properly align empty viewer and measurement placeholders; preserve point corrections, 29 landmarks and 16 angles | **DONE — founder approved; live browser QA T4** |
| **T3** | Rebalance existing Clinical Records, Diagnosis and Treatment Plans box layouts after simplifying records. Remove genuine dead spaces using existing CSS blocks; preserve all responsive breakpoints | **DONE — founder approved; browser checked in T4** |
| **T4** | Resolve preview-only AI access without exposing the paid Gemini backend; test full draft Diagnosis → approval → distinct treatment options and final desktop/mobile UI; deliver one final protected preview | **Build/guest browser QA PASS; final protected preview READY. Google OAuth redirect allowlist and real authenticated Gemini-output test pending founder action** |

### T1 — Completed source simplification

- [x] **New-case label is empty** in state and on resets, with input placeholder “Patient name or case ID”; the title bar reads “New case” until a label is entered. Existing saved cases retain their names and earlier clinical content.
- [x] New cases prefill the **editable** chief complaint as “Improve my smile.”. Medical history, dental/orthodontic history and allergies/notes read **“Not provided”** rather than “no history” or “no known allergies”; this does not falsely assert that negative clinical histories were confirmed.
- [x] Deleted the full **Additional clinical records** section including History/CC, clinical exam, STL/PLY scans and cephalometric summary “Add” flags. Existing five intraoral photographs, three facial photographs, two radiographic upload cards, and downstream Diagnosis findings remain intact.
- [x] Removed the source-only `RecordStatus` component, `clinicalRecordRows`, `RecordKey` checklist state, callbacks, unused persistence updates and associated old CSS, including its mobile rules and focus override selector. No CSS appended, no `!important`, no changes to visual design system.
- [x] Updated **existing** `scripts/validate-v1.mjs` to validate the nine real record inputs and assert that neither the obsolete checklist nor old demo label can return.
- [x] **Validation/build:** exact GitHub `bracketmotion` checkout at commit `1c48fee863190812567c8511ca57e57380f43159` ran `npm run validate:v1` successfully and `npx tsc -b` successfully (`T1_BUILD_OK`). Validator reports 6/6 representative families, nine record fields, five-photo Diagnosis gate, 34 V1 scope exclusions, AI photo contract and approvals.
- [x] Source commits: `98290bbbe46447b675802592e3ab5626517921af` (clinical page/state), `2699a5b7bf50f72bf1ca186698452c7309b99f17` (remove dead CSS), `1c48fee863190812567c8511ca57e57380f43159` (release guard).
- [ ] Founder visual sign-off will happen with combined final preview in T4. **No new Vercel deployment** in T1. No backend, auth, 3D, or DentAIstudy production changes.

### T2 — Completed in source: cephalogram fitting and empty-state alignment

- [x] Refined the **existing** `CephAnalysis.tsx` structure: moved **Landmark tracing** heading into the left viewer column. The right column now has a matching **Measurements** heading and brief text when detection has not run. Both begin at the same grid row; redundant tall “29 editable landmarks” subtitle no longer takes a separate line.
- [x] Shortened the empty-state action to **Clinical Records** and aligned the single instruction and button as flexible adjacent controls. Kept the same existing `onOpenRecords` navigation; no duplicate controls or new component.
- [x] Replaced **existing** `.ceph-tracing__viewer` sizing CSS in `src/styles.css`: viewer height is now `clamp(260px, calc(100dvh - 300px), 540px)`; embedded SVG and initial image use `width: 100%; height: 100%; object-fit: contain`. The SVG retains `viewBox` and `preserveAspectRatio="xMidYMid meet"`, so the entire tall or wide radiograph fits inside one fixed-height viewport-relative panel rather than being clipped or requiring an internal scrollbar. The outer page may still scroll to reach the Diagnosis section; this task does not relocate it.
- [x] Removed old tracing section's redundant top rule/padding and emptied extra state padding. Did not change global card layout, clinical palette, breakpoints, coordinates, image processing, model download, or inferencing logic. Any broader whitespace/layout changes are reserved for **T3**, not appended as overlapping CSS.
- [x] Preserved the **29 editor points**, pointer-to-image coordinate conversion via `getScreenCTM()`, pointer capture, keyboard nudges, approval invalidation after edits and all **16 angle calculations**. Existing cyan/red/yellow colors and the 1100 px responsive stack remain.
- [x] **23/23 targeted static source checks passed** for single ceph component, full-image viewBox scaling, bounded container, no inner scrolling, matched empty headings, same records action, detection/edit/approval retention and no inline/duplicate/`!important` CSS.
- [x] GitHub source commits: `f5b6084dde7d67e3eac14f59ee1e3fbe9609a101` (`CephAnalysis.tsx`) and `d214ba38fa22ba41777020425998b1d08fae04bf` (existing `styles.css`).
- [ ] **No new TypeScript build or browser screenshot during T2.** Container networking could not resolve GitHub for a fresh local clone; we did not substitute a Vercel sandbox or deployment because founder explicitly requested **no Vercel until final T4**. Visually verify the updated image fit and small-screen behavior at T4.
- **Next after approval:** T3 align Clinical Records, Diagnosis, Treatment Plans content panels using only existing component markup/CSS; no new preview.

### T3 — Source-implemented: consistent record, diagnosis and planning layout

- [x] **Clinical Records:** Removed the now-unnecessary left/right `case-content-column` wrappers within the existing `case-content-grid` so four original cards occupy a natural two-column grid at desktop: **Patient history / Five intraoral photographs**, followed by **Facial photographs / Radiographic records**. On a narrow viewport the existing auto-fit grid stacks them in that same logical order, keeping the required intraoral photographs immediately after history. No duplicated cards, uploads, new classes, new CSS or cosmetic whitespace fillers.
- [x] **Diagnosis:** Moved the unchanged **Facial + soft tissue** section into the existing right column between **Occlusion** and **V1 scope screen**, balancing the right side against the clinician's diagnosis and oral examination on the left. No clinical values, selectors, approval gates or ceph algorithms were changed. The cephalometric card remains full-width underneath the grid.
- [x] **Treatment Plans and all three workflow pages:** Edited **seven existing CSS width declarations** to share the already-established `1280px` content width: workflow header, readiness, section cards, AI review card, blocked-plan card, three-plan grid and approval panel. Removed the now-redundant `.case-workflow-page--split` CSS rule and its two dead class usages in JSX; did not append override CSS or use `!important`. Existing mobile auto-fit, cards, content, buttons and breakpoints are unchanged.
- [x] Updated **existing** `scripts/validate-v1.mjs` to protect four-card mobile reading order, Diagnosis's facial/scope card placement, seven aligned widths and removal of the stale split CSS. No new test framework or file.
- [x] **Source review:** 18/18 targeted checks passed for section order, matching JSX section/div/label structures in Clinical Records and Diagnosis, treatment DOM container balance, shared widths, breakpoint retention, one full-width ceph card, 16 angles, editable plan options and no stale override. This is static checking, **not** a browser screenshot or compile pass.
- [x] Code commits on `bracketmotion`: `5608ab8aca6be0284315ff8631b06a079cfad7b6` (layout markup), `48a0142757d63eb00a5b8bbdc198b13dc58d3cef` (edit shared CSS widths), `5ddb3a3cac532dbd4b444a9dedad67fba486b05b` (remove obsolete JSX class), `a2303635db518129d49d00543a95b7555129e50d` (release guard).
- [ ] Fresh `npm run validate:v1`, TypeScript, Vite build and actual desktop/mobile rendering have **not** yet been run for T3. An attempted non-Vercel container checkout could not resolve `github.com`; no false PASS claimed. T4 will check actual 320px through desktop widths, scrolling, form responsiveness and clinician flow before one final protected preview.
- [ ] Founder approval pending. No Vercel tool, preview, deployment, Supabase, DentAIstudy `main`, pay-per-use AI endpoint or Task 18 touched.
- **Next after approval: T4**, the controlled AI preview-access decision and the complete integrated build/browser/live AI check where permitted, finishing with one protected Vercel preview.

### T4 — Build, real-browser regression, corrected ceph clipping and final preview

- [x] Founder approved T3 for final integration. The **exact current branch** was built by Vercel: `npm run validate:v1`, TypeScript, SHA256-verified CephViT model and Vite all passed. Final source commit: `7f1b48049acbcd8a3e56be06f9d52c3ba8573aeb`. Final preview deployment `dpl_2VLjuePtNwNR4DDa11fyF97CkNAD` is **READY**.
- [x] Verified with **real headless Chromium** from a GitHub branch checkout and synthetic nonpatient photos: empty case label, editable “Improve my smile.” chief complaint, “Not provided” histories, four direct Clinical Records cards in natural mobile order, five uploaded photos unlocking Diagnosis, editable diagnosis and clinician approval, hidden empty treatment cards, manual strategy selection and approval unlocking 3D.
- [x] **Six viewport widths checked** (1440, 1280, 1024, 768, 390, 320 px). No document-level horizontal overflow. Diagnosis ceph workspace starts with left and right columns at identical vertical position and stacks under 1100 px. Treatment page header, AI panel, objectives and approval panel measured identical desktop width (1196 px within available viewport). No JS page errors during guest workflow.
- [x] **Found and fixed a real T2 ceph fit bug**: tall synthetic image had its SVG rendered to **1709 px high inside a 540 px viewer**, clipping the radiograph. Modified only existing `.ceph-tracing__viewer` grid rule with `grid-template-rows: minmax(0, 1fr)` and existing SVG/image rule with `min-width: 0; min-height: 0`. Actual Chromium retest confirmed internal SVG **538 px high within 540 px viewer** and image scales using `preserveAspectRatio="xMidYMid meet"`. No hidden CSS override or `!important`.
- [x] Strengthened original `scripts/validate-v1.mjs` to reject regression of SVG min-size/track sizing. Source commits `44819add179949ba8cd698e16edb8150fca8b1f6` (ceph sizing) and `7f1b48049acbcd8a3e56be06f9d52c3ba8573aeb` (guard). Final browser retest passed **without injected CSS**, matching shipped source.
- [x] Protected **stable Vercel branch alias:** https://bracketmotion-preview-git-bracketmotion-amarsaaliomer-6121.vercel.app/app . Exact release deployment https://bracketmotion-preview-dhmaomvfg-amarsaaliomer-6121.vercel.app/app . Deployment protection remains enabled; GitHub `main`, DentAIstudy prod, BracketMotion Supabase Edge v4, auth providers and cost controls not changed.
- [ ] **Controlled AI login still needs a one-time Supabase Authentication URL-configuration action by founder.** The BracketMotion Google sign-in code already passes `redirectTo: new URL("/app", window.location.origin).toString()`. The reported fallback to DentAIstudy is consistent with the BracketMotion Vercel domain not being in the shared Supabase Auth redirect URL allowlist. The connected Supabase integration does not expose an Auth URL-configuration update. Add this exact stable URL in Supabase dashboard → Authentication → URL Configuration → Redirect URLs: `https://bracketmotion-preview-git-bracketmotion-amarsaaliomer-6121.vercel.app/app`. This maintains the existing login and avoids exposing Gemini to unauthenticated users. After allowlisting, open the **stable alias** and sign in with Google.
- [ ] **Not verified**: signed-in Google OAuth return, actual 5-photo Gemini diagnosis, three distinct AI treatment alternatives and account persistence in the protected preview. These require founder login and patient-specific clinical acceptance; no paid inference or patient data was used for automated QA. Do not claim they passed. No separate AI model, code proxy or anonymous inference was created.
- [ ] Founder sign-off pending before Task 18. Task 18 remains the separate **last** stage, not folded into UI simplification.

## New founder correction round — 27 November 2026 (after final-preview clinical test)

Founder confirmed shared Supabase sign-in works; the earlier OAuth redirect limitation no longer blocks preview access. Use existing BracketMotion and DentAIstudy structures, replace responsible rules directly, and avoid new agents, CSS files, overlays or duplicate buttons. Protect current responsive layout and keep **Task 18 last**. Founder wants the master updated after every small approved task, with **one Vercel preview only at the final QA task**.

| Task | Target | Status |
| --- | --- | --- |
| **F1** | Recover slow AI diagnosis and move Prepare diagnosis/sign-in and response messages directly under Records status, without weakening clinician approval | **DONE — founder approved; dedicated Edge v5 ACTIVE; live photo inference still requires F4 QA** |
| **F2** | Make BracketMotion app wordmark lead to Clinical Records, not public landing page; constrain login, sign-up and sign-out buttons to label width and center them using existing CSS | **DONE — founder approved; 15/15 targeted static checks** |
| **F3** | Use more of the available ceph viewport space while retaining full-image uncropped scaling and editable tracing; streamline changing detection-status phrases inside the existing action | **DONE — founder approved; browser and ceph runtime checks passed in F4** |
| **F4** | Reuse an existing UIORI or DentAIstudy shimmer pattern for meaningful slow operations (AI diagnosis, treatment and ceph inference), no decorative or constant loading; final full build, responsive browser checks, authenticated AI-output test when possible and **one final Vercel preview** | **IMPLEMENTED — build, guest workflow, inference and responsive tests PASS; Vercel READY; live signed-in Gemini and founder approval pending** |

### F1 — Implemented: bounded diagnosis AI and visible diagnosis action

- [x] Reviewed actual Supabase logs for founder's failed trial. `bracketmotion-clinical-reasoning` received a valid authenticated five-photo POST and returned **HTTP 504 after 160,270 ms**; no application exception was emitted before platform timeout. This supports a hung/upstream wait, **not** an invalid login or proof that the user selected incorrect images. Logs did **not** establish a specific Google model error, so do not claim one.
- [x] Updated only the existing dedicated `supabase/functions/bracketmotion-clinical-reasoning/index.ts`. Primary is `gemini-3.6-flash`, fallback `gemini-2.5-flash-lite` (the latter was working for existing DentAIstudy requests at the time). The same one request path and clinical schema remain. An AbortSignal limits the primary to 55 seconds and fallback to 45 seconds; retry/fallback is invoked on timeout, 404, 429 and 5xx. No new model service, auth path or user-record fields were created. These caps keep backend work within the previous 160s platform timeout when upstream requests respect cancellation.
- [x] Deployed **only** BracketMotion's dedicated function to shared Supabase project as **version 5 ACTIVE**, with its pre-existing explicit authenticated-user guard. `verify_jwt=false` retained from prior deployment because the function handles user verification internally; anonymous paid inference remains forbidden. Verified deployed Edge source is identical to GitHub. DentAIstudy's independent `ai-generate` function was **not** redeployed.
- [x] Moved the **existing Diagnosis action/error** from underneath three long clinical textareas to a single existing `ai-review-card` directly under **Records status / Ready for diagnosis**, before the two-column findings layout. The same `onGenerateDiagnosis` callback and photo/approval gates are retained, without a duplicated CTA.
- [x] Updated its compact button labels: **Prepare diagnosis**, **Reviewing photographs…** while loading and **Sign in to prepare** for signed-out clinicians. The sign-in CTA remains clickable before photo completion; actual draft action still requires five photos; **Approve diagnosis** remains disabled until a valid summary and interpretation exist. Active AI buttons use the original purple accent; only truly unavailable states become gray.
- [x] Replaced misleading client failure copy blaming the five images with **“Diagnosis could not be prepared. Please try again.”** The actual failure was a remote timeout, not demonstrated bad clinical photographs.
- [x] GitHub commits: `529837ef5cdf613b88c1e931a3cc8d581623f1a2` (existing Edge model timeout/fallback); `678489ad7ad0d74fcd68b437847afa1724ea71ea` (relocate Diagnosis CTA); `cc10cae98c42db96211ed63ddfea728962ceaee8` (active/disabled CTA styling).
- [x] **12/12 static cross-source checks** passed: live v5 equals GitHub, separate auth gate, bounded retry, one top-level CTA/error, active guest sign-in, no premature clinical approval and source-level styling.
- [ ] **Do not claim Gemini diagnosis is successfully producing outputs yet.** Live signed-in photo requests and subsequent treatment drafting were **not** replayed because test credentials or consented patient photos were not available for this review. Founder will verify with real case in final F4 preview. No new Vercel deployment or final browser check in F1.
- **Next on founder approval:** F2 button sizing and wordmark destination.

### F2 — Completed in source: workspace navigation and compact account buttons

- [x] Replaced **only the BracketMotion clinical workspace** wordmark link in existing `src/App.tsx` with a semantic button using the **existing** `openSection("Case")` function. This returns to **Clinical Records**, closes Patients/Settings views, preserves the current case and local photos without a browser reload, and leaves public landing/footer wordmark links to `/` untouched.
- [x] Edited the **existing** `.app-wordmark` CSS rule to remove native button border/padding/background and preserve the established typography; included this interactive wordmark in the existing keyboard focus-visible rule.
- [x] Edited **one existing shared auth-button CSS rule**: login, signup and signout button widths are now `fit-content`, centered using `justify-self: center`, with 24px horizontal internal padding. The account dialog's form, Google button, auth handlers, disabled/loading state and mobile padding remain unchanged. Other site-wide `.app-primary-action` buttons remain full width wherever previously intended.
- [x] **15/15 targeted static source checks passed**, including route callback and no page reload, current case preservation, unchanged marketing wordmarks, login/signup and signout behavior, auth CSS targeting, keyboard focus visibility, small-screen padding and no `!important`.
- [x] GitHub commits on `bracketmotion`: `4c14f5b351bf841eb347e27a28b8851827b70c26` (app navigation), `a7b6bcfcc73bbd69f169e22c5dc713307f03c5b3` (existing CSS).
- [ ] No live browser visual test or TypeScript/Vite build claimed in F2; these are reserved for full F4 regression testing. **No Vercel preview/deployment**, API, database, Supabase function, `main` or Task 18 changes.
- **Next on founder approval:** F3 taller cephalogram viewer and consolidated model progress messages. Preserve uncropped fit of 29 editable landmarks and 16 analyses.

### F3 — Source-complete: taller tracing image and single-button progress

- [x] Enlarged the **existing** `src/styles.css` `.ceph-tracing__viewer` height rule from `clamp(260px, calc(100dvh - 300px), 540px)` to **`clamp(340px, calc(100dvh - 210px), 730px)`**. This gives the radiograph more visible height as available screen height grows. Existing two-column desktop / one-column narrow breakpoints remain intact.
- [x] Kept the previous real-browser clipping fix: `grid-template-rows: minmax(0, 1fr)`, SVG/image `height: 100%; min-height: 0`, `object-fit: contain` and the SVG `preserveAspectRatio="xMidYMid meet"`. **No cropping, stretching, inner scrolling or new image container** intended. On typical 900px-tall screens, the viewer now targets 690px instead of 540px; exact visual rendering must still be confirmed at F4.
- [x] In existing `CephAnalysis.tsx`, the single **Detect landmarks** button now switches its own label through progress stages, and shows **Run again** after an analysis. Removed the separate line below the actions and its dead `.ceph-tracing__progress` CSS rule, rather than hiding it. Added `role="status"` / `aria-live="polite"` to the button's existing text span for accessible live updates.
- [x] Simplified only the three **existing** worker status texts in `cephInference.worker.ts` to **Preparing analysis… → Finding landmarks… → Finishing tracing…**. Initial local image preparation uses **Preparing image…**. No model path, dimensions, session, heatmaps, decoding, worker threading or clinical calculation was changed.
- [x] Preserved all 29 editable points, pointer and keyboard corrections, clinician reapproval requirements, 16 angular measurements, cyan lines, red point markers and yellow point labels; failed inference continues to display its actual error.
- [x] Updated the **existing** `scripts/validate-v1.mjs` to reject regression of larger responsive height, missing inline status, old duplicate progress CSS, altered uncropped SVG fit or missing worker progress labels. No additional test file.
- [x] **23/23 static source checks passed** for viewer bounds, scaling, responsive layouts, button status, three worker stages, UI geometry, color palette, 29 landmarks, 16 angles, edit/approval state and existing guard.
- [x] F3 source commits: `fd581f3501ce6950e10d2d5e254a97592f13365d` (CephAnalysis), `59ec53b3b4c22e1edfda0282064ca1822310461f` (existing inference worker), `979b453a46d2f703f1fb85c9a67180f922637189` (CSS), `c74ea8dfb362b35fff295dce6896135aa14f6782` (release guard).
- [ ] **No new Vercel preview or deployment.** No real browser screenshot, full TypeScript/Vite compile or live model runtime test claimed during F3; those remain for F4. The prior validated clipping behavior is preserved by source constraints but must be rechecked at larger heights. No new classes, inline CSS/JS or `!important`; no backend, `main` or Task 18 edits.
- **Next after founder approval:** F4, reuse existing loading shimmer only where warranted, then final integrated browser tests (including tall/short ceph images) and one final protected Vercel preview.

### F4 — Finished in source and preview: meaningful shimmer, full integration and real browser testing

- [x] Inspected **UIORI** `omariwest/uiori/assets/css/layout/admin-shell.css` to reuse its established shimmer behavior: subtle `linear-gradient(100deg)`, a background size of `200% 100%` and a **1.45-second linear sweep**. Applied the same restrained motion (in BracketMotion's purple-neutral palette) to existing buttons **only while working**, selected by `[aria-busy="true"]`. No new overlay, skeleton cards, loader framework, additional CSS files or layout-shifting elements.
- [x] Updated existing `src/App.tsx`: diagnosis and treatment buttons expose `aria-busy={diagnosisLoading/suggestionsLoading}`. Simplified treatment button text to **Prepare options / Preparing options…**, with one concise static title **Treatment options**. No duplicate loading sentence. Clinician approval gates and photo send-on-request remain unchanged.
- [x] Updated existing `CephAnalysis.tsx` detecting button to expose `aria-busy={busy}`; prior F3's changing status words remain inside the button. Kept the existing global `prefers-reduced-motion` rule, which disables meaningful animation for reduced-motion users. Normal idle buttons remain static.
- [x] **Real accessibility bug discovered and fixed during F4:** a nested `role="status"` on the ceph button's text span prevented the button from exposing **Detect landmarks** as an accessible name. Removed only that nested role and kept `aria-live="polite"`; Chromium `ariaSnapshot()` now returns `button "Detect landmarks"`. Tightened the existing release guard to detect this regression.
- [x] **Local production build from exact commit `3d0e324e84f1bcacf9f2e8b611c259306ddd94bd`: PASS** `npm run validate:v1`, TypeScript, verified 90.5 MB CephViT INT8 model SHA256 and Vite. Existing large-chunk warning is non-fatal and did not prevent build; do not add premature architecture/chunking changes.
- [x] **Actual headless Chromium, synthetic nonpatient records:** initial label blank, smile complaint and neutral unknown histories present; four naturally ordered records cards; five intraoral uploads unlock Diagnosis; diagnosis draft action immediately beside readiness; no navigation to Treatment before approval; logo returns to Clinical Records **without losing the five photographs**; sign-in modal login button **84px** wide versus **430px** modal; shimmer exists in computed styles only on busy AI/ceph controls.
- [x] Manual synthetic diagnosis approval unlocks Treatment Plans; three empty options are initially hidden; no 3D Setup before a complete selected Plan A; manually entered Plan A can be approved and unlocks 3D Setup. Treatment control shimmer styling verified. **No real paid Gemini generation was executed**.
- [x] **Taller cephalogram validated** with a synthetic image 450 × 1200px: rendered SVG **688px inside 688px viewer** at test viewport, not the old 1709px clipping. CSS responsive columns stack under the existing 1100px breakpoint. Zero document horizontal overflow across **320, 390, 768, 1024, 1280, 1440px** and zero page errors in the guest flow.
- [x] **Real local CephViT WASM inference test:** generated **29 editable landmarks** and **16 cephalometric measurements** from the synthetic test radiograph. The invented image yields clinically meaningless numerical angles; do not cite or present them as patient data. Clinician approval disabled re-approval while unchanged, and keyboard adjustment of landmark N properly invalidated approval.
- [x] Latest code commits: `0b0b3871e44404bc6ee7b0e366aae97e7adfc6d6` (AI busy states), `afad464f5bbbce8dcec4db9a74806552715bf9a1` (ceph busy), `8391772a4d21d6f15a297722d527e36bf5acab76` (UIORI-style shimmer), `5705adbfdae06ac519f21c4412b67391238b635f` (guard), `a04d172e6f25a6055c059835ce84bf2f8f2fff35` (button accessible name), `3d0e324e84f1bcacf9f2e8b611c259306ddd94bd` (updated validator).
- [x] **One final Vercel deployment:** project `bracketmotion-preview`, deployment `dpl_7Vv1Ry9ifJdabn8dFsFh8wSP9xaG` **READY**, exact tested commit `3d0e324e84f1bcacf9f2e8b611c259306ddd94bd`. Stable protected branch URL: https://bracketmotion-preview-git-bracketmotion-amarsaaliomer-6121.vercel.app/app ; direct deployment: https://bracketmotion-preview-m6j8a0jbi-amarsaaliomer-6121.vercel.app/app .
- [ ] **Requires signed-in founder test:** real five-photo Gemini diagnosis and distinct drafted treatment options after approval, including clinical usefulness, timing, and error-free Edge v5 response. This **cannot be counted as passed** from synthetic guest-browser checks; those never called the paid Gemini backend. Do not disable authentication or claim this resolves the previous 504 without such a result.
- [ ] **Founder visual acceptance** of final preview pending, including loading effects and cephalometric fit. Task 18 remains the separate last stage, not part of F4. No change to DentAIstudy `main`, DentAIstudy `ai-generate`, Supabase schema, OAuth config or the BracketMotion Edge v5 function.

## New clinical-test correction round — 28 November 2026

Founder tested a signed-in real case **Sumbillo** and reported that **Prepare diagnosis failed twice**. Screenshots confirm the five-photo readiness banner and actual busy state, followed by “Diagnosis could not be prepared. Please try again.” Other requested repairs: content shimmer during drafting; remove internal V1 scope control; remove redundant cephalometric categorical findings; move empty Measurements heading upward; require both approved diagnosis and reviewed ceph measurements before Treatment Plans; restore approved black transparent favicon and desktop install icons. Work in small founder-approved tasks and update a historical master version each time. Never alter DentAIstudy `main`, create parallel Gemini agents, append competing CSS overrides, hide unwanted HTML with CSS, or deploy Vercel until N5.

| Task | Focus | Status |
| --- | --- | --- |
| **N1** | Diagnose live AI failure and correct the existing authenticated BracketMotion Gemini Edge function | **Edge v6 ACTIVE — founder approved; successful signed-in AI generation still unverified and requires founder preview test** |
| **N2** | Keep Continue to Treatment Plans disabled until **both** draft diagnosis and cephalometric measurements are clinician-approved; preserve edit invalidation | **DONE — founder approved; browser QA still planned in N5** |
| **N3** | Remove V1 scope screen and unnecessary cephalometric categorical Clinical findings; align Measurements; shimmer the existing Clinical diagnosis, Occlusion, Oral + periodontal, Facial + soft tissue headings only while AI works | **DONE — founder approved; browser QA N5** |
| **N4** | Verify approved black transparent favicon and installed-app icons; refresh icon cache references without modifying artwork | **DONE — founder approved; browser verified favicon/manifest URL references and source verified black assets; OS-level installed shortcut not retested** |
| **N5** | Build and real Chromium desktop/mobile integration, 29-point CephViT, manual treatment approval and final Vercel preview; signed-in live Gemini test where possible | **TECHNICAL QA PASS / PREVIEW READY; founder sign-off pending; real signed-in Gemini diagnosis and suggestions NOT TESTED** |

### N1 — Backend timeout and model configuration repair

- [x] Supabase `function_edge_logs` verified a signed-in `bracketmotion-clinical-reasoning` POST returned **HTTP 504 after 160,260 ms** at **2026-11-28 09:00:46 UTC**. There was no matching application error log before timeout; the exact blocked await could not be conclusively isolated from logs. User screenshots independently demonstrate the same visible client error. Do **not** assume images were invalid or authentication was rejected.
- [x] Reviewed BracketMotion's live **v5** source and the existing DentAIstudy `supabase/functions/ai-generate/index.ts`. Matched its configured primary `gemini-3.5-flash-lite` and fallback `gemini-2.5-flash-lite`; corrected Gemini 3 vs 2.5 thinking configuration (`thinkingLevel: low` vs `thinkingBudget: 0`). This avoids sending a Gemini 3 setting to Gemini 2.5.
- [x] Updated only the existing dedicated `bracketmotion-site/supabase/functions/bracketmotion-clinical-reasoning/index.ts`: a 12-second absolute Promise-race deadline for the existing Supabase user-context lookup, then **36 seconds primary** and **26 seconds fallback** maximum via independent deadlines plus `AbortSignal.timeout`. Primary/fallback remain in the same single clinical function; no additional AI agent, database or infrastructure. Total bounded application awaits are within the previous 160-second edge gateway limit, even if abort alone does not resolve the upstream request.
- [x] Logged only the requested mode and a bounded provider error label for troubleshooting; never the photographs, names, clinical histories or prompt body.
- [x] Preserved `auth: "user"`, user claims checks, required photo/approval gates, the existing structured response fields, five labeled Gemini inline image parts, and stage-reasoning modes. Function deployment's existing `verify_jwt: false` is still paired with explicit in-function user authentication, not anonymous inference.
- [x] **12/12 source/security checks passed** before deploying. BracketMotion function **v6 ACTIVE** and live source equals GitHub commit `bf417688fe47b8c102afdc1f18626e9ad00c9178`. DentAIstudy `ai-generate` and GitHub `main` were not modified.
- [ ] **No signed-in Gemini output test yet.** This repair is only proven source-correct and deployed; a complete diagnosis has **not** been observed. A later authenticated clinical test should record actual function status, error label and response timing. Do not claim this issue is fixed from static checks alone.
- [ ] Founder approval pending. No Vercel deployment for N1.

### N2 — Source-implemented: combined diagnosis and cephalometric approval gate

- [x] Added **one existing-state derived gate** in `src/App.tsx`: `cephVerified = Boolean(photos.ceph && cephTrace?.approved && cephAngles(cephTrace.points))`, then `canOpenTreatment = planningReady && diagnosis.approved && cephVerified`. This requires all five mandatory intraoral photographs, in-scope case, clinician-approved diagnosis, a matching uploaded cephalogram and a complete clinician-approved 29-landmark trace producing measurements. No new state store, UI section or clinical assessment is created.
- [x] Wired the **existing** Diagnosis **Continue to Treatment Plans** button, right-side inspector button and top-tab navigation to the same gate. Attempting to open Plan/3D/Mechanics prematurely returns to Diagnosis. The Treatment Plans view, manual plan approval and **AI treatment suggestion request** also check the gate, preventing bypass through existing callbacks. The **Prepare diagnosis** button is unchanged and still needs only five intraoral photographs: clinicians can draft diagnosis before cephalometric review.
- [x] Fixed a conflict in the original flow: confirming **Approve measurements** previously revoked an already-approved diagnosis. First approval now retains diagnosis approval; the plan unlocks immediately after *both* approvals. The first cephalogram upload likewise does not revoke the preceding dental diagnosis. A replacement cephalogram does revoke clinical approval and plan approvals, as before.
- [x] If an **already-verified landmark is moved**, existing correction code sets `approved: false`; the parent revokes diagnosis, plan and setup approval and clears the old selected treatment strategy while **preserving editable diagnosis and treatment-option text**. After reviewing/reapproving the altered trace and diagnosis, the plan can reopen. **Rerunning detection** on previously approved cephalometry now revokes verification **immediately** at request start rather than allowing stale plan access during analysis.
- [x] Updated the **existing** `scripts/validate-v1.mjs` to assert the unified plan gate at each navigation/AI/approval entry and protect both first-approval behavior and correction/re-run invalidation. No new test framework.
- [x] **24/24 targeted static cross-source checks passed:** five-photo status, uploaded ceph, real ceph angles, three navigation paths, treatment generation, manual approval, 29-point editing, rerun invalidation, first upload/approval behavior, validator and preserved dedicated authenticated AI v6 source.
- [x] Source commits on `bracketmotion`: `c035aa25c2f420bd12e851edc8a304f08c4a387a` (unified UI gate); `cf5c10a1303ce0d972ac38957a508b99db4aa565` (existing guard); `bcb29161b7b87de16d4faf763b00cc725319c8ce` (rerun invalidation); `16e71b43776bce4dc98004e34f4cdc6dd3c10445` (guard for reruns).
- [ ] Full TypeScript/Vite build, live signed-in AI output, and Chromium browser checks **not run for N2**; they remain assigned to final **N5**. No Vercel preview or deployment, Supabase update, new CSS/JS files or `main` changes in N2.
- **Next after founder approval:** N3 remove obsolete V1 scope / redundant categorical ceph fields, align Measurements and implement only meaningful in-place shimmer while drafting.

### N3 — Implemented in source: simplify Diagnosis/ceph and animate only live draft headings

- [x] Removed the **actual** clinician-facing **V1 scope screen** section and its unsupported-treatment/unsupported-mechanics select options from `src/App.tsx`, the now-unused `onScopeIssue` prop/callback, obsolete option list and `.scope-select/.scope-warning` CSS. No hiding behind CSS, duplicate UI or replacement checkbox. Previously stored `scope_issue` values **remain respected** by the existing `planningReady` logic; existing saved-case restrictions are not silently cleared. Readiness and blocked-case copy no longer exposes technical “V1 scope” terminology. The old manual exclusion picker no longer exists on new cases; do not claim unchanged new-case scope filtering.
- [x] Removed the unnecessary **Clinical findings** cephalometry subform and its five extra manual fields from the `CephAnalysis` child slot. Deleted that unused `children/ReactNode` API and corresponding `.ceph-tracing__clinical-fields` CSS; kept the original 29-point editable tracing and 16 calculated measurements untouched.
- [x] Normalized the empty **Measurements / Available after landmark detection** block into the same `section > h3` structure as the populated Skeletal / Dental / Soft tissue analyses, aligning its top with the tracing column and eliminating uneven text styling. Numeric result groups and existing ceph approval button remain.
- [x] The AI payload no longer includes now-hidden, uneditable categorical cephalometric fields; the existing `cephalometric` payload continues to send **clinician-verified numeric measurements** after tracing approval. The old categorical values may remain in legacy saved records, but they are not silently presented as fresh cephalometric assessments.
- [x] Added `aria-busy={diagnosisLoading}` to the **four existing** Diagnosis cards: **Clinical diagnosis**, **Occlusion**, **Oral + periodontal** and **Facial + soft tissue**. One targeted rule beside the **existing** heading CSS applies a restrained text-only gradient using the **same `clinical-action-shimmer` keyframes already introduced from UIORI**. It stops automatically when AI ends and retains the existing reduced-motion rule. No skeleton panels, new CSS file, class proliferation, shifting placeholders or animation of idle cards.
- [x] Replaced the obsolete lazy-ceph fallback class, whose stylesheet was already removed, with plain `role="status"` text in its original Suspense block.
- [x] Updated `scripts/validate-v1.mjs` in place: it now checks the real Diagnosis facial/ceph section order, forbids deleted UI and dead CSS, requires all four live heading-busy attributes, reused shimmer and reduced-motion style, and protects semantic Measurements/verified numeric cephalometry. Deleted the old validator requirement for removed manual exclusion options rather than leaving a broken test.
- [x] **29/29 targeted static cross-file checks passed**: four loading headings, no scope/ceph duplicate UI or CSS, ceph section/result alignment, full 29-point/16-measurement data path, approval and N2 gating, saved-case restrictions, accessible loading, model v6 source untouched and no `!important`.
- [x] Source commits on `bracketmotion`: `68f95b1df43130df8803591ea2b8f251fe10bc57` (UI deletion and four heading busy states); `255079085cc71f689253fee7230ebe29fd3bfba6` (ceph alignment/unused children); `e2c84b20a7cedb99e73e1ab2efaa46ce87bf46c8` (clean CSS and text shimmer); `c916fec7289f97c538a0255f8913cda2d697f87d` (verified-only ceph AI payload); `b4d85154857f50854be95981f73f778726c84373`, `d3ea26d1a8c31d0afc88602f9af02a475d903d75` (release validator and variable naming).
- [ ] **Full TypeScript/Vite build, real-browser layout/animation/ceph tests and paid signed-in Gemini outputs were NOT run in N3.** They remain in N5. No Vercel preview or backend deployment, no GitHub `main` edits. Founder acceptance pending.
- **Next on founder approval: N4** identify and restore the previously approved **black transparent favicon and install-icon assets** from existing project files; do not invent substitute artwork.

### N4 — Source-complete: approved black icon provenance and browser/PWA refresh

- [x] Inspected the **actual existing** final kit in `bracketmotion-site/assets/BracketMotion-Icon-Kit/black/`, both `public` icons and all `index.html` / `manifest.webmanifest` / `sw.js` references. The black artwork was **already correctly published in source**, not missing or replaced. Git blob SHA confirms all eight served files match the approved originals (ICO, SVG, 16/32/48 favicons, 180/192/512 app icons). The SVG contains the black `#000000` mark and no painted background; verified 32/192/512 PNGs use the RGBA PNG format. No new generated/reconstructed icons were needed.
- [x] The older icon seen in the browser therefore was **not explained by an incorrect icon asset committed in the repository**; browser/PWA caching is plausible but not proven as the only cause. Avoid claiming that asset content was repaired when it was already correct.
- [x] Updated **existing** `index.html` favicon, SVG, 16/32 PNG, Apple touch icon and manifest references to a consistent versioned URL: `?v=black-20261128`. Preserved the same icon filenames, dark artwork, markup links, responsive layout and the original text-only workspace wordmark.
- [x] Versioned **existing** `manifest.webmanifest` black transparent 192/512 PNG and SVG icon URLs. Preserved `id: /app`, `start_url: /app`, scope, standalone display mode and icon `purpose: any`. No white/maskable-background art or duplicate app identity introduced.
- [x] Bumped only **existing** service-worker cache name from `bracketmotion-shell-v3` to `bracketmotion-shell-v4` and updated its existing nine precached manifest/icon paths to the same version. Network-first navigation, offline app shell, cache cleanup and no caching of Supabase patient API responses remain unchanged. The update will take effect only after deployment and service-worker refresh; **already installed OS shortcuts may need reinstalling for their cached pinned image to change**.
- [x] Extended the **existing** `scripts/validate-v1.mjs` guard to compare every one of the 8 served icon binaries byte-for-byte with the approved black kit using `Buffer.equals`, verify all versioned HTML and PWA links, and reject old service-worker cache names. Also corrected one stale `exclusions.length` message left behind by N3's UI deletion, which otherwise would have caused the release validator to throw when it reached its final log statement.
- [x] **17/17 targeted cross-source checks passed**, confirming all versioned links, unchanged PWA identity, black SVG matches approved source, no accidental changes to app-shell caching, and source validator coverage. Black PNGs 192/512 and 32 favicon were directly inspected for RGBA encoding; ICO has three embedded images.
- [x] Commits on `bracketmotion`: `f3cb62f38891eee63be43a61ebd56e4330bc320b` (HTML URL refresh), `795f93d6ff4ca5ef8825f830dcb86df39593b234` (manifest), `c62f320a463377649a05515b52b1eefbf33db119` (service worker), `d8143ecb5c03b88ea4d757a716e89b37753f21f4` (existing validator).
- [ ] **Not deployed or browser-tested in N4**, as requested. A release check in **N5** must verify the loaded favicon and manifest icon URLs, full Chromium/installed-app behavior and that the validator truly executes. Previously pinned Windows/macOS shortcuts may require removal/reinstallation; a versioned browser icon URL cannot guarantee OS-level pinned icon replacement.
- **Next after founder approval:** N5 integrated build, live clinician workflow / cef tracing and successful authenticated Gemini diagnosis and treatment outputs where possible, then one final protected Vercel preview. Do not start Task 18 until founder accepts the result.

### N5 — Integrated regression QA and final protected Vercel preview

- [x] Checked out `bracketmotion` at source commit `ba54f0bb6aaec4528ee20bd913ba0d6a09b748d0` (v82) in an isolated Vercel testing sandbox. The project has **no package-lock.json**, so `npm ci` is unsupported; used the project's existing `npm install` workflow without committing a generated lockfile.
- [x] **Caught a real stale N3 validator assertion**: the representative Class II profile still required the removed `"Proclined"` manual dropdown. Updated the original `scripts/validate-v1.mjs` assertion to use the existing `overjet` input instead; commit `e64e672ab93b964eee7e22e24f07595faca5d585`. No UI/backend/CSS changes or duplicate test blocks.
- [x] Rebuilt **exact final source commit**. `npm run validate:v1` passed (six representative families, nine record inputs, double-approval gate and exact black icon binaries); `npx tsc -b` passed; `npm run build` passed including CephViT fetch/integrity step and Vite. Vite's large-chunk warning is informational; did not implement unsolicited architecture or bundling changes.
- [x] **Real Chromium in isolated sandbox, synthetic nonpatient test data:** all five intraoral photos unlock Diagnosis, which initially blocks top tab, main button and right-sidebar entry to Treatment. Manually approving a synthetic diagnosis **does not** unlock Treatment without cephalometry. The Diagnosis draft action is directly under the readiness status.
- [x] Confirmed N3 removal: V1 scope selector and duplicate ceph categorical Clinical findings absent; the four requested existing headings (**Clinical diagnosis**, **Occlusion**, **Oral + periodontal**, **Facial + soft tissue**) expose the existing shimmer animation when their `aria-busy` state is true. This was checked using computed animation styles; a live signed-in AI loading cycle was **not** observed. The Measurements placeholder and 3 real results groups remain.
- [x] **Real local CephViT inference**, using synthetic nonclinical image: 29 editable landmarks detected and **16** calculated measurements visible. Ceph image/viewer maintained exact bounded height with no clipping. Verifying measurements **preserves approved diagnosis** and unlocks Treatment; moving landmark N invalidates approval, closing Treatment; doctor must reapprove both. Rerunning landmark detection also closes Treatment immediately, before inference completes. Reapproving after rerun restores the permitted flow.
- [x] Continued end-to-end **manual treatment**: Treatment Plans opened only after both approvals; empty autogenerated options remain hidden; manually entering and selecting a synthetic Plan A, approving the clinical plan, and opening **3D Setup** passed. This does **not** establish that Gemini can generate treatment alternatives.
- [x] Responsive headless browser measured **0 document-level horizontal overflow** at 1440, 1280, 1024, 768, 390 and 320 pixels. Synthetic image and trace SVG stayed within the resized viewer at all six widths. No page-level JavaScript errors in tested guest flow.
- [x] Browser verified versioned favicon links (`favicon.ico`, black SVG, 32 and 16px) and versioned manifest with the black transparent 192/512/SVG icon references; existing N4 validation checks all **eight** actual icon files against approved kit. The browser screenshot of an OS-installed Windows/macOS shortcut and its pinned icon was **not** available; do not claim the installed OS icon was visually confirmed.
- [x] **One final explicitly requested preview deployment:** Vercel team `team_7vPGis1jU8txPcn93djD43bE`, project `bracketmotion-preview`, `dpl_9NfgM5g8tWaMcKJJjYrm9822iKeJ` **READY**, exact source `e64e672ab93b964eee7e22e24f07595faca5d585`. Stable protected branch preview: https://bracketmotion-preview-git-bracketmotion-amarsaaliomer-6121.vercel.app/app . Exact deployment: https://bracketmotion-preview-iipv65205-amarsaaliomer-6121.vercel.app/app . Build logs show release validator and full Vite output passed.
- [ ] **Real logged-in diagnosis and treatment options remain unverified.** The connected sandbox did not have the founder's authenticated browser session, nor should credentials be retrieved or copied. Supabase dedicated Edge function remains **v6 ACTIVE**; its improved timeout/model configuration was independently deployed during N1, but no successful real five-photo Gemini response was observed. The prior HTTP 504 cannot be marked fixed until the founder tests **Prepare diagnosis** and **Prepare options** from the protected preview and receives a genuine response. If it fails, use the resulting timestamp/status and function logs for a targeted correction rather than further unrelated UI work.
- [ ] Founder visual/clinical acceptance of N5 preview pending. **Task 18 stays deferred and last.** No change to DentAIstudy production `main`, `ai-generate`, Supabase schema or pricing/auth boundaries. No unnecessary infrastructure or duplicated CSS rules.

### N5 follow-up — One-line authenticated claim identity repair and new preview (29 November 2026)

- [x] Founder supplied repeated screenshot of **Prepare diagnosis** returning an immediate generic error despite an apparently signed-in user. Supabase Edge logs of the previous test showed POST **401**, around two seconds after OPTIONS 204. The request log reported the authenticated role and user JWT, so missing-header theories were not accepted without evidence.
- [x] Compared independent agent conclusions with the **actual existing Edge source** and Supabase's documented `@supabase/server` context: `userClaims.id` identifies the authenticated user; the raw JWT's `sub` belongs under `jwtClaims.sub`. The function incorrectly required `auth?.userClaims?.sub` and could return 401 even with valid user claims.
- [x] **Only one line** changed in `bracketmotion-site/supabase/functions/bracketmotion-clinical-reasoning/index.ts`: `if (authError || !auth?.userClaims?.sub) {` → `if (authError || !auth?.userClaims?.id) {`. GitHub commit `7125d0ef1ee1f469bcba3ef7b8a1d0ba6aad07fd` on the isolated `bracketmotion` branch.
- [x] Predeploy verified the previous **v6** source matched the changed source after that **one** substitution (no other diff), all existing `auth: "user"` checks, Gemini primary/fallback, structured responses and timeouts intact. Deployed only the dedicated BracketMotion Supabase Edge Function, **v7 ACTIVE**. Postdeploy verified its full source is **identical to GitHub**, `verify_jwt: false` remains unchanged, and in-function user auth remains enforced.
- [x] Founder explicitly requested a fresh Vercel link. Created **one** preview from exactly `7125d0ef1ee1f469bcba3ef7b8a1d0ba6aad07fd`, deployment `dpl_HscH8ow5TerkANSjJ4JXmLLAF9Tw` **READY**. Exact new preview: https://bracketmotion-preview-ogd21wvo4-amarsaaliomer-6121.vercel.app/app . The Vercel build passed the existing release validator, CephViT ONNX SHA256 integrity, TypeScript/Vite build and output upload (nonblocking existing chunk-size warning). Stable branch alias: https://bracketmotion-preview-git-bracketmotion-amarsaaliomer-6121.vercel.app/app .
- [ ] **Critical remaining founder acceptance:** The defect in the auth guard is corrected and the function is live, **but a successful authenticated diagnosis has NOT yet been observed from the founder's browser**. Test one case via **Prepare diagnosis** using the fresh preview, then after approving diagnosis and verified ceph, **Prepare options**. If it fails, inspect the actual POST status, the structured error response and `BRACKETMOTION_AI_START`/fallback logs before changing any other code. Do not assume Gemini now works or create more agents, auth plumbing, or unrelated frontend fixes.
- [ ] No direct authenticated browser token was available to test user-specific inference; no simulated identity, copied login token or patient records were used. No separate Vercel architecture or CSS changes. GitHub `main` untouched, `DentAIstudy ai-generate` untouched, no database schema or OAuth changes. Task 18 remains last pending founder acceptance.

### Diagnostic follow-up after v7 still timed out — Edge v8, no UI changes (29 November 2026)

- [x] Rechecked **live source v7** against GitHub; both matched before editing. Known founder test: Supabase `bracketmotion-clinical-reasoning` POST returned **504 after 160,067 ms** on **28 Nov 2026, 16:13:39 UTC**, request ID `01a222ec-9452-7186-aa42-64af8118429b`; earlier error had been a fast 401 before the corrected `userClaims.id` guard. The 504 had a body `Content-Length` of **328,893 bytes**. These observations do **not** identify the stalled stage.
- [x] Consulted independent backend-agent analysis. Chose **minimal five-line instrumentation**, not an invasive TransformStream/heartbeat/restructured handler. Inserted exactly five non-sensitive `console.info` markers in the **existing** `bracketmotion-site/supabase/functions/bracketmotion-clinical-reasoning/index.ts`: `BM_STAGE handler_entry` at the top of `Deno.serve` (covers OPTIONS/GET/POST), `BM_STAGE auth_start` before `createSupabaseContext`, `BM_STAGE auth_ok` after successful user-identity gate, `BM_STAGE body_start` before the original `await req.text()`, `BM_STAGE body_done` immediately afterwards.
- [x] Validated diff mechanically: **removing those exact five log lines restores the entire previous deployed v7 source byte-for-byte**. No changed authentication, CORS, request reading, Gemini models, deadlines, response shape, frontend, CSS, schema or unrelated function. Logs contain **no credentials, patient information or image data**.
- [x] Source commit `18f23afa3d8b4bb342e3f5883cc25edbaf20ba56` on `bracketmotion`; dedicated Supabase `bracketmotion-clinical-reasoning` deployed as **v8 ACTIVE**. Postdeploy live source **matches GitHub exactly**, contains exactly five stage markers and preserves `verify_jwt: false` paired with required in-function `auth: "user"`.
- [ ] **No authenticated request has yet been executed against diagnostic v8**. Existing protected Vercel preview is still valid (frontend unchanged): https://bracketmotion-preview-ogd21wvo4-amarsaaliomer-6121.vercel.app/app . We deliberately did **not** redeploy Vercel. Do not claim that v8 resolves the 504: it records where a future invocation gets to.
- [ ] After the founder makes **one** signed-in `Prepare diagnosis` attempt, inspect its POST timestamp/status and matching `function_logs` (plus OPTIONS as logging control). Read the last recorded `BM_STAGE`: no POST entry = routing/log visibility; `auth_start` without `auth_ok` = auth context; `body_start` without `body_done` = body read; `body_done` without existing `BRACKETMOTION_AI_START` = parsing/gates or execution path; `BRACKETMOTION_AI_START` = Gemini/timeouts/runtime. Absence of custom logs **alone** is not proof that code never ran; compare with invocation metadata and custom OPTIONS logs.
- [ ] When the actual cause is identified, make only the smallest justified correction, remove temporary diagnostic logs afterwards and update the next historical master. Keep Task 18 last; no main-branch edits.

### Diagnostic follow-up — isolate HTTP 401 rejection details, Edge v9 (29 November 2026)

- [x] Real founder-signed-in attempt on dedicated **v8** produced POST **HTTP 401** after **2,687 ms**, 2026-11-28 16:40:46 UTC; request ID `01a22307-ce15-7dfa-8af4-0a66398d8d59`. Supabase function logs for the same request show exactly `BM_STAGE handler_entry`, then `BM_STAGE auth_start`. No `auth_ok`, `body_start`, `body_done` or `BRACKETMOTION_AI_START` were recorded. The immediate failure is thus **at the function's existing authentication check**, not during photo upload or Gemini for that invocation. Earlier v7 504 remains a distinct unresolved observation; don't infer its cause from this 401.
- [x] Confirmed current source returns `AUTH_REQUIRED` on `authError || !auth?.userClaims?.id`; without an auth error code in the log, neither a rejected JWT nor missing userClaims.id is independently confirmed. No renewed JWT override or bypass.
- [x] Added **one** diagnostic `console.warn("BM_AUTH_REJECT", { code: authError?.code ?? null, status: authError?.status ?? null, hasUserId: Boolean(auth?.userClaims?.id) })` inside that existing 401 branch; **no token, email, photograph, patient name, request body or secret** is included. Old `BM_STAGE` logs remain.
- [x] Verified mechanically that deleting this single new diagnostic log block reproduces the full previously deployed v8 source byte-for-byte; all auth gates, Gemini settings, time limits and CORS unchanged. Commit `56a1fb72c69894703c7c1c9ad1d3824623541fe6` on `bracketmotion`.
- [x] Deployed **only** dedicated Supabase `bracketmotion-clinical-reasoning` Edge Function **v9 ACTIVE**; postdeploy source **exactly matches GitHub**; previous `verify_jwt: false` with mandatory internal `auth: "user"` unchanged.
- [ ] **One test pending:** Use the existing Vercel preview https://bracketmotion-preview-ogd21wvo4-amarsaaliomer-6121.vercel.app/app and click **Prepare diagnosis** once while signed in. Then query matching Supabase POST and function logs for `BM_AUTH_REJECT` to distinguish `authError.code/status` from missing `userClaims.id`. Only after this evidence should any authentication logic change. **No Vercel deployment is required** for an Edge-only logging change.
- [ ] After the cause is established, remove temporary diagnostic logs in the eventual approved cleanup; do not mark Gemini diagnosis or treatment generation as successful yet. GitHub `main`, DentAIstudy `ai-generate`, models, frontend and clinical approval flow untouched. Task 18 still last.

## Task 11 — historical migration preparation; deferred at founder request
- Existing DentAIstudy Supabase project: `hlvkbqpesiqjxbastxux`. BracketMotion case table contained **zero** rows on 25 Nov 2026. Keep this shared backend fully operational now; no auth, data, storage or AI migration.
- Source-only SQL: [independent Supabase bootstrap](bracketmotion-site/supabase/migrations/20261125_bracketmotion_independent_backend.sql). **Not applied** to either project; requires a newly created project.
- Source-only Edge Function: [bracketmotion-clinical-reasoning](bracketmotion-site/supabase/functions/bracketmotion-clinical-reasoning/index.ts), copied from currently active v3. It expects its own `GEMINI_API_KEY` secret and verified user auth; do not claim it was deployed to the new backend.
- Future client cutover is limited to the BracketMotion-specific Supabase URL/publishable key in `bracketmotion-site/src/supabase.ts`, the **new** project's redirect settings and signed-in verification. Remove DentAIstudy-specific signup/account labels and metadata **at the source** during cutover. Do not swap before backend exists.
- Auth user IDs do not need to be migrated because there are no BracketMotion users. This is a new product signup, not a DentAIstudy account migration.
- Profile/scan storage remains private; the **five intraoral photographs stay browser-local** during Task 11. No photos to Gemini.
- Founder confirmed there is another project in a separate organization, accounting for the two-Free-project quota. **Do not pursue new project creation now.** No authorization bypass, payment or changes to either live project.
- **Task 11 completion requires:** new project healthy, SQL applied and inspected, Edge Function deployed with secret, auth URL/email flow configured, separate client preview deployed, signed-in patient row and avatar read/write/delete tested without accessing another account, and DentAIstudy unaffected.

## Task 13 — first small subgate (focus-only)

- [x] Reworked existing focus states for clinical record inputs, shared dropdowns, unit fields, diagnosis/plan text areas, plan option inputs, patient search, auth dialog and 3D target values.
- [x] Removed the duplicate `.plan-textarea:focus-visible` outline and overlapping clinical input outline selectors at their source.
- [x] Used restrained 1px low-opacity shadow and subtle visible border-color on focus; no changes to control width, height, margins, padding, breakpoints, layouts or fonts.
- [x] Exact CSS-only commit: `7b1744666ca90530519eeaf7ad976962aa5070c9`; Vercel preview: https://bracketmotion-preview-3tjqrcjy0-amarsaaliomer-6121.vercel.app/app
- [x] Production deployment **READY**. Build logs: V1 guard (6 profiles, 7 records, 34 exclusions) PASS; TypeScript and Vite PASS. Existing large-chunk warning remains nonblocking.
- [ ] Human/browser visual inspection of focused fields on actual devices not independently completed; do not claim screenshot validation.
- [ ] Remaining Task 13 darker neutral 1px actionable borders and tighter/thinner button fit, including public pages, deliberately not mixed into this focus gate.

## Task 13 — border/button subgate, 26 November 2026

- [x] Edited the original `bracketmotion-site/src/styles.css` only, without new files, copied styling systems, appended overrides, `!important`, HTML inline styles or React/JavaScript changes.
- [x] Selectively strengthened existing **1px** neutral borders on patient/diagnosis records, input/select/textarea fields, panels, clinical cards, settings, dialog and primary/secondary actions; preserved intentional purple selected states and colored warnings.
- [x] Reduced common public/clinical action heights and padding: public CTA 48→42px (compact 40→34), quiet app buttons 34→30, primary app buttons 38→34; removed enforced large minimum widths on clinical page/approval actions. Full-width account/inspector actions remain appropriate.
- [x] Updated **existing narrow-screen rules** for label-fitting clinical and public action buttons. No new breakpoint, fixed container width, geometry change, AI change or database change.
- [x] Removed public install-button upward movement on hover; stable hover state remains.
- [x] CSS-only implementation commit: `1b6d2b3d83e7c07d51fe18eb128d3f22fdf3266d`.
- [x] Vercel preview: https://bracketmotion-preview-8igi3y0f7-amarsaaliomer-6121.vercel.app/app — **READY**, correct commit SHA. Build logs confirmed 6/6 V1 profiles, 7 required record groups, 34 exclusions, clinical approval/PWA invariants; TypeScript and Vite production build passed.
- [ ] Independent browser screenshot and interactive QA at 1440, 1280, 1024, 768, 390 and 320px has **not been executed in this gate**; do not assert no overflow from build alone. Founder preview review still pending.
- **Next after approval:** Task 14 split light `bracket` / bold `motion` wordmark and app header account/Patients/Settings alignment; keep design inside current components.

## Task 14 — header, branding and clinician account, 26 November 2026

- [x] Edited the **existing** `bracketmotion-site/src/App.tsx` and `src/styles.css` only. No new components, dependencies, CSS files, cloned styles, backend changes or overrides.
- [x] All three shared wordmark occurrences changed to lowercase light `bracket` + bold **motion**, via the existing wordmark styling: landing/header, footer (including legal pages through the shared layout), clinical app header.
- [x] Moved existing Patients and Settings controls to the right-side topbar actions without changing their handlers, active states or navigation conditions; no Help link.
- [x] Restyled existing account control as subtle capsule with circular 28px saved-avatar/initial and existing clinician name, ellipsis for long names. Signed-out state says Sign in; mobile shows avatar-only, retaining accessible button label.
- [x] Under existing 1180px breakpoint, hide long case title to protect action space; at existing 640px breakpoint, show avatar only and retain compact Patients/Settings buttons. No new breakpoint or fixed-page width.
- [x] Source commit: `30482e1da0b7124bfd0347fa657c57c0c6e6ecfb`; Vercel **READY** preview: https://bracketmotion-preview-fl4zksa14-amarsaaliomer-6121.vercel.app/app
- [x] Production build logs: 6/6 V1 family profile regression, 7 required record groups, 34 exclusions, clinician gates, PWA invariants, TypeScript and Vite completed without errors.
- [x] Isolated **header-only** Chromium layout fixture using matching revised markup/CSS measured browser viewport and bounding boxes at 1440, 1280, 1180, 1024, 768, 640, 390 and 320px with a deliberately long name: no fixture overflow or clipped action row; profile name hidden under 640px.
- [ ] **Live** interactive browser QA at all widths not completed. Preview requires Vercel SSO; do not conflate fixture or build validation with a live authenticated browser test. Avatar save and name persistence also remain signed-in QA work from Task 12.
- [ ] Founder to inspect live preview and approve Task 14 before starting Task 15 workflow ribbon.

## Task 15 — five-step icon-and-label workflow ribbon, 26 November 2026

- [x] Edited existing `bracketmotion-site/src/App.tsx` `clinicalFlow` and existing ribbon render block; added five lightweight outlined SVG icon paths in existing flow data, drawn through the same small reusable SVG in the existing item markup. No icon library, dependencies, new components or external artwork.
- [x] Removed obsolete step-number markup and its original `.app-flow-item__index` CSS; used original `.app-flow-nav`, `.app-flow-item`, `.app-flow-item__copy` and the existing 640px media block for all changes. No appended CSS overrides, `!important` or inline styling.
- [x] Kept the exact five workflow labels and current implementation semantics: Case Presentation → Diagnosis → Treatment Plans → 3D Setup (existing scan workspace, **not yet photo-to-3D**) → Mechanics. Did not claim unbuilt five-photo matching is live.
- [x] Kept `openSection` handlers, `aria-current`, title/tooltips, all clinician approval gates, existing 48px desktop / 42px mobile ribbon grid rows and contextual 3D toolbars/inspector untouched.
- [x] Selected state is subdued lavender, regular actions stay neutral. Five controls use small icon above label inside the fixed ribbon; narrow screens keep its original independent horizontal scrolling rather than forcing page-level overflow.
- [x] Exact frontend commit `28a984819b4e19b129793db11ae98baced975d11`; **READY** preview: https://bracketmotion-preview-ev9i34zmz-amarsaaliomer-6121.vercel.app/app
- [x] Vercel production build PASS: 6/6 representative V1 family profiles, 7 Gate 2 record groups, 34 Gate 4 exclusions, clinician gates/PWA invariants, TypeScript and Vite. No build errors.
- [x] Isolated **Chromium ribbon fixture** tested at 1440, 1280, 1180, 1024, 768, 640, 390 and 320 px. No document horizontal overflow or vertically clipped ribbon items; all five actions reachable with horizontal nav scroll at 390/320. This is not a whole-app browser regression test.
- [ ] Full authenticated live-app browser inspection blocked by Vercel Deployment Protection; do not claim live responsive screenshots or auth testing were performed. Leave protection in place.
- [ ] Founder visual approval of Task 15. **Next task after approval: Task 16** stage density and comprehensive responsive/clinical-gate checks.

## Task 16 — compact workspace and Diagnosis empty-scroll fix, 26 November 2026

- [x] Root cause of the reported Diagnosis bottom blank region traced to the shared `.ui-select-menu`. A closed dropdown previously used `visibility:hidden` but still occupied an **absolutely positioned 230px scrollable box**, extending its ancestor scrollable area. An isolated Chromium reproduction showed roughly **191px of phantom extra scroll** in a representative case.
- [x] Edited the original hidden/open menu rules in `src/styles.css`: closed menus now have zero box height, maximum height, padding, border and shadow. The **same menu** regains its original padding, border, 230px maximum and shadow while open. Did **not** hide a broken container, change placement to fixed, or introduce CSS overrides.
- [x] Edited the existing `src/UiSelect.tsx` opening calculation to account for the restored 12px menu frame and clear the prior inline `max-height` on close. The existing `is-dropup` state, measured available-space direction, focus, keyboard/escape and option selection behavior otherwise remain untouched.
- [x] Closed/open/close **isolated Chromium dropdown fixture** verified at 1440, 1280, 1024, 768, 390 and 320px: dropdowns below the fold opened **up**, near the top opened **down**, no vertical clipping, no document horizontal overflow, and ancestor scrollHeight stayed stable after close. This tests the original component behavior pattern, not a signed-in live app.
- [x] **Reused and moved** the single existing Diagnosis **V1 scope screen** section to the end of the right column, after cephalometric findings. The previous 4-section left / 2-section right imbalance is now 3 / 3, which reduces the visibly unused right-hand area. Scope selection and clinician gating logic untouched. Single-column mobile reading order remains logical.
- [x] Reduced existing shell header height (desktop 58→54px, ribbon 48→46px; mobile header 52→50px); compacted outer form padding, card/gap/header spacing, settings/patients chrome, 3D viewer toolbars and stage/scan margins. Kept existing widths, mobile breakpoints, anatomy canvas rendering, and contextual controls; no CSS added at file bottom.
- [x] Changed only `bracketmotion-site/src/styles.css`, `src/UiSelect.tsx`, and the existing Diagnosis section location in `src/App.tsx`. Commits: `ba1eed629bd1b41e25e045f89be0d659b66efc62` (dropdown and density), `61680c5b3988f8dee73925311e5fb896cb262895` (column rebalance).
- [x] Final Vercel **READY** preview: https://bracketmotion-preview-bkrszgtk0-amarsaaliomer-6121.vercel.app/app for commit `61680c5b3988f8dee73925311e5fb896cb262895`. Build logs: 6/6 V1 representative families, 7 record groups, 34 scope exclusions, clinical gates and PWA invariants PASS; TypeScript/Vite build in 4.36s; no deployment errors.
- [ ] Full **live** app visual/browser QA at all six sizes is not independently verified while the preview remains behind Vercel authentication. The isolated dropdown fixture is not an app-level substitute.
- [ ] Founder to review at the bottom of Diagnosis, open the V1 scope dropdown near the page bottom, and inspect case/3D workspace density.

## Task 16B — interface polish before cephalometry, 26 November 2026

- [x] On the original `.app-flow-nav`, `justify-content: safe center` centers the five actions when they fit, and falls back to start alignment when wider than the available scrollable ribbon so the leftmost action stays reachable on phones. Same routing and clinician approval gates.
- [x] Renamed the visual first-phase title to **Clinical Records**, without changing the `Case` internal label, stored state or clinical flow behavior.
- [x] Removed `/ My patients` and its now-obsolete style directly from existing sources, leaving `Patients` as the single heading.
- [x] Made the Settings **Save Changes** primary button black inside its existing footer style; other purple clinical action semantics unchanged.
- [x] Rebuilt the **existing** React auth-dialog markup and its original, co-located stylesheet section to follow the DentAIstudy login/signup visual language: centered BracketMotion app icon, large title, subtitle, Google G in circular button, email divider, native email/password fields, password visibility, forgot-password affordance, black primary action, policy links and switch action. Preserved BracketMotion blur backdrop and popup (no new auth pages, no new CSS file, no inline CSS).
- [x] Copied DentAIstudy's actual `assets/img/google-icon.svg` into BracketMotion's own `public/icons/google-icon.svg`, used existing `/icons/icon-180.png` for the auth logo. GitHub V1 asset check prohibits a visible `bracketmotion-icon.svg` import into the React app, so the existing PWA icon is used **without weakening the guard**.
- [x] Added Google sign-in via the existing Supabase project's `signInWithOAuth({ provider:"google", options:{redirectTo:"/app" on current origin} })`. Password reset uses DentAIstudy's existing `settings.html` recovery destination while accounts remain shared. Password eye toggle and registration terms use the existing BracketMotion routes.
- [x] Added one reusable `NumberInput.tsx` with thin, opposing chevron SVG stepper buttons using the browser's real `HTMLInputElement.stepUp()/stepDown()` and React `onChange`. Replaced native spinner controls in records/findings and 3D target transformation positions/angles. Kept number inputs, min/step settings, typed and keyboard entry. Relevant CSS lives beside the original number-field rules in `styles.css`; no appended override blocks or `!important`.
- [x] Source commit `05234abf2d22c09f16f401d13cbeeed3422b3902`; release-check correction commit `6c15da80cf9d1e5f99194a769f3d820c087f1db5`.
- [x] Final Vercel preview **READY**: https://bracketmotion-preview-avm2ynvuv-amarsaaliomer-6121.vercel.app/app (exact UI commit `6c15da80cf9d1e5f99194a769f3d820c087f1db5`). Clinical validation PASS: 6/6 family profiles, 7 records, 34 exclusions, clinician approval gates and PWA invariants. TypeScript/Vite production build finished successfully, no errors. Initial attempt failed the preexisting no-visible-favicon-SVG assertion; corrected by using the existing 180px PWA app icon and retested without modifying the validator.
- [ ] **Not claimed:** live authenticated Google callback success, password-reset email delivery, full 320–1440px interactive browser sign-in, or live clinician avatar/patient persistence tests. The app preview is protected by Vercel SSO and a user-authenticated session is needed. The Supabase redirect URL allowlist may require confirmation if Google returns to the wrong origin; don't change shared production auth settings blindly.
- [ ] Founder to review the center alignment, sign-in/sign-up modal, settings Save Changes, Patients heading and numeric steppers. After approval, proceed to Task 17 cephalometric feasibility, keeping independent account deletion gated until independent auth.

## Task 16C — UI corrections requested by founder, 26 November 2026

- [x] Fixed the unit/stepper ordering in existing `src/styles.css`: `.field-with-unit` is the positioned anchor, the existing `NumberInput` uses the unit field as its positioning context, and `mm` or `%` is physically between the numeric value and two far-right arrow buttons. Numeric input state, steps, min/max, keyboard and handlers are **unchanged**. No new numeric component or CSS appended at the end.
- [x] Retained the compact **vertical** authentication popup and its blur backdrop, but edited existing auth CSS directly: 64px circular logo replaced with a 49×42px standalone black transparent SVG; 30px header top padding→17px, Google button 54→43px, form gap 12→8px, input height 42→37px, bottom padding 26→17px; smaller overall form spacing and narrower mobile padding. Controls remain readable. No separate sign-in page.
- [x] The existing `public/icons/bracketmotion-icon.svg` already contains transparent black artwork; used as the background of the **auth dialog only** and removed the black circular badge and white-inverted image. Original file not altered and the release validator's no-icon-in-wordmark guard remains intact.
- [x] Isolated Chromium CSS popup layout fixture tested signup at widths/heights 1440×900, 1209×802 (100%, 125%, 150% zoom approximations), 390×844, 320×640 and 320×568: **no internal popup scrollbar and no horizontal overflow** in these test conditions. This is not a full live-app screenshot.
- [x] Isolated Chromium numeric-unit layout fixture verified unit label is visually before the right-edge steppers with no horizontal page overflow; numeric control still uses native number input.
- [x] Source-only commit `d67ad10e4cff7309f67ae7e00a84dee5a8612a31` changes **only** `bracketmotion-site/src/App.tsx` and `src/styles.css` in-place; no Supabase, authentication logic, patient storage, CSS breakpoints, domain or `main` changes.
- [x] Vercel **READY** preview https://bracketmotion-preview-r6vo6tvhn-amarsaaliomer-6121.vercel.app/app is built from the exact UI commit `d67ad10e4cff7309f67ae7e00a84dee5a8612a31`. Release guard passed 6/6 V1 family profiles, 7 records, 34 exclusions, clinical gates and PWA invariants; Vite/TypeScript production build passed in 4.91s; deployment logs show no errors.
- [ ] Founder actual modal and number-field visual review; separate live Google OAuth callback/password reset and real signed-in persistence tests remain unverified.

## Task 17A — cephalometry model and license feasibility, 26 November 2026

**Decision: select one provisional trial candidate; do not integrate or ship it as a diagnostic AI yet.** The existing `photos.ceph` tab-local lateral-cephalogram upload is the entry. Existing Diagnosis cephalometric-summary fields remain clinician-entered until real inference is demonstrated.

### Lead candidate — CEPHA29 HRNet-W32 ONNX

- Weights/model card: https://huggingface.co/MuhammadNabeelSh/cephalometry-landmarks
- Provided artifacts: `landmarks-cepha29.int8.onnx` **29.7 MB** (static-QDQ INT8), `landmarks-cepha29.onnx` **114 MB** (FP32); input **1×3×768×768**, output **1×29×192×192 heatmaps**. Channel ordering must match the card **exactly**. No downloaded file or checksum verified locally yet.
- License/provenance: model card lists **CC BY 4.0**, training implementation https://github.com/Cestovatels/CephaloHRNet is **MIT**, listed ImageNet backbone `hrnet_w32.ms_in1k` **Apache-2.0**. The underlying Aariz dataset license was independently checked at its **source metadata** https://api.figshare.com/v2/articles/27986417 — **CC BY 4.0**, DOI https://doi.org/10.6084/m9.figshare.27986417.v1.
- Claims (author-reported validation, **not independently reproduced**): mean radial error **1.24 mm**; successful detection within 2 mm **83.1%**, 3 mm **93.7%**, 4 mm **97.2%** on **150 validation images**.
- Model card also says **"Research and education only. Not a medical device; not for diagnosis or treatment."** Its intended-use wording warrants explicit clarification before offering it as a clinical/commercial diagnostic service, notwithstanding CC BY 4.0 metadata. No declaration of full medical-device/clinical clearance.
- Potential architecture: on-demand, lazy-loaded **ONNX Runtime Web/WASM** (https://onnxruntime.ai/docs/tutorials/web/) working **locally in the browser**; avoid new Supabase function, GPU server or radiograph upload. Test operator support, memory, initial load, speed and mobile/desktop behavior *before* adding dependency or 29.7 MB binary to the release. No inference benchmark yet.

### Compared and excluded for this first trial

- **CephTrace v4:** https://github.com/sidwiz/cephtrace-research — published pipeline and self-reported 1.04 mm MRE, but ONNX weights **CC BY-NC-SA 4.0**, ~277 MB, and explicit patent notice. **Do not use these weights in a future commercial service without separate permission.**
- **CephaloHRNet standalone:** MIT source with train/evaluate/predict support, but the repository is mainly a *training framework*; assuming pretrained cephalometric checkpoints are automatically usable/commercially cleared would be an error. No reason to train a new model while the compact licensed candidate can be feasibility-tested.
- Avoid unconstrained Gemini landmark coordinate generation and guessed radiographic findings.

### Next implementation subgates (sequential, no unnecessary infrastructure)

1. **17B — Runtime proof:** acquire/verify the INT8 artifact and provenance; load a permitted nonpatient test radiograph, run inference **in the browser**, compare output heatmaps/29 named coordinates with reference landmarks, correctly map all letterbox/resize transforms back to original image. Record timing/memory on representative machines and actual output errors; reject/defer if inaccurate, slow, or incompatible. Use original published sample data under its terms and attribution.
2. **17C — Interactive measurement layer:** reuse `photos.ceph` **without uploading twice**; add editable landmark overlay on the original lateral film, with clear automatic/manual provenance. First calculations **SNA, SNB, ANB and FMA** from corrected points using deterministic angle geometry (Po–Or Frankfort plane; Go–Me mandibular plane); do not invent uncalibrated linear-mm measurements. Changes recalculate immediately; missing landmarks show missing values, not zeros.
3. **17D — Clinical integration and checks:** clinician reviews, edits and explicitly approves landmarks/measurements; only approved structured results feed the existing Diagnosis draft. Photo/radiograph replacement invalidates prior tracing approval. Test incorrect orientation, unreadable scans, inferred missing points, wide/mobile viewports and clinical status gating. Keep both radiograph and unsaved landmark work browser-local in this development phase.

**Task 17A completion is documentary research only.** No new package, ONNX artifact, X-ray data transfer, UI change, Supabase modification, clinical feature claim or Vercel deployment in this gate. Current build from latest frontend fix remains unchanged.

## Task 17B — actual ONNX model test and rejection decision, 26 November 2026

**Verdict: DO NOT integrate the 29.7 MB INT8 model; DO NOT mark automated cephalometry completed.** The full-precision model is more plausible but must be validated on reference landmark annotations before any clinical-facing integration.

### What was actually executed
- Downloaded both the official Hugging Face ONNX binaries into a temporary test environment; **not uploaded to or committed into BracketMotion**. INT8: **29,745,715 bytes** SHA256 `f7f1db9cc2de37c0fa94dab431d7d3446d1d8ffc62fa92e6610c2380af83080d`. FP32: **114 MB** SHA256 `cacd38201ada69fa7d3ea2566cb63b315302f35e3c66fb483a6eed32c88f14c5`.
- Used **onnxruntime-web 1.31.1**, WebAssembly CPU execution provider, 2 vCPU / 4 GB RAM cloud sandbox. Both artifacts successfully loaded and produced exactly **29×192×192** float heatmaps for **1×3×768×768** float32 inputs. This was ONNX Runtime Web **under Node.js WASM**; not interactive browser UI and not a true mobile-device test.
- Preprocessing duplicated the CephaloHRNet published inference path: resize the original RGB radiograph to **768×768** (bilinear, stretch), RGB pixels normalized `(pixel/255 - [0.485,0.456,0.406])/[0.229,0.224,0.225]`, CHW tensor. For each of 29 channels, choose maximum heatmap position and map the coordinate back to original image width/height.
- Public test image 1: `alexcorvi/cephalometric/sample.png`, **1398×1702**, not an Aariz annotated test-set case. Public test image 2: `thomaspenny/Lateral-Cephalogram-App/Example  lat ceph image.png`, **1154×978**. No patient data transferred outside the local user-provided files; specifically **Ojimba was not uploaded to the cloud test sandbox or processed by this model**.

| Public image | Quantized INT8 | FP32 full precision | Finding |
| --- | --- | --- | --- |
| Image 1 | SNA **74.67°**, SNB **78.97°**, ANB **−4.30°** | SNA **81.37°**, SNB **79.89°**, ANB **+1.48°** | Same source produces a **5.78° ANB difference**, enough to alter skeletal classification |
| Image 2 | SNA **74.77°**, SNB **73.72°** | SNA **78.83°**, SNB **77.40°** | Several angles differ by 3–4° |
| Image 2 Orbitale | `Or` at **y=823**, peak **0.071**, well beneath expected orbit | `Or` at **y=390**, peak **0.425** | **433 px** vertical disagreement; the INT8 finding is anatomically implausible |
| Approximate FMA from predicted FH and mandibular plane, image 2 | **20.56°** | **29.56°** | **9.0°** difference; do not use either for clinical interpretation without correction |

- Sample inference timings (after input preprocessing, not including network download): **INT8 ~4.6–5.0 s**, **FP32 ~7.7–7.8 s** on the 2-vCPU test environment; load ~0.7–1.1 s. FP32 requires a **114 MB download** plus browser memory and compute; production mobile responsiveness/load not verified.
- **Interpretation:** performance claims reported on the model card (1.24 mm mean error, 83.1% within 2 mm) were **not replicated**: these public images do not carry verified 29-point ground truth. The tests prove the smaller release has unsafe internal divergences, not that the larger release is clinically accurate. Numeric heatmap peaks are **not calibrated confidence probabilities**.
- **License:** author lists CC BY 4.0 weights, but also labels intended use **research and education only / not for diagnosis or treatment**. Attribution and a two-word results note **“Verify landmarks.”** cannot establish clinical suitability or provide legal immunity. Do not assume this research model is an independently validated clinical product.

### Decision and direct handoff
**No feature code, additional services, AI calls, Gemini prompt, backend, patient upload path or release dependency was changed for Task 17B.** Do not integrate INT8 or label cephalometry done. If pursuing FP32, the single acceptance gate is a **browser-local** test using Ojimba's original cephalogram with independent orthodontist-annotated coordinate reference, and a review of which discrepancies are landmark error versus the user's different cephalometric analyses. The current screenshots contain manually interpreted summary tables, **not a full machine-readable 29-landmark ground truth**, and SNA differs between reference tables. After actual accuracy/clinical-purpose validation, either ship the **complete** clinician-correctable, clinician-approved, deterministic-angle workflow once or omit automatic tracing; no misleading intermediate release.

Files and provenance: https://huggingface.co/MuhammadNabeelSh/cephalometry-landmarks ; https://github.com/Cestovatels/CephaloHRNet ; public sample sources above. No external patient dataset copied into GitHub. The sandbox test session was stopped after use.

## Task 17C — second-round model search and candidate selection, 26 November 2026

**Selected for the next isolated feasibility test: NIH/NLM CephViT (do not integrate yet).**

- Model and code: https://huggingface.co/nlm-dir/CephViT ; original paper https://arxiv.org/abs/2608.16535 (ODIN 2026 MICCAI satellite event). Authors Benjamin Hou, Konstantinia Almpani, Janice S. Lee, Zhiyong Lu; NLM/NIDCR US NIH research groups.
- **29 landmark heatmaps** on the Aariz public dataset; published held-out test results **1.28 ± 1.42 mm MRE**, **82.1% SDR@2 mm**, **92.0% SDR@3 mm**. Source: original paper Results §3.1, not arbitrary model-card marketing figures. **Reported results are not reproduced locally by BracketMotion**, and the prior model's 1.24 mm figure is not a valid direct superiority comparison without identical benchmark protocol.
- Hugging Face repository distributes Python/PyTorch/Gradio inference code, landmark heatmap decoding (DARK), and an **encrypted pretrained `best.pt.enc` checkpoint**. Its model card **publishes the decryption key**. Source explicitly exposes `args["num_landmarks"]`, and app includes a temporary hard-coded list of 29 labels; do **not** trust label order blindly—verify checkpoint metadata and map to full documented anatomy.
- Model card declares **OpenMDW 1.1**. Official FAQ https://openmdw.ai/faq/ identifies it as a permissive model-materials license with commercial use and modification rights without field-of-use restrictions, conditional on retaining its license and copyright/origin notices when redistributing. Third-party data/dependency provenance and model release must still be respected; this is not clinical-device authorization.
- The **original 29.7 MB CEPHA29 INT8** is still REJECTED from Task 17B; the 114 MB CEPHA29 FP32 works technically but remains unvalidated.
- Alternatives screened: cwlachap/HRNet https://huggingface.co/cwlachap/hrnet-cephalometric-landmark-detection has MIT weights but **347 MB** PyTorch checkpoint and weaker independent research evidence; CEPHMark-Net https://github.com/manwaarkhd/CEPHMark-Net has Apache-2.0 research implementation but an immediately reproducible and downloadable full pretrained clinical checkpoint remains unverified; CeLDA+ https://github.com/ShanghaiTech-IMPACT/CeLDA_plus publishes strong age-robust research code but the benchmark data is restricted to research and repository examples assume training checkpoints, not a ready-to-run permissive pretrained release. Don't train a new model.
- **Next test (17D):** independently confirm checkpoint download/decryption + 29-name order, run author's unmodified reference inference on approved nonpatient cephalograms; compare with source annotations where available. If credible, export to ONNX **without quantizing yet**, run exactly the same inputs and compare heatmaps/coordinates/angles across PyTorch and browser WASM; record weight size and cold-load/inference timing at realistic memory/CPU. Test Ojimba only with local permission and proper clinical reference before making claims.
- **Implementation boundary:** keep the original upload local (`photos.ceph`), no automatic results from Gemini, no external patient-image API and no new paid/cloud service. After a real accuracy gate, integrate complete clinician-editable landmark/tracing + deterministic SNA/SNB/ANB/FMA and explicit acceptance. Note under results: **“Verify landmarks.”** No unfinished norms selector.
- **Status:** Documentary second-round research only. No CephViT binary downloaded or executed, no ONNX export, no Ojimba validation, no app code, Supabase or preview modification. Do not mark Task 17 finished.

## Task 17D — CephViT reference inference, ONNX conversion and independent 20-case benchmark, 26 November 2026

**Verdict: CephViT is accepted as a technical candidate for a clinician-reviewed local trial. NOT accepted as a finished clinical BracketMotion feature.** The founder's requested Ojimba-specific analysis was NOT performed and must not be implied. No patient data were uploaded to third-party inference services, GitHub or the temporary Vercel evaluation sandbox.

### Actual inference and conversion
- Downloaded official encrypted CephViT checkpoint from https://huggingface.co/nlm-dir/CephViT ; repository revision 220de6977793eb1b80aa982d04b33f0aa40bef1c. AES-GCM decryption succeeded with the publicly published model key; source checkpoint has an 87,592,221-parameter ViT-Base network plus optimizer state. PyTorch model is 29-landmark, 512×512 BGR/255 input, 29×128×128 heatmaps. Exact label order was checked against dataset senior-orthodontist annotation JSON.
- Encrypted checkpoint 976,710,027 bytes, SHA256 018b89108a18be63689aea6ce7d2cedbc22c09e1fe28558b5bddd901efb3f558. Decrypted checkpoint 1,051,274,214 bytes SHA256 5aee9c220e3a36e119325ef4cc3c750ca5d318cac03d30536621289d8a05fe92. These are test-environment files only, not committed.
- Successfully exported the exact FP32 PyTorch network to ONNX opset 18, fixed 1×3×512×512 input. ONNX checker PASS, 647 graph nodes, 350,471,595 bytes, SHA256 1c664fdc7651a2cd87b5a00887c3537ccb3a5cb059806521453d8f76ec5db46a.
- Native ONNX Runtime FP32 predictions on two public radiographs matched PyTorch at **all 29 DARK-decoded coordinates**. Mean heatmap absolute delta ~1.7–1.8×10^-8 and max ~1.8×10^-6; ONNX CPU ~5.5–5.7 s per image.
- Dynamic MatMul INT8 quantization produced **90,531,621 bytes**, SHA256 0d3984e6809a1708f2e41645162273d88e1763f7b03d4e1b3438e5ab8d045044, WITHOUT retraining. Do not confuse this validated model-specific conversion with the previously REJECTED CEPHA29 INT8 model.

### Reproduced landmark and angle errors versus true reference annotations
- Downloaded original Aariz Figshare CC BY 4.0 test archive (Figshare 27986417). Chose **20 fixed, spaced cases from its 150-image held-out test set** (580 landmarks), using each image's **senior orthodontist coordinate JSON** and machine-calibrated mm-per-pixel mapping. Images were resized using the upstream author's reference preprocessing; coordinates decoded with the published DARK postprocessing. No inference on Ojimba's attached radiograph.
- Error columns below are computed differences from values derived from senior-annotated landmarks, not population reference ranges or class interpretations.

| Independent 20-image metric | FP32 ONNX / source PyTorch | Dynamic INT8 ONNX |
| --- | ---: | ---: |
| Mean landmark radial error | 1.228 mm | **1.224 mm** |
| Fraction within 2 mm | 81.6% | **82.2%** |
| Fraction within 3 mm | 92.6% | **93.3%** |
| SNA mean absolute angle difference | 1.63° | **1.69°** |
| SNB mean absolute angle difference | 1.37° | **1.37°** |
| ANB mean absolute angle difference | 0.75° | **0.77°** |
| FMA mean absolute angle difference | 1.70° | **1.71°** |
| Worst case ANB / FMA difference | 2.33° / 5.14° | **2.40° / 5.39°** |

- The quantized variant's per-case difference from the full variant's reference-error magnitude averaged only **0.078° for ANB** and **0.188° for FMA** across these 20 cases. No sizeable benchmark collapse, unlike the earlier CEPHA29 INT8. These are internal feasibility estimates on a small but authentically annotated held-out sample, not regulatory/clinical clearance.
- ORT Web WASM package 1.31.1 loaded and executed both FP32 and INT8 artifacts in Node.js (browser-compatible WASM provider, **not actual Chrome/phone UI**). On a test system with 2 vCPUs and 4 GB RAM, solo FP32 cold model initialization ~7.1 seconds + inference **28.34 seconds**, INT8 initialization ~2.59 seconds + inference **27.80 seconds**. Dynamic INT8 reduced network/model download by ~74%, but **did not materially speed up WASM inference** on this hardware.
- Model checkpoint **does not include embedded landmark-name mapping**. Upstream app.py hardcodes all 29 names; the current mapping was cross-checked against the full senior orthodontist reference order. Implementation must retain a version-pinned mapping and audit the origin.
- Model material license documented by author as OpenMDW 1.1 (commercial use permissions subject to its attribution/notice conditions); Aariz data under CC BY 4.0. Licensing is separate from clinical accuracy and patient-data obligations.

### Boundary and next decision
- The user-supplied Ojimba CP.jpg and tracing are visually available in the ChatGPT conversation, but their **raw image bytes could not be accessed inside the isolated Vercel inference sandbox** from this session. Therefore **NO numerical Ojimba landmarks, SNA, SNB, ANB or FMA were generated or compared**, and the model is NOT patient-case-approved. Do not manufacture those results from the reference tables or mix SNA 86/88 sources.
- For the first BracketMotion end-to-end delivery, the candidate is **the 90.5 MB ONNX INT8 model**, evaluated locally on a real Ojimba browser upload, with all 29 markers draggable, SNA/SNB/ANB/FMA recalculated from corrected points, doctor confirmation, and only **“Verify landmarks.”** displayed. No unfinished population-norm selector or Gemini-derived coordinates.
- Browser-only inference is technically possible but slow on measured CPU hardware. A private GPU/CPU inference backend can be assessed if the actual clinician hardware fails the performance criterion, but do NOT silently activate a paid service or move patient radiographs to Hugging Face. Existing DentAIstudy Supabase remains the account backend, not an inference host.
- No BracketMotion application code, AI functions, Supabase storage, identity settings, patient records or published frontend changed in this task. Model weights, public sample radiographs and evaluation outputs remain out of the product repository. Do not mark Task 17 complete until the entire clinician-approved feature and Ojimba comparison are verified.

## Task 17E — completed CephViT integration and browser validation, 26 November 2026

**Status: implemented and Vercel READY; development technical gates passed on a public radiograph. Pending the founder's actual Ojimba browser upload and comparison.**

- [x] Reproduced the *reviewed and SHA-pinned* 90,531,621-byte NIH/NLM CephViT dynamic INT8 ONNX file from model revision `220de6977793eb1b80aa982d04b33f0aa40bef1c`. GitHub Actions CPU build successfully decrypted, exported FP32, applied dynamic MatMul quantization and verified SHA256 **`0d3984e6809a1708f2e41645162273d88e1763f7b03d4e1b3438e5ab8d045044`**. Versioned release: https://github.com/omariwest/dentaistudy-site/releases/tag/cephvit-web-v1 . **Model binary not committed to Git source**.
- [x] Only on `bracketmotion` branch, integrated a lazy-loaded CephAnalysis component inside the existing **Diagnosis → Cephalometric summary**. Reuses `photos.ceph` from **Clinical Records → Lateral cephalogram** (JPG/PNG/WebP, max 12 MB). Image processed in a Web Worker with locally running ONNX Runtime Web 1.31.1 WASM; **no external image inference API, AI landmarks from Gemini, Supabase storage or new server**. Build downloads and verifies binary into same-origin `public/models/` before Vite. Includes OpenMDW 1.1/NLM attribution and existing legal-page limitations.
- [x] Preserved published **BGR / 255, 512×512** image preprocessing, fixed 29-index name mapping and **11-pixel Gaussian + DARK peak-refinement** decoding back to original radiograph coordinates. Initial heatmaps produce 29 editable landmarks. User may show all 29, drag or keyboard-nudge a selected point. SNA, SNB, ANB and FMA deterministically recalculate; no population-norm selector and no guessed linear measurements. Brief result note: **“Verify landmarks.”**
- [x] Explicit clinician approval required; modifying a verified landmark removes approval and invalidates the existing Diagnosis/Plan/3D approvals where applicable. Only **approved** numerical angles are added to the existing clinician AI payload. Replacing/removing radiograph, switching/reopening cases or clearing local photos invalidates browser-local tracing.
- [x] Existing styles edited in-place near shared clinical controls; no new CSS file, inline CSS/JS, `!important`, or overrides appended to the bottom. Build-time fetch checksums fail closed if unavailable.
- [x] Public upload **actually tested in headless Chromium** at `http://127.0.0.1:4173/app`: selected source file `https://raw.githubusercontent.com/alexcorvi/cephalometric/master/sample.png` (not patient data), uploaded through real Clinical Records file input, moved to Diagnosis, clicked **Detect landmarks**, model loaded and returned **SNA 81.0°, SNB 77.7°, ANB 3.3°, FMA 25.9°** in ~32 seconds end-to-end. Previously tested FP32 reference source yielded 80.89°, 77.55°, 3.34°, 26.29°; close agreement. All 29 markers rendered; clinician approval changed status to verified; keyboard movement of N changed displayed angles and returned status to review required, re-enabling approval.
- [x] Chromium width checks after tracing at **1280, 1024, 768, 390 and 320 px**, document scrollWidth matched viewport width (no page-level horizontal overflow); viewer remained within viewport. Existing clinical V1 validation (6 representative families, 7 required records, 34 excluded scope groups, gates/PWA) **PASS**, TypeScript/Vite build PASS.
- [x] Vercel **READY** preview from exact integration commit `b428d20e021ba5dc48015fb90bf1c5a212d80b32`: https://bracketmotion-preview-c3l95ifwo-amarsaaliomer-6121.vercel.app/app ; Vercel release guard and checksum verification passed, deployment errors none.
- [ ] **Ojimba raw-radiograph patient-specific inference NOT performed**: attached `Ojimba CP.jpg` and reference tracing are present in conversation Files, but the user-authored raw file cannot be carried into the isolated Vercel browser session under the current file-tool bridge. **Do not fabricate patient-specific SNA/SNB/ANB/FMA, do not claim actual Ojimba pass.** Founder can upload original Ojimba CP.jpg to the protected preview's Clinical Records lateral ceph slot, click Diagnosis → Detect landmarks, review/adjust and provide the resulting numbers/screenshot; then we can compare to **Steiner SNA 88°, SNB 86°, ANB 2°; FMA 22°** (not the inconsistent ABO SNA=86 with SNB=86 and ANB=2).
- [ ] Still no genuine authenticated account persistence, real patient's browser benchmark, independent prospective clinical evaluation, or mobile hardware inference timings. The benchmark is a development feasibility test, not independent regulatory/clinical clearance.
- **Next:** founder Ojimba upload/review and any required tracing corrections before formally closing full Task 17 and moving to Task 18 photo-to-3D.

## Founder correction round — five small tasks before Task 18 (26 November 2026)

This round implements the requested clinician-centered, Canva-like workflow without a new agent, new paid inference backend, new CSS system or mandatory STL/PLY entry. DentAIstudy is the first design-pattern reference. Implement one task, verify, and return for founder approval before beginning the next.

| Task | Scope | Status |
| --- | --- | --- |
| **P1** | Eliminate fabricated preview clinical data; make five intraoral photos sufficient to enter Diagnosis; synchronize inspector and page navigation with clinician diagnosis/plan approvals | **DONE — founder approved** |
| **P2** | Rebalance cephalogram beside a compact, plain-text measurement panel; make cyan tracing thin, landmark dots red and labels yellow, with comfortable drag targets; remove developer/model/download metadata from the clinical workspace while retaining required attribution in legal/about surfaces | **DONE — founder approved** |
| **P3** | Derive additional clinically meaningful skeletal, dental and soft-tissue analyses from the same 29 landmarks using independently checkable formulas; organize them as concise text sections, distinguish not measurable from measured, and preserve clinician correction/approval | **DONE — founder approved** |
| **P4** | Improve the existing one Gemini clinical-reasoning Edge Function for photo-aware provisional findings, editable diagnosis and up to three genuinely distinct treatment options. Reuse the existing sign-in/backend and Proffit source-note method. Five photo inputs are processed only on explicit clinician request, with proportionate privacy protection, not silently sent when uploaded. No second agent/model/server | **DONE — founder approved; Edge Function v4 ACTIVE** |
| **P5** | Integrated UI and clinical-flow regression, legal disclosures in legal pages rather than repeated clinical chrome, auth/saved-case review, responsive browser QA, and final polish. Keep existing 3D reconstruction work as Task 18 | **Build, source and guest Chromium/ceph checks PASS; final protected preview READY; authenticated AI/persistence and founder visual approval outstanding** |

### P1 — Completed: eliminate demo case clinical defaults and correct next-action flow

- [x] Replaced example case details, fabricated Class I/crowding/overjet/overbite findings, seven pre-checked record flags and prewritten problem-list/plan goals with true empty local-case state in original `bracketmotion-site/src/App.tsx`. Explicit 3D demo reference remains available; no real saved cases were retroactively overwritten.
- [x] Replaced the old mandatory seven-item diagnosis readiness shortcut with **five uploaded intraoral photos**. Panoramic, lateral ceph, clinician exams and legacy STL/PLY remain visible as additional records and available for later steps, but no longer prevent an initial editable Diagnosis draft. Ceph measurements still need an actual radiograph.
- [x] Clinical Records main CTA and inspector both say **Continue to Diagnosis** and enable together when the five photos exist and scope is not blocked. Diagnosis inspector says **Review clinical plan** but stays disabled until clinician approval. Treatment Plans inspector says **Continue to 3D setup** and stays disabled until clinical-plan approval. Both use the existing `openSection` gating path; no shortcut directly sets a later section.
- [x] Sidebar now shows a separate Diagnosis approval row. Case header no longer assumes every local case has permanent dentition or claims a pre-approved treatment plan; progress status says **Ready for diagnosis**, not that all optional records are complete. Existing CSS and breakpoints untouched.
- [x] Code commits `988f90e25744ec8aa0a25596d8dad8de4f6245dd`, `55dfa405ec7d63ebc8214d0ff2e609ec77ad6d10`, and final wording refinement `38ac551aaeecd0f1572a8e351026328d08d8fe18`. Exact final **READY** Vercel preview: https://bracketmotion-preview-4arsx3o8x-amarsaaliomer-6121.vercel.app/app .
- [x] Vercel build confirmed existing V1 source guard (6 representative profiles, seven clinical record surfaces, 34 scope exclusions, gates/PWA) PASS; TypeScript, model fetch/integrity and Vite compilation completed. The guard retains legacy record names for regression but those records are **not all mandatory before Diagnosis**.
- [ ] Full authenticated live-browser visual/interaction and real clinician sign-in tests were not independently completed. The protected preview and code/build checks are not proof of full clinical QA.
- **Founder approved P1** in the following chat and requested no new Vercel previews before the final P5; proceed with P2 in a source-only review gate.

### P2 — Implemented in source: clean cephalometric workspace

- [x] Moved the existing Diagnosis cephalometric section out of the narrow right-column stack into one full-width grid row; within that row the **radiograph + edit tools are on the left** and **compact analysis + clinician-entered cephalometric fields are on the right**. The original V1 scope form stays in its existing clinical workflow; no second ceph section or duplicated content.
- [x] Reworked the original `CephAnalysis.tsx` display in place. Four existing deterministic SNA/SNB/ANB/FMA values are now compact plain text rows under **Skeletal analysis**, with the original manually editable clinical findings below. **No new measurements or invented interpretations in P2**; additional supported measurements are reserved for P3.
- [x] Replaced the original ceph CSS rules in `src/styles.css` rather than appending overrides: thin continuous **cyan** line strokes, small **red** landmark points, **yellow** landmark labels; independent, larger transparent hit circles maintain mouse/touch selection and existing arrow-key corrections. Breakpoint at 1100 px stacks the columns without changing the global responsive system.
- [x] Removed CephViT name, NIH/NLM technical footer, OpenMDW version and 90.5 MB model-size messaging from the **clinical panel**. The model provenance and OpenMDW 1.1 attribution remain stated in the existing BracketMotion Terms (legal page), which was not altered.
- [x] The same one CephViT browser worker, 29 landmark mapping, approval and invalidation hooks, 4-angle calculations, original image privacy, and 3D/plan gates are unchanged.
- [x] Code commits: `18f6e6cf75d0842d439fa9bb025649b88f904d32` (layout), `0a0a75bf97f711e3148ed4a30a509a2eb17a950a` (viewer/interaction), `c84ba241007b07635e244226fb1ab59437be25d7` (existing ceph styles), `f520677d986f5cb8ad63dc3aaf97536ce5fdda82` (source formatting).
- [x] Static source review: 15/15 checks for single cephalometric component, editor/approval retention, four clinical fields, larger pointer hit region, prescribed colors, full-span layout, narrow-screen CSS, legal attribution and no inline/duplicate/important CSS.
- [ ] No TypeScript/Vite build, actual browser screenshot, cephalogram pointer test or viewport overflow measurements ran during P2. Founder explicitly asked **not to create or share Vercel previews between now and P5**; all actual browser/integration regression will run before final P5 acceptance. P2 is *source-implemented*, not independently browser-verified.
- **Founder approved P2**; P3 source implementation follows. Browser/device QA remains reserved for the final integration task P5.

### P3 — Implemented in source: expanded measured cephalometric angles (26 November 2026)

- [x] Updated **existing** `bracketmotion-site/src/cephGeometry.ts` without changing the 29-point model, marker mapping or four legacy outputs. Now computes **16 angle measurements total**, grouped by clinical category: **nine skeletal**, **five dental**, **two soft tissue**; 12 new angles.
- [x] Skeletal: SNA, SNB, ANB, FMA, **SN–MP, SN–palatal plane, palatal plane–MP, Ar–Go–Me (gonial), S–Gn to FH (Y-axis)**. Angle conventions use SN, FH (Po–Or), palatal plane (PNS–ANS), mandibular plane (Go–Me).
- [x] Dental: **U1–SN, U1–NA, L1–NB, IMPA, interincisal angle**, using the detected central-incisor apices and incisal tips. Directed incisor axes retain clinically meaningful obtuse angles where appropriate; un-oriented plane comparisons use their smaller intersection angle.
- [x] Soft tissue: **N′–Sn–Pog′ profile angle** and **N′–Pog′ relative to FH**. Display concrete landmark definitions, not unsourced normal/abnormal labels.
- [x] Edited the **existing** `CephAnalysis.tsx` measurement block to show three compact sections with measured values and em dashes for individual unmeasurable values. No new CSS classes, new components or generated clinical interpretations. Edited the relevant existing `styles.css` h3 selector and local inter-section spacing only.
- [x] Explicitly **excluded** millimetre-based U1–NA/L1–NB distances, lip-to-E-line millimetres, Wits and nasolabial angle: existing uncalibrated image or missing columella/required point definitions cannot reliably provide those values. No arbitrary norms or patient-specific numbers supplied.
- [x] Degenerate additional axes return `null` rather than plausible numeric output. Existing main four-angle summary (`cephAngleSummary`) stays unchanged, as does existing AI clinical payload for P3; P4 will pass additional clinician-approved measurements into the single Gemini prompt.
- [x] Reviewed formula definitions against Proffit 2025 **Chapter 6**, Aariz 29-landmark dataset definitions (https://pmc.ncbi.nlm.nih.gov/articles/PMC12313948/), and manual cephalometric tracing reference (https://scielo.org.za/scielo.php?pid=S0011-85162019000700008&script=sci_arttext).
- [x] Static and independent numeric checks: 16 unique interface mappings, numerical synthetic-case calculations, invariance of added angles to image rotation/mirroring, unmeasurable-incisor handling without invalidating unrelated skeletal measures, unchanged clinician approval/invalidation, and no pixel-mm conversions. **These do not constitute real patient accuracy or browser tests.**
- [x] Code commits: `ca74623a3e77beba374ce3b5c486bb85d84f2d2e` (geometry), `afae60ddc9afed4ec234a93a659ff3c29a5699bf` (UI grouping), `2892507f9cfde7e0f28f4d815b37bbea9a66cfca` (existing CSS).
- [ ] Founder acceptance, TypeScript/Vite compilation and actual clinical/browser comparison remain outstanding until P5, per founder instruction to skip intermediate previews.
- **Founder approved P3.** P4 upgrades existing image-aware clinical-reasoning function without changing models, keys, account, database schema or DentAIstudy tools.

### P4 — Implemented: one image-aware Gemini assistant and clinician-editable planning

- [x] Existing React `src/App.tsx`: **Generate AI draft** now resizes and recompresses exactly five intraoral files on demand using browser canvas (max 960 px edge, JPEG quality 0.7), strips original file metadata and transmits only base64 JPEGs with the five view names to the existing authenticated BracketMotion function. Photos remain local until explicit action, are not added to case storage or the treatment request. Each image capped at 440,000 base64 characters; source photos stay unchanged in UI.
- [x] Existing diagnosis workflow remains editable and clinician-approved. Full **16-angle approved cephalometric summary** is now included in existing clinical text sent to Gemini; absent numerical overjet, overbite, arch space and midline values are labeled **not measured**, rather than ambiguous blank `mm` fields. The five images support provisional clinical findings; neither input nor prompt invents photo-derived mm or skeletal angles.
- [x] Existing Treatment Plans page no longer displays **three empty selectable plan cards** before generation. Show options once generated or after an explicit **Enter manually** action. Preserve edit/select/approve flow and allow another manually entered option when Gemini returns fewer than three.
- [x] Updated existing dedicated `supabase/functions/bracketmotion-clinical-reasoning/index.ts` (no new agent/function). Request accepts five strictly named and validated JPEG inline images for diagnosis only; base64 is passed as Gemini image parts, excluded from the textual prompt. Old text-only diagnosis requests remain accepted for compatible earlier clients.
- [x] Replaced old no-image clinical prompt in that function with professional evidence-hierarchy drafting instructions: provisional visually observed spacing/crowding and missing-tooth spaces, avoid fabricated molar class/measurements, use verified ceph for skeletal context, concise orthodontic terminology and only case-specific missing information. Treatment response proposes up to **three distinct** clinician-editable fixed-appliance approaches; source IDs only for supported biomechanics. Neither tool autonomously approves diagnosis or plan. Existing Proffit source-note catalog, model `gemini-3.8-flash`, fallback `gemini-3.6-flash`, clinical approval gates, auth check and saved-case structures retained.
- [x] Updated existing BracketMotion Privacy Policy wording to say that photos are sent to the Google Gemini API **when the clinician initiates AI drafting**, not on upload; no repeated clinical UI legal banner. Existing record-card microcopy accurately describes the trigger.
- [x] **Supabase Edge Function successfully deployed on existing shared project `hlvkbqpesiqjxbastxux` as dedicated `bracketmotion-clinical-reasoning` version 4, ACTIVE.** Read-back verified function file is byte-for-byte equal to current GitHub source; internally authenticated user guard remains in place, Edge `verify_jwt=false` preserved as in v3 because publishable-key compatibility depends on the function's own user authentication.
- [x] Unrelated DentAIstudy `ai-generate` function remains **version 102 unchanged**. No schema, storage, RLS, auth provider, model settings, credentials, or public DentAIstudy `main` changes. No Vercel deployment/preview per founder instruction.
- [x] Static implementation review verified explicit five-photo trigger, no raw-image data inside LLM text prompt, strict photo shape limits, doctor approvals, 16-angle context, displayed cards, privacy wording, and source/live Edge match. Source commits: `021d7c815d262b8ddd3ae2c3800bb34d5b19f7f4` (client), `8011b34ef0ffb6c133f18e440a49ffdfda63fa61` (dedicated Edge), `11f12318fbf5755b464064695966e06a1641963f` (privacy disclosure).
- [ ] **No real signed-in Gemini test, actual user-photo inference, client TypeScript build or browser UI regression has yet passed.** Edge ACTIVE validates deployment availability, not clinical output accuracy, end-to-end model success or approved plan quality. P5 must test synthetic/nonpatient images and full approval-gated workflow, including screenshots across breakpoints, before final founder acceptance.
- **Founder approved P4.** P5 performed the actual browser/build/regression checks and prepared the final protected preview without touching Task 18.

### P5 — Final integration, independent Chromium QA and protected preview (26 November 2026)

- [x] Updated the **existing** `bracketmotion-site/scripts/validate-v1.mjs` release guard to reflect the approved five-photo entry rule instead of incorrectly calling all seven clinical record sections mandatory. Added static assertions for real Diagnosis → Plan → 3D approval gates, five view names, CephUI measurements, image-part clinical AI contract and absence of technical model text from the clinical screen. No duplicate validator or extra CSS/JS.
- [x] Release build from final application source commit **`b5f130c93ab7bf27903bb3f095e7b18f8fa06af6`**: Vercel V1 validator PASS (6/6 representative families, 7 record **surfaces**, five-photo Diagnosis gate, 34 scope exclusions, PWA and AI contract), TypeScript build PASS, CephViT binary SHA256 check PASS, Vite build PASS; chunk-size notices are non-fatal pre-existing build warnings.
- [x] Source review **26/26** cross-feature checks PASS: blank real-case state, 5-photo gate, nav/inspector approvals, upload and case-switch invalidations, on-demand image serialization, no photos in treatment calls, no empty plan cards before generation, manual edit/approval, same authenticated dedicated AI service, 16 angles, CSS colors, responsive ceph breakpoint and existing legal disclosures.
- [x] **Actual Chromium browser test on an exact sparse Git checkout of the deployed source** (not a simulated HTML rendering): supplied only synthetic PNG pictures, then verified 5 uploads → Diagnosis unlocked, empty diagnosis initially, Treatment Plans blocked before clinician approval, manual Diagnosis approval → Treatment Plans unlocked, no 3 blank plan cards, manual Plan A entry/selection/approval → 3D Setup unlocked. **No JavaScript page errors.**
- [x] On that flow, document scroll width matched viewport at **1280, 1024, 768, 390 and 320 px**, with no horizontal overflow.
- [x] **Public nonpatient cephalogram inference** tested in real Chromium with existing 90,531,621-byte INT8 CephViT worker/model, returning **all 16** nonempty cephalometric measurements; sample SNA 81.0°, SNB 77.7°, ANB 3.3°, FMA 25.9° (these are **NOT Ojimba/patient findings**). All **29 landmarks** shown and editable; approving the tracing disables the approve button; ArrowRight on N recalculates/revokes the approval, enabling it again.
- [x] Browser computed styling verified **cyan** rgb(3,185,223) lines, **red** rgb(237,64,72) points, **yellow** rgb(255,227,107) labels. At width 1440/1280 the radiograph and results use two side-by-side columns; at **1024, 768, 390 and 320 px**, CSS stacks to one column and document width stays within the viewport. No page errors.
- [x] Actual BracketMotion Edge v4 unauthenticated POST on shared Supabase returned **HTTP 401 AUTH_REQUIRED**; user auth guard is active despite the preserved Edge `verify_jwt=false` compatibility setting. No patient data was submitted and no paid Gemini generation was invoked by the test. Unrelated DentAIstudy `ai-generate` function remained at version 102 in the last verified source comparison.
- [x] Vercel final protected **preview READY** (project `bracketmotion-preview`, not DentAIstudy production): https://bracketmotion-preview-hku6r1o4l-amarsaaliomer-6121.vercel.app/app — exact source `b5f130c93ab7bf27903bb3f095e7b18f8fa06af6`. Vercel Authentication protects the URL; a bare external browser reaches the Vercel login gate. The independent test ran locally from the exact public branch checkout rather than bypassing preview protection.
- [x] Temporary Vercel QA sandbox created for Chromium source checkout and public nonpatient model testing was **deleted** after validation to avoid leaving a paid running resource; no persistent testing infrastructure added.
- [ ] **Not authenticated / not yet claimable:** clinician Google sign-in, a live Gemini image diagnosis response, realistic quality/accuracy of three treatment options on Ojimba, cross-session saved case/photograph behavior, and real user account persistence. These require founder-provided authenticated session and clinical acceptance in the protected preview, not an invented pass. Photo upload remains browser-local on purpose.
- [ ] **Founder visual acceptance** on the final protected preview (particularly 16-angle ceph list and treatment draft after real sign-in) is pending. No move to Task 18 until founder accepts the correction round.
- **Next:** Founder opens protected final preview and tests Ojimba with appropriate lawful consent. Review draft diagnosis and options, edit/approve, and report any functional/UI defects. Only then start Task 18 five-photo approximate 3D reconstruction; keep separate backend migration deferred.

## Engineering and review rules
Edit existing source blocks and remove the original obsolete rule instead of appending overrides. No `!important`, inline CSS/JS, unrelated design system, new CSS file, duplicate hidden UI, or silent merge to `main`. Small reviewed gates; guarded build and real browser QA before claiming completion. Use existing DentAIstudy/UIORI controls as reference, not blindly imported CSS.

## Handoff
**18C2 original five-view parametric optimizer preflight SUCCESS, 18C3 true optimization still required.** The exact pretrained original U-Net now yields actual labeled-view edge masks for both public cases (18C1), and the exact original statistical shape engine loads its own 28 FDI tooth priors and executes a real initial five-camera expectation on case 0 (18C2), objective 549.40819696368, finite, 4.939 seconds; run [46436353547](https://github.com/omariwest/dentaistudy-site/actions/runs/46436353547). This is **NOT an image-derived 3D model**: no iterative shape/pose fitting, new H5, GLB, or clinical accuracy yet. Next v101 gate is small bounded genuine M-step fitting and new geometry export, then compare to published photos and saved H5, always honestly labeling limitations. All experimental work in `bracketmotion-site/reconstruction` and two narrowly triggered read-only research GitHub CI workflows; live app and private data untouched; **no Vercel until 18E**. OJIMBA unnecessary for public initial tests. Ask founder for already authorized Sketchfab Blender package only when appliances integration starts.


## v101 historical handoff

**Task 18C3A COMPLETE; awaiting founder acceptance.** Actual original bounded M-step PASS on GitHub Actions run 46444326046, with nonzero camera update and zero tooth-geometry change. E-only regression PASS on run 46444297741. Next v102, only upon approval: 18C3B bounded, actual FDI per-tooth translation/rotation fitting. No Vercel deployment, Supabase modifications, patient content or frontend/backend edits.

## v102 handoff

**18C3B COMPLETE; founder acceptance pending.** GitHub Actions run 46446137142 PASS: original stage-2 tooth fitting changed all 28 FDI teeth with accepted translation, rotation and scale steps; research five-view E loss 281.216768 → 72.818234 in source optimizer units. Next v103 only on approval: 18C3C original stage-3 bounded shape deformation plus *newly computed* 28-tooth geometry export. No app, Vercel, Supabase, DentAIstudy main, private patient records or retired scan workflow changed.

## v103 handoff

**18C3C COMPLETE, awaiting founder approval.** Newly optimized tooth shapes and 28 individual 3D meshes verified in final CI 46449391158. Original lower-arch interarch alignment correctly represented by FDI GLB node transforms; mesh regression 46449391048 PASS. Next v104: 18C3D compare model projections/visible teeth with the original five photographs; inspect impossible anatomy, jaw orientation/occlusion and fit artifacts before any clinical generalization. No Vercel/Supabase/main changes or private clinical records.

## v104 handoff

**18C3D COMPLETE for QA instrumentation, NOT approved for clinical fidelity.** Verified GitHub runs 46452124079 and 46452124184 both SUCCESS; per-view F1(4px) upper 0.398, lower 0.541, left 0.279, right 0.195, frontal 0.346. The original published photographs and model were inspected in side-by-side overlays; lateral/posterior mismatch is apparent. For user approval, recommend a narrow source-contour-vs-exporter silhouette diagnostic before altering optimizer parameters. **18C4, 18D and 18E stay blocked.** No Vercel, Supabase, DentAIstudy main or private patient-record changes.

## v105 handoff

**18C3E COMPLETE.** Original P_pred vs exported GLB contours match closely (F1 at 4px 0.971–1.000; mean differences 0.8–1.3 px); **original optimizer P_pred** still fits reference edges poorly (right buccal F1 0.181). Research runs 46459017594 / 46459017610 PASS. Founder authorized continued targeted diagnosis; v106 should change only iteration budgets of the original optimizer with same public inputs and compare all five model scores against this baseline. 18C4/18D/18E remain blocked; no patient content or deployment changes.

## v106 handoff

**18C3F COMPLETE as research benchmark; FIDELITY HOLD.** CI run 46459907376 SUCCESS, all five original P_pred F1(4px) improved; right buccal 0.181→0.229 but mean pixel distance 15.1→16.2 worsened. Original pinned `run_emopt` includes outer E/M cycles and camera/pose search absent from the current single-pass research runner. Next v107 should test a SMALL, rollback-safe camera outer cycle before any costly search or integration. No clinical accuracy, Vercel, Supabase, DentAIstudy main or patient content.

## v107 handoff

**18C3G COMPLETE, fidelity still HOLD.** CI run 46460997577: three original bounded camera E/M passes all accepted, Stage-0 loss 393.72→158.88; original P_pred F1 improved across all five published photographs, right buccal 0.229→0.290, lower occlusal 0.591→0.704. Next v108 compare six rollback-safe original Stage-0 passes with identical source data, not production or clinician cases. 18C4/18D/18E blocked.

## v108 handoff

**18C3H COMPLETE AS EXPERIMENT; NOT SELECTED.** Six-pass original Stage-0 camera E/M run 46461927466 succeeded numerically but degraded 4/5 original source contour F1 scores vs better three-pass 46460997577. Active workflow restored to 3 passes and **regression verified in run 46462797328** (identical H5/contour scores). Next small gate should test **original alternating tooth-pose/shape E/M cycles with selected camera state held at three passes**, before the heavier upstream camera grid search; do not keep increasing camera iterations. Clinical-fidelity gate remains HOLD; no app, Supabase, Vercel, DentAIstudy main or patient data changes.

## v109 handoff

**18C3I EXPERIMENT COMPLETE / NOT SELECTED.** GitHub run 46465872831 PASS with two original pose/shape cycles and lower E objective (29.745), but direct original photo contour F1 fell in three views: lower 0.704→0.691, left 0.389→0.385 and right 0.290→0.263. The preferred v108 three-camera-pass and no-extra-cycles workflow has been restored and **regression verified** by run 46466858453 (byte-identical H5 and original F1 values). **Next v110** should investigate author-original extrinsic/relative-pose initialization search; do not keep adding outer cycles when fidelity fails. No production or patient data changes.

## v110 handoff

**18C3J TEST COMPLETE, REJECTED.** Original z=3 candidate (run 46469009603) worsened 4/5 source-photo F1 scores versus the selected v108 z=0; 28-tooth QA passed. Preferred research workflow restored to z=0/three camera passes and validated for execution/geometry in [run 46469798724](https://github.com/omariwest/dentaistudy-site/actions/runs/46469798724). **Reproducibility caveat:** the newly fitted H5 was not byte-identical to the v108 selected artifact and five contour F1 scores shifted, despite the same inputs and flags. This likely reflects sensitivity to small floating-point optimizer differences; root cause unverified. Keep the saved and verified v108 H5/metrics as the selected benchmark. No reason to test z=6 automatically or keep adjusting knobs without a clear visualization acceptance criterion. 18C4/18D/18E and any private patient processing remain blocked.

## v111 handoff

**18C4A CASE-1 TECHNICAL PASS / CLINICIAN USABILITY UNVALIDATED.** Run 46472837029 generated new H5 and GLB (28 watertight FDI teeth) and all five public photo overlays. Most views approximate visible arrangement, **lower anterior occlusal alignment fails automated matching expectations** and needs clinician correction. This case is a different published demo, not proven independent external clinical data. Keep original saved v108 case-0 reference. Before implementation, next decision is whether the existing viewer permits quick manual tooth correction with the photos visible, using only public test geometry. No new optimization experiments or premature production/backend changes.

## v112 handoff

**18C4B CLINICIAN USABILITY PASS (ONE PUBLIC CASE); 18C4C REPLAY CODE SUBMITTED.** Founder/orthodontic resident exported valid case-1 review: corrected FDI 31 and 41 via rotation in 65s, assessment usable after corrections. Developer-only v113 route can import the same saved JSON after reopening the original GLB and reapply its offsets. Confirm TypeScript/CI and founder replay before closing task. Then move toward basic bracket/wire visualization on this corrected mesh; do not introduce physical force simulation, CAD or reconstruction tuning. No production backend/deployment.

## v113 isolated Vercel preview delivery (1 December 2026)

- [x] Existing `bracketmotion-preview` Vercel project identified in the correct user team; **no new project**, domain, production release or deployment promotion. Existing project preview environment variable `VITE_BM_RESEARCH_PREVIEW=1` enables the research-only route at build time while regular local development remains supported. Only public research models can be selected; no model bytes or saved JSON are transmitted by this React file picker to the app backend.
- [x] Existing `App.tsx` research route condition updated in place to allow the isolated Vercel **preview build** but not the default production build. Retained the entire V1 workflow and original product UI, no CSS/JS modules or new routes.
- [x] **Preview and CI verified:** GitHub Actions [run 46636582684](https://github.com/omariwest/dentaistudy-site/actions/runs/46636582684) both TypeScript/V1 and public-case research mesh jobs **SUCCESS** on source SHA `51755361687d97d45f4516d863799bf313944b07`. Existing Vercel project built matching `bracketmotion` source SHA, deployment ID `dpl_HummQKPWhZJbAxxdd81TPeKWcig3`, target preview (**not production**), state **READY**, access protected by Vercel SSO. Review link: [Open v113 research correction preview](https://bracketmotion-preview-4ysl2z6x8-amarsaaliomer-6121.vercel.app/research-correction). The tester still selects local public-case `NEW-photo-fit-case1.glb` and saved correction JSON; neither file is bundled into the deployed website or sent to Supabase.
- [ ] Founder confirms restored rotations visually in browser; v114 discussion and work are explicitly held.


## v114 — Generic fixed-appliance visual system research and execution plan (2 December 2026)

> **Status:** **P1 RESEARCH COMPLETE; IMPLEMENTATION NOT STARTED.** Founder confirmed the v113 saved-correction replay is visually acceptable, so v113 is closed. The paid Sketchfab appliance model will **not** be purchased or used. The next product program is a small, brand-neutral appliance layer built on the existing BracketMotion viewer and current photo-guided 28-tooth model.

### Product goal

Finish the launch-level visual appliance kit without turning BracketMotion into CAD, a manufacturing system or a force simulator. Required generic visual components:

- conventional twin brackets,
- NiTi and stainless-steel archwires,
- elastomeric O-ties,
- steel ligature ties,
- power chain,
- open/closed coil spring visualization,
- interarch elastics.

These components are illustrative clinician-selected mechanics. They do not claim exact manufacturer geometry, force magnitude, biologic response, bracket prescription accuracy or manufacturing suitability.

### P1 — Research and architecture decision — COMPLETE

**Existing BracketMotion foundation**

The current `bracketmotion-site/src/ClinicalViewer.tsx` already has the correct technical foundation. `ApplianceIllustration` calculates per-tooth appliance positions, draws placeholder metal brackets and builds each archwire from tooth positions with `CatmullRomCurve3` + `TubeGeometry`. Therefore this is an **in-place upgrade of the existing appliance layer**, not a new 3D engine or viewer.

**Paid Sketchfab route rejected**

The previously approved CriisMora Sketchfab model is still useful as visual reference, and the creator granted written permission to use/modify it, but the downloadable asset is paid. BracketMotion will not spend money on it and will not copy its geometry from screenshots. Permission does not create free access to a paid file.

**Open-source / free-asset search**

GitHub and general web research did not reveal a complete fixed-orthodontic appliance pack with clearer provenance and better suitability than the options below. Random “free STL” downloads are not acceptable when commercial redistribution rights are unclear.

A stronger zero-cost source now exists in the Innerscene Free Parts Library. Its published terms state that library parts are CC0/public-domain, may be copied, modified, redistributed and used commercially, and that the dedication remains effective for copies already obtained even if the hosted file is later removed.

Selected candidate assets:

1. **Twin bracket with archwire and ligature (true size)**  
   https://www.innerscene.com/tools/library/3d-parts/twin-bracket-with-archwire-and-ligature-true-size-73fb5f7d  
   CC0, GLB, about 194 KB. Generic stainless twin bracket about 3.4 × 3.1 mm with a 0.56 mm slot, short archwire and O-ring. **Preferred source for the bracket mesh only**, subject to direct download/node inspection in P2.

2. **Upper and lower arches with metal braces (typodont)**  
   https://www.innerscene.com/tools/library/3d-parts/upper-and-lower-arches-with-metal-braces-typodont-6b9e543d  
   CC0, GLB, about 4.0 MB. Brackets, archwires, bands/tubes and ligatures are described as separate nodes. Use as a visual/reference fallback, not as a replacement dental model.

3. **Elastic ligature rings and power chain**  
   https://www.innerscene.com/tools/library/3d-parts/elastic-ligature-rings-and-power-chain-f844b3a2  
   CC0, GLB, about 341 KB. Useful as a visual reference and possible geometry fallback. Runtime power chain should still be procedural so it can follow arbitrary bracket spans.

License terms:  
https://www.innerscene.com/tools/library/terms

**Clinical/source check**

The supplied *Contemporary Orthodontics* source supports the generic component vocabulary and visual relationships we need: contemporary twin brackets with rectangular slots and elastomeric ligatures; dead-soft steel ligatures; NiTi/steel archwires; coil springs; and interarch elastics. We are modelling recognizable generic components, not copying textbook artwork or any commercial bracket prescription.

### Architecture decision — HYBRID, LOCAL, REUSE-FIRST

Use **one high-quality CC0 bracket mesh** if P2 inspection passes. Generate the flexible/deformable auxiliaries procedurally inside the existing Three.js viewer:

- **Bracket:** local CC0 GLB clone; procedural generic bracket remains fallback if the external GLB is unsuitable.
- **Archwire:** existing dynamic spline upgraded to pass through actual bracket-slot anchor points. NiTi vs stainless steel is an appliance/material selection, not a separate external mesh.
- **O-tie:** small procedural torus/loop at each selected bracket.
- **Steel ligature:** thin metallic procedural loop around the bracket/tie wings.
- **Power chain:** repeated procedural elastomeric loops between clinician-selected bracket endpoints.
- **Coil spring:** procedural helix around the archwire segment; support simple open/closed appearance.
- **Interarch elastic:** procedural elastic tube/loop between clinician-selected upper and lower attachment points; add only the minimum generic hook geometry needed for a believable attachment.

No runtime dependency on Innerscene, Sketchfab or any external model host. Any selected CC0 asset is downloaded once, verified, stored locally with provenance/checksum and served with BracketMotion.

### P1.5 — Generic appliance geometry contract — COMPLETE / FOUNDER APPROVED

The Innerscene twin bracket is **reference material and a possible mesh donor only**, not the visual standard for BracketMotion. Repeating one identical generic bracket across all teeth would look clinically wrong and visually cheap. Before implementing P2, freeze a deliberately small family of appliance geometries that reproduces the visual logic of conventional fixed appliances without copying any manufacturer product.

**Launch geometry families**

1. **Incisor twin bracket** — wider/flatter twin form, no mandatory hook. Central/lateral visual difference can come from controlled width/base scaling rather than separate commercial-style prescriptions.
2. **Canine twin bracket** — slightly taller/narrower twin form with a simple gingival hook suitable for elastics.
3. **Premolar twin bracket** — compact twin form with a more rounded/contoured base; optional hook where needed.
4. **Molar buccal tube** — direct-bond generic tube rather than a four-wing bracket. One clean base model can support first/second-molar scaling and left/right mirroring; add a simple auxiliary tube/hook only if required by the selected visual mechanics.

Upper/lower and left/right differences should be created through modest scaling, mirroring, base contour and hook placement wherever possible. Do **not** sculpt 28 unique bracket assets. We need recognizable clinical families, not manufacturer-level prescription geometry.

**Visual standard**

Use the founder-supplied Sketchfab screenshots only as a quality/composition reference: distinct tooth-group attachments, realistic metallic proportions, readable slots/tie wings, molar tubes, coherent archwire path and no toy-like repeated square blocks. Do not copy protected geometry or reconstruct the paid model from screenshots.

Official manufacturer/reference catalogs confirm the same broad morphology distinction we need: anterior twins, cuspid twins, bicuspid brackets and single buccal tubes for molars. This supports the four-family generic contract while keeping BracketMotion brand-neutral.

**Decision required before P2**

- determine whether each of the four families is best produced from a cleaned/modified CC0 base or authored procedurally in Three.js;
- establish a single local coordinate convention: facial normal, slot axis, occlusal direction and bracket-center/slot-center anchor;
- establish the per-FDI family map and small scale multipliers;
- keep one shared metallic material system across all families so they look like one appliance system.

No Vercel deployment and no clinical UI changes in P1.5.

### P2 — Four-family bracket/tube system

P2 is deliberately split into small gates so a long geometry task cannot be cut off mid-change.

#### P2.1 — Incisor twin prototype + coordinate contract — IMPLEMENTED / SOURCE+TYPECHECK PASS; VISUAL ACCEPTANCE PENDING

- Build one clean generic **incisor twin bracket** directly in the existing `ApplianceIllustration` path.
- Freeze the local attachment coordinates used by every later family: local X = mesiodistal/slot axis; local Y = occlusogingival; local Z = facial/outward; origin = archwire slot center.
- Use the existing tooth-derived attachment point and arch tangent only for this anterior proof. Do not solve posterior surface-normal placement yet.
- Upper/lower central/lateral incisors share one authored geometry with modest scale variation.
- Keep non-incisor placeholder attachments temporarily unchanged until P2.2 replaces them; do not deploy this mixed research state to Vercel.
- Run source validation / TypeScript build on the branch after implementation.
- Founder reviews only after the source/build gate; no production or preview deployment needed.
- [x] Implemented one reusable bevelled incisor twin family in the existing `ClinicalViewer.tsx` `ApplianceIllustration` block. No new viewer, CSS, backend, asset dependency or framework.
- [x] Coordinate contract frozen in code: local X mesiodistal/slot axis, local Y occlusogingival, local Z facial/outward, origin at archwire slot center.
- [x] Upper/lower central/lateral incisors reuse the same authored geometry with restrained scale variation.
- [x] Existing non-incisor placeholders intentionally remain only for this undeployed P2.1 research state and are scheduled for source replacement in P2.2.
- [x] Existing V1 validation + TypeScript passed in GitHub Actions run `46918737935`, job `correction-viewer-types`.
- [ ] Founder visual acceptance. P2.2 does not begin until this gate is accepted.

#### P2.2 — Canine, premolar and molar-tube families — COMPLETE / SOURCE+TYPECHECK PASS

- [x] Added the remaining three geometry families in the same existing appliance block.
- [x] Removed the old non-incisor placeholder boxes at their source; static audit confirms no old fallback geometry remains.
- [x] Canine twin uses a taller/narrower form with a simple gingival hook.
- [x] Premolar twin uses a more compact/deeper form; first-premolar hook retained as a restrained generic visual.
- [x] Molar attachment is a separate generic buccal-tube form rather than another twin bracket.
- [x] One metallic material language and the same slot-center coordinate contract are reused across all families.
- [x] Existing V1 validation + TypeScript passed in GitHub Actions run `46919935019`, job `correction-viewer-types`.
- Code commit: `1527102d3b28df2cd28af41c5471ad9ebd432e67`.

#### P2.3 — Full-arch placement/orientation proof — COMPLETE / SOURCE+TYPECHECK PASS

- [x] FDI teeth map to incisor / canine / premolar / molar-tube families with controlled family scaling.
- [x] Replaced global +Z placement with an arch-derived local tangent and outward facial normal.
- [x] Each attachment is moved from tooth center to the estimated outward crown surface using its actual world-space bounding extent.
- [x] Each family rotates around the arch so posterior attachments follow the facial surface direction instead of all facing the same axis.
- [x] Existing upper/lower archwire spline now runs through the same calculated attachment slot/tube-center points.
- [x] Corrected/rotated teeth and absent-teeth state remain inputs to the same existing model traversal; no second state system introduced.
- [x] Existing V1 validation + TypeScript passed in GitHub Actions run `46920145017`, job `correction-viewer-types`.
- Code commit: `5235e3289041951008ef7cb9d78c113c3bfa3f0c`.

#### P2.4 — Browser visual proof — REJECTED BY FOUNDER (3 DECEMBER 2026)

- Inspect the actual completed four-family system in the isolated BracketMotion preview.
- Check frontal, right, left, upper and lower views with brackets + archwire on.
- Confirm no attachments float obviously off crowns, invert toward the lingual surface, collide grossly with neighboring teeth, or look toy-like at normal zoom.
- Confirm molars visually read as buccal tubes and canine/premolar forms remain distinct from incisors.
- Make only targeted geometry/scale/orientation corrections discovered by the browser review; do not redesign the viewer.
- [x] Exact P2.3 commit deployed to the existing isolated `bracketmotion-preview` Vercel project; deployment `dpl_GSDq2XhUjquQ7JC45SE8MTSLvYM1` READY. No production promotion.
- [x] Founder supplied actual front/oblique screenshots (3 December 2026) and explicitly **REJECTED** the appearance and placement. The generic OrganUI model, box-based brackets and gingiva-level wire mean P2.4 visual proof **FAILS**. Vercel preview READY and TypeScript PASS do not override this rejection.
- **P3 BLOCKED**. This P2.4 attempt is superseded by P1R asset inspection and real photo-reconstructed crown placement proof.

### P2 — Build the four-family bracket/tube system and placement proof

- Inspect the small CC0 Innerscene bracket GLB for useful subgeometry, scale/material clues and topology. Record URL, CC0 status and checksum if any geometry is retained.
- Do **not** accept the downloaded bracket unchanged merely because it is free. If its tie wings/base are visibly crude, use it only as dimensional reference and author cleaner generic geometry ourselves.
- Build the approved **incisor / canine / premolar / molar-tube** families in the existing `ApplianceIllustration` path. No second viewer or parallel appliance engine.
- Map FDI teeth to the correct family. Use controlled scaling/mirroring for central vs lateral, upper vs lower and left vs right rather than unique meshes where visual differences are minor.
- Orient each attachment from the existing tooth surface/arch geometry and neighboring slot path so it sits against the facial crown instead of floating. The archwire anchor must be the actual slot/tube center, not the tooth bounding-box center.
- First proof: one maxillary anterior segment plus one premolar and one molar tube. After visual acceptance, populate both arches.
- Keep bracket placement illustrative and clinician-editable/visual; no prescription-specific torque, tip or in-out accuracy claim.
- Delete the old box-placeholder geometry once the new family system is accepted.

**Next historical master after this gate:** v115.

### P3 — Archwires and ligatures

- Reuse the existing upper/lower archwire spline and drive it through bracket slot anchor points.
- Provide the existing clinician choices for **NiTi** and **stainless steel** with restrained material/size differences.
- Round wire is sufficient for launch. Add a rectangular visual cross-section only if it can be done cleanly inside the current geometry path; do not create a separate CAD subsystem for it.
- Add O-ties and dead-soft steel ligature visualization to selected/all brackets.
- Keep these objects attached to bracket transforms so corrected tooth positions remain visually coherent.

**Next historical master:** v116.

### P4 — Power chain

- Add a clinician-selected start/end bracket span.
- Generate linked elastomeric loops along the actual bracket path; do not stretch one static imported chain mesh across arbitrary teeth.
- Follow current tooth corrections and hidden/missing-tooth state.
- Generic neutral/default material; optional color is secondary and must not create a new UI system.

**Next historical master:** v117.

### P5 — Coil springs and interarch elastics

- Generate an open/closed coil appearance procedurally along a selected archwire segment.
- Generate interarch elastics between selected upper/lower attachment points; keep endpoint selection simple rather than hard-coding dozens of named protocols.
- Add a minimal generic hook only where the selected elastic needs a believable attachment.
- These are **visual mechanics**, not force calculations or automatic treatment prescriptions.

**Next historical master:** v118.

### P6 — Existing-controls integration and launch QA

- Wire the new visual components into the **existing** contextual mechanics controls; do not create a second toolbar or duplicate workflow.
- Delete the old placeholder bracket geometry once the replacement is accepted. No CSS hiding, appended overrides, inline CSS/JS or `!important`.
- Keep the current photo-guided model, manual tooth correction and v113 correction logic intact.
- Test frontal/lateral/occlusal views, corrected rotated teeth, absent teeth, upper/lower arch visibility, appliance combinations and reset/remove behavior.
- Guard performance and page width at the established desktop/tablet/mobile breakpoints.
- Verify locally packaged asset license/provenance and no manufacturer branding.
- Run the existing release validator, TypeScript/Vite build and browser regression; only then create the final protected Vercel preview.

**Next historical master:** v119 / launch-candidate handoff.

### v114 boundaries

- No paid Sketchfab purchase.
- No STL/PLY workflow revival.
- No new 3D framework, physics engine, backend service or AI model.
- No exact force, torque, wire-deflection, stress/strain, treatment-time or biologic prediction.
- No manufacturer-specific bracket prescription or branding.
- No copied textbook/competitor geometry.
- Edit the existing responsible viewer/control blocks in place and remove superseded code.
- Feature-complete visual MVP after P6 does **not** equal regulatory validation or autonomous treatment-planning clearance.

### v114 handoff

**Research decision: proceed with the hybrid route.** The best zero-cost path is one inspected/localized CC0 generic twin-bracket asset plus BracketMotion-authored procedural archwire, O-tie, steel ligature, power-chain, coil and elastic geometry using the Three.js stack already in the application. This is materially simpler and safer than buying the Sketchfab package, searching indefinitely for a full GitHub appliance kit, or starting a second modelling pipeline.

**Historical v114 handoff, now superseded:** Do not resume the old P2 path; v115 P1R must first verify genuine asset geometry and one bracket placed on the real photo-derived crown. No deployment in this research gate.










