// =====================================================================
//  AgentLight - top-level file
//
//  Open in OpenSCAD and pick PART in the Customizer, or export from the
//  command line:
//    openscad -o ../stl/head.stl -D 'PART="head"' agentlight.scad
//  (see tools/export_stl.py to export every part at once)
// =====================================================================

include <config.scad>
include <lib/shapes.scad>
include <parts/head.scad>
include <parts/stem.scad>
include <parts/base.scad>
include <parts/coupon.scad>

/* [Part selection] */
// What to render
PART = "assembly"; // [assembly, exploded, section, head, head_panel, stem, base, base_cover, lenses, coupon]
EXPLODE = 25;      // explode distance for PART = "exploded"

shell_color = [0.12, 0.12, 0.12];
lens_colors = [[1, 0.1, 0.1, 0.8], [1, 0.75, 0, 0.8], [0.1, 0.9, 0.2, 0.8]];

module assembly(e = 0) {
    // base + cover + board
    color(shell_color) translate([0, 0, e*0.6]) base_shell();
    color([0.2, 0.2, 0.2]) translate([0, 0, -e]) base_cover();
    translate([0, 0, -e]) board_dummy();
    // stem
    color(shell_color) translate([0, 0, e*1.6]) stem();
    // head
    translate([0, 0, head_z0 + e*2.6]) {
        color(shell_color) head_shell();
        color([0.2, 0.2, 0.2]) translate([0, e, 0]) head_panel();
        for (i = [0:2])
            color(lens_colors[i])
                translate([0, head_front_y + lens_recess_depth - e*0.6, led_z[i]]) rotate([90, 0, 0]) lens();
    }
}

if (PART == "assembly")        assembly(0);
else if (PART == "exploded")   assembly(EXPLODE);
else if (PART == "section")    difference() { assembly(0); translate([0, -100, -1]) cube([200, 200, 200]); }
else if (PART == "head")       head_shell();
else if (PART == "head_panel") head_panel_print();
else if (PART == "stem")       stem_print();
else if (PART == "base")       base_shell_print();
else if (PART == "base_cover") base_cover_print();
else if (PART == "lenses")     lens_set_print();
else if (PART == "coupon")     led_coupon();
else assert(false, str("Unknown PART: ", PART));
