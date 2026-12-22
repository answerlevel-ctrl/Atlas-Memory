# AP-02 Independent-Bearing Finger Joint — Rev 0.3 Design Review

**CAD source:** [ap02_independent_bearing_finger_joint_rev03.scad](./ap02_independent_bearing_finger_joint_rev03.scad)  
**Status:** Compiled architecture mock-up; not a vendor-integrated assembly and not a fabrication release.

## 1. Design change

The previous concept allowed the small smart-servo output interface to appear to carry the finger pivot load. Rev 0.3 separates the functions:
- XM540 is shown only as an actuator envelope.
- Finger rotation is carried by a separate yoke, two bearing envelopes, a 12 mm pivot-pin envelope and a rotating hub/link.
- No horn spline, FR13 hinge frame, motor mounting hole or screw engagement is claimed to fit. Those still require manufacturer STEP geometry.

This is a mechanical architecture study, not proof of strength.

## 2. Identified catalogue bearing

**SKF 6001-2RSH** official product data:
- Bore: 12 mm
- Outside diameter: 28 mm
- Width: 8 mm
- Basic dynamic load rating C: 5.4 kN
- Basic static load rating C0: 2.36 kN

Official source: https://www.skf.com/uk/products/rolling-bearings/ball-bearings/deep-groove-ball-bearings/productid-6001-2RSH

The CAD uses only the nominal 12 × 28 × 8 mm envelope. It does not implement bearing internal geometry or production fit tolerances. The catalogue ratings are not an allowable payload rating for this custom assembly. Bearing life, equivalent dynamic load, static safety factor, shock, moment, shaft deflection, housing stiffness, fit, lubrication and contamination all remain to be calculated.

## 3. XM540 manufacturer's external-load note

The ROBOTIS XM540 e-Manual's specification table also lists “40 N (10 mm away from horn)” and “20 N” adjacent to the no-load speed rows. The extracted table does not preserve the column labels for these two values. They are recorded here as an unresolved manufacturer external-load note; do not assign radial/axial meanings without inspecting the dimensioned PDF or obtaining confirmation from ROBOTIS.

Official manual: https://emanual.robotis.com/docs/kr/dxl/x/xm540-w270/

The manual separately warns that stall torque is a momentary maximum and that the N-T performance graph is the more representative loaded operating measure. Do not design a continuous duty around stall torque.

## 4. 250 kg requirement — order-of-magnitude check

A 250 kg static mass has weight:

`W = m g = 250 × 9.80665 = 2,451.7 N`

That is only the static gravitational force. It excludes acceleration, impact, load eccentricity, grasp geometry, tool mass, robot wrist moment, emergency stopping, fatigue and safety factors. A human-like finger joint is not an appropriate primary load path for this requirement.

Required architecture:
1. A separately engineered positive-capture fixture / hook / clamp carries the 250 kg load.
2. The articulated fingers locate, guide or retain the object but do not carry the primary suspended weight.
3. The load path bypasses the XM540 output bearing and small finger actuators.
4. The wrist, arm, base, fasteners and fixture are rated as one system for the actual center of gravity and motion profile.
5. Independent mechanical retention and a safety-rated stop prevent release on power loss or control fault.

No 250 kg rating is established by this design.

## 5. CAD build and mesh checks

OpenSCAD CGAL export command:
`openscad -o ap02_independent_bearing_finger_joint_rev03.stl ap02_independent_bearing_finger_joint_rev03.scad`

Observed build output:
- 2,006 vertices
- 1,018 facets
- 4 volumes
- Simple: yes
- STL inspected with trimesh: watertight = true; winding consistent = true
- Bounds: X 103.5 mm, Y 123.75 mm, Z 48 mm

This validates only that the conceptual solids produce a watertight STL mesh. It does not validate mechanical assembly, manufacturability, interference, material strength or load capacity.

## 6. Blocking work

1. Retrieve the official ROBOTIS X540 STEP and FR13-H101K / S101K / S102K STEP files from the official download center. The files are listed in the official manual and download center, but binary retrieval was not successful in the current execution environment.
2. Import actual vendor geometry into a CAD kernel and inspect valid solids, units and mounting geometry.
3. Obtain the exact bearing seat fits and shaft/retainer design from engineering calculations.
4. Select shaft material and heat treatment; calculate bending, shear, bearing contact, fatigue and deflection.
5. Validate the complete mechanism by simulation and controlled proof testing with guarding.

## 7. Verification honesty

- CAD source committed to GitHub: yes.
- OpenSCAD STL export: yes.
- Watertight mesh check: yes.
- Official vendor STEP imported: no.
- Real fastener fit: no.
- Structural FEA / fatigue validation: no.
- Physical test: no.
- 250 kg capacity: no.
