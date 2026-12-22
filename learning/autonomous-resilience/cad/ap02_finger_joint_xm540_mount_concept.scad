// AP-02 finger-joint actuator envelope + bracket concept
// Units: mm. OpenSCAD F5 preview / F6 render.
// Actuator envelope is based on ROBOTIS XM540-W270-T/R published overall dimensions:
// 33.5 x 58.5 x 44 mm, 165 g. The model is an envelope, not internal CAD geometry.
// The exact manufacturer STEP drawing must replace this envelope before fabrication.
// This actuator is a small-joint prototype candidate ONLY. It is NOT capable of
// supporting the requested 250 kg hand payload. Manufacturer lists 10.6 N.m stall
// torque at 12 V, but no continuous torque rating on the product spec; stall torque
// is momentary and must not be treated as a working rating.
//
// IMPORTANT: Mounting-hole locations, depths, output-horn geometry and bolt lengths
// are intentionally NOT fabricated here. The manufacturer drawing controls those.
// Bracket and pivot dimensions below are provisional fit-envelope geometry only.

$fn=64;

// ROBOTIS XM540-W270-T/R overall envelope (manufacturer published)
ACT_W=33.5;   // X
ACT_H=58.5;   // Y
ACT_D=44.0;   // Z
ACT_MASS=0.165; // kg

// Concept finger link / joint envelope (not load-rated)
BRACKET_W=58;
BRACKET_L=78;
BRACKET_T=6;
SIDE_GAP=1.5;       // visualization clearance only
PIVOT_D=8;          // placeholder pivot; requires bearing/pin calculation
PIVOT_CTR=48;
LINK_W=28;
LINK_T=10;
LINK_L=62;
HORN_ENVELOPE_D=24; // placeholder only; replace with vendor horn STEP
SHOW_LABELS=true;

module actuator_envelope(){
  // Axes are selected for visualization only; orientation must be checked against
  // the official X540 drawing and the selected horn/frame configuration.
  color([0.18,0.22,0.28])
    translate([-ACT_W/2,-ACT_H/2,-ACT_D/2])
      cube([ACT_W,ACT_H,ACT_D]);
  // Visual output-side marker, not an accurate horn or shaft model.
  color([0.75,0.75,0.78])
    translate([0,ACT_H/2,0]) rotate([90,0,0])
      cylinder(d=HORN_ENVELOPE_D,h=5);
}

module side_plate(zpos){
  // Generic cheek plate. No actuator mounting holes are shown because the
  // manufacturer's hole positions/depths must be imported from the official drawing.
  difference(){
    color([0.65,0.68,0.72])
      translate([-BRACKET_W/2,-BRACKET_L/2,zpos])
        cube([BRACKET_W,BRACKET_L,BRACKET_T]);
    translate([0,-BRACKET_L/2+PIVOT_CTR, zpos-1])
      cylinder(d=PIVOT_D,h=BRACKET_T+2);
  }
}

module finger_link(){
  difference(){
    color([0.82,0.58,0.20])
      translate([-LINK_W/2,BRACKET_L/2-5,-LINK_T/2])
        cube([LINK_W,LINK_L,LINK_T]);
    translate([0,BRACKET_L/2-5+LINK_L/2,0])
      rotate([90,0,0]) cylinder(d=PIVOT_D,h=LINK_W+2,center=true);
  }
}

module joint_assembly(){
  // Two side plates form a conceptual clevis around actuator envelope.
  side_plate(-ACT_D/2-SIDE_GAP-BRACKET_T);
  side_plate(ACT_D/2+SIDE_GAP);
  actuator_envelope();
  finger_link();
  // Pivot axis marker
  color([0.75,0.75,0.78])
    translate([0,BRACKET_L/2-5+LINK_L/2,0])
      rotate([90,0,0]) cylinder(d=PIVOT_D,h=LINK_W+10,center=true);
}

joint_assembly();

// Reference axes
color([0.9,0.1,0.1]) translate([0,0,ACT_D/2+20]) cube([40,1,1],center=false);
color([0.1,0.7,0.1]) translate([0,0,ACT_D/2+20]) cube([1,40,1],center=false);
color([0.1,0.2,0.9]) translate([0,0,ACT_D/2+20]) cube([1,1,40],center=false);
