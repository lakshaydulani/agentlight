// =====================================================================
//  AgentLight - LED-hole / fit test coupon
//  Print upright exactly as modelled: the LED holes are horizontal, just
//  like in the head, so the fit you measure is representative.
//  Contents:
//    * LED holes in a 2.4 mm wall, diameters from coupon_hole_d
//    * one full LED module (boss + diffuser recess) at led_hole_d
//    * M2 pilot-hole block for self-tapping screw tests
// =====================================================================

function coupon_label(d) = d == floor(d) ? str(d, ".0") : str(d);

module led_coupon() {
    n      = len(coupon_hole_d);
    pitch  = 9;
    mod_w  = 18;
    wall_h = 18;
    zc     = 10;
    foot_t = 2;
    foot_d = 10;
    W      = n*pitch + mod_w + 2;
    xm     = n*pitch + 1 + mod_w/2;     // full-module centre
    pb_w   = len(coupon_pilot_d)*6 + 2; // pilot block
    difference() {
        union() {
            cube([W, wall, wall_h]);
            translate([0, -foot_d, 0]) cube([W + pb_w, foot_d + wall, foot_t]);
            // full LED module boss (behind the wall, +Y)
            translate([xm, wall - eps, zc]) rotate([-90, 0, 0])
                linear_extrude(led_boss_len + eps) teardrop2d(led_boss_od/2);
            // pilot block
            translate([W, -foot_d, 0]) cube([pb_w, foot_d + wall, 8]);
        }
        for (i = [0:n-1]) {
            x = 1 + pitch/2 + i*pitch;
            y_cyl(coupon_hole_d[i], -1, wall + 2, x, zc);
            translate([x, -foot_d/2 - 0.5, foot_t - 0.6]) linear_extrude(1)
                text(coupon_label(coupon_hole_d[i]), size = 2.4, font = "Liberation Sans:style=Bold",
                     halign = "center", valign = "center");
        }
        // full module: LED hole + diffuser recess
        y_cyl(led_hole_d, -1, wall + led_boss_len + 2, xm, zc);
        y_cyl(lens_d, -1, 1 + lens_recess_depth, xm, zc);
        translate([xm, -foot_d/2 - 0.5, foot_t - 0.6]) linear_extrude(1)
            text("LENS", size = 2.4, font = "Liberation Sans:style=Bold", halign = "center", valign = "center");
        // pilot holes
        for (i = [0:len(coupon_pilot_d)-1]) {
            translate([W + 4 + i*6, -foot_d/2 + 1, 1]) cylinder(d = coupon_pilot_d[i], h = 10);
            translate([W + 4 + i*6, -foot_d + 2, 8 - 0.6]) linear_extrude(1)
                text(coupon_label(coupon_pilot_d[i]), size = 1.8, font = "Liberation Sans:style=Bold",
                     halign = "center", valign = "center");
        }
    }
}
