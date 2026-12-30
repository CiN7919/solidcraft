// Untitled: written by SolidCraft.
// Lengths are in millimetres, angles in degrees.

// Parameters
width = 80;
depth = 50;
thickness = 8;

/* [Hidden] */
// How finely circles are drawn: at most so many degrees, or so many millimetres, a side.
$fa = 4;
$fs = 0.4;

// Plate
Plate_Extrude4();

// Extrude1
module Plate_Extrude1() {
  linear_extrude(height = thickness)
    square([80, 50]);
}

// Extrude2
module Plate_Extrude2() {
  difference() {
    Plate_Extrude1();
    linear_extrude(height = thickness)
      union() {
        translate([12, 25]) circle(r = 4);
        translate([68, 25]) circle(r = 4);
      }
  }
}

// Extrude3
module Plate_Extrude3() {
  union() {
    Plate_Extrude2();
    translate([0, 0, 8])
      translate([40, 25, 0])
        cylinder(h = 14, r = 12);
  }
}

// Extrude4
module Plate_Extrude4() {
  difference() {
    Plate_Extrude3();
    translate([0, 0, 22])
      translate([40, 25, 0 - (thickness + 14)])
        cylinder(h = thickness + 14, r = 6);
  }
}
