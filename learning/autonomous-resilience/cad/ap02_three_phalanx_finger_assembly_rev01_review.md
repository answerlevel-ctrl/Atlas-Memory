# AP-02 Three-Phalanx Finger Assembly — Rev 0.1 Review

**CAD:** [ap02_three_phalanx_finger_assembly_rev01.scad](./ap02_three_phalanx_finger_assembly_rev01.scad)  
**Status:** articulated geometry prototype; not a fabrication release.

## Geometry represented
- Three links: proximal 58 mm, middle 42 mm, distal 32 mm (nominal center-to-center layout parameters).
- Three pivot locations: palm/root, proximal-to-middle and middle-to-distal.
- Each pivot is represented with a 12 mm pin and two nominal 12 × 28 × 8 mm bearing envelopes.
- XM540 envelope is shown separately from the structural pivot. The actuator is not represented as the load-bearing pivot shaft.
- Bend angles are illustrative pose parameters only, not an actuator control solution.

## Important geometric limitations
This revision is an assembly layout, not a true mechanical drawing:
- The bearing envelopes and clevises are not yet dimensioned with real press/slip fits.
- Link ends and clevises are simplified solids; the joint geometry needs a proper coaxial datum scheme and explicit shoulder/retainer details.
- The current STL export generated an OpenSCAD CGAL warning: “Simple: no” and “may not be a valid 2-manifold”. Trimesh reports a watertight combined mesh, but that does not override the CGAL warning. Treat the STL as a visualization/inspection artifact only; do not machine from it.
- Separate part exports and an interference/contact review are required before any manufacturing drawing.

## Load path and safety
A 250 kg suspended load is not an allowable use of this finger assembly. The articulated fingers should locate or retain the object while a separately engineered positive-capture fixture and structural frame carry the weight. The primary load path must bypass small finger servos and their output bearings.

Static weight alone:
`250 × 9.80665 = 2,451.7 N`

This excludes dynamics, impact, eccentricity, tool mass, wrist moment, fatigue and safety factors. No load rating or proof test exists.

## Build record
OpenSCAD CGAL STL export:
- Vertices reported by OpenSCAD: 5,741
- Facets reported by OpenSCAD: 3,927
- OpenSCAD “Simple”: no
- Export warning: possible invalid 2-manifold
- Trimesh combined STL: 5,725 vertices / 11,540 faces; watertight true; winding consistent true
- Bounding box: approximately 193.8 × 128.2 × 56 mm

Interpretation: mesh topology checks are inconsistent across tools; the OpenSCAD warning is retained as a blocking defect, not concealed.

## Next engineering gate
1. Rebuild the finger as separately exportable parts (palm bracket, clevis pair, pin, bearing seats, each phalanx).
2. Add explicit datum references and bearing fit tolerances based on SKF fit guidance and calculated loads.
3. Retrieve/import actual ROBOTIS STEP files before defining servo mounts.
4. Run interference, shaft bending, bearing life, fastener, fatigue and structural analyses.
5. Define actuator gearing/cable routing and safe fail-state retention.
