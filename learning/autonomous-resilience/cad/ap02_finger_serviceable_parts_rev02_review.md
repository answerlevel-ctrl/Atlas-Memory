# AP-02 Serviceable Finger Parts — Rev 0.2

**Source CAD:** [ap02_finger_serviceable_parts_rev02.scad](./ap02_finger_serviceable_parts_rev02.scad)  
**Purpose:** split the three-phalanx concept into independently exportable solids so geometry can be inspected and revised per component.

## Exportable parts

Run from the directory containing the SCAD file:

```sh
openscad -D 'PART="palm_adapter"' -o palm_adapter.stl ap02_finger_serviceable_parts_rev02.scad
openscad -D 'PART="clevis"' -o clevis.stl ap02_finger_serviceable_parts_rev02.scad
openscad -D 'PART="phalanx_58"' -o phalanx_58.stl ap02_finger_serviceable_parts_rev02.scad
openscad -D 'PART="phalanx_42"' -o phalanx_42.stl ap02_finger_serviceable_parts_rev02.scad
openscad -D 'PART="phalanx_32"' -o phalanx_32.stl ap02_finger_serviceable_parts_rev02.scad
openscad -D 'PART="pivot_pin"' -o pivot_pin.stl ap02_finger_serviceable_parts_rev02.scad
openscad -D 'PART="bearing_envelope"' -o bearing_envelope.stl ap02_finger_serviceable_parts_rev02.scad
```

Pivot axis is Y; link centerline is X. Bearing and pin export modules were corrected to use the Y axis in the final rev 0.2 source.

## Nominal geometry

| Part | Nominal geometry |
|---|---|
| Palm adapter | 64 × 54 × 18 mm; four provisional 8.5 mm holes |
| Clevis | 38 × 46 × 48 mm; two 10 mm cheeks; 26 mm clear gap |
| Proximal phalanx | 58 mm nominal center distance |
| Middle phalanx | 42 mm nominal center distance |
| Distal phalanx | 32 mm nominal center distance |
| Pivot pin | Ø12 × 52 mm plain pin envelope |
| Bearing envelope | Ø28 × 8 mm outer envelope, Ø12 bore |

Phalanx STL bounding lengths are larger than center distances because eye bosses extend beyond the pivot centers.

## Build and mesh checks

Each of the seven components was exported separately with OpenSCAD CGAL. All seven generated STL files; all were reported as Simple: yes for solids, and Trimesh checks reported watertight and consistent winding.

| Part | STL faces | Bounding dimensions (mm) |
|---|---:|---|
| Palm adapter | 1,564 | 64 × 54 × 18 |
| Clevis | 704 | 38 × 46 × 48 |
| Phalanx 58 | 1,340 | 85 × 22 × 28 |
| Phalanx 42 | 1,340 | 69 × 22 × 28 |
| Phalanx 32 | 1,340 | 59 × 22 × 28 |
| Pivot pin | 380 | 12 × 52 × 12 |
| Bearing envelope | 768 | 28 × 8 × 28 |

These checks only establish that each exported mesh is closed and consistently oriented. They do not establish that the parts fit together, that the bearing seats have correct fits, or that the assembly is strong enough.

## Engineering status and blockers

- This is still concept geometry, not a manufacturing drawing.
- Bearing envelope represents a nominal 6001-size bearing only; no manufacturer tolerance, internal geometry or fit class is modelled.
- No retaining rings, shaft shoulders, washers, fasteners or assembly access features are designed.
- The clevis, link and palm adapter have no material specification, machining tolerances or stress analysis.
- No actual ROBOTIS STEP geometry has been integrated.
- No actuator transmission, tendon routing, sensors, control or safe fail-state has been engineered.
- No physical prototype, proof test or payload rating exists.

**250 kg warning:** the finger is not rated to lift 250 kg. Its fingers may eventually guide or retain a payload, but a separately engineered positive-capture fixture and structural load path must carry the suspended weight, bypassing small finger actuators and their output bearings.
