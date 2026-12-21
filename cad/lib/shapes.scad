// AgentLight - shared geometry helpers (requires config.scad for `eps`)

// 2D rounded rectangle, centred.
module rrect2d(w, d, r) {
    r_ = max(0.01, min(r, w/2 - 0.01, d/2 - 0.01));
    offset(r = r_) square([w - 2*r_, d - 2*r_], center = true);
}

// Box centred in XY, Z from 0 to h, rounded vertical edges.
// top_round  : round the top edges with radius r
// bot_chamfer: chamfer the bottom edges (bed side)
module rbox(w, d, h, r, top_round = false, bot_chamfer = 0) {
    cx = w/2 - r;
    cy = d/2 - r;
    hull() for (sx = [-1, 1], sy = [-1, 1]) translate([sx*cx, sy*cy, 0]) {
        if (bot_chamfer > 0)
            cylinder(r1 = r - bot_chamfer, r2 = r, h = bot_chamfer + eps);
        translate([0, 0, bot_chamfer])
            cylinder(r = r, h = h - bot_chamfer - (top_round ? r : 0));
        if (top_round) translate([0, 0, h - r]) sphere(r);
    }
}

// Rounded-rectangle prism with its axis along +Y, starting at y0.
// (w along X, h along Z, centred on [x, zc]).
module y_rrect_prism(w, h, r, y0, depth, zc, x = 0) {
    translate([x, y0, zc]) rotate([-90, 0, 0]) linear_extrude(depth) rrect2d(w, h, r);
}

// Cylinder along +Y starting at [x, y0, z].
module y_cyl(d, y0, len, x, z) {
    translate([x, y0, z]) rotate([-90, 0, 0]) cylinder(d = d, h = len);
}

// 2D teardrop with its tip toward +Y: 45 deg flanks make it printable
// without support when the tip points up in the printed part.
module teardrop2d(r) {
    hull() {
        circle(r);
        translate([0, r*sqrt(2) - 0.01]) square(0.02, center = true);
    }
}
