// =====================================================================
//  AgentLight - master parameter file
//  All dimensions in millimetres.
//
//  Global assembly coordinate system:
//    origin = centre of the base footprint, on the desk surface
//    +Z up, front (LED side) faces -Y, rear (USB side) faces +Y
//
//  Override any value from the command line, e.g.
//    openscad -D board_l=52 -D board_w=21 -D 'PART="base"' agentlight.scad
// =====================================================================

/* [Render] */
$fn = 48;
eps = 0.01;

/* [FDM print & tolerances] */
wall          = 2.4;    // nominal wall thickness (6 perimeters @ 0.4 nozzle)
layer_h       = 0.2;    // reference only
fit_clear     = 0.20;   // sliding-fit clearance PER SIDE (panels, lips, sockets)
hole_comp     = 0.00;   // extra diameter added to small holes (FDM holes shrink)
edge_r        = 3.0;    // external vertical-edge radius
bed_chamfer   = 0.6;    // chamfer on bed-facing external edges (anti elephant-foot)

/* [Fasteners - M2] */
m2_clear_d    = 2.4 + hole_comp;  // clearance hole
m2_pilot_d    = 1.7 + hole_comp;  // self-tapping pilot into PETG/PLA
m2_head_d     = 4.2;              // counterbore for pan/socket head
m2_head_h     = 1.4;              // counterbore depth

/* [Head] */
head_w        = 38;
head_d        = 32;      // OVERALL depth incl. visors (body depth = head_d - visor_len)
head_h        = 78;
head_gable_roof = true;  // 45 deg internal roof -> no ceiling bridge when printed upright
head_rear_rim = 4;       // frame width around rear access opening
rear_open_r   = 1.5;     // corner radius of rear opening / panel

/* [LEDs & diffusers] */
led_d           = 5.0;
led_hole_d      = 5.2 + hole_comp;   // tune with the test coupon
led_flange_d    = 5.8;
led_from_top    = [17, 39, 61];      // red, yellow, green centre distance from head top
led_body_len    = 7.6;  // flange top -> dome tip (standard 5 mm LED: 8.6 total - 1.0 flange)
led_boss_od     = 9.0;
lens_d          = 11.0; // diffuser recess diameter
lens_recess_depth = 1.2;
lens_protrude   = 0.6;  // how far the diffuser stands proud of the front face
lens_clear      = 0.05; // per side; snug push fit

/* [Visors] */
visor_enable  = true;
visor_r       = 8.0;    // outer radius of hood
visor_t       = 1.2;    // hood thickness
visor_len     = 6.0;    // forward projection at the crown (taken out of head_d)

/* [Panel screws (head rear panel)] */
panel_scr_inset  = 3.0;  // screw centre inset from rear-opening edge
panel_boss_half  = 3.0;
panel_boss_depth = 6.0;

/* [Stem] */
stem_w            = 22;
stem_d            = 20;
stem_r            = 2.0;
stem_h_exposed    = 24;
stem_bore_w       = 12;   // clear wiring passage (min 10 x 10 required)
stem_bore_d       = 10;
stem_end_chamfer  = 0.4;
head_socket_depth = 3.0;  // stem engagement into head floor
base_socket_depth = 3.0;  // stem engagement into base top
joint_pad         = 3.0;  // local thickening of head floor / base top around sockets
stem_pilot_depth  = 9.0;
stem_pos          = [0, 0];  // stem centre in XY (relative to base & head centre)

/* [Base] */
base_w           = 66;
base_d           = 56;
base_h           = 28;     // includes bottom cover
cover_t          = 2.4;
cover_lip_h      = 3.0;
cover_lip_t      = 1.6;
base_boss_d      = 6.0;
base_boss_inset  = 2.2;    // boss centre inset from inner wall corner
base_pilot_depth = 10;
base_label       = "AgentLight";  // engraved on front; "" to disable
label_size       = 5.5;
label_depth      = 0.6;
feet_enable      = true;   // recesses for 8 mm self-adhesive rubber feet
foot_d           = 8.5;
foot_depth       = 0.8;
foot_inset       = 11;

/* [Dev board - PLACEHOLDER envelope, measure your real board!] */
board_l          = 45;     // along Y (USB edge at +Y / rear)
board_w          = 25;     // along X
board_t          = 1.6;    // PCB thickness
board_env_h      = 12;     // total envelope height incl. PCB and tallest top component
board_standoff_h = 3.0;    // PCB underside clearance above cover (solder joints)
board_offset_x   = 0;      // shift board sideways
board_rear_gap   = 0.3;    // gap between USB connector face and inner rear wall
board_mount      = "clips";  // "clips" | "screws" | "both"
board_holes      = [];     // PCB-relative [x,y] hole centres, e.g. [[-10,-19],[10,-19]]
board_standoff_d = 5.0;

/* [USB connector] */
usb_x            = 0;      // connector centre X, PCB-relative
usb_z            = 1.6;    // connector centre height above PCB top surface
usb_overhang     = 0.5;    // connector protrusion beyond PCB edge
usb_open_w       = 13.0;   // wall opening (fits typical USB-C / micro-B plug overmould)
usb_open_h       = 8.5;
usb_open_r       = 1.5;

/* [BOOT button access] */
boot_access      = "top";  // "top" | "none"
boot_xy          = [8, -16];  // PCB-relative button centre (+Y toward USB edge)
boot_btn_h       = 1.5;    // button cap height above PCB top
boot_hole_d      = 3.0;    // pin / paper-clip access
boot_guide_od    = 6.0;
boot_guide_gap   = 1.0;    // guide tube end to button-cap clearance

/* [Board clips & cradle] */
clip_t           = 1.0;
clip_w           = 6.0;
clip_hook        = 0.5;
fence_t          = 1.2;
fence_len        = 5.0;
cradle_pad       = 4.0;

/* [Test coupon] */
coupon_hole_d    = [4.9, 5.0, 5.1, 5.2, 5.3, 5.4, 5.5];
coupon_pilot_d   = [1.5, 1.6, 1.7, 1.8];

// =====================================================================
//  Derived values (do not edit)
// =====================================================================
total_h       = base_h + stem_h_exposed + head_h;
head_z0       = base_h + stem_h_exposed;
stem_len      = stem_h_exposed + head_socket_depth + base_socket_depth;
stem_z0       = base_h - base_socket_depth;

led_z         = [for (t = led_from_top) head_h - t];     // head-local Z
led_boss_len  = led_body_len - (wall - lens_recess_depth);

// The head body is centred over the stem; the visors project forward from
// its front face so that body + visors exactly fill the head_d envelope.
visor_proj    = visor_enable ? visor_len : 0;
head_body_d   = head_d - visor_proj;
head_front_y  = -head_body_d/2;                 // front face of the body
head_env_y    = [head_front_y - visor_proj, head_body_d/2];  // overall Y extent

head_in_x     = head_w/2 - wall;
head_in_y     = head_body_d/2 - wall;
head_in_top   = head_h - wall;

rear_open_w   = head_w - 2*head_rear_rim;
rear_open_z0  = head_rear_rim;
rear_open_z1  = head_h - head_rear_rim;
rear_open_h   = rear_open_z1 - rear_open_z0;
rear_open_zc  = (rear_open_z0 + rear_open_z1)/2;
panel_scr_x   = rear_open_w/2 - panel_scr_inset;
panel_scr_z   = [rear_open_z0 + panel_scr_inset, rear_open_z1 - panel_scr_inset];
panel_screws  = [for (sx=[-1,1], z=panel_scr_z) [sx*panel_scr_x, z]];

socket_w      = stem_w + 2*fit_clear;
socket_d      = stem_d + 2*fit_clear;
pad_w         = socket_w + 2*wall;
pad_d         = socket_d + 2*wall;
// Joint screws sit in the front/back stem walls, off the centre line so a
// driver reaches them past the LED bosses and the rear-panel bosses.
stem_scr_x    = panel_scr_x - panel_boss_half - m2_head_d/2 - 0.4;
stem_scr_y    = (stem_d/2 + stem_bore_d/2)/2;   // middle of front/back walls
stem_screws   = [for (sx=[-1,1], sy=[-1,1]) [sx*stem_scr_x, sy*stem_scr_y]];

base_in_x     = base_w/2 - wall;
base_in_y     = base_d/2 - wall;
base_ceiling_z = base_h - wall;
base_pad_z    = base_ceiling_z - joint_pad;
base_boss_pos = [for (sx=[-1,1], sy=[-1,1]) [sx*(base_in_x - base_boss_inset), sy*(base_in_y - base_boss_inset)]];

board_cx      = board_offset_x;
board_cy      = base_in_y - board_rear_gap - usb_overhang - board_l/2;
board_bottom_z = cover_t + board_standoff_h;
board_top_z   = board_bottom_z + board_t;
board_env_top_z = board_bottom_z + board_env_h;
usb_abs       = [board_cx + usb_x, board_top_z + usb_z];          // [x, z]
boot_abs      = [board_cx + boot_xy[0], board_cy + boot_xy[1]];   // [x, y]
boot_guide_z0 = board_top_z + boot_btn_h + boot_guide_gap;

// =====================================================================
//  Design-rule checks (rendering stops with a message if violated)
// =====================================================================
assert(stem_bore_w >= 10 && stem_bore_d >= 10, "Stem wiring passage must be >= 10 x 10 mm");
assert((stem_d - stem_bore_d)/2 >= m2_pilot_d + 2.4, "Stem front/back wall too thin for M2 pilot");
assert(stem_scr_x + m2_pilot_d/2 + 1.2 <= stem_w/2, "Stem joint screws too close to stem side faces");
assert(stem_scr_x - 1.5 >= led_boss_od/2, "No driver access to stem screws past the LED bosses");
assert(abs(head_env_y[1] - head_env_y[0] - head_d) < 1e-6, "Head envelope (body + visors) must equal head_d");
assert((head_body_d - socket_d)/2 >= wall && (head_w - socket_w)/2 >= wall,
       "Head body too shallow around the stem socket - reduce visor_len");
assert(pad_w < head_w && pad_d < head_body_d, "Head floor pad sticks out of the head body");
assert(2*head_in_y - led_boss_len >= 12, "Head interior too shallow behind the LED bosses for leads + resistors");
assert(lens_d/2 < visor_r - visor_t, "Diffuser recess larger than visor opening");
assert(board_w/2 + abs(board_offset_x) + fit_clear + clip_t + cover_lip_t + fit_clear < base_in_x,
       "Board too wide for base - increase base_w");
assert(board_cy - board_l/2 - fit_clear - fence_t > -base_in_y + cover_lip_t + fit_clear,
       "Board too long for base - increase base_d");
assert(usb_abs[1] - usb_open_h/2 > cover_t + 0.8, "USB opening runs into the cover - raise board_standoff_h");
assert(usb_abs[1] + usb_open_h/2 < base_ceiling_z - 0.8, "USB opening runs into the base top");
assert(board_env_top_z + 1.0 <= base_pad_z, "Board components collide with base top / stem pad");
assert(boot_access != "top" || boot_guide_z0 < base_ceiling_z - 1, "No room for BOOT guide tube");
assert(boot_access != "top" ||
       abs(boot_abs[0]-stem_pos[0]) > socket_w/2 + boot_hole_d/2 + 0.8 ||
       abs(boot_abs[1]-stem_pos[1]) > socket_d/2 + boot_hole_d/2 + 0.8,
       "BOOT access hole intersects the stem socket - move stem_pos or boot_xy");

echo(str("AgentLight: head envelope = ", head_w, " x ", head_d, " x ", head_h,
         " mm (body depth ", head_body_d, " + visors ", visor_proj, ")"));
echo(str("AgentLight: total height = ", total_h, " mm; stem length = ", stem_len,
         " mm; LED boss length = ", led_boss_len, " mm"));
echo(str("AgentLight: board centre = [", board_cx, ", ", board_cy,
         "], component clearance to base top = ", base_pad_z - board_env_top_z, " mm"));
