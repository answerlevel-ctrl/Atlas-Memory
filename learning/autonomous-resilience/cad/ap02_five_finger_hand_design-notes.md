# AP-02 Five-Finger Hand — CAD Design Notes

**Revision:** 0.1  
**CAD source:** [ap02_five_finger_hand_concept.scad](./ap02_five_finger_hand_concept.scad)  
**Units:** mm  
**Status:** Parametric geometry concept; not a fabrication release and not rated for lifting.

## 1. What was created

A parametric OpenSCAD assembly containing:
- One palm envelope: 220 × 165 × 42 mm.
- Four articulated fingers, each represented by three linked phalanx envelopes.
- One opposing thumb represented by two linked phalanx envelopes.
- Provisional 10 mm hinge-pin bores.
- Provisional four-hole 150 × 100 mm palm mounting pattern with 12 mm holes.
- Adjustable finger spread/curl and thumb angle parameters.

The geometry is intentionally simple and editable. It is suitable for layout discussion, proportions, and later CAD refinement.

## 2. Parameter table

| Parameter | Initial value | Meaning |
|---|---:|---|
| PALM_X | 220 | Palm width |
| PALM_Y | 165 | Palm length |
| PALM_Z | 42 | Palm thickness |
| PHALANX_W / boss envelope | 30 / 34 | Finger link nominal width / joint boss diameter |
| PHALANX_T | 22 | Finger link thickness |
| PIN_D | 10 | Provisional hinge bore diameter |
| FINGER_1 | 62 | Proximal phalanx length |
| FINGER_2 | 48 | Middle phalanx length |
| FINGER_3 | 34 | Distal phalanx length |
| THUMB_1 | 58 | Thumb proximal segment length |
| THUMB_2 | 43 | Thumb distal segment length |
| MOUNT_X × MOUNT_Y | 150 × 100 | Provisional palm mounting-hole spacing |

These are design-envelope values selected for a first editable model. They are not derived from a selected actuator, verified anatomy, ergonomic study, or load case.

## 3. Critical 250 kg requirement

The requested 250 kg single-hand payload is **not satisfied or demonstrated by this hand model**. The articulated fingers in this CAD are not a 250 kg load-bearing mechanism.

For a 250 kg payload, the hand must be redesigned around a positive-capture load path (for example, a mechanically retained lifting attachment or engineered clamp) so that the payload is supported by structural contact rather than finger friction alone. The final design requires:
- Defined payload geometry, centre of gravity, contact surfaces, and lifting orientation.
- Defined duty cycle, acceleration/deceleration, shock allowance, and required safety factors.
- Selected actuator and transmission models with manufacturer torque/speed/thermal data.
- Pin, bearing, shaft, link, palm, wrist adapter, and fastener calculations.
- Material specifications, heat treatment, tolerances, fatigue assessment, and inspection plan.
- Manufacturer-approved robot wrist load diagram and interface drawing.
- Independent risk assessment, guarding, safety-rated controls, and proof testing by qualified engineers.

No motor, gearbox, bearing, pin material, or fastener grade is selected in this revision. Inventing those part numbers without the load case and supplier data would create false precision.

## 4. How to open and inspect

1. Install OpenSCAD.
2. Open `ap02_five_finger_hand_concept.scad`.
3. Press F5 for preview and F6 for render.
4. Adjust the top-level parameters to inspect alternate proportions.
5. Export STL only for visualization or non-load-bearing fit mock-ups.

The source has been saved to GitHub and re-fetched for content verification. It has not been compiled by a local OpenSCAD executable or validated against physical hardware in this workflow.

## 5. Next engineering tasks

1. Define the payload interface and positive-capture strategy.
2. Obtain the selected robot's official wrist interface drawing and payload/inertia limits.
3. Choose one finger joint architecture: servo + reducer, electric cylinder/linkage, or tendon drive.
4. Select candidate motors and reducers from manufacturer catalogues, then calculate joint torque, speed, duty cycle, and thermal limits.
5. Replace placeholder joints with bearing seats, shoulder bolts/pins, retainers, cable paths, hard stops, and actuator mounts.
6. Export a neutral 3D format only after dimensions and interfaces are verified.
7. Run interference, kinematic, structural, fatigue, and safety reviews before fabrication.

## 6. Release statement

**Not for fabrication, lifting, or human interaction.** This revision is a dimensioned parametric concept model, not a certified or structurally validated 250 kg hand.
