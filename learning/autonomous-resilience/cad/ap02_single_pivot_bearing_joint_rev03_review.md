# AP-02 Single Finger Pivot Assembly — Rev 0.3

**CAD source:** [ap02_single_pivot_bearing_joint_rev03.scad](./ap02_single_pivot_bearing_joint_rev03.scad)  
**Status:** dimensioned concept assembly with individually exported parts; not a manufacturing release.

## 1. Assembly architecture

- Fixed fork bracket with two coaxial bearing seats.
- Two nominal 6001-size bearing envelopes, 12 × 28 × 8 mm.
- Central rotating link hub, 25.6 mm wide, positioned between the fork cheeks.
- Two 1.2 mm spacer envelopes between the link hub and bearing inner-ring faces.
- Ø11.8 mm shoulder-pin envelope with Ø20 × 4 mm head and Ø10 × 8 mm threaded-end envelope.
- Simplified hex nut envelope at the threaded end.
- Fork mounting base with four provisional Ø9 mm holes.

Pivot axis is Y; the link extends along +X. The pin, link hub, spacers and bearing inner rings form the intended rotating stack; bearing outer rings are seated in the fixed fork cheeks.

## 2. Nominal stack-up

Along the pivot axis:
- Left bearing: Y = -22 to -14 mm.
- Left spacer: Y = -14 to -12.8 mm.
- Link hub: Y = -12.8 to +12.8 mm.
- Right spacer: Y = +12.8 to +14 mm.
- Right bearing: Y = +14 to +22 mm.
- Pin shoulder: Y = -22 to +22 mm.
- Pin head: Y = -26 to -22 mm.
- Thread envelope: Y = +22 to +30 mm.
- Nut envelope: Y = +22 to +30 mm.

This is a nominal geometric stack, not a tolerance stack analysis. The Ø11.8 pin, Ø12 bearing bore and Ø12.3 link/spacer bores are visualization dimensions only. Do not interpret them as a recommended fit.

## 3. Export and mesh verification

OpenSCAD CGAL exports were generated for fork.stl, link.stl, pin.stl, bearing.stl, spacer.stl, nut.stl and assembly.stl.

Individual part checks:
- All six individual component exports reported OpenSCAD Simple: yes.
- All six individual component meshes were watertight in Trimesh.
- All six individual component meshes had consistent winding.

Assembly export:
- OpenSCAD reported Simple: yes.
- Trimesh reported the assembly STL as multiple connected solids and not watertight as one single shell. This is expected for a multi-part assembly export; it is not a single printable body.
- Assembly mesh: 7,236 faces; six connected mesh components.

This verifies mesh generation only. It does not verify contact pressure, clearance under tolerance, bearing preload, torque transfer, structural strength or safe operation.

## 4. Critical unresolved mechanical details

1. **Anti-rotation:** the pin is not positively keyed to the link hub. Axial clamping friction alone must not be assumed to transmit design torque. Add a positively retained key, cross-pin or engineered clamp interface after stress analysis.
2. **Bearing retention:** no circlips, shoulders, covers or validated press-fit are designed.
3. **Pin retention:** the thread and nut are schematic envelopes; no thread form, grade, engagement length, locking method or preload is specified.
4. **Bearing model:** annular nominal envelope only, not an exact SKF internal geometry model.
5. **Material and strength:** no material, heat treatment, surface finish, fatigue calculation, shaft bending calculation or FEA.
6. **Mounting:** four Ø9 mm holes are provisional; no fastener specification or supporting palm structure is defined.
7. **Vendor actuator:** no ROBOTIS STEP file is integrated and no servo horn or output shaft is part of this load path.

## 5. Payload boundary

This joint is not rated for 250 kg. The articulated finger should guide or retain an object only. A separately engineered positive-capture fixture and structural load path must carry the suspended weight and bypass the finger servos. System validation must include robot wrist moment, tool mass, center of gravity, acceleration, emergency stop, shock and fatigue.

## 6. Next engineering gate

The next revision must add a positive anti-rotation feature and explicit bearing/shaft retention, then run a tolerance-stack and interference review. Only after the exact bearing, material and fastener choices are fixed should shaft, bearing-life, fastener and fatigue calculations be performed.
