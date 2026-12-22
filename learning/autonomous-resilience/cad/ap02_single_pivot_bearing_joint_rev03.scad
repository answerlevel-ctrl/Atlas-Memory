// AP-02 single finger pivot: fork + twin bearings + rotating link + shoulder pin
// REV 0.3. Units mm. Assembly architecture, NOT a fabrication release.
// Pivot axis = Y. Link extends +X. Bearing envelope = nominal 6001 (12x28x8).
// All custom dimensions are provisional. Fits, anti-rotation, retention, materials,
// fastener grades, fatigue and load rating remain unvalidated. NOT for 250 kg.
$fn=96;
PART="assembly"; // fork, link, pin, bearing, spacer, nut, assembly
GAP=26; CHEEK_T=10; CHEEK_H=58; CHEEK_X=42;
BASE_X=64; BASE_T=12; BEARING_OD=28; BEARING_ID=12; BEARING_W=8;
PIN_D=11.8; PIN_THREAD_D=10; PIN_HEAD_D=20; PIN_HEAD_T=4;
PIN_SHOULDER_LEN=44; THREAD_LEN=8;
LINK_LEN=82; LINK_WIDTH=22; LINK_THICK=14; HUB_D=24; HUB_W=25.6; SPACER_W=1.2;
BASE_HOLE_D=9; BEARING_SEAT_CLEAR=0.20;
module y_cyl(d,h){ rotate([90,0,0]) cylinder(d=d,h=h,center=true); }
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
  translate([0,-(GAP/2+CHEEK_T/2),0]) y_cyl(BEARING_OD+BEARING_SEAT_CLEAR,CHEEK_T+1);
  translate([0, (GAP/2+CHEEK_T/2),0]) y_cyl(BEARING_OD+BEARING_SEAT_CLEAR,CHEEK_T+1);
  for(x=[-22,22],y=[-22,22]) translate([x,y,-CHEEK_H/2-BASE_T/2]) cylinder(d=BASE_HOLE_D,h=BASE_T+1,center=true);
 }
}
module link(){
 color([0.82,0.56,0.22]) difference(){
  union(){ y_cyl(HUB_D,HUB_W); hull(){ translate([24,0,0]) cube([48,LINK_WIDTH,LINK_THICK],center=true); translate([LINK_LEN,0,0]) cube([LINK_WIDTH,LINK_WIDTH,LINK_THICK],center=true); } }
  y_cyl(PIN_D+0.3,HUB_W+1);
 }
}
module pin(){
 color([0.78,0.80,0.84]) union(){
  y_cyl(PIN_D,PIN_SHOULDER_LEN);
  translate([0,-(PIN_SHOULDER_LEN/2+PIN_HEAD_T/2),0]) y_cyl(PIN_HEAD_D,PIN_HEAD_T);
  translate([0,PIN_SHOULDER_LEN/2+THREAD_LEN/2,0]) y_cyl(PIN_THREAD_D,THREAD_LEN);
 }
}
module spacer(){
 color([0.68,0.70,0.72]) difference(){ y_cyl(16,SPACER_W); y_cyl(PIN_D+0.3,SPACER_W+1); }
}
module nut(){
 color([0.72,0.74,0.77]) difference(){
  rotate([90,0,0]) cylinder(d=19.63,h=8,$fn=6,center=true);
  y_cyl(PIN_THREAD_D+0.3,9);
 }
}
module assembly(){
 fork();
 translate([0,-(GAP/2+CHEEK_T/2),0]) bearing();
 translate([0, (GAP/2+CHEEK_T/2),0]) bearing();
 link();
 translate([0,-13.4,0]) spacer();
 translate([0, 13.4,0]) spacer();
 pin();
 translate([0,26,0]) nut();
}
if(PART=="fork") fork();
else if(PART=="link") link();
else if(PART=="pin") pin();
else if(PART=="bearing") bearing();
else if(PART=="spacer") spacer();
else if(PART=="nut") nut();
else assembly();
