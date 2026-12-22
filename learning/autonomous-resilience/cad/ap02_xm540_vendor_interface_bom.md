# AP-02 — XM540 Vendor Interface and Preliminary BOM

**Revision:** 0.2  
**Status:** Manufacturer-source research; interface geometry still pending STEP import.  
**Primary actuator:** ROBOTIS DYNAMIXEL XM540-W270-R, SKU 902-0133-000.

## 1. Manufacturer CAD source identified

ROBOTIS e-Manual drawing section lists these official downloadable source files:
- `XM,H,D-540.N101.I101.pdf` — dimensioned drawing
- `XM,H,D-540.N101.I101.dwg` — 2D CAD drawing
- `XM,H,D-540.N101.I101.STP` — 3D STEP model
- `fr13_h101.stp` — FR13-H101K hinge frame
- `fr13_s101.stp` — FR13-S101K side frame
- `fr13_s102.stp` — FR13-S102K side frame

Official source page:
https://emanual.robotis.com/docs/kr/dxl/x/xm540-w270/
The same model drawing set is listed on the official English manual:
https://emanual.robotis.com/docs/en/dxl/x/xm540-w270/

The existence and filenames are verified from the manufacturer manual. The binary CAD files have **not** yet been downloaded into this repository or inspected here. No STEP geometry is claimed to be embedded in the current OpenSCAD source.

## 2. Manufacturer-listed included parts

Official Korean product page identifies the package contents:
https://shop-kr.robotis.com/shop/item.php?it_id=902-0133-000

| Part | Qty | Purpose / note |
|---|---:|---|
| XM540-W270-R | 1 | Actuator |
| HN13-N101 | 1 | X540 standard horn |
| Thrust washer | 1 | Horn/case interface |
| Robot Cable-X4P 180 mm JST-JST | 1 | RS-485 cable |
| Robot Cable-X4P 180 mm Molex-JST | 1 | Conversion cable |
| Robot Cable-3P-Sync 160 mm | 1 | Dual-joint connector cable |
| WB M2.5×5 | 16 | Side-hole/frame assembly screws |
| WB M2.5×4 | 10 | Horn/frame assembly screws |
| WB M3×8 | 1 | Horn assembly screw |
| Spacer ring | 8 | Frame spacing/protection |

The exact screw application, stack-up and permissible engagement must be checked against the official drawing. Do not assume every included screw is used in the custom adapter.

## 3. Candidate commercial frame components

The manufacturer store lists:
- FR13-H101K Set — X540 hinge frame with idler; product page lists SKU family as a compatible accessory.
- FR13-S101K Set — X540 side frame.
- FR13-S102K Set — X540 side frame.
- HN13-I101 Set — X540 idler-bearing set.
- HN13-N101 Set — XH/XM540 standard horn.
- HNX540-C101 Set — XH/XM540 clamping horn.
- EPX540-BR101 Set — high-load option horn for XM/XH/XD540 output shaft.

These are candidate standard interfaces, not yet approved for this hand joint. In particular, the EPX540-BR101 marketing description does not itself establish a payload or allowable external moment. Obtain the technical drawing and load limits before relying on it.

## 4. Actuator rating boundary

The manufacturer product specification lists:
- 10.6 N·m stall torque at 12 V
- 4.4 A stall current at 12 V
- 30 rpm no-load speed at 12 V
- 33.5 × 58.5 × 44 mm overall envelope
- 165 g mass
- Continuous-operation torque/speed/current fields are shown as unavailable.

The manufacturer e-Manual warns that stall torque differs from continuous output and real-world performance. Therefore:
- Do not use 10.6 N·m as continuous design torque.
- Do not assume the actuator can support external bending or axial loads beyond its specified limits.
- Support finger-link radial loads with a separately designed bearing/pivot structure, not by overloading the servo output bearing.
- Do not treat the actuator as a 250 kg load-bearing component.

## 5. Interface integration sequence

1. Download official X540 STEP and PDF drawing.
2. Download FR13-H101K / S101K / S102K STEP models as candidate interfaces.
3. Import into a CAD kernel (FreeCAD or equivalent) and verify units, orientation and solid validity.
4. Measure mounting holes, depth, horn geometry, frame stack-up and clearances from source CAD.
5. Select a standard hinge-frame architecture where practical; avoid inventing hole coordinates.
6. Design a separate finger pivot bearing and link, with loads specified independently of the servo.
7. Verify fastener engagement, thread depth, interference, assembly access and cable routing.
8. Only then issue a dimensioned manufacturing drawing.

## 6. Verification status

- Manufacturer page and listed drawing filenames: verified by web research.
- Package screw/horn/cable list: verified against manufacturer product page.
- STEP binary download and geometry inspection: not yet done.
- Custom adapter fit: not verified.
- OpenSCAD compilation: not performed.
- Structural analysis and physical testing: not performed.
- 250 kg capacity: not established.
