# D2R3A-R1 canine family

**Awaiting founder review.** Both hands derive from one dedicated canine construction. The patient-right specimen appears in every single-bracket view.

## Standalone

![Patient-right canine, facial view](Front.png)

![Patient-right canine, oblique](Oblique.png)

At facial depth Y = 8, the outer wing wall shifts 1.072 local units mesiodistally over 16 units of gingival rise. Its angle to the measured slot-floor direction is 86.17°, a 3.83° departure from square. Both twin posts share the shear. Their opposing slot lips stay parallel, with 5.64 local units of clearance. The long wall supplies the alignment reference. The patient-left reflection reverses the signed tip and distal hook direction.

The underlying wing envelope spans 19.58 units across the two posts and 26.96 units from incisal to gingival before corner rounding and shear. Each gingival crest falls away from its center by up to 1.45 units. The flatter incisal crest uses 0.20 units of relief. The hook grows from the distal gingival wing.

## Base and profile

![Distal profile, facial toward the right and gingival up](Distal_profile.png)

The planar slot floor and matched facial wing heights sit over a tapered pedestal. At the midline, floor-to-retention-land depth is 7.25 local units at Z = −10 and 6.83 at Z = +10. This asymmetry expresses the generic torque-in-base geometry. These are illustrative, uncalibrated model dimensions.

![Lingual oblique, compound bonding surface and physical retention channels](Bonding_base.png)

The bonding land recedes 1.053 units from its center at X = ±9. Its mean recession at Z = ±12 is 0.547 units. A mixed XZ curvature term varies the ridge across the pad. Intersecting diagonal channels are modeled into this newly generated surface.

## Comparison

![Same scale and frontal camera, rejected D2R3A on the left and R1 on the right](Comparison_left_rejected_right_redesign.png)

Left is the rejected patient-right D2R3A. Right is the patient-right R1. Both share the D2R2 satin-steel material.

## FDI 13 seating

The case-1 proof uses the D5B scale of 0.126330056. The bracket pivots about the approved slot target until its wing reference follows the D5B crown long axis. The slot makes a 4.63° angle to the same arch tangent, compared with 4.28° in D5B. Seating then translates the bracket -0.00295 reconstruction units along the crown facial axis. Distal and gingival slot-center errors are each below 0.00001. The hook tip ends 1.193 units distal and 2.495 units gingival to the slot center.

| Signed facial gap | Reconstruction units |
|---|---:|
| Minimum | 0.00020 |
| 5th percentile | 0.01169 |
| Median | 0.04278 |
| 95th percentile | 0.07704 |
| Maximum | 0.12076 |

The 0.3-local-unit XZ grid yielded 6,737 bonding-side hits, including retention channels. Positive gap is clearance. 6,703 samples (99.5%) fell within 0.10 reconstruction units of enamel. 0 samples penetrated. These measurements describe the sampled fit on this crown.

| Facial | Oblique |
|---|---|
| ![FDI 13 facial](FDI13_Facial.png) | ![FDI 13 oblique](FDI13_Oblique.png) |

| Occlusal | Distal profile |
|---|---|
| ![FDI 13 occlusal](FDI13_Occlusal.png) | ![FDI 13 distal profile](FDI13_Profile.png) |

## Files and verification

[Patient-right GLB](Canine_Right.glb) · [Patient-left GLB](Canine_Left.glb) · [Blender family master](Canine_Master.blend) · [FDI 13 scene](FDI13_Proof.blend) · [Blender 5.3 source](build.py) · [Numerical QA and export hashes](QA.json)

Each authored hand has 46,328 triangles in one connected shell, with consistent winding, manifold edges, positive triangle areas and zero loose vertices. GLB re-import verified the position set, triangle count, material and identity transform. The source checks the left mesh against the reflected right mesh vertex by vertex.
