// Untitled: written by SolidCraft.
// Lengths are in millimetres, angles in degrees.

// Parameters
gap = 30;
bore = 6;
up = 20;
d4 = bore;
d5 = gap;
d6 = 20;
d7 = up;
d8 = up;

/* [Hidden] */
// How finely circles are drawn: at most so many degrees, or so many millimetres, a side.
$fa = 4;
$fs = 0.4;

// Body1
Body1_Extrude1();

// Box1
module Body1_Box1() {
  translate([-50, -50, 0])
    cube([100, 100, 10]);
}

// Extrude1
module Body1_Extrude1() {
  difference() {
    Body1_Box1();
    translate([0, 0, -0.01])
      linear_extrude(height = 10 + 0.02)
        union() {
          translate([d6, d7]) circle(r = d4 / 2);
          translate([-d5 + d6, d8]) circle(r = d4 / 2);
        }
  }
}
