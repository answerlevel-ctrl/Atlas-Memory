// AP-02 single finger pivot: fork + twin bearings + rotating link + shoulder pin
// REV 0.3. Units mm. Assembly architecture, NOT a fabrication release.
// Pivot axis = Y. Link extends +X. Bearing envelope = nominal 6001 (12x28x8).
// All custom dimensions are provisional. Fits, retaining details, materials,
// fastener grades, fatigue and load rating remain unvalidated. NOT for 250 kg.

$fn=96;
PART="assembly"; // fork, link, pin, bearing, spacer, assembly
GAP=26;                 // clear distance between fork cheeks
CHEEK_T=10;
CHEEK_H=58;
CHEEK_X=42;
BASE_X=64;
BASE_Y=62;
BASE_T=12;
BEARING_OD=28;
BEARING_ID=12;
BEARING_W=8;
PIN_D=12;
PIN_HEAD_D=20;
PIN_HEAD_T=4;
PIN_LEN=48;
LINK_LEN=82;
LINK_WIDTH=22;
LINK_THICK=14;
HUB_D=24;
HUB_W=GAP;
BASE_HOLE_D=9; // provisional mounting holes
BEARING_SEAT_CLEAR=0.20; // geometry placeholder only; not a fit recommendation

module y_cyl(d,h){ rotate([90,0,0]) cylinder(d=d,h=h,center=true); }
module bearing(){
  color([0.70,0.72,0.76]) difference(){
    y_cyl(BEARING_OD,BEARING_W);
    y_cyl(BEARING_ID,BEARING_W+1);
  }
}
module fork(){
  // Two cheeks with coaxial bearing seats, joined by a base plate.
  difference(){
    color([0.48,0.56,0.66]) union(){
      translate([-CHEEK_X/2,-GAP/2-CHEEK_T,-CHEEK_H/2])
        cube([CHEEK_X,CHEEK_T,CHEEK_H]);
      translate([-CHEEK_X/2,GAP/2,-CHEEK_H/2])
        cube([CHEEK_X,CHEEK_T,CHEEK_H]);
      translate([-BASE_X/2,-(GAP/2+CHEEK_T),-CHEEK_H/2-BASE_T])
        cube([BASE_X,GAP+2*CHEEK_T,BASE_T]);
      // Back web ties the cheeks to the mounting base.
      translate([-CHEEK_X/2,-GAP/2-CHEEK_T,-CHEEK_H/2])
        cube([12,GAP+2*CHEEK_T,CHEEK_H]);
    }
    // coaxial bearing seats through each cheek, axis Y
    translate([0,-(GAP/2+CHEEK_T/2),0]) y_cyl(BEARING_OD+BEARING_SEAT_CLEAR,CHEEK_T+1);
    translate([0, (GAP/2+CHEEK_T/2),0]) y_cyl(BEARING_OD+BEARING_SEAT_CLEAR,CHEEK_T+1);
    // Four base mounting holes through base plate
    for(x=[-22,22],y=[-22,22])
      translate([x,y,-CHEEK_H/2-BASE_T/2]) cylinder(d=BASE_HOLE_D,h=BASE_T+1,center=true);
  }
}
module link(){
  // Central rotating lug lies between the two fork cheeks.
  color([0.82,0.56,0.22]) difference(){
    union(){
      y_cyl(HUB_D,HUB_W);
      hull(){
        translate([24,0,0]) cube([48,LINK_WIDTH,LINK_THICK],center=true);
        translate([LINK_LEN,0,0]) cube([LINK_WIDTH,LINK_WIDTH,LINK_THICK],center=true);
      }
    }
    y_cyl(PIN_D+0.30,HUB_W+1);
  }
}
module pin(){
  // Simplified shoulder pin. Thread and retention not represented.
  color([0.78,0.80,0.84]) union(){
    y_cyl(PIN_D,PIN_LEN);
    translate([0,-(PIN_LEN/2+PIN_HEAD_T/2),0]) y_cyl(PIN_HEAD_D,PIN_HEAD_T);
  }
}
module spacer(){
  // Nominal spacer sleeve envelope only; not an engineered bearing preload stack.
  color([0.68,0.70,0.72]) difference(){
    y_cyl(16,4);
    y_cyl(PIN_D+0.3,5);
  }
}
module assembly(){
  fork();
  // bearings centered in the cheek plates
  translate([0,-(GAP/2+CHEEK_T/2),0]) bearing();
  translate([0, (GAP/2+CHEEK_T/2),0]) bearing();
  link();
  pin();
}
if(PART=="fork") fork();
else if(PART=="link") link();
else if(PART=="pin") pin();
else if(PART=="bearing") bearing();
else if(PART=="spacer") spacer();
else assembly();
