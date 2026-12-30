// Untitled: written by SolidCraft.
// Lengths are in millimetres, angles in degrees.

/* [Hidden] */
// How finely circles are drawn: at most so many degrees, or so many millimetres, a side.
$fa = 4;
$fs = 0.4;

// Body1
Body1_RectangularPattern1();

// Box1
module Body1_Box1() {
  cube([60, 20, 10]);
}

// Box2
module Body1_Box2() {
  difference() {
    Body1_Box1();
    cube([30, 20, 5]);
  }
}

// Shaft
module Body1_Shaft() {
  difference() {
    Body1_Box2();
    translate([0, 0, 10])
      translate([10, 10, 0 - 5])
        cylinder(h = 5, r = 3);
  }
}

// RectangularPattern1
module Body1_RectangularPattern1() {
  difference() {
    Body1_Shaft();
    for (i = [1 : 1 : 2 - 1]) translate([i * 40, 0, 0])
      translate([0, 0, 10])
        translate([10, 10, 0 - 5])
          cylinder(h = 5, r = 3);
  }
}
