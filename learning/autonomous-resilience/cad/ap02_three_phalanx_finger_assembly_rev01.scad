// AP-02 three-phalanx articulated finger assembly, REV 0.1
// Units mm. Parametric architecture prototype, NOT for manufacture.
// Three phalanges connected by three independent-bearing pivots (root, PIP, DIP).
// Each pivot uses two nominal SKF 6001-2RSH envelope placeholders (12x28x8).
// Actual bearing fits, shaft shoulders/retainers, material, fasteners, actuator
// transmission and load capacity are unresolved. No 250 kg rating.
// Servo envelopes are deliberately separated from the structural pivot load path.

$fn=72;
bearing_id=12; bearing_od=28; bearing_w=8;
pin_d=12; pin_len=48;
cheek_t=10; cheek_gap=32; cheek_h=48;
link_w=22; link_h=14;
L1=58; L2=42; L3=32;
root_x=0;
joint_offset=18;
show_actuator_envelopes=true;
finger_bend_1=25; // illustrative pose only, degrees
finger_bend_2=20;
finger_bend_3=15;

module bearing(){
 color([0.68,0.70,0.74]) difference(){
  cylinder(d=bearing_od,h=bearing_w,center=true);
  cylinder(d=bearing_id,h=bearing_w+1,center=true);
 }
}
module pivot_pair(){
 // Bearings occupy separate cheek plates on the same pivot axis.
 translate([0,-(cheek_gap/2+cheek_t/2),0]) bearing();
 translate([0, (cheek_gap/2+cheek_t/2),0]) bearing();
 color([0.8,0.82,0.85]) cylinder(d=pin_d,h=cheek_gap+2*cheek_t+4,center=true);
}
module clevis(){
 difference(){
  color([0.52,0.60,0.69]) union(){
   translate([-cheek_h/2,-cheek_gap/2-cheek_t,-cheek_h/2])
    cube([cheek_h,cheek_t,cheek_h]);
   translate([-cheek_h/2,cheek_gap/2,-cheek_h/2])
    cube([cheek_h,cheek_t,cheek_h]);
  }
  rotate([90,0,0]) cylinder(d=bearing_od,h=cheek_gap+2*cheek_t+1,center=true);
 }
}
module link(len){
 color([0.78,0.53,0.20]) difference(){
  hull(){
   translate([0,0,0]) rotate([90,0,0]) cylinder(d=link_w,h=link_h,center=true);
   translate([len,0,0]) rotate([90,0,0]) cylinder(d=link_w*0.82,h=link_h,center=true);
  }
  translate([0,0,0]) rotate([90,0,0]) cylinder(d=pin_d+0.4,h=link_h+1,center=true);
  translate([len,0,0]) rotate([90,0,0]) cylinder(d=pin_d+0.4,h=link_h+1,center=true);
 }
}
module servo_envelope(){
 if(show_actuator_envelopes)
  color([0.18,0.24,0.32,0.8]) translate([-22,-29,-22]) cube([33.5,58.5,44]);
}
module finger(){
 // Palm-side root clevis and first phalanx.
 color([0.48,0.52,0.58]) translate([-18,-25,-24]) cube([36,50,48]);
 translate([0,0,0]) clevis();
 translate([0,0,0]) pivot_pair();
 translate([0,0,0]) rotate([0,0,finger_bend_1]) {
  link(L1);
  translate([L1,0,0]) rotate([0,0,finger_bend_2]) {
   clevis();
   pivot_pair();
   link(L2);
   translate([L2,0,0]) rotate([0,0,finger_bend_3]) {
    clevis();
    pivot_pair();
    link(L3);
    translate([L3,0,0]) color([0.84,0.66,0.40])
      sphere(d=link_w*0.72);
   }
  }
 }
 // Separate actuator envelope, not part of the structural pin load path.
 translate([-55,0,0]) servo_envelope();
}
finger();
