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
d1 = width;
d2 = depth;
d5 = wall;
d6 = depth - 40;
d7 = left;
d8 = 20;
d9 = wall;
d10 = depth - 40;
d11 = left + wall + gap;
d12 = 20;
d15 = gap;
d16 = 10;
d17 = left + wall;
d18 = middle - 5;
d21 = 14;
d22 = tall * 0.6;
d23 = left;
d24 = thickness;
d25 = 14;
d26 = tall * 0.6;
d27 = left + 2 * wall + gap;
d28 = thickness;
d31 = bore;
d32 = middle;
d33 = axle;
d36 = 4;
d37 = middle + bore / 2 + 5;
d38 = axle;
d50 = gap - 12;
d51 = 8;
d52 = left + wall + 6;
d53 = 5;
d56 = 12;
d57 = width / 2;
d58 = depth - 11;
d61 = gap - 16;
d62 = depth / 3;
d63 = left + wall + 8;
d64 = depth / 3;
d67 = 8;
d68 = 7;
d69 = middle;
d73 = bore - 2;
d74 = middle;
d75 = axle;
d78 = 26;
d79 = 30;
d80 = 12;
d81 = middle - 15;
d84 = bore + 14;
d85 = bore - 1;
d86 = middle;
d87 = axle;
d90 = 20;
d91 = 3;
d92 = left + 2 * wall + gap + 10;
d93 = middle - 1.5;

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
    square([d1, d2]);
}

// Ears
module Block_Ears() {
  union() {
    Block_Plate();
    translate([0, 0, thickness])
      linear_extrude(height = tall)
        union() {
          translate([d7, d8]) square([d5, d6]);
          translate([d11, d12]) square([d9, d10]);
        }
  }
}

// Web
module Block_Web() {
  union() {
    Block_Ears();
    translate([0, 0, thickness])
      linear_extrude(height = tall / 2)
        translate([d17, d18]) square([d15, d16]);
  }
}

// Gussets
module Block_Gussets() {
  union() {
    Block_Web();
    rotate([270, 0, 0])
      translate([0, 0, middle - (8 / 2)])
        linear_extrude(height = 2 * (8 / 2))
          union() {
            polygon([
              [d23, -d24], [-d21 + d23, -d24], [d23, -d22 - d24]
            ]);
            polygon([
              [d25 + d27, -d28], [d27, -d28], [d27, -d26 - d28]
            ]);
          }
  }
}

// Bore
module Block_Bore() {
  difference() {
    Block_Gussets();
    rotate([90, 0, 90])
      translate([d32, d33, width / 2 - max(73, width / 2 + 3)])
        cylinder(h = max(73, width / 2 + 3) + max(73, 143 - (width / 2)), r = d31 / 2);
  }
}

// Screw
module Block_Screw() {
  difference() {
    Block_Bore();
    rotate([90, 0, 90])
      translate([d37, d38, width / 2 - max(73, width / 2 + 3)])
        cylinder(h = max(73, width / 2 + 3) + max(73, 143 - (width / 2)), r = d36 / 2);
  }
}

// Screws
module Block_Screws() {
  difference() {
    Block_Screw();
    for (i = [1 : 1 : bolts - 1]) translate([0, middle, axle]) rotate(a = i * (360 / bolts), v = [1, 0, 0]) translate([0, -middle, -axle])
      rotate([90, 0, 90])
        translate([d37, d38, width / 2 - max(73, width / 2 + 3)])
          cylinder(h = max(73, width / 2 + 3) + max(73, 143 - (width / 2)), r = d36 / 2);
  }
}

// Corner
module Block_Corner() {
  difference() {
    Block_Screws();
    translate([edge, edge, thickness]) rotate([180, 0, 0])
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
      translate([edge, edge, thickness]) rotate([180, 0, 0])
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
    translate([0, 0, thickness / 2 - max(70, thickness / 2 + 63)])
      linear_extrude(height = max(70, thickness / 2 + 63) + max(70, 77 - (thickness / 2)))
        translate([d52, d53]) square([d50, d51]);
  }
}

// Window
module Block_Window() {
  difference() {
    Block_Slot();
    translate([d57, d58, thickness / 2 - max(70, thickness / 2 + 63)])
      cylinder(h = max(70, thickness / 2 + 63) + max(70, 77 - (thickness / 2)), r = d56 / 2);
  }
}

// Pocket
module Block_Pocket() {
  difference() {
    Block_Window();
    translate([0, 0, -0.01])
      linear_extrude(height = pocket + 0.01)
        translate([d63, d64]) square([d61, d62]);
  }
}

// Cone
module Block_Cone() {
  difference() {
    Block_Pocket();
    translate([d68, d69, -0.01])
      cylinder(h = thickness + 0.02, r1 = d67 / 2 + thickness * tan(-8) + 0.01 * tan(-8), r2 = d67 / 2 - (0.01 * tan(-8)));
  }
}

// Shaft
module Shaft_Shaft() {
  translate([-10, 0, 0]) rotate([90, 0, 90])
    translate([d74, d75, 0])
      cylinder(h = width + 20, r = d73 / 2);
}

// Flat
module Shaft_Flat() {
  difference() {
    Shaft_Shaft();
    translate([0, 0, axle])
      linear_extrude(height = max(51, 100 - axle))
        translate([-d80, d81]) square([d78, d79]);
  }
}

// Ring
module Ring_Ring() {
  rotate([90, 0, 90])
    translate([0, 0, left + 2 * wall + gap + 15])
      linear_extrude(height = wall - 4)
        difference() {
          translate([d86, d87]) circle(r = d84 / 2);
          translate([d86, d87]) circle(r = d85 / 2);
        }
}

// Gap
module Ring_Gap() {
  difference() {
    Ring_Ring();
    translate([0, 0, axle])
      linear_extrude(height = max(51, 100 - axle))
        translate([d92, d93]) square([d90, d91]);
  }
}
