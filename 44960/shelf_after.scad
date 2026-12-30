// Untitled: written by SolidCraft.
// Lengths are in millimetres, angles in degrees.

// Parameters
wide = 40;
deep = 20;
up = 6;
d2 = wide;
d3 = deep;

/* [Hidden] */
// How finely circles are drawn: at most so many degrees, or so many millimetres, a side.
$fa = 4;
$fs = 0.4;

// Body1
Body1_Extrude1();
// Body2
Body2_Revolve1();

// Extrude1
module Body1_Extrude1() {
  translate([0, 0, up])
    linear_extrude(height = 5)
      translate([-(d2 / 2), -(d3 / 2)]) square([d2, d3]);
}

// Revolve1
module Body2_Revolve1() {
  translate([0, up, 0])
    translate([60, 0, 0]) rotate([180, 0, 0])
      rotate([0, 0, -90])
        rotate_extrude(angle = 90)
          polygon([
            [0, 5], [0, 0], [10, 0], [10, 5]
          ]);
}
