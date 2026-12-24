// AP-02 single finger pivot assembly — REV 0.4
// Units: mm. Parametric concept geometry ONLY; NOT for manufacture or lifting.
// Rev 0.4 adds a transverse anti-rotation fastener and serviceable outer-race
// retainer plates. All custom dimensions and fasteners remain provisional.
// No 250 kg rating, strength, fatigue, bearing-life, or safety claim is made.
// Pivot axis = Y; link extends +X; anti-rotation fastener axis = Z.

$fn=96;
PART="assembly"; // fork, link, pin, bearing, spacer, axial_washer, axial_nut, axial_jam_nut, retainer_plate, retainer_screw, anti_rotation_bolt, anti_rotation_nut, assembly

GAP=26; CHEEK_T=10; CHEEK_H=58; CHEEK_X=56;
BASE_X=64; BASE_T=12; BEARING_OD=28; BEARING_ID=12; BEARING_W=8;
BEARING_SEAT_CLEAR=0.20; RETAINER_ID=24.4; RETAINER_OD=48; RETAINER_T=2.5;
PIN_D=11.8; PIN_THREAD_D=10; PIN_HEAD_D=20; PIN_HEAD_T=4;
PIN_SHOULDER_LEN=46; THREAD_LEN=16;
LINK_LEN=82; LINK_WIDTH=22; LINK_THICK=14; HUB_D=24; HUB_W=25.6; SPACER_W=2.2;
BASE_HOLE_D=9;
RET_SCREW_D=2.4; RET_SCREW_HEAD_D=5.5; RET_SCREW_HEAD_T=2.5; RET_SCREW_LEN=8;
ANTI_BOLT_D=3; ANTI_BOLT_HEAD_D=5.5; ANTI_BOLT_HEAD_T=2; ANTI_BOLT_LEN=28;
ANTI_NUT_CIRC_D=6.35; ANTI_NUT_T=2.4; ANTI_HOLE_D=3.2;
AXIAL_NUT_CIRC_D=19.63; AXIAL_NUT_T=8; JAM_NUT_T=5;
AXIAL_WASHER_OD=18; AXIAL_WASHER_ID=10.5; AXIAL_WASHER_T=1.5;

function ret_x(i) = i==0 ? 20.5 : -10.25;
function ret_z(i) = i==0 ? 0 : (i==1 ? 17.75 : -17.75);
module y_cyl(d,h){ rotate([90,0,0]) cylinder(d=d,h=h,center=true); }
module z_cyl(d,h){ cylinder(d=d,h=h,center=true); }
module bearing(){
 color([0.70,0.72,0.76]) difference(){ y_cyl(BEARING_OD,BEARING_W); y_cyl(BEARING_ID,BEARING_W+1); }
}
module fork(){
 difference(){
  color([0.48,0.56,0.66]) union(){
   translate([-CHEEK_X/2,-GAP/2-CHEEK_T,-CHEEK_H/2]) cube([CHEEK_X,CHEEK_T,CHEEK_H]);
   translate([-CHEEK_X/2,GAP/2,-CHEEK_H/2]) cube([CHEEK_X,CHEEK_T,CHEEK_H]);
   translate([-BASE_X/2,-(GAP/2+CHEEK_T),-CHEEK_H/2-BASE_T]) cube([BASE_X,GAP+2*CHEEK_T,BASE_T]);
  }
  translate([0,-(GAP/2+CHEEK_T/2+1),0]) y_cyl(BEARING_OD+BEARING_SEAT_CLEAR,CHEEK_T+1);
  translate([0, (GAP/2+CHEEK_T/2+1),0]) y_cyl(BEARING_OD+BEARING_SEAT_CLEAR,CHEEK_T+1);
  // Provisional tapped-hole pilot envelopes for three retainer screws per cheek.
  for(side=[-1,1],i=[0:2])
   translate([ret_x(i),side*(GAP/2+CHEEK_T-2.75),ret_z(i)]) y_cyl(2.5,5.5);
  for(x=[-22,22],y=[-16,16]) translate([x,y,-CHEEK_H/2-BASE_T/2]) cylinder(d=BASE_HOLE_D,h=BASE_T+1,center=true);
 }
}
module link(){
 color([0.82,0.56,0.22]) difference(){
  union(){ y_cyl(HUB_D,HUB_W); hull(){ translate([24,0,0]) cube([48,LINK_WIDTH,LINK_THICK],center=true); translate([LINK_LEN,0,0]) cube([LINK_WIDTH,LINK_WIDTH,LINK_THICK],center=true); } }
  y_cyl(PIN_D+0.3,HUB_W+1);
  // Cross-bolt clearance through the hub, perpendicular to pivot axis.
  z_cyl(ANTI_HOLE_D,HUB_D+2);
 }
}
module pin(){
 color([0.78,0.80,0.84]) difference(){
  union(){
   y_cyl(PIN_D,PIN_SHOULDER_LEN);
   translate([0,-(PIN_SHOULDER_LEN/2+PIN_HEAD_T/2),0]) y_cyl(PIN_HEAD_D,PIN_HEAD_T);
   translate([0,PIN_SHOULDER_LEN/2+THREAD_LEN/2,0]) y_cyl(PIN_THREAD_D,THREAD_LEN);
  }
  // Matching transverse bore: positive torque transfer is via bolt, not clamp friction.
  z_cyl(ANTI_HOLE_D,PIN_D+2);
 }
}
module spacer(){ color([0.68,0.70,0.72]) difference(){ y_cyl(16,SPACER_W); y_cyl(PIN_D+0.3,SPACER_W+1); } }
module axial_washer(){ color([0.64,0.66,0.69]) difference(){ y_cyl(AXIAL_WASHER_OD,AXIAL_WASHER_T); y_cyl(AXIAL_WASHER_ID,AXIAL_WASHER_T+1); } }
module axial_nut(){ color([0.72,0.74,0.77]) difference(){ rotate([90,0,0]) cylinder(d=AXIAL_NUT_CIRC_D,h=AXIAL_NUT_T,$fn=6,center=true); y_cyl(PIN_THREAD_D+0.3,AXIAL_NUT_T+1); } }
module axial_jam_nut(){ color([0.62,0.65,0.69]) difference(){ rotate([90,0,0]) cylinder(d=AXIAL_NUT_CIRC_D,h=JAM_NUT_T,$fn=6,center=true); y_cyl(PIN_THREAD_D+0.3,JAM_NUT_T+1); } }
module retainer_plate(){
 color([0.35,0.58,0.68]) difference(){
  y_cyl(RETAINER_OD,RETAINER_T);
  y_cyl(RETAINER_ID,RETAINER_T+1);
  for(i=[0:2]) translate([ret_x(i),0,ret_z(i)]) y_cyl(3.4,RETAINER_T+1);
 }
}
module retainer_screw(){
 color([0.22,0.24,0.27]) union(){
  y_cyl(RET_SCREW_D,RET_SCREW_LEN);
  translate([0,RET_SCREW_LEN/2+RET_SCREW_HEAD_T/2,0]) y_cyl(RET_SCREW_HEAD_D,RET_SCREW_HEAD_T);
 }
}
module anti_rotation_bolt(){
 color([0.20,0.22,0.25]) union(){
  translate([0,0,1.2]) z_cyl(ANTI_BOLT_D,26.5);
  translate([0,0,-13.05]) z_cyl(ANTI_BOLT_HEAD_D,ANTI_BOLT_HEAD_T);
 }
}
module anti_rotation_nut(){
 color([0.30,0.32,0.35]) difference(){ cylinder(d=ANTI_NUT_CIRC_D,h=ANTI_NUT_T,$fn=6,center=true); z_cyl(ANTI_BOLT_D+0.3,ANTI_NUT_T+1); }
}
module assembly(){
 fork();
 translate([0,-(GAP/2+CHEEK_T/2+1),0]) bearing();
 translate([0, (GAP/2+CHEEK_T/2+1),0]) bearing();
 // Outboard plates overlap the bearing outer-ring OD; inner aperture clears the pin head/nuts.
 translate([0,-(GAP/2+CHEEK_T+RETAINER_T/2+0.05),0]) retainer_plate();
 translate([0, (GAP/2+CHEEK_T+RETAINER_T/2+0.05),0]) retainer_plate();
 for(side=[-1,1],i=[0:2]){
  translate([ret_x(i),side*(GAP/2+CHEEK_T+RETAINER_T-RET_SCREW_LEN/2+0.10),ret_z(i)]) if(side<0) mirror([0,1,0]) retainer_screw(); else retainer_screw();
 }
 link();
 translate([0,-13.9,0]) spacer();
 translate([0, 13.9,0]) spacer();
 pin();
 // Washer and two nuts provide a provisional serviceable axial clamp/lock arrangement.
 translate([0,23+AXIAL_WASHER_T/2,0]) axial_washer();
 translate([0,23+AXIAL_WASHER_T+AXIAL_NUT_T/2,0]) axial_nut();
 translate([0,23+AXIAL_WASHER_T+AXIAL_NUT_T+JAM_NUT_T/2,0]) axial_jam_nut();
 // Cross-bolt is coaxial with the transverse holes in link and pin.
 anti_rotation_bolt();
 translate([0,0,13.25]) anti_rotation_nut();
}

if(PART=="fork") fork();
else if(PART=="link") link();
else if(PART=="pin") pin();
else if(PART=="bearing") bearing();
else if(PART=="spacer") spacer();
else if(PART=="axial_washer") axial_washer();
else if(PART=="axial_nut") axial_nut();
else if(PART=="axial_jam_nut") axial_jam_nut();
else if(PART=="retainer_plate") retainer_plate();
else if(PART=="retainer_screw") retainer_screw();
else if(PART=="anti_rotation_bolt") anti_rotation_bolt();
else if(PART=="anti_rotation_nut") anti_rotation_nut();
else assembly();
