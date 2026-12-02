// p006 crystal ball: frosted diffuser caps for the LED ring, for the Bambu A1 mini.
// Units: mm. Why a cap, and why only if the 20 dots show: ../optics.md.
// A cap stands on the ring post's seat (p006_parts.scad) over the ring: its skirt rests on the
// seat's ledge and the arms, notched over the ring's two outer tabs; a lip over the seat plate's
// side keeps it centred. Printed disc face down on the textured plate, which frosts that face.
// The ring and seat parameters below are copies of p006_parts.scad's (same names, same
// defaults): change both files together. Previews draw the post and pot from p006_parts.scad at
// its own defaults.

use <p006_parts.scad>

part = "coupons";  // [coupons, cap, seat, section]

/* [Copied from p006_parts.scad: keep in step] */
clr = 0.25;
ring_z = 30;       // MEASURE: the ring's LED face above the pot floor; the hook tip is ~38
ring_d = 28.7;
ring_hole = 19.3;
ring_tabs = 43.2;  // across the two outer tabs
ring_tab_w = 9;    // MEASURE: width of an outer tab
ring_t = 1.0;      // MEASURE: ring board thickness
ring_proud = 0.4;  // the ring's face sits this far above the seat
post_r = 8;
cable_d = 4.5;     // MEASURE: the 4-wire cable bundled 2 x 2

/* [Orb's hook] */
hook_tip = 38;  // hook tip above the pot floor (Miles, 2026-11-09: about 1.5 in)
hook_clr = 2;   // the cap's top stays this far under the tip

/* [Diffuser cap] */
led_h = 0.9;    // MEASURE: LED tops above the ring's face
cap_t = 1.2;    // disc thickness; the coupons are 0.6, 1.2 and 1.8
cap_gap = 3;    // air between the LED tops and the disc: blurs the 3.8 mm LED pitch
skirt_t = 1.2;
lip_h = 2;      // lip over the seat plate's side, between the arms
mark = 0;       // notches in the lip naming a coupon (0: none)

$fn = 96;

// ---- derived, as in p006_parts.scad
plate_r = ring_d / 2 + clr + 1.6;
arm_w = ring_tab_w + 2 * clr + 3.2;
arm_l = ring_tabs / 2 - 1;
z_face = ring_z - ring_proud;  // seat face: the plate's top and the arms'
pocket_r = ring_d / 2 + clr;

// ---- the cap
cap_in = pocket_r + 0.2;           // skirt's inside: clear of the ring's edge
cap_r = plate_r + clr + skirt_t;   // outside
z_cap0 = ring_z + led_h + cap_gap; // disc's underside
coupon_t = [0.6, 1.2, 1.8];

function z_top(t) = z_cap0 + t;

assert(cap_in + 0.8 <= plate_r, "the skirt has no ledge to stand on");
assert(z_top(max(coupon_t)) <= hook_tip - hook_clr,
       str("cap top at ", z_top(max(coupon_t)), " mm, closer than hook_clr to the hook's tip at ",
           hook_tip, ": use a lower post (ring_z), a smaller cap_gap or thinner caps"));

module cap(t, marks = 0) {  // in place over the ring, pot coordinates
  difference() {
    union() {
      translate([0, 0, z_cap0]) cylinder(r = cap_r, h = t);
      translate([0, 0, z_face]) linear_extrude(z_cap0 - z_face + 0.01) difference() {
        circle(cap_r);
        circle(cap_in);
      }
      translate([0, 0, z_face - lip_h]) linear_extrude(lip_h + 0.01) difference() {
        circle(cap_r);
        circle(plate_r + clr);
        square([arm_w + 2 * clr, 2 * cap_r + 2], center = true);  // the arms run along y
        translate([0, -(cable_d / 2 + 0.5)]) square([cap_r + 1, cable_d + 1]);  // wire channel, +x
      }
    }
    // notches over the ring's outer tabs
    translate([-(ring_tab_w / 2 + 2 * clr), -cap_r - 1, z_face - 0.01])
      cube([ring_tab_w + 4 * clr, 2 * cap_r + 2, ring_proud + clr + 0.01]);
    // marks: 1, 2 or 3 notches in the lip's edge on the -x side
    if (marks > 0) for (i = [0:marks - 1])
      rotate(180 + (i - (marks - 1) / 2) * 16)
        translate([plate_r, -0.6, z_face - lip_h - 1]) cube([cap_r, 1.2, 2]);
  }
}

module cap_print(t, marks = 0) {  // disc face down on the bed
  translate([0, 0, z_top(t)]) rotate([180, 0, 0]) cap(t, marks);
}

module coupons() {
  for (i = [0:len(coupon_t) - 1])
    translate([i * (2 * cap_r + 6), 0, 0]) cap_print(coupon_t[i], i + 1);
}

module liner_ghost() {  // white paper rolled inside the pot, up to 5 mm under the rim
  color("#fbfbf6") translate([0, 0, 0]) difference() {
    cylinder(r = 41, h = 78);
    translate([0, 0, -1]) cylinder(r = 40.6, h = 80);
  }
}

// ---- dispatch
if (part == "coupons") {
  coupons();
} else if (part == "cap") {
  cap_print(cap_t, mark);
} else if (part == "seat") {  // a cap lifted off the seat: notches over the ring's tabs
  color("#f2eddf") intersection() {
    plug_post();
    translate([0, 0, ring_z - 12]) cylinder(r = 40, h = 20);
  }
  ring_ghost();
  color("#cfe8f0") translate([0, 0, 12]) cap(cap_t, 2);
} else if (part == "section") {  // the pot with a paper liner, the post, the ring and a cap
  pot_ghost();
  half_y() liner_ghost();
  color("#e8e2d0") half_y() plug_base();
  color("#f2eddf") half_y() plug_post();
  ring_ghost();
  color("#cfe8f0", 0.85) half_y() cap(cap_t);
}
