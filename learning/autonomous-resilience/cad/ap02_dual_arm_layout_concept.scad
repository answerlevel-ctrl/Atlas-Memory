// AP-02 Dual-arm heavy manipulation layout — CONCEPTUAL ENVELOPE MODEL
// Units: millimetres. Open with OpenSCAD; F6 render; export STL for visualization.
// This is NOT a manufacturer-accurate FANUC model and NOT a fabrication/installation drawing.
// Do not use its dimensions for foundations, anchors, robot mounting, payload approval,
// collision safety, or lifting operations. Replace envelopes with vendor STEP models and
// vendor-approved installation/load data before engineering release.
//
// Coordinate system: floor XY, Z upward. Two arm base origins are separated by BASE_SPACING.
// The links are simplified visual placeholders; joint angles below are illustrative only.

$fn = 48;
BASE_SPACING = 6000;       // preliminary layout assumption, not validated
BASE_DIA = 900;            // placeholder pedestal envelope, not mounting footprint
BASE_HEIGHT = 650;         // placeholder
LINK_RAD = 115;            // visualization only
ARM1 = 650; ARM2 = 900; ARM3 = 700; ARM4 = 400;
REACH_REF = 2655;          // stated product reach reference; not a swept-volume guarantee
SHOW_REACH = true;
SHOW_FLOOR = true;

module floor_grid(){
  color([0.82,0.84,0.86]) translate([-4000,-3500,-30]) cube([12000,7000,30]);
  for(x=[-3000:500:8000])
    color([0.65,0.68,0.70,0.35]) translate([x,-3500,1]) cube([2,7000,1]);
  for(y=[-3000:500:3500])
    color([0.65,0.68,0.70,0.35]) translate([-4000,y,1]) cube([12000,2,1]);
}
module pedestal(){
  color([0.25,0.28,0.32]) cylinder(d=BASE_DIA,h=BASE_HEIGHT);
  color([0.48,0.50,0.53]) translate([0,0,BASE_HEIGHT]) cylinder(d=520,h=160);
}
module link_between(a,b,r=LINK_RAD){
  hull(){
    translate(a) sphere(r=r);
    translate(b) sphere(r=r);
  }
}
module arm_placeholder(mirror_side=1, pose=[0,0,0,0]){
  // Abstract six-axis articulated arm. Dimensions are deliberately illustrative.
  // Use actual manufacturer STEP geometry for accurate interference studies.
  rotate([0,0,pose[0]]) {
    color([0.92,0.55,0.08]) translate([0,0,BASE_HEIGHT+160]) cylinder(d=360,h=220);
    link_between([0,0,BASE_HEIGHT+270],[0,0,BASE_HEIGHT+270+ARM1],125);
    translate([0,0,BASE_HEIGHT+270+ARM1]) {
      color([0.95,0.62,0.12]) sphere(r=155);
      rotate([0,pose[1],0]){
        link_between([0,0,0],[ARM2,0,0],LINK_RAD);
        translate([ARM2,0,0]) {
          color([0.95,0.62,0.12]) sphere(r=135);
          rotate([0,pose[2],0]){
            link_between([0,0,0],[ARM3,0,0],LINK_RAD*0.82);
            translate([ARM3,0,0]){
              color([0.95,0.62,0.12]) sphere(r=110);
              rotate([pose[3],0,0]){
                link_between([0,0,0],[ARM4,0,0],LINK_RAD*0.65);
                translate([ARM4,0,0]) wrist_and_tool();
              }
            }
          }
        }
      }
    }
  }
}
module wrist_and_tool(){
  color([0.25,0.30,0.36]) sphere(r=105);
  color([0.22,0.24,0.27]) translate([0,0,-65]) cylinder(d=180,h=130);
  // Generic palm + five finger placeholders; no grip/load rating implied.
  color([0.35,0.38,0.42]) translate([0,0,-150]) cube([210,180,55],center=true);
  for(i=[-2:2]){
    translate([65,i*34,-205]) color([0.55,0.58,0.62])
      rotate([0,18,0]) cube([28,24,110],center=true);
  }
  translate([-105,0,-205]) color([0.55,0.58,0.62])
    rotate([0,-35,0]) cube([28,24,100],center=true);
}
module reach_envelope(x0){
  if(SHOW_REACH)
    color([0.15,0.55,0.95,0.10])
      translate([x0,0,BASE_HEIGHT+REACH_REF/2])
        sphere(r=REACH_REF);
}
module robot_station(x0, side){
  translate([x0,0,0]){
    pedestal();
    reach_envelope(0);
    arm_placeholder(1,[side*18,-28,42,10]);
  }
}
if(SHOW_FLOOR) floor_grid();
robot_station(-BASE_SPACING/2,1);
robot_station(BASE_SPACING/2,-1);

// Central nominal work zone (layout assumption only)
color([0.1,0.75,0.35,0.16])
  translate([-1400,-900,2]) cube([2800,1800,4]);

// Dimension markers: base centre spacing
color([0.05,0.05,0.05])
  translate([-BASE_SPACING/2,-1600,5]) cube([BASE_SPACING,12,12]);
for(x=[-BASE_SPACING/2,BASE_SPACING/2])
  color([0.05,0.05,0.05]) translate([x,-1650,5]) cylinder(d=45,h=20);
