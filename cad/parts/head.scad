// =====================================================================
//  AgentLight - traffic-light head, LED mounts, visors, rear panel
//  Head-local coordinates: origin at bottom centre of the head,
//  body front face at y = head_front_y = -head_body_d/2, rear face at
//  y = +head_body_d/2; the visors project forward so the overall depth,
//  visors included, is exactly head_d.
//  Print orientation: upright, as modelled (no supports).
// =====================================================================

// ---------- LED mounting feature -------------------------------------
// Boss behind the front wall. The LED is pushed in from inside until its
// flange stops on the rear face of the boss; the dome then sits just
// behind the diffuser. Teardrop "keel" underneath = support-free.
module led_boss(z) {
    translate([0, -head_in_y - eps, z]) rotate([-90, 0, 0])
        linear_extrude(led_boss_len + eps) teardrop2d(led_boss_od/2);
}

module led_cut(z) {
    // LED body hole through front wall and boss
    y_cyl(led_hole_d, head_front_y - 1, wall + led_boss_len + 2, 0, z);
    // recess for translucent diffuser
    y_cyl(lens_d, head_front_y - 1, 1 + lens_recess_depth, 0, z);
}

// ---------- LED visor (hood) -----------------------------------------
module visor2d() {
    intersection() {
        difference() {
            teardrop2d(visor_r);
            teardrop2d(visor_r - visor_t);
        }
        translate([-visor_r - 1, 0]) square([2*visor_r + 2, 2*visor_r]);
    }
}

// Pointed-arch hood; the legs are trimmed at 45 deg so every layer is
// supported when the head is printed upright.
module led_visor(z) {
    y0 = head_front_y;
    intersection() {
        translate([0, y0 + eps, z]) rotate([90, 0, 0])
            linear_extrude(visor_len + eps) visor2d();
        rotate([90, 0, 90]) linear_extrude(height = 2*visor_r + 4, center = true)
            polygon([[y0 + 1, z - 1],
                     [y0 - visor_len - 1, z + visor_len + 1],
                     [y0 - visor_len - 1, z + 2*visor_r + 10],
                     [y0 + 1, z + 2*visor_r + 10]]);
    }
}

// ---------- head shell -----------------------------------------------
module head_cavity() {
    zs = head_gable_roof ? head_in_top - head_in_x : head_in_top;
    pts = head_gable_roof
        ? [[-head_in_x, wall], [head_in_x, wall], [head_in_x, zs], [0, head_in_top], [-head_in_x, zs]]
        : [[-head_in_x, wall], [head_in_x, wall], [head_in_x, zs], [-head_in_x, zs]];
    translate([0, head_in_y, 0]) rotate([90, 0, 0])
        linear_extrude(2*head_in_y) polygon(pts);
}

// Corner bosses that receive the rear-panel screws.
module panel_bosses() {
    x0 = panel_scr_x - panel_boss_half;
    x1 = head_in_x + eps;
    y0 = head_in_y - panel_boss_depth;
    for (sx = [-1, 1]) mirror([sx < 0 ? 1 : 0, 0, 0]) {
        // bottom: standing on the floor
        translate([x0, y0, wall - eps])
            cube([x1 - x0, panel_boss_depth, panel_scr_z[0] + panel_boss_half - wall + eps]);
        // top: 45 deg gusset underneath, merges into the side wall
        zb = panel_scr_z[1] - panel_boss_half;
        hull() {
            translate([x0, y0, zb]) cube([x1 - x0, panel_boss_depth, head_in_top - zb]);
            translate([x1 - 0.01, y0, zb - (x1 - x0)]) cube([0.01, panel_boss_depth, x1 - x0]);
        }
    }
}

module head_floor_pad() {
    translate([stem_pos[0], stem_pos[1], wall - eps])
        linear_extrude(joint_pad + eps) rrect2d(pad_w, pad_d, 1);
}

module head_shell() {
    difference() {
        union() {
            difference() {
                rbox(head_w, head_body_d, head_h, edge_r, top_round = true, bot_chamfer = bed_chamfer);
                head_cavity();
            }
            head_floor_pad();
            panel_bosses();
            for (z = led_z) led_boss(z);
            if (visor_enable) for (z = led_z) led_visor(z);
        }
        // LED holes and diffuser recesses
        for (z = led_z) led_cut(z);
        // rear access opening
        y_rrect_prism(rear_open_w, rear_open_h, rear_open_r, head_in_y - eps, wall + 1, rear_open_zc);
        // rear-panel screw pilots
        for (p = panel_screws)
            translate([p[0], head_in_y + eps, p[1]]) rotate([90, 0, 0])
                cylinder(d = m2_pilot_d, h = panel_boss_depth - 0.5);
        // stem socket (from below)
        translate([stem_pos[0], stem_pos[1], -eps])
            linear_extrude(head_socket_depth + eps) rrect2d(socket_w, socket_d, stem_r + fit_clear);
        // wiring passage
        translate([stem_pos[0], stem_pos[1], -1])
            linear_extrude(wall + joint_pad + 2) rrect2d(stem_bore_w, stem_bore_d, 1);
        // stem screw clearance holes (screws driven down from inside)
        for (s = stem_screws)
            translate([stem_pos[0] + s[0], stem_pos[1] + s[1], -1])
                cylinder(d = m2_clear_d, h = wall + joint_pad + 2);
    }
}

// ---------- removable rear access panel ------------------------------
// Modelled in head-local assembly position (flush with rear face).
module head_panel() {
    difference() {
        y_rrect_prism(rear_open_w - 2*fit_clear, rear_open_h - 2*fit_clear,
                      max(0.2, rear_open_r - fit_clear), head_in_y, wall, rear_open_zc);
        for (p = panel_screws) {
            y_cyl(m2_clear_d, head_in_y - 1, wall + 2, p[0], p[1]);
            y_cyl(m2_head_d, head_body_d/2 - m2_head_h, m2_head_h + 1, p[0], p[1]);
        }
        // decorative engraved grooves on the outer face
        for (i = [-2:2])
            y_rrect_prism(14, 1.2, 0.6, head_body_d/2 - 0.6, 1, rear_open_zc + i*4);
    }
}

// Print orientation: outer face down on the bed.
module head_panel_print() {
    translate([0, -rear_open_zc, head_body_d/2]) rotate([-90, 0, 0]) head_panel();
}

// ---------- translucent diffuser lens --------------------------------
module lens() {
    d = lens_d - 2*lens_clear;
    t = lens_recess_depth + lens_protrude;
    c = 0.3;
    hull() {
        cylinder(d = d, h = t - c);
        cylinder(d = d - 2*c, h = t);
    }
}

module lens_set_print() {
    for (i = [0:2]) translate([(i - 1)*(lens_d + 4), 0, 0]) lens();
}
