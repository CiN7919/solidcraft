// Untitled: written by SolidCraft.
// Lengths are in millimetres, angles in degrees.

// Parameters
width = 140;
depth = 90;
thickness = 14;
wall = 12;
gap = 52;
tall = 60;
bore = 26;
pocket = 5;
edge = 10;
bolts = 6;
left = (width - gap) / 2 - wall;
axle = thickness + tall - 25;
middle = depth / 2;
d31 = bore;
d36 = 4;
d56 = 12;
d67 = 8;
d73 = bore - 2;
d84 = bore + 14;
d85 = bore - 1;

/* [Hidden] */
// How finely circles are drawn: at most so many degrees, or so many millimetres, a side.
$fa = 4;
$fs = 0.4;

// Block
Block_Cone();
// Shaft
Shaft_Flat();
// Ring
Ring_Gap();

// Plate
module Block_Plate() {
  linear_extrude(height = thickness)
    square([140, 90]);
}

// Ears
module Block_Ears() {
  union() {
    Block_Plate();
    translate([0, 0, 14])
      linear_extrude(height = tall)
        union() {
          translate([32, 20]) square([12, 50]);
          translate([96, 20]) square([12, 50]);
        }
  }
}

// Web
module Block_Web() {
  union() {
    Block_Ears();
    translate([0, 0, 14])
      linear_extrude(height = tall / 2)
        translate([44, 40]) square([52, 10]);
  }
}

// Gussets
module Block_Gussets() {
  union() {
    Block_Web();
    translate([0, 45, 0]) rotate([270, 0, 0])
      translate([0, 0, 0 - (8 / 2)])
        linear_extrude(height = 2 * (8 / 2))
          union() {
            polygon([
              [32, -14], [18, -14], [32, -50]
            ]);
            polygon([
              [122, -14], [108, -14], [108, -50]
            ]);
          }
  }
}

// Bore
module Block_Bore() {
  difference() {
    Block_Gussets();
    translate([70, 0, 0]) rotate([90, 0, 90])
      translate([45, 49, 0 - 73])
        cylinder(h = 146, r = d31 / 2);
  }
}

// Screw
module Block_Screw() {
  difference() {
    Block_Bore();
    translate([70, 0, 0]) rotate([90, 0, 90])
      translate([63, 49, 0 - 73])
        cylinder(h = 146, r = d36 / 2);
  }
}

// Screws
module Block_Screws() {
  difference() {
    Block_Screw();
    for (i = [1 : 1 : bolts - 1]) translate([0, middle, axle]) rotate(a = i * (360 / bolts), v = [1, 0, 0]) translate([0, -middle, -axle])
      translate([70, 0, 0]) rotate([90, 0, 90])
        translate([63, 49, 0 - 73])
          cylinder(h = 146, r = d36 / 2);
  }
}

// Corner
module Block_Corner() {
  difference() {
    Block_Screws();
    translate([10, 10, 14]) rotate([180, 0, 0])
      union() {
        translate([0, 0, -0.01])
          cylinder(h = 202 + 0.01, r = 6 / 2);
        translate([0, 0, -0.01])
          cylinder(h = thickness / 2 + 0.01, r = 11 / 2);
      }
  }
}

// Corners
module Block_Corners() {
  difference() {
    Block_Corner();
    for (i = [0 : 1 : 2 - 1], j = [0 : 1 : 2 - 1]) if (i + j > 0) translate([j * (width - (2 * edge)), i * (depth - (2 * edge)), 0])
      translate([10, 10, 14]) rotate([180, 0, 0])
        union() {
          translate([0, 0, -0.01])
            cylinder(h = 202 + 0.01, r = 6 / 2);
          translate([0, 0, -0.01])
            cylinder(h = thickness / 2 + 0.01, r = 11 / 2);
        }
  }
}

// Slot
module Block_Slot() {
  difference() {
    Block_Corners();
    translate([0, 0, 7])
      translate([0, 0, 0 - 70])
        linear_extrude(height = 70)
          translate([50, 5]) square([40, 8]);
  }
}

// Window
module Block_Window() {
  difference() {
    Block_Slot();
    translate([0, 0, 7])
      translate([70, 79, 0 - 70])
        cylinder(h = 140, r = d56 / 2);
  }
}

// Pocket
module Block_Pocket() {
  difference() {
    Block_Window();
    linear_extrude(height = pocket)
      translate([52, 30]) square([36, 30]);
  }
}

// Cone
module Block_Cone() {
  difference() {
    Block_Pocket();
    translate([0, 0, 14])
      translate([7, 45, 0 - thickness])
        cylinder(h = thickness, r1 = d67 / 2 + thickness * tan(-8), r2 = d67 / 2);
  }
}

// Shaft
module Shaft_Shaft() {
  translate([-10, 0, 0]) rotate([90, 0, 90])
    translate([45, 49, 0])
      cylinder(h = width + 20, r = d73 / 2);
}

// Flat
module Shaft_Flat() {
  difference() {
    Shaft_Shaft();
    translate([0, 0, 49])
      linear_extrude(height = 51)
        translate([-12, 30]) square([26, 30]);
  }
}

// Ring
module Ring_Ring() {
  translate([123, 0, 0]) rotate([90, 0, 90])
    linear_extrude(height = wall - 4)
      difference() {
        translate([45, 49]) circle(r = d84 / 2);
        translate([45, 49]) circle(r = d85 / 2);
      }
}

// Gap
module Ring_Gap() {
  difference() {
    Ring_Ring();
    translate([0, 0, 49])
      linear_extrude(height = 51)
        translate([118, 43.5]) square([20, 3]);
  }
}
