// AP-02 independent-bearing finger joint, REV 0.3
// Units: mm. CAD architecture prototype; NOT a fabrication drawing.
// Vendor actuator envelope: ROBOTIS XM540-W270, 33.5 x 58.5 x 44 mm.
// Commercial bearing envelope: SKF 6001-2RSH, d12 x D28 x B8 mm.
// Bearing seats, pin, yoke and link are preliminary custom geometry. Fits/tolerances,
// material, shaft shoulders, retaining method, lubrication and fatigue are unresolved.
// Servo is shown as a separate actuator envelope; no unverified horn/frame interface
// is claimed. Load-bearing pivot is carried by two independent bearings, not servo.
// Absolutely not rated for 250 kg and not for manufacture.

$fn=96;
MOTOR_X=33.5; MOTOR_Y=58.5; MOTOR_Z=44;
BRG_ID=12; BRG_OD=28; BRG_W=8;
YOKE_W=54; YOKE_H=52; YOKE_T=10;
BEARING_CTR_Z=17;
PIN_D=12; PIN_LEN=48;
HUB_D=25; HUB_LEN=22;
LINK_W=22; LINK_T=14; LINK_L=82;
MOTOR_GAP=16;

module motor_envelope(){
  color([0.20,0.24,0.30])
    translate([-MOTOR_X/2,-MOTOR_Y/2,-MOTOR_Z/2])
      cube([MOTOR_X,MOTOR_Y,MOTOR_Z]);
  color([0.75,0.75,0.78])
    translate([0,MOTOR_Y/2+1,0]) rotate([90,0,0]) cylinder(d=18,h=2);
}
module bearing_model(){
  color([0.68,0.70,0.73]) difference(){
    cylinder(d=BRG_OD,h=BRG_W,center=true);
    cylinder(d=BRG_ID,h=BRG_W+1,center=true);
  }
  color([0.82,0.84,0.86]) difference(){
    cylinder(d=BRG_ID+3,h=BRG_W*0.72,center=true);
    cylinder(d=BRG_ID,h=BRG_W+1,center=true);
  }
}
module cheek(zc){
  difference(){
    color([0.58,0.63,0.70])
      translate([-YOKE_W/2,-YOKE_H/2,zc-YOKE_T/2])
        cube([YOKE_W,YOKE_H,YOKE_T]);
    translate([0,0,zc]) cylinder(d=BRG_OD,h=YOKE_T+1,center=true);
  }
}
module hub_and_link(){
  color([0.78,0.52,0.18]) difference(){
    union(){
      cylinder(d=HUB_D,h=HUB_LEN,center=true);
      translate([-LINK_W/2,HUB_D/2-4,-LINK_T/2])
        cube([LINK_W,LINK_L,LINK_T]);
    }
    cylinder(d=PIN_D+0.25,h=HUB_LEN+2,center=true);
  }
}
module pivot_pin(){
  color([0.78,0.80,0.83]) cylinder(d=PIN_D,h=PIN_LEN,center=true);
}
module assembly(){
  translate([-(YOKE_W/2+MOTOR_GAP+MOTOR_X/2),-4,0]) motor_envelope();
  cheek(-BEARING_CTR_Z);
  cheek(BEARING_CTR_Z);
  translate([0,0,-BEARING_CTR_Z]) bearing_model();
  translate([0,0,BEARING_CTR_Z]) bearing_model();
  hub_and_link();
  pivot_pin();
}
assembly();
