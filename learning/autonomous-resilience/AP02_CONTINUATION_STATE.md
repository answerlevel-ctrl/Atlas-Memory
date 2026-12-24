# AP-02 Continuation State

**Last updated:** 2026-12-25  
**Purpose:** Resume AP-02 dual-arm / five-finger heavy-manipulation engineering from verified repository artifacts.

## User's active requirement

Develop a physically buildable two-arm robot concept with five-finger hands. The stated target is **250 kg lifted by one hand**. The user requires concrete, dimensioned CAD and component-level engineering rather than prose-only concepts.

**Safety and status boundary:** 250 kg is a system-level target, not a rating achieved by any current CAD. No concept model, STL, nominal bearing envelope, mesh check, or vendor stall-torque value is a load rating or fabrication approval. The finger actuators must not be treated as the suspended-load path.

## Current engineering state

Latest CAD stage: **AP-02 single finger pivot assembly Rev 0.4 — concept geometry and mesh checks completed; not a manufacturing release.**

### Immutable prior revision

- Rev 0.3 source: [ap02_single_pivot_bearing_joint_rev03.scad](cad/ap02_single_pivot_bearing_joint_rev03.scad)
- Rev 0.3 review: [ap02_single_pivot_bearing_joint_rev03_review.md](cad/ap02_single_pivot_bearing_joint_rev03_review.md)
- Rev 0.3 remains unchanged.

### Rev 0.4 source and review

- CAD: [ap02_single_pivot_bearing_joint_rev04.scad](cad/ap02_single_pivot_bearing_joint_rev04.scad)
- Review: [ap02_single_pivot_bearing_joint_rev04_review.md](cad/ap02_single_pivot_bearing_joint_rev04_review.md)
- CAD blob SHA after fetch-back: `f127bdacbcf4f697c6882b993a9f9625f62be211`
- Review blob SHA after fetch-back: `4449497c7a226e27bc06d687c68a0871ad36bbec`

### Rev 0.4 architecture changes

1. Added a transverse Ø3.0 nominal cross-bolt and matching Ø3.2 holes through the link hub and Ø11.8 pivot pin for positive torque transfer. Strength and fatigue are unverified.
2. Added two Ø48 × 2.5 ring-shaped outer-race retainer plates with Ø24.4 apertures and three screw locations per plate.
3. Added a provisional Ø10 threaded-end envelope, Ø18 × 1.5 washer, main nut envelope, and jam-nut envelope for axial retention. Thread form, pitch, grade, preload, and locking performance are not modeled.
4. Shifted bearing centres to Y=±19 and increased both spacers to 2.2 mm so the 25.6 mm hub plus both spacers spans the bearing inner faces at ±15.
5. Moved the base mounting-hole pattern from Y=±22 to Y=±16 to correct the previous concept's edge-overrun geometry.

### Verified CAD/export status

Executed in the available runtime using OpenSCAD and Trimesh 4.11.1:

- Assembly CGAL render: OpenSCAD `Simple: yes`.
- Assembly STL: 24,236 faces, 13 connected components; not watertight as a single shell because it is a multi-part assembly. This is expected and is not a failure by itself.
- All 12 individual part exports: OpenSCAD `Simple: yes`; Trimesh `watertight=True`, `winding=True`, one connected component each.
- Individual parts: fork, link, pin, bearing, spacer, axial_washer, axial_nut, axial_jam_nut, retainer_plate, retainer_screw, anti_rotation_bolt, anti_rotation_nut.
- Selected dimensional interfaces were checked manually: bearing-seat clearance, retainer overlap, hub/spacer/bearing axial stack, pin-head/nut clearance through the retainer aperture, and cross-bolt hole clearance.
- A full tolerance-stack, automated collision analysis, material analysis, structural FEA, fatigue calculation, bearing-life calculation, or physical test was **not** performed.
- An OpenSCAD PNG preview attempt crashed; no preview image is claimed.

These checks establish only that the concept CAD and exported meshes are geometrically generated and topologically usable. They do not establish fit, strength, durability, safe operation, vendor compatibility, or lifting capability.

## Mandatory unresolved engineering work

1. **Bearing selection:** the model uses only a nominal 6001-size envelope. Select an exact manufacturer/model and obtain its official drawing, internal geometry, static/dynamic ratings, and fit recommendations.
2. **Pin and cross-bolt:** specify material, heat treatment, surface finish, actual thread and fastener grade; calculate pin bending/shear, cross-bolt shear, bearing stress around the transverse hole, stress concentration, and fatigue.
3. **Retainer system:** calculate plate bending, bearing outer-ring contact, screw loads, thread engagement, loosening resistance, and service access.
4. **Fork and base:** calculate cheek bearing stress/tear-out, base bending, mounting-bolt loads, and edge distances. The current dimensions remain provisional.
5. **Fits and tolerances:** establish a full tolerance stack using the selected bearing and actual manufacturing processes. Review assembly/disassembly and tool access.
6. **Actuator integration:** obtain and inspect the official ROBOTIS STEP/drawing files before integrating geometry. Do not use XM540 stall torque as continuous rated torque or as a structural load path.
7. **System load path:** separately verify the arm/wrist/tool/payload load diagram against OEM load-versus-reach, moment, inertia, acceleration, and duty-cycle limits. A 250 kg suspended load must be carried by an independently engineered positive-capture structure that bypasses small finger servos.

## Next task — resume here

1. Select the exact candidate 6001 bearing and obtain the official manufacturer drawing.
2. Freeze the cross-bolt and pin material/fastener choices.
3. Perform hand calculations for pin, cross-bolt, retainer screws/plates, fork cheeks, and base before any further geometry is called buildable.
4. Complete tolerance-stack and assembly access review.
5. Only after calculations and independent engineering review should a guarded, instrumented prototype test plan be considered.

## Related project files

- System requirements: [ap-02-dual-arm-heavy-manipulation-system.md](ap-02-dual-arm-heavy-manipulation-system.md)
- Dual-arm layout concept: [ap02_dual_arm_layout_concept.scad](cad/ap02_dual_arm_layout_concept.scad)
- Five-finger hand concept: [ap02_five_finger_hand_concept.scad](cad/ap02_five_finger_hand_concept.scad)
- XM540 vendor interface BOM: [ap02_xm540_vendor_interface_bom.md](cad/ap02_xm540_vendor_interface_bom.md)
- 36-month resilience roadmap: [plan-04-36-month-execution-roadmap.md](plan-04-36-month-execution-roadmap.md)

## Operating rules

- Fetch this checkpoint, the latest CAD, and its review before continuing.
- Keep revisions immutable.
- Separate measured/catalog facts from provisional dimensions and assumptions.
- Re-fetch every saved artifact and verify its contents.
- Report exactly what was generated and checked; never imply physical testing, OEM compatibility, or a 250 kg rating unless verified.
