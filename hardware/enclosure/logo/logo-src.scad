// DecksmithOS logo for the enclosure's back wall (light shines through it).
// A simplified redraw of the skin logo (mixxx/skins/*/images/decksmithos_logo.png):
// the waveform as separate spikes (no centre line: printed in a vertical wall,
// the wall between the spikes would hang in the air), the name in Quicksand
// Bold, made bolder, without "DJ APPLIANCE". Sizes in mm, at the final size.
// make-logo.sh renders it and adds the bridges that hold the letters' counters.
stage = "final";        // "text" (letters only, for finding the counters) or "final"
logo_w = 80;            // width of the name
text_size = 9.3;        // Quicksand size giving logo_w
text_bold = 0.15;       // outline grown by this much (stroke ~1.0 -> ~1.3 mm; more closes the e)
wave_h = 19;            // waveform height (peak to peak)
wave_gap = 3;           // waveform to the top of the letters
spike_w = 1.4;          // spike width (hole); the wall between spikes is pitch - spike_w
spike_pitch = 2.8;
spike_min = 1.4;        // shortest spike half-height
tail_dash = 2.6;        // dashes at both ends, where the logo's line fades out
tail_n = 2;

include <bridges.scad>   // module bridges2d(), written by make-bridges.py

function bump(t, c, s) = exp(-pow((t - c) / s, 2));
function env(t) = 0.12 + 0.88 * max(bump(t, 0.5, 0.11), 0.62 * bump(t, 0.24, 0.08), 0.7 * bump(t, 0.76, 0.08));

module name2d() {
    offset(r = text_bold) text("DecksmithOS", size = text_size, font = "Quicksand:style=Bold",
                               halign = "center", valign = "baseline", $fn = 24);
}

module wave2d() {
    n = floor((logo_w - 2 * tail_n * (tail_dash + spike_pitch)) / spike_pitch);
    up = rands(0.55, 1, n, 7);
    dn = rands(0.45, 1, n, 11);
    x0 = -(n - 1) * spike_pitch / 2;
    half = wave_h / 2;
    for (i = [0 : n - 1]) {
        t = i / (n - 1);
        a = max(spike_min, half * env(t) * up[i]);
        b = max(spike_min, half * env(t) * dn[i]);
        hull() for (y = [a - spike_w / 2, -(b - spike_w / 2)])
            translate([x0 + i * spike_pitch, y]) circle(d = spike_w, $fn = 16);
    }
    // fading line ends: short dashes (each top edge is a short bridge)
    for (s = [-1, 1], k = [0 : tail_n - 1]) {
        xa = s * (-x0 + spike_pitch + k * (tail_dash + spike_pitch));
        hull() for (x = [xa, xa + s * (tail_dash - spike_w)])
            translate([x, 0]) circle(d = spike_w * 0.8, $fn = 16);
    }
}

if (stage == "text") name2d();
else {
    cap = text_size * 0.7;
    // origin: centre of the logo's bounding box
    total = cap + text_bold + wave_gap + wave_h;
    translate([0, -total / 2]) {
        difference() {
            name2d();
            bridges2d();
        }
        translate([0, cap + text_bold + wave_gap + wave_h / 2]) wave2d();
    }
}
