// =====================================================================
//  AgentLight - electronics base, bottom cover, board cradle
//  Modelled in assembly coordinates (desk = z 0).
//  Print orientation:
//    base shell  -> upside down (top face on bed): no internal bridges
//    bottom cover-> as modelled (outer face on bed)
// =====================================================================

// ---------- base shell -----------------------------------------------
module base_shell() {
    difference() {
        union() {
            difference() {
                translate([0, 0, cover_t]) rbox(base_w, base_d, base_h - cover_t, edge_r, top_round = true);
                translate([0, 0, cover_t - eps])
                    linear_extrude(base_ceiling_z - cover_t + eps) square([2*base_in_x, 2*base_in_y], center = true);
            }
            // thickened top around the stem socket
            translate([stem_pos[0], stem_pos[1], base_pad_z])
                linear_extrude(joint_pad + eps) rrect2d(pad_w, pad_d, 1);
            // cover screw bosses
            for (p = base_boss_pos)
                translate([p[0], p[1], cover_t]) cylinder(d = base_boss_d, h = base_ceiling_z - cover_t + eps);
            // BOOT button guide tube
            if (boot_access == "top")
                translate([boot_abs[0], boot_abs[1], boot_guide_z0])
                    cylinder(d = boot_guide_od, h = base_ceiling_z - boot_guide_z0 + eps);
        }
        // stem socket
        translate([stem_pos[0], stem_pos[1], base_h - base_socket_depth])
            linear_extrude(base_socket_depth + 1) rrect2d(socket_w, socket_d, stem_r + fit_clear);
        // wiring passage
        translate([stem_pos[0], stem_pos[1], base_pad_z - 1])
            linear_extrude(joint_pad + wall + 2) rrect2d(stem_bore_w, stem_bore_d, 1);
        // stem screw clearance holes (screws driven up from inside)
        for (s = stem_screws)
            translate([stem_pos[0] + s[0], stem_pos[1] + s[1], base_pad_z - 1])
                cylinder(d = m2_clear_d, h = joint_pad + wall + 2);
        // cover screw pilots
        for (p = base_boss_pos)
            translate([p[0], p[1], cover_t - eps]) cylinder(d = m2_pilot_d, h = base_pilot_depth);
        // rear USB opening
        y_rrect_prism(usb_open_w, usb_open_h, usb_open_r, base_in_y - 1, wall + 2, usb_abs[1], usb_abs[0]);
        // BOOT access hole
        if (boot_access == "top")
            translate([boot_abs[0], boot_abs[1], boot_guide_z0 - 1]) cylinder(d = boot_hole_d, h = base_h);
        // engraved front label
        if (base_label != "")
            translate([0, -base_d/2 + label_depth, cover_t + (base_h - cover_t)/2 - 1])
                rotate([90, 0, 0]) linear_extrude(label_depth + 1)
                    text(base_label, size = label_size, font = "Liberation Sans:style=Bold",
                         halign = "center", valign = "center");
    }
}

module base_shell_print() {
    translate([0, 0, base_h]) rotate([180, 0, 0]) base_shell();
}

// ---------- board cradle (on the cover) ------------------------------
module board_clip() {
    // flexible tab on the +X side of the board, hook pointing inward
    x_in = board_w/2 + fit_clear;
    zb = board_top_z + 0.1;
    lead = clip_hook * 1.5;
    translate([x_in, -clip_w/2, cover_t - eps]) cube([clip_t, clip_w, zb + lead - cover_t + eps]);
    rotate([90, 0, 0]) linear_extrude(clip_w, center = true)
        polygon([[x_in + eps, zb], [x_in - clip_hook, zb], [x_in + eps, zb + lead]]);
}

module board_cradle() {
    bx = board_w/2;
    by = board_l/2;
    fx = bx + fit_clear;
    fy = by + fit_clear;
    translate([board_cx, board_cy, 0]) {
        // support pads under the PCB corners
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(bx - cradle_pad/2 - 0.5), sy*(by - cradle_pad/2 - 0.5), cover_t - eps])
                linear_extrude(board_standoff_h + eps) square(cradle_pad, center = true);
        // locating fences: L-shaped at the front corners, side-only at the rear
        for (sx = [-1, 1]) {
            for (sy = [-1, 1])
                translate([sx*(fx + fence_t/2), sy*(fy - fence_len/2), cover_t - eps])
                    linear_extrude(board_top_z - cover_t + eps) square([fence_t, fence_len], center = true);
            translate([sx*(fx + fence_t - fence_len/2), -(fy + fence_t/2), cover_t - eps])
                linear_extrude(board_top_z - cover_t + eps) square([fence_len, fence_t], center = true);
        }
        // edge clips
        if (board_mount == "clips" || board_mount == "both")
            for (sx = [-1, 1], sy = [-1, 1])
                translate([0, sy*board_l/4, 0]) mirror([sx < 0 ? 1 : 0, 0, 0]) board_clip();
        // screw standoffs (only when hole positions are known)
        if (board_mount == "screws" || board_mount == "both")
            for (h = board_holes) translate([h[0], h[1], cover_t - eps]) difference() {
                cylinder(d = board_standoff_d, h = board_standoff_h + eps);
                cylinder(d = m2_pilot_d, h = board_standoff_h + 1);
            }
    }
}

// ---------- removable bottom cover -----------------------------------
module base_cover() {
    lip_ox = 2*(base_in_x - fit_clear);
    lip_oy = 2*(base_in_y - fit_clear);
    difference() {
        union() {
            hull() {
                linear_extrude(eps) rrect2d(base_w - 2*bed_chamfer, base_d - 2*bed_chamfer, edge_r - bed_chamfer);
                translate([0, 0, bed_chamfer]) linear_extrude(cover_t - bed_chamfer) rrect2d(base_w, base_d, edge_r);
            }
            // locating lip inside the base walls
            translate([0, 0, cover_t - eps]) linear_extrude(cover_lip_h + eps) difference() {
                square([lip_ox, lip_oy], center = true);
                square([lip_ox - 2*cover_lip_t, lip_oy - 2*cover_lip_t], center = true);
            }
            board_cradle();
        }
        // lip notches around the screw bosses
        for (p = base_boss_pos)
            translate([p[0], p[1], cover_t]) cylinder(d = base_boss_d + 2*fit_clear + 0.4, h = cover_lip_h + 1);
        // lip notch at the USB opening
        translate([usb_abs[0] - usb_open_w/2 - 1, base_in_y - cover_lip_t - 2, cover_t])
            cube([usb_open_w + 2, cover_lip_t + 4, cover_lip_h + 1]);
        // screw clearance + counterbore from below
        for (p = base_boss_pos) {
            translate([p[0], p[1], -1]) cylinder(d = m2_clear_d, h = cover_t + 2);
            translate([p[0], p[1], -1]) cylinder(d = m2_head_d, h = m2_head_h + 1);
        }
        // rubber-foot recesses
        if (feet_enable)
            for (sx = [-1, 1], sy = [-1, 1])
                translate([sx*(base_w/2 - foot_inset), sy*(base_d/2 - foot_inset), -1])
                    cylinder(d = foot_d, h = foot_depth + 1);
    }
}

module base_cover_print() { base_cover(); }

// ---------- placeholder dev board (visualisation only) ---------------
module board_dummy() {
    translate([board_cx, board_cy, 0]) {
        color("seagreen") translate([-board_w/2, -board_l/2, board_bottom_z]) cube([board_w, board_l, board_t]);
        // component envelope
        color("seagreen", 0.15) translate([-board_w/2, -board_l/2, board_top_z])
            cube([board_w, board_l, board_env_h - board_t]);
        // USB connector
        color("silver") translate([usb_x - 4.5, board_l/2 + usb_overhang - 7.5, usb_abs[1] - 1.6])
            cube([9, 7.5, 3.2]);
        // BOOT button
        color("white") translate([boot_xy[0], boot_xy[1], board_top_z]) cylinder(d = 3, h = boot_btn_h);
    }
}
