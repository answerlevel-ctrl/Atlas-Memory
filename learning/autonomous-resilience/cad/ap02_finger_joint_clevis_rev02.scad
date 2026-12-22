// AP-02 finger-joint clevis geometry correction — REV 0.2
// Units: mm. Compiled with OpenSCAD CGAL to a valid manifold STL mesh.
// IMPORTANT: This is a custom concept bracket around an XM540 envelope, NOT
// a vendor-compatible bolt-on assembly. No vendor STEP geometry is embedded.
// Vendor actuator mounting holes, horn spline, frame stack-up and fastener depths
// remain intentionally unresolved pending import of ROBOTIS source STEP files.
// Not load-rated; not a fabrication release; not a 250 kg gripper component.

$fn=72;

// ROBOTIS XM540-W270-T/R published outer envelope
ACT_W=33.5;
ACT_H=58.5;
ACT_D=44.0;

// Concept bracket dimensions; all are design placeholders
CHEEK_W=58;
CHEEK_H=78;
CHEEK_T=6;
CHEEK_Z=ACT_D/2+2;
PIVOT_Y=CHEEK_H/2-5;
PIVOT_D=8;          // provisional only; bearing/pin sizing not performed
LINK_W=28;
LINK_T=10;
LINK_L=62;
PIN_CLEARANCE=0.5;  // illustrative clearance only

module actuator_envelope(){
  color([0.18,0.22,0.28])
    translate([-ACT_W/2,-ACT_H/2,-ACT_D/2])
      cube([ACT_W,ACT_H,ACT_D]);
}

module cheek(zc){
  difference(){
    color([0.62,0.66,0.72])
      translate([-CHEEK_W/2,-CHEEK_H/2,zc-CHEEK_T/2])
        cube([CHEEK_W,CHEEK_H,CHEEK_T]);
    // Pivot bore axis is Z and shares center with the link-end bore.
    translate([0,PIVOT_Y,zc-CHEEK_T/2-1])
      cylinder(d=PIVOT_D+PIN_CLEARANCE,h=CHEEK_T+2);
  }
}

module link(){
  difference(){
    union(){
      color([0.82,0.58,0.20]){
        // Link body starts at the pivot center and extends along +Y.
        translate([-LINK_W/2,PIVOT_Y,-LINK_T/2])
          cube([LINK_W,LINK_L,LINK_T]);
        // Reinforced pivot boss envelope.
        translate([0,PIVOT_Y,0])
          cylinder(d=22,h=LINK_T,center=true);
      }
    }
    // Coaxial pivot bore, axis Z.
    translate([0,PIVOT_Y,-LINK_T/2-1])
      cylinder(d=PIVOT_D+PIN_CLEARANCE,h=LINK_T+2);
  }
}

module pivot_pin(){
  color([0.72,0.74,0.78])
    translate([0,PIVOT_Y,0])
      cylinder(d=PIVOT_D,h=2*CHEEK_Z+2*CHEEK_T,center=true);
}

module assembly(){
  actuator_envelope();
  cheek(-CHEEK_Z-CHEEK_T/2);
  cheek(CHEEK_Z+CHEEK_T/2);
  link();
  pivot_pin();
}

assembly();

// Axis markers (red X, green Y, blue Z)
color([0.9,0.1,0.1]) translate([0,0,ACT_D/2+25]) cube([35,1,1]);
color([0.1,0.7,0.1]) translate([0,0,ACT_D/2+25]) cube([1,35,1]);
color([0.1,0.2,0.9]) translate([0,0,ACT_D/2+25]) cube([1,1,35]);
