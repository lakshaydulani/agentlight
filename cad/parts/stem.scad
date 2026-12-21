// =====================================================================
//  AgentLight - hollow supporting stem
//  Modelled in assembly coordinates. Print orientation: standing on end.
//  Joint: rectangular tenon ends sit in 3 mm sockets in the head floor and
//  base top (anti-rotation + alignment) and are clamped by 4 x M2 screws
//  at each end, driven into pilot holes in the front and back stem walls.
// =====================================================================

module stem_body() {
    c = stem_end_chamfer;
    hull() {
        linear_extrude(eps) rrect2d(stem_w - 2*c, stem_d - 2*c, stem_r - c);
        translate([0, 0, c]) linear_extrude(stem_len - 2*c) rrect2d(stem_w, stem_d, stem_r);
        translate([0, 0, stem_len - eps]) linear_extrude(eps) rrect2d(stem_w - 2*c, stem_d - 2*c, stem_r - c);
    }
}

module stem_local() {
    difference() {
        stem_body();
        translate([0, 0, -1]) linear_extrude(stem_len + 2) rrect2d(stem_bore_w, stem_bore_d, 1);
        for (s = stem_screws) {
            translate([s[0], s[1], -eps]) cylinder(d = m2_pilot_d, h = stem_pilot_depth);
            translate([s[0], s[1], stem_len - stem_pilot_depth + eps]) cylinder(d = m2_pilot_d, h = stem_pilot_depth);
        }
    }
}

module stem() {
    translate([stem_pos[0], stem_pos[1], stem_z0]) stem_local();
}

module stem_print() { stem_local(); }
