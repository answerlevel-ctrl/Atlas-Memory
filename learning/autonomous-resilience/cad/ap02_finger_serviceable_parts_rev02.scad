// AP-02 finger modular serviceable parts, REV 0.2
// Export one part at a time with: openscad -D 'PART="palm_adapter"' -o palm_adapter.stl this_file.scad
// Valid PART values: palm_adapter, clevis, phalanx_58, phalanx_42, phalanx_32, pivot_pin, bearing_envelope
// Units mm. Concept geometry only; not for manufacture or 250 kg lifting.
// Pivot axis is Y. Link centerline is X. Bearing envelope nominal 12x28x8 mm.
// Clearances, fits, materials, retaining rings, fasteners and stress validation unresolved.

$fn=96;
PART="assembly"; // set to one of the values above for individual export

PIN_D=12;
PIN_CLEAR=0.35;
BEARING_ID=12;
BEARING_OD=28;
BEARING_W=8;
CLEVIS_GAP=26;
CHEEK_T=10;
CHEEK_H=48;
CHEEK_X=38;
PALM_X=64;
PALM_Y=54;
PALM_Z=18;
LINK_W=22;
LINK_T=14;

module y_hole(d,h){
  rotate([90,0,0]) cylinder(d=d,h=h,center=true);
}
module bearing_envelope(){
  // Bearing axis is Y, matching the pivot datum.
  rotate([90,0,0]) difference(){
    cylinder(d=BEARING_OD,h=BEARING_W,center=true);
    cylinder(d=BEARING_ID,h=BEARING_W+1,center=true);
  }
}
module pivot_pin(){
  // Plain cylindrical pin along Y; no retaining feature is implied.
  rotate([90,0,0]) cylinder(d=PIN_D,h=CLEVIS_GAP+2*CHEEK_T+6,center=true);
}
module palm_adapter(){
  difference(){
    translate([-PALM_X/2,-PALM_Y/2,-PALM_Z/2])
      cube([PALM_X,PALM_Y,PALM_Z]);
    for(x=[-20,20], y=[-15,15])
      translate([x,y,0]) cylinder(d=8.5,h=PALM_Z+1,center=true);
    // Four mounting holes are provisional layout only.
  }
}
module clevis(){
  difference(){
    union(){
      translate([-CHEEK_X/2,-CLEVIS_GAP/2-CHEEK_T,-CHEEK_H/2])
        cube([CHEEK_X,CHEEK_T,CHEEK_H]);
      translate([-CHEEK_X/2,CLEVIS_GAP/2,-CHEEK_H/2])
        cube([CHEEK_X,CHEEK_T,CHEEK_H]);
      // Back bridge joins both cheeks; pivot axis remains unobstructed.
      translate([-CHEEK_X/2,-CLEVIS_GAP/2-CHEEK_T,-CHEEK_H/2])
        cube([CHEEK_T,2*CHEEK_T+CLEVIS_GAP,CHEEK_H]);
    }
    y_hole(BEARING_OD+0.25,2*CHEEK_T+CLEVIS_GAP+1);
  }
}
module phalanx(len){
  // One-piece link with enlarged eye bosses at both ends.
  difference(){
    union(){
      hull(){
        translate([0,0,0]) y_hole(22,LINK_W);
        translate([len,0,0]) y_hole(20,LINK_W);
        translate([len/2,0,0]) cube([len-18,LINK_W,LINK_T],center=true);
      }
      // Local boss material around both pivot axes.
      translate([0,0,0]) y_hole(28,LINK_W);
      translate([len,0,0]) y_hole(26,LINK_W);
    }
    translate([0,0,0]) y_hole(PIN_D+PIN_CLEAR,LINK_W+1);
    translate([len,0,0]) y_hole(PIN_D+PIN_CLEAR,LINK_W+1);
  }
}
module assembly_layout(){
  color([0.58,0.62,0.68]) palm_adapter();
  translate([42,0,0]) color([0.45,0.52,0.62]) clevis();
  translate([42,0,0]) color([0.78,0.54,0.22]) phalanx(58);
  translate([100,0,0]) color([0.78,0.58,0.27]) phalanx(42);
  translate([142,0,0]) color([0.82,0.65,0.35]) phalanx(32);
}
if(PART=="palm_adapter") palm_adapter();
else if(PART=="clevis") clevis();
else if(PART=="phalanx_58") phalanx(58);
else if(PART=="phalanx_42") phalanx(42);
else if(PART=="phalanx_32") phalanx(32);
else if(PART=="pivot_pin") pivot_pin();
else if(PART=="bearing_envelope") bearing_envelope();
else assembly_layout();
