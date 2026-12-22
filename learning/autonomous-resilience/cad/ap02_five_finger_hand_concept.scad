// AP-02 five-finger articulated hand — parametric CAD concept
// Units: mm. Open with OpenSCAD. F5 preview / F6 render / Export STL.
// REV 0.1 — geometry envelope only; NOT a 250 kg rated gripper or fabrication release.
// Dimensions below define a coherent printable/visual prototype envelope only.
// No material, pin, bearing, actuator, fatigue, grip, or structural rating is implied.
// A 250 kg load must be carried by a separately engineered positive-capture fixture
// and verified wrist/tool interface, not by friction from these fingers.
//
// Axes: palm lies in XY; fingers extend toward +Y; Z is hand thickness.
// Finger joints rotate about Z. All clearances and pin fits are provisional.

$fn = 48;

// Main envelope
PALM_X = 220;
PALM_Y = 165;
PALM_Z = 42;
PALM_CORNER_D = 24;

// Finger geometry
PHALANX_W = 30;
PHALANX_T = 22;
PIN_D = 10;
FINGER_1 = 62;
FINGER_2 = 48;
FINGER_3 = 34;
THUMB_1 = 58;
THUMB_2 = 43;
JOINT_BOSS_D = 34;

// Mounting interface (provisional pattern only)
MOUNT_HOLE_D = 12;
MOUNT_X = 150;
MOUNT_Y = 100;

SHOW_PINS = true;
SHOW_MOUNTING_HOLES = true;
FINGER_SPREAD = 0;  // degrees, illustrative only
FINGER_CURL_1 = 0;
FINGER_CURL_2 = 0;
THUMB_ANGLE = -52;
THUMB_CURL_1 = 0;
THUMB_CURL_2 = 0;

module rounded_plate(x,y,z,r){
  hull(){
    for(px=[-x/2+r,x/2-r])
      for(py=[-y/2+r,y/2-r])
        translate([px,py,0]) cylinder(d=2*r,h=z,center=true);
  }
}

module palm(){
  difference(){
    color([0.32,0.36,0.42])
      rounded_plate(PALM_X,PALM_Y,PALM_Z,PALM_CORNER_D);
    if(SHOW_MOUNTING_HOLES)
      for(x=[-MOUNT_X/2,MOUNT_X/2])
        for(y=[-MOUNT_Y/2,MOUNT_Y/2])
          translate([x,y,0]) cylinder(d=MOUNT_HOLE_D,h=PALM_Z+2,center=true);
  }
  // Provisional wrist-interface boss, not a manufacturer flange.
  color([0.22,0.25,0.30])
    translate([0,-PALM_Y/2+24,PALM_Z/2+9])
      cylinder(d=86,h=18);
}

module hinge_pin(){
  if(SHOW_PINS)
    color([0.72,0.74,0.77])
      cylinder(d=PIN_D,h=PHALANX_T+8,center=true);
}

module phalanx(length){
  // Link with a pin bore at both ends.
  difference(){
    color([0.78,0.56,0.22])
      hull(){
        translate([0,0,0]) cylinder(d=JOINT_BOSS_D,h=PHALANX_T,center=true);
        translate([0,length,0]) cylinder(d=JOINT_BOSS_D,h=PHALANX_T,center=true);
      }
    translate([0,0,0]) cylinder(d=PIN_D,h=PHALANX_T+2,center=true);
    translate([0,length,0]) cylinder(d=PIN_D,h=PHALANX_T+2,center=true);
  }
}

module finger(xpos, base_y, spread=0, curl1=0, curl2=0){
  translate([xpos,base_y,0]){
    rotate([0,0,spread]){
      hinge_pin();
      phalanx(FINGER_1);
      translate([0,FINGER_1,0]){
        hinge_pin();
        rotate([0,0,curl1]){
          phalanx(FINGER_2);
          translate([0,FINGER_2,0]){
            hinge_pin();
            rotate([0,0,curl2]){
              phalanx(FINGER_3);
              translate([0,FINGER_3,0]) hinge_pin();
            }
          }
        }
      }
    }
  }
}

module thumb(){
  translate([-PALM_X/2+18,-4,0])
    rotate([0,0,THUMB_ANGLE]){
      hinge_pin();
      phalanx(THUMB_1);
      translate([0,THUMB_1,0]){
        hinge_pin();
        rotate([0,0,THUMB_CURL_1]){
          phalanx(THUMB_2);
          translate([0,THUMB_2,0]) hinge_pin();
        }
      }
    }
}

module hand(){
  palm();
  // Four fingers distributed across the distal palm edge.
  for(i=[0:3]){
    xpos = (i-1.5)*43;
    finger(xpos,PALM_Y/2-14,FINGER_SPREAD,FINGER_CURL_1,FINGER_CURL_2);
  }
  thumb();
}

hand();

// Coordinate axes for CAD orientation reference.
color([0.9,0.1,0.1]) translate([0,0,PALM_Z/2+2]) cube([100,2,2],center=false);
color([0.1,0.7,0.1]) translate([0,0,PALM_Z/2+2]) cube([2,100,2],center=false);
color([0.1,0.2,0.9]) translate([0,0,PALM_Z/2+2]) cube([2,2,50],center=false);
