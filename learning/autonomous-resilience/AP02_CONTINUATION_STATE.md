# AP-02 Continuation State

**Last updated:** 2026-12-23  
**Purpose:** Resume the AP-02 dual-arm / five-finger heavy-manipulation engineering work in a later conversation without relying on conversational memory alone.

## User's active requirement

Develop a physically buildable two-arm robot concept with five-finger hands. The stated target is **250 kg lifted by one hand**. The user requires concrete, dimensioned CAD and real component-level engineering, not prose-only concepts. Save each meaningful stage to this repository and verify the saved result by fetching it again.

**Important:** 250 kg is a system-level target, not a rating achieved by any current CAD. Never describe a concept, STL, nominal envelope, or mesh check as a load-rated or fabrication-approved design.

## Current engineering state

Latest completed CAD stage: **AP-02 single finger pivot assembly Rev 0.3**.

### Source and review

- CAD: [ap02_single_pivot_bearing_joint_rev03.scad](cad/ap02_single_pivot_bearing_joint_rev03.scad)
  - Blob SHA: `7e61287e20c9d819ee003f6e951ff0719ff6b277`
  - Last known commit: `f9a3ba79fe7d883096fcd71e561b08fc6e9959fc`
  - 2,828 characters.
- Review: [ap02_single_pivot_bearing_joint_rev03_review.md](cad/ap02_single_pivot_bearing_joint_rev03_review.md)
  - Blob SHA: `536b7fb200d026cc3c40a01d9f4015f77f99a5d2`
  - Last known commit: `0b69e24da3f8cacd7a4a769350eab3097cd2ec45`
  - 4,088 characters.

The source and review were fetched from the default branch on 2026-12-23 before this checkpoint was written. Their content matched the Rev 0.3 description below.

### Rev 0.3 architecture

- Fixed fork bracket with two cheeks, 10 mm each, 26 mm clear gap.
- Two nominal 6001 bearing envelopes: 12 × 28 × 8 mm.
- Central rotating link hub, 25.6 mm wide.
- Two 1.2 mm spacer envelopes.
- Ø11.8 mm shoulder-pin envelope, Ø20 × 4 mm head, Ø10 × 8 mm threaded-end envelope.
- Simplified hex nut envelope.
- Four provisional Ø9 mm mounting holes.
- Pivot axis Y; link extends +X.
- Export selector: fork, link, pin, bearing, spacer, nut, assembly.

### Verified geometry/export status

Previously generated with OpenSCAD at `/usr/bin/openscad`:

- Individual STL exports: fork, link, pin, bearing, spacer, nut.
- Assembly STL: separate multi-body assembly.
- All six individual component meshes reported OpenSCAD `Simple: yes`, Trimesh watertight true, and consistent winding true.
- Assembly reported OpenSCAD `Simple: yes`; it is a multi-body assembly and is not watertight as one shell. Trimesh reported 7,236 faces and six connected components.
- Local package: `/mnt/data/ap02/ap02_single_pivot_joint_rev03_parts.zip` (158,814 bytes).
- Local source: `/mnt/data/ap02/ap02_single_pivot_bearing_joint_rev03.scad`.

These are mesh/topology checks only. They are not interference, tolerance, strength, fatigue, bearing-life, fastener, or payload validation.

## Mandatory unresolved issues before any fabrication claim

1. **Positive anti-rotation:** pin and link hub currently have no positive torque-transmitting key. Friction from axial clamping is not an acceptable unverified assumption. Next revision should add a mechanically positive feature (e.g. cross-pin or key) and explicitly model its mating geometry.
2. **Bearing retention:** no validated outer-race shoulders, retaining plates, circlips, or press-fit design.
3. **Pin retention:** thread and nut are simplified envelopes only; no thread form, grade, engagement, locking method, or preload.
4. **Fits/tolerances:** Ø11.8 pin, Ø12 bearing bore, and Ø12.3 link/spacer bores are visualization values, not fit recommendations. Establish tolerance stack only after selecting exact components and manufacturing process.
5. **Bearing model:** annular envelope only, not exact manufacturer geometry.
6. **Materials and stress:** no material/heat treatment/surface finish, shaft bending, contact stress, fatigue, fastener, bearing-life, or FEA calculations.
7. **Mounting:** four Ø9 mm holes are provisional; no fastener or palm load-path specification.
8. **Actuator interface:** no ROBOTIS STEP model integrated; servo horn/output shaft is not part of a validated structural load path.
9. **250 kg system target:** this finger joint is not rated for 250 kg. Finger actuators must not carry suspended payload. Use a separately engineered positive-capture/load-bearing structure that bypasses small finger servos.

## Next task — resume here

Create **Rev 0.4** of the pivot assembly:

1. Start from Rev 0.3 source; preserve it unchanged.
2. Add a positive anti-rotation connection between the pivot pin and rotating link hub. Model all mating features in both parts, with clear access for assembly and removal. Do not claim strength without calculations.
3. Add explicit, serviceable bearing outer-race retention (for example, screw-fastened retainer plates) and a defined pin axial-retention arrangement. Avoid inventing standard circlip or fastener dimensions; label provisional dimensions and select actual catalog parts before release.
4. Recheck the axial stack so bearing inner rings, spacers, hub, pin head, retainer and locking hardware do not overlap unintentionally.
5. Export each component independently and the assembly with OpenSCAD CGAL.
6. Run mesh checks on every individual STL (simple/manifold, watertight, winding) and an interference/clearance review. Assembly STL being multi-body is expected; do not require one-shell watertightness.
7. Write a review document listing geometry, assumptions, checks, failures and unresolved calculations.
8. Commit both source and review to GitHub, then fetch both files and verify exact blob SHAs and key content. Do not claim success until re-fetch verification succeeds.

### Engineering sequence after Rev 0.4

- Freeze exact bearing manufacturer/model and obtain its official dimensional drawing.
- Freeze pin/shaft material, heat treatment and machining process.
- Calculate pin bending/shear, cross-pin/key bearing and shear stress, fork cheek bearing/tear-out, retainer screw loads, bearing static/dynamic life, fatigue and safety factors.
- Run tolerance stack and assembly/disassembly review.
- Only then consider a controlled prototype test fixture with load cells, guards, independent emergency stop and staged proof testing.
- Integrate actual actuator CAD only after obtaining and verifying the manufacturer's STEP/drawing. ROBOTIS XM540 stall torque must not be treated as continuous rated torque.
- Separately calculate the full arm/wrist/tool/payload load diagram. Robot nominal payload alone does not prove 250 kg capacity at the chosen reach, orientation, acceleration or custom tool.

## Related project files

- System requirements: [ap-02-dual-arm-heavy-manipulation-system.md](ap-02-dual-arm-heavy-manipulation-system.md)
- Dual-arm layout concept: [ap02_dual_arm_layout_concept.scad](cad/ap02_dual_arm_layout_concept.scad)
- Five-finger hand concept: [ap02_five_finger_hand_concept.scad](cad/ap02_five_finger_hand_concept.scad)
- Five-finger design notes: [ap02_five_finger_hand_design-notes.md](cad/ap02_five_finger_hand_design-notes.md)
- XM540 mount concept: [ap02_finger_joint_xm540_mount_concept.scad](cad/ap02_finger_joint_xm540_mount_concept.scad)
- XM540 vendor interface BOM: [ap02_xm540_vendor_interface_bom.md](cad/ap02_xm540_vendor_interface_bom.md)
- Independent bearing finger joint: [ap02_independent_bearing_finger_joint_rev03.scad](cad/ap02_independent_bearing_finger_joint_rev03.scad)
- Serviceable finger parts Rev 0.2: [ap02_finger_serviceable_parts_rev02.scad](cad/ap02_finger_serviceable_parts_rev02.scad)
- Three-phalanx assembly Rev 0.1 (known manifold warning): [ap02_three_phalanx_finger_assembly_rev01.scad](cad/ap02_three_phalanx_finger_assembly_rev01.scad)

## Operating rules for future continuation

- Treat this file as the handoff checkpoint; fetch it and the latest CAD/review before continuing.
- Keep revisions immutable: create Rev 0.4 files rather than silently overwriting Rev 0.3.
- Every meaningful engineering stage gets a source file, review note, GitHub commit, and fetch-back verification.
- Separate measured/catalog facts from provisional dimensions and engineering assumptions.
- Report exactly what was generated and checked. Never imply background execution, physical testing, vendor compatibility, or a 250 kg rating unless actually verified.
- Prioritize a working, inspectable CAD artifact over another high-level promise.
