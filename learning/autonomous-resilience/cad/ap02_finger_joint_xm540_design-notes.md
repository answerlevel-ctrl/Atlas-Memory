# AP-02 Finger Joint — XM540 Actuator Envelope Design Notes

**Revision:** 0.1  
**CAD:** [ap02_finger_joint_xm540_mount_concept.scad](./ap02_finger_joint_xm540_mount_concept.scad)  
**Status:** Conceptual envelope / fit study only; not fabrication release.

## 1. Manufacturer-identified actuator candidate

**ROBOTIS DYNAMIXEL XM540-W270-R** (SKU 902-0133-000), official manufacturer product page and e-Manual:
- Product: https://shop-kr.robotis.com/shop/item.php?it_id=902-0133-000
- e-Manual: https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/

Published data:
| Item | Published value |
|---|---:|
| Recommended input | 12.0 V |
| Operating input range | 10.0–14.8 V |
| Stall torque at 12 V | 10.6 N·m |
| Stall current at 12 V | 4.4 A |
| No-load speed at 12 V | 30 rpm |
| Gear ratio | 272.5:1 |
| Encoder resolution | 4096 pulse/rev |
| Backlash | 15 arcmin (0.25°) |
| Overall dimensions | 33.5 × 58.5 × 44 mm |
| Mass | 165 g |
| Communication | RS-485, Protocol 2.0 default |

**Critical rating note:** ROBOTIS explicitly distinguishes stall torque from real operating performance. The product specification page lists continuous-operation torque as unavailable. Therefore 10.6 N·m is not a continuous working rating and must not be used as one. See the official e-Manual performance notes and N-T graph.

## 2. CAD geometry

The OpenSCAD model includes:
- An actuator bounding box at the published overall dimensions.
- Two conceptual side plates around the actuator envelope.
- A placeholder output-side marker.
- A conceptual finger-link envelope and pivot axis.

The CAD deliberately does **not** invent actuator mounting-hole locations, hole depths, output-horn spline geometry, or screw lengths. ROBOTIS provides an official X540 drawing and STEP file in the e-Manual Drawings section:
https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/#drawings

The official X540 drawing / STEP must be imported before the bracket can be made dimensionally compatible. The current model is an envelope study, not a bolt-together assembly.

## 3. Intended use boundary

This actuator is a candidate for a small-scale finger-joint motion prototype only. It is categorically not a 250 kg load-bearing actuator and does not establish any payload capacity for the hand. The requested 250 kg payload requires a separate positive-capture load path, independently engineered structure, validated robot wrist interface, and qualified safety review.

## 4. Required next engineering work

1. Download and inspect the official XM540 STEP and dimensioned drawing.
2. Confirm the exact R variant, horn, frame and included fasteners.
3. Replace the envelope with the official actuator STEP.
4. Design the adapter using manufacturer mounting-point coordinates and screw-depth limits.
5. Select pivot pin and bearing only after radial/axial loads, life, fits and lubrication are specified.
6. Obtain continuous torque/thermal limits from manufacturer or controlled test; do not infer from stall torque.
7. Run kinematic, collision, fatigue and pinch-point risk checks.
8. Keep the high-load 250 kg grasping path mechanically separate from this small actuator prototype.

## 5. Verification status

The OpenSCAD source and this note are committed to GitHub and re-fetched for content verification. The source has not been compiled in OpenSCAD, and no physical fit or load test has been performed.


## 6. Manufacturer assembly constraints and CAD revision 0.2

The official e-Manual assembly section adds important constraints:
- The hinge frame FR13-H101K is driven from the horn and requires the idler horn on the actuator's rear case.
- The thrust washer must be correctly seated during horn installation.
- Spacer rings fill the gap between the assembled frame and actuator case to protect the frame.
- Screw length must account for the combined horn/frame thickness; an overlong screw can damage the case or destroy the actuator during operation.
- The manual's side-tab mounting warning identifies a 3 mm mounting-depth constraint. This must be checked against the exact screw and frame stack-up; it is not permission to use a generic M3 screw of arbitrary length.

Source: https://emanual.robotis.com/docs/kr/dxl/x/xm540-w270/ (sections “혼 조립하기”, “프레임 조립하기”, “도면”).

CAD revision 0.2:
- New file: `ap02_finger_joint_clevis_rev02.scad`
- Corrected the pivot geometry so the two cheek bores and link bore share one Z-axis centerline.
- Added a coaxial pivot pin envelope.
- Compiled with OpenSCAD CGAL to STL successfully: 636 vertices, 327 facets, simple manifold result.
- This compile validates mesh generation only. It does not validate vendor fit, pin strength, bearing selection, fatigue life, or payload.

## 7. Source STEP retrieval status

The official manual lists the actuator STEP and three frame STEP files, but the web-readable page extraction exposes the filenames rather than a retrievable binary URL. A direct binary download was attempted in the working environment but did not succeed. Accordingly, no vendor STEP has been committed and no vendor geometry has been imported. This remains the blocking step before a dimensionally faithful assembly model.

## 8. Corrected boundary

Revision 0.2 is a geometrically coherent concept clevis around the published XM540 outer envelope. It is not a dimensionally compatible XM540 bracket. The manufacturer drawing must govern all motor mounting holes, horn spline, frame interfaces, screw lengths and engagement. Do not manufacture this revision.
