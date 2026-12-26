// LymoPhone 3D Enclosure - Parametric OpenSCAD Source
// Board: ESP32-2432S028R (2.8" CYD, 50.0 x 86.0 x 1.6 mm, M3 pitch 42.0 x 78.0 mm)
// Battery Bay: 45.0 x 45.0 x 6.5 mm (fits 40 x 5 mm 1000mAh LiPo + tape + wires)
// Speaker Bay: 34.0 x 22.0 x 6.5 mm + 7 acoustic grille slots (connects to CYD P4)

$fn = 48;

outer_w = 55.6;
outer_h = 91.6;
outer_r = 6.5;
pcb_w   = 50.8;
pcb_h   = 86.8;
m3_x    = 21.0;
m3_y    = 39.0;

module rbox(w, h, z, r) {
    linear_extrude(height = z)
        offset(r = r)
            square([w - 2*r, h - 2*r], center = true);
}

module front_shell() {
    difference() {
        union() {
            rbox(outer_w, outer_h, 5.8, outer_r);
            translate([0, 0, 5.5]) rbox(52.6, 88.6, 1.0, 4.8);
        }
        translate([0, 0, 1.8]) rbox(pcb_w, pcb_h, 6.0, 2.2);
        translate([0, 1.5, -0.1]) rbox(45.2, 60.2, 2.5, 2.5);
        translate([0, -outer_h/2, 4.5]) cube([28, 9, 4], center = true);
    }
    for (sx = [-m3_x, m3_x], sy = [-m3_y, m3_y]) {
        translate([sx, sy, 1.8]) difference() {
            cylinder(r = 3.3, h = 4.0);
            translate([0, 0, 0.2]) cylinder(r = 1.4, h = 4.5);
        }
    }
}

module back_shell() {
    difference() {
        rbox(outer_w, outer_h, 12.6, outer_r);
        translate([0, 0, 11.7]) rbox(53.1, 89.1, 1.5, 5.0);
        translate([0, 0, 11.0]) rbox(pcb_w, pcb_h, 2.0, 1.8);
        translate([0, 0, 6.2])  rbox(48.0, 84.0, 5.0, 3.0);
        // 1000mAh (40 x 5 mm) Battery Bay
        translate([0, 13.5, 2.0]) rbox(45.0, 45.0, 6.5, 3.0);
        // Speaker Acoustic Bay
        translate([0, -23.0, 2.0]) rbox(34.0, 22.0, 6.5, 3.5);
        // Wire channel
        translate([0, -10.5, 5.0]) cube([12.0, 10.0, 6.0], center = true);
        // Acoustic Grille Slots
        for (i = [-3:3])
            translate([0, -23.0 + i*2.8, -0.2]) rbox(16.0, 1.6, 2.8, 0.75);
        // USB, SD, Power Switch cutouts
        translate([0, -outer_h/2, 10.0]) cube([26.0, 10.0, 5.6], center = true);
        translate([0, outer_h/2, 9.8])   cube([17.0, 10.0, 3.4], center = true);
        translate([-outer_w/2, 12.0, 6.0]) cube([9.0, 10.5, 4.0], center = true);
        // M3 Counterbores
        for (sx = [-m3_x, m3_x], sy = [-m3_y, m3_y]) {
            translate([sx, sy, -0.2]) cylinder(r = 1.7, h = 13.0);
            translate([sx, sy, -0.2]) cylinder(r = 3.1, h = 2.6);
        }
    }
    for (sx = [-m3_x, m3_x], sy = [-m3_y, m3_y]) {
        translate([sx, sy, 2.0]) difference() {
            cylinder(r = 3.7, h = 9.0);
            translate([0, 0, -0.1]) cylinder(r = 1.7, h = 9.5);
        }
    }
}

translate([-34, 0, 0]) front_shell();
translate([ 34, 0, 0]) back_shell();
