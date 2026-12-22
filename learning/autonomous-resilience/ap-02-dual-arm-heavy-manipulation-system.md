# AP-02 — Dual-Arm, Five-Finger Heavy Manipulation System

**Project:** Atlas Physical Intelligence  
**Document status:** Preliminary engineering requirements and layout basis  
**Revision:** 0.1  
**Date:** 2026-12-23  
**Fabrication status:** NOT RELEASED — this document is not a fabrication drawing, certified structural design, or validated robot configuration.

## 1. User requirement

The requested platform has two arms and articulated five-finger hands. The stated lifting target is **250 kg with one hand**. This is treated as a required design load, not as a verified capability of any selected robot. The user has not specified the payload centre of gravity, grasp geometry, duty cycle, acceleration, reach at load, or whether the second arm must simultaneously carry another 250 kg. Therefore, a 500 kg simultaneous system rating is **not assumed**.

The system is intended for lawful, supervised industrial manipulation. It must not be operated around people until an integrator completes the required risk assessment, safeguarding, commissioning, and validation.

## 2. Architecture decision

Use commercially manufactured industrial robot arms as the initial motion platform rather than designing high-torque joints from scratch. Develop the five-finger end effector, perception, offline planning, data logging, and maintenance knowledge as separate modules.

Candidate arm family discussed: **FANUC M-900iB/360E**. This is a candidate for OEM feasibility review only. No arm is approved by this document. Before procurement, obtain current OEM documents and verify:
- payload-versus-reach and wrist moment/inertia diagrams;
- permitted wrist load, centre of gravity, tool mass and inertia;
- exact mounting interface and installation envelope;
- robot/controller configuration and safety options;
- operating speed, duty cycle, environmental limits and foundation requirements.

A nominal payload figure alone does not prove that a 250 kg payload can be handled at the required reach with a five-finger hand attached.

## 3. Preliminary plan-view layout basis

The following are **layout assumptions for a first CAD study**, not OEM installation dimensions:
- left and right robot base reference points: X = -3000 mm and +3000 mm;
- base centre-to-centre spacing: 6000 mm;
- nominal reach reference circle: radius 2655 mm, subject to confirmation against the exact OEM model and configuration;
- central shared work-zone placeholder: 2800 mm × 1800 mm;
- safety perimeter: not dimensioned for construction; must be determined by a machinery risk assessment and validated safeguarding design.

The reach circle is a geometric reference only. It is not the actual swept volume, collision-free workspace, or permitted loaded workspace. The final CAD assembly must use the OEM robot geometry and motion limits.

## 4. Preliminary load calculations

For a 250 kg payload, gravitational force is:

`F = m g = 250 × 9.81 = 2452.5 N`

Payload-only static moment about a reference axis is:

| Horizontal offset | Payload-only static moment |
|---:|---:|
| 0.5 m | 1.226 kN·m |
| 1.0 m | 2.453 kN·m |
| 1.5 m | 3.679 kN·m |
| 2.0 m | 4.905 kN·m |
| 2.655 m | 6.511 kN·m |

These values exclude the hand, adapter, wrist tooling, cable dress, arm-link masses, acceleration, deceleration, impact, eccentricity, and dynamic effects. They are not motor sizing values and must not be used to select motors, reducers, bearings, bolts, or foundations.

For a valid design, calculate the complete mass and inertia properties of the tool and payload, then compare them with the OEM load diagrams and dynamic limits. Any structural components designed in-house require appropriate load cases, material specifications, fatigue assessment, fastener calculations, and independent engineering review.

## 5. Five-finger end-effector concept

The requested hand is a dexterous five-finger manipulator, but a 250 kg lifting task must not rely on fingertip friction alone. Separate the functions:
1. **Load-bearing attachment / cradle / clamp:** carries the heavy payload through a mechanically retained load path.
2. **Five articulated fingers:** provide positioning, contact, stabilisation, and fine manipulation within a separately rated force envelope.
3. **Wrist adapter:** connects the tool to the robot using the exact OEM-approved interface and fasteners.
4. **Sensing:** joint position, actuator current/torque estimate, contact sensing, and tool/payload identification as appropriate.
5. **Fail-safe retention:** loss of power must not cause an uncontrolled dropped load; the detailed mechanism requires a qualified end-effector design review.

No finger actuator, motor, gearbox, bearing, material thickness, fastener size, or machining tolerance is selected in this revision. Those choices depend on the required finger forces, geometry, speed, duty cycle, and validated load path. Inventing part numbers or dimensions would create false precision.

## 6. CAD deliverables required before fabrication

The AP-02 CAD package is not complete until it contains:
- native parametric assembly with named components and coordinate systems;
- neutral 3D exchange model (STEP) for each approved component and full assembly;
- 2D manufacturing drawings (DXF/PDF) with dimensions, tolerances, datums, materials, finishes, and revision blocks;
- OEM robot geometry and installation envelope imported from authorized manufacturer files;
- tool-centre-point and payload centre-of-gravity definitions;
- full mass and inertia report for each tool configuration;
- collision and reach study for both arms, including singularities and restricted zones;
- hand subassembly drawings, actuator and transmission datasheets, and validated load path;
- foundation and anchoring design by a qualified structural engineer;
- electrical schematics, controller I/O, safety architecture, and risk assessment;
- BOM with manufacturer, exact part number, quantity, datasheet, supplier, and substitution rules;
- assembly, inspection, commissioning, and proof-test procedures.

## 7. Required design inputs still missing

The following must be resolved before detailed sizing:
- payload dimensions and shape;
- payload centre of gravity and allowable grasp/contact surfaces;
- required reach while carrying 250 kg;
- whether 250 kg is a one-arm rating only or both arms must each carry 250 kg simultaneously;
- required lift height and motion speed/acceleration;
- duty cycle and expected service life;
- hand opening, finger lengths, number of joints, and dexterity requirements;
- whether the heavy-load attachment is a cradle, clamp, hook, or other positive-retention tool;
- installation site slab/foundation data and available floor area;
- power supply, controller placement, environmental conditions, and budget.

## 8. Safety and release gates

No fabrication or live-load test is authorized by this concept document. Before operation, the system integrator must complete applicable machinery risk assessment and safeguarding, including emergency stops, safe motion limits, protective separation, interlocked guarding, load-retention failure analysis, safe recovery, and commissioning validation. Standards applicability must be determined by the responsible integrator for the installation jurisdiction.

Progression gates:
- **G0 — Requirements frozen:** payload, reach, duty cycle, geometry and site data complete.
- **G1 — OEM feasibility:** written confirmation that the selected robot configuration can carry the complete tool-plus-payload mass and inertia over the required workspace.
- **G2 — Detailed design:** CAD, calculations, BOM, electrical and safety design independently reviewed.
- **G3 — Empty-tool commissioning:** safeguarding and motion tests pass without payload.
- **G4 — Controlled load validation:** staged tests under an approved test plan and exclusion zone.
- **G5 — Operational release:** documented inspection, validation, training and maintenance plan accepted by the responsible integrator.

## 9. Current artifact status

This repository entry records the engineering requirements and preliminary layout assumptions only. It does **not** contain a generated STEP assembly, a validated DXF manufacturing drawing, a complete BOM, or verified motor/gearbox selections. Those artifacts must be created from OEM CAD and datasheets and then checked for geometric, kinematic, structural, electrical, and safety consistency.

The next concrete task is to obtain the exact OEM installation/geometry and load-diagram files, freeze the missing payload and workspace requirements, and build the parametric CAD assembly from those controlled source files.
