"""Generates Popamp Modern: SVG pictures and skin.toml, a skin for Popamp 1.4.0.

Every window wears one shared title bar ([bars.title]) and only its name
differs; the shaded windows share one shade bar. The controls are drawn once
each, in controls/, at the size the main window's bar view needs, and every
window and view takes them from there.

Usage: python3 -I tools/gen_modern_skin.py .
Needs python3-fonttools and fonts-dejavu-core.
Own artwork in the spirit of the silver "modern" players; labels are
DejaVu Sans Condensed Bold outlines.
"""
import colorsys
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skinsvg  # noqa: E402
from skinsvg import Outlines, Svg, Toml, part, rrect, val  # noqa: E402

skinsvg.OUT = sys.argv[1]
FONT = Outlines("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf")
text_path, label = FONT.text_path, FONT.label

# --- palette -----------------------------------------------------------------
BODY = ("#f1f3f6", "#d6dbe1", "#b3bac3")
EDGE = "#56606c"
TITLE = ("#cfd5dc", "#a7afb9")
RULE = "#8a929c"
LCD = ("#0a131b", "#15222d")
LCD_TEXT = "#8fd6ff"
LCD_DIM = "#29475a"
INK = "#2b333d"
ACCENT = "#2f9bff"
FACE = ("#fdfdfe", "#c3c9d1")
FACE_DOWN = ("#aab2bc", "#e2e6ea")
RING = "#66707c"
GLOW = ("#7fd0ff", ACCENT, "#1f62b8")
LIST = {"normal": "#9fd8ff", "normal_bg": "#0d1720", "selected_bg": "#24496f"}
WHITE = "#ffffff"


def vis_colors():
    """Background, grid, 16 spectrum steps from the top down and 6 scope shades."""
    top, mid, bottom = (0xff, 0xff, 0xff), (0x2f, 0x9b, 0xff), (0x14, 0x3d, 0x73)
    steps = []
    for i in range(16):
        t = i / 15
        a, b, u = (top, mid, t * 2) if t < 0.5 else (mid, bottom, (t - 0.5) * 2)
        steps.append("#%02x%02x%02x" % tuple(round(a[k] + (b[k] - a[k]) * u) for k in range(3)))
    return [LCD[0], "#1b2a36"] + steps + [WHITE, "#c8e8ff", LCD_TEXT, "#4fb0f0", ACCENT, WHITE]


VIS = vis_colors()


# --- colour sets -------------------------------------------------------------
# The silver body stays as it is; a set changes the display and the lamps,
# which all share one hue. The other sets are the first one with that hue
# turned, so the light and dark steps keep their places.
def first_set():
    """Every colour a set can change, by name, as the blue set has them."""
    named = {"lcd-top": LCD[0], "lcd-bottom": LCD[1], "lcd-text": LCD_TEXT, "lcd-dim": LCD_DIM, "accent": ACCENT,
             "glow-light": GLOW[0], "glow-dark": GLOW[2], "list-text": LIST["normal"], "list-bg": LIST["normal_bg"],
             "list-selected": LIST["selected_bg"]}
    for i, color in enumerate(VIS):
        if color != WHITE and color not in named.values():
            named[f"vis-{i}"] = color
    return named


def turned(color, degrees):
    """`color` with its hue turned by `degrees`."""
    h, l, s = colorsys.rgb_to_hls(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    return "#%02x%02x%02x" % tuple(round(c * 255) for c in colorsys.hls_to_rgb((h + degrees / 360) % 1, l, s))


BLUE = first_set()
# Name and how far its hue is from the blue set's.
OTHER_SETS = (("Green", -70), ("Pink", 120))
skinsvg.CLASSES = {color: name for name, color in BLUE.items()}


def named(color):
    """The colour's name if a colour set can change it."""
    return skinsvg.CLASSES.get(color, color)


T = Toml()

# --- the shared title bar ------------------------------------------------------
# Every window's title bar: 14 high, silver, rounded at its top corners, with
# two ridges on each side of the window's name. The window's body starts under it.
BAR = 14
CORNER = 7  # the rounded ends' width
RIDGES = ((6, WHITE, ' opacity="0.8"'), (7, RULE, ""), (9, WHITE, ' opacity="0.8"'), (10, RULE, ""))
NAME_SIZE, NAME_BASE = 7.5, 10


def bar_ground(s, w, ridges=False):
    """A slice of the title bar `w` wide: the gradient, the edge on top, the rule under it."""
    s.add(f'<rect x="0" y="1" width="{w}" height="{BAR - 1}" fill="{s.grad(TITLE)}"/>')
    s.add(f'<line x1="0" y1="0.5" x2="{w}" y2="0.5" stroke="{EDGE}"/>')
    s.add(f'<line x1="0" y1="{BAR - 0.5}" x2="{w}" y2="{BAR - 0.5}" stroke="{RULE}"/>')
    if ridges:
        for y, color, extra in RIDGES:
            s.add(f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{color}"{extra}/>')


def bar_end(name, right):
    """A rounded end of the title bar."""
    w, r = CORNER, CORNER - 0.5
    s = Svg(w, BAR)
    if right:
        s.add(f'<path d="M0 0 H{w - r} A{r} {r} 0 0 1 {w} {r} V{BAR} H0 Z" fill="{s.grad(TITLE)}"/>')
        s.add(f'<path d="M0 0.5 H{w - r} A{r - 0.5} {r - 0.5} 0 0 1 {w - 0.5} {r} V{BAR}" fill="none" stroke="{EDGE}"/>')
    else:
        s.add(f'<path d="M{w} 0 H{r} A{r} {r} 0 0 0 0 {r} V{BAR} H{w} Z" fill="{s.grad(TITLE)}"/>')
        s.add(f'<path d="M{w} 0.5 H{r} A{r - 0.5} {r - 0.5} 0 0 0 0.5 {r} V{BAR}" fill="none" stroke="{EDGE}"/>')
    s.add(f'<line x1="0" y1="{BAR - 0.5}" x2="{w}" y2="{BAR - 0.5}" stroke="{RULE}"/>')
    s.save(name)


def name_art(path, text):
    """A window's name for its title bar, on nothing: the bar shows under it."""
    w = name_width(text)
    s = Svg(w, BAR)
    s.add(label(text, w / 2, NAME_BASE, NAME_SIZE, INK))
    s.save(path)


def name_width(text):
    return int(text_path(text, NAME_SIZE)[1]) + 2


NAMES = {"main": "POPAMP MODERN", "eq": "EQUALIZER", "playlist": "PLAYLIST", "library": "MEDIA LIBRARY"}


def title_art():
    bar_end("title/left.svg", right=False)
    bar_end("title/right.svg", right=True)
    plain = Svg(8, BAR)
    bar_ground(plain, 8)
    plain.save("title/plain.svg")
    ridged = Svg(8, BAR)
    bar_ground(ridged, 8, ridges=True)
    ridged.save("title/fill.svg")
    for key, text in NAMES.items():
        name_art(f"title/name-{key}.svg", text)
    for name, glyph in BUTTON_GLYPHS.items():
        small_button(f"title/{name}.svg", glyph)


def bar_piece(file, w):
    return {"normal": part(file, 0, 0, w, BAR)}


def title_bar_toml():
    plain = bar_piece("title/plain.svg", 8)
    T.table("[bars.title]", height=BAR, left=bar_piece("title/left.svg", CORNER), left_buttons=plain,
            left_fill=bar_piece("title/fill.svg", 8), title_left=bar_piece("title/plain.svg", 6), title_back=plain,
            title_right=bar_piece("title/plain.svg", 6), right_fill=bar_piece("title/fill.svg", 8), right_buttons=plain,
            right=bar_piece("title/right.svg", CORNER))


def window_head(comment, **kv):
    T.lines.append(f"\n# --- {comment} ---")
    T.table("[[window]]", **kv)


def normal_view(size, name_key=None, **kv):
    """`[window.normal]` with the shared title bar and the window's name on it."""
    head = dict(size=size)
    head.update(kv)
    head["title_bar"] = "title"
    if name_key:
        head["title_letters"] = {"normal": f"title/name-{name_key}.svg"}
    T.table("[window.normal]", **head)


# --- the bars' buttons -----------------------------------------------------------
GLYPH_MENU = f'<path d="M2.5 3.5 h5 M2.5 5 h5 M2.5 6.5 h5" stroke="{INK}" stroke-width="0.9"/>'
GLYPH_MIN = f'<path d="M2.5 6.8 h5" stroke="{INK}" stroke-width="1.3"/>'
GLYPH_SHADE = f'<path d="M2.5 3.2 h5 v3.6 h-5 Z M2.5 4.4 h5" stroke="{INK}" stroke-width="0.9" fill="none"/>'
GLYPH_UNSHADE = f'<path d="M2.5 3.2 h5 v3.6 h-5 Z M2.5 5.6 h5" stroke="{INK}" stroke-width="0.9" fill="none"/>'
GLYPH_CLOSE = f'<path d="M3 3 L7 7 M7 3 L3 7" stroke="{INK}" stroke-width="1.3"/>'
GLYPH_MAX = f'<path d="M2.5 3.2 h5 v3.6 h-5 Z" stroke="{INK}" stroke-width="0.9" fill="none"/><path d="M2.5 3.9 h5" stroke="{INK}" stroke-width="1.4"/>'
BUTTON_GLYPHS = {"menu": GLYPH_MENU, "min": GLYPH_MIN, "shade": GLYPH_SHADE, "unshade": GLYPH_UNSHADE, "close": GLYPH_CLOSE,
                 "max": GLYPH_MAX}


def small_button(name, glyph):
    """A title bar button, 10 x 10: normal and pressed side by side."""
    svg = Svg(20, 10)
    for i, face in enumerate((FACE, FACE_DOWN)):
        svg.add(f'<g transform="translate({i * 10},0)">')
        svg.add(rrect(0.5, 0.5, 9, 9, 2.5, svg.grad(face), RING))
        svg.add(glyph)
        svg.add("</g>")
    svg.save(name)


def small(name):
    return {"normal": part(f"title/{name}.svg", 0, 0, 10, 10), "pressed": part(f"title/{name}.svg", 10, 0, 10, 10)}


# Distance of each right-hand button from the bar's right end.
CLOSE_AT, SECOND_AT, THIRD_AT = 6, 18, 30


def bar_button(corner, at, look, **kv):
    T.table("[[window.bar_button]]", type=kv.pop("type", "button"), rect=[at, 2, 10, 10], corner=corner, **look, **kv)


def menu_button():
    bar_button("left", 6, small("menu"), gap=[0, 4], menu_press="main", cursor="mainmenu", tip="Main Menu")


def shade_button(at, cmd, cursor, last=False):
    look = small("shade")
    look.update(on=part("title/unshade.svg", 0, 0, 10, 10), on_pressed=part("title/unshade.svg", 10, 0, 10, 10))
    kv = {"cursor": cursor} if cursor else {}
    bar_button("right", at, look, type="toggle", gap=[6 if last else 2, 0], flag="shaded", click=cmd, **kv,
               tip="Toggle Windowshade Mode")


def close_button(cmd, cursor="close", gap=None):
    kv = {"gap": [gap, 0]} if gap is not None else {}
    bar_button("right", CLOSE_AT, small("close"), **kv, click=cmd, cursor=cursor, tip="Close")


# --- drawing -------------------------------------------------------------------
def panel(svg, x, y, w, h, r=3):
    """A dark display set into the body."""
    svg.add(rrect(x - 0.5, y - 0.5, w + 1, h + 1, r + 0.5, "none", "#ffffff", 1, ' opacity="0.8"'))
    svg.add(rrect(x, y, w, h, r, svg.grad(LCD), "#3a4450"))


def body_art(path, w, h, draw):
    """A window's body under the title bar, rounded at its bottom corners; `draw` adds to it in window coordinates."""
    s = Svg(w, h - BAR)
    bh, r = h - BAR, 7
    s.add(f'<path d="M0 0 H{w} V{bh - r} A{r} {r} 0 0 1 {w - r} {bh} H{r} A{r} {r} 0 0 1 0 {bh - r} Z" fill="{s.grad(BODY)}"/>')
    s.add(f'<path d="M0.5 0 V{bh - r} A{r - 0.5} {r - 0.5} 0 0 0 {r} {bh - 0.5} H{w - r} A{r - 0.5} {r - 0.5} 0 0 0 {w - 0.5} '
          f'{bh - r} V0" fill="none" stroke="{EDGE}"/>')
    s.add(f'<path d="M1.5 0 V{bh - r} A{r - 1.5} {r - 1.5} 0 0 0 {r} {bh - 1.5} H{w - r} A{r - 1.5} {r - 1.5} 0 0 0 {w - 1.5} '
          f'{bh - r} V0" fill="none" stroke="#ffffff" opacity="0.7"/>')
    s.add(f'<g transform="translate(0,-{BAR})">')
    draw(s)
    s.add("</g>")
    s.save(path)


# --- the controls ----------------------------------------------------------------
ICONS = {
    "prev": lambda c, s: f'<path d="M{c - s * .55} {c - s * .5} h{s * .2} v{s} h{-s * .2} Z M{c + s * .5} {c - s * .5} v{s} L{c - s * .3} {c} Z" fill="{INK}"/>',
    "play": lambda c, s: f'<path d="M{c - s * .35} {c - s * .55} L{c + s * .6} {c} L{c - s * .35} {c + s * .55} Z" fill="{ACCENT}"/>',
    "pause": lambda c, s: f'<path d="M{c - s * .45} {c - s * .5} h{s * .3} v{s} h{-s * .3} Z M{c + s * .15} {c - s * .5} h{s * .3} v{s} h{-s * .3} Z" fill="{INK}"/>',
    "stop": lambda c, s: f'<rect x="{c - s * .45}" y="{c - s * .45}" width="{s * .9}" height="{s * .9}" fill="{INK}"/>',
    "next": lambda c, s: f'<path d="M{c + s * .55} {c - s * .5} h{-s * .2} v{s} h{s * .2} Z M{c - s * .5} {c - s * .5} v{s} L{c + s * .3} {c} Z" fill="{INK}"/>',
    "eject": lambda c, s: f'<path d="M{c - s * .5} {c + s * .1} L{c} {c - s * .5} L{c + s * .5} {c + s * .1} Z M{c - s * .5} {c + s * .3} h{s} v{s * .2} h{-s} Z" fill="{INK}"/>',
}

# Name, diameter and icon size of the transport's round buttons.
TRANSPORT = (("prev", 20, 8), ("play", 22, 10), ("pause", 20, 8), ("stop", 20, 7), ("next", 20, 8), ("eject", 20, 7))
TRANSPORT_ACTS = {
    "prev": ({"click": "previous", "shift": "back5s", "ctrl": "start-of-list"}, "previous", "Previous"),
    "play": ({"click": "play", "shift": "open-file", "ctrl": "open-url"}, "play", "Play"),
    "pause": ({"click": "pause"}, "pause", "Pause"),
    "stop": ({"click": "stop", "shift": "stop-fadeout", "ctrl": "stop-after-current"}, "stop", "Stop"),
    "next": ({"click": "next", "shift": "fwd5s", "ctrl": "end-of-list"}, "next", "Next"),
    "eject": ({"click": "open-file", "shift": "open-folder", "ctrl": "open-url"}, "eject", "Open"),
}
TRANSPORT_PRESSED_Y = 24
# The toggles: name, label, flag, command, menu. All 28 x 12.
TOGGLES = (("shuffle", "SHUF", "shuffle", "toggle-shuffle", "shuffle"), ("repeat", "REP", "repeat", "toggle-repeat", "repeat"),
           ("eq", "EQ", "eq-window", "toggle-eq-window", None), ("pl", "PL", "playlist-window", "toggle-playlist-window", None))
TOGGLE_W, TOGGLE_H = 28, 12
VOL_W, VOL_H, VOL_STEPS = 76, 10, 28
BAL_W = 18
SEEK_THUMB = (22, 8)
BAND_W, BAND_H, EQ_THUMB_H = 14, 62, 7


def transport_x():
    """Each transport button's place in controls/transport.svg."""
    xs, x = {}, 0
    for name, d, _ in TRANSPORT:
        xs[name] = (x, d)
        x += d + 2
    return xs, x - 2


def round_face(svg, ox, oy, d, icon, size, down):
    c, r = d / 2, d / 2 - 1
    face = FACE_DOWN if down else FACE
    svg.add(f'<g transform="translate({ox},{oy})">')
    svg.add(f'<circle cx="{c}" cy="{c + 0.6}" r="{r}" fill="#000000" opacity="0.25"/>')
    svg.add(f'<circle cx="{c}" cy="{c}" r="{r}" fill="{svg.grad(face)}" stroke="{RING}"/>')
    svg.add(f'<circle cx="{c}" cy="{c}" r="{r - 1.5}" fill="none" stroke="#ffffff" opacity="{0.3 if down else 0.8}"/>')
    svg.add(ICONS[icon](c + (0.5 if down else 0), size))
    svg.add("</g>")


def pill_face(svg, ox, oy, w, h, text, down=False, on=None):
    """A pill button; with `on` given it has a lamp, lit while `on` holds."""
    svg.add(f'<g transform="translate({ox},{oy})">')
    svg.add(rrect(0.5, 0.5, w - 1, h - 1, h / 2 - 0.5, svg.grad(FACE_DOWN if down else FACE), RING))
    left = 3
    if on is not None:
        svg.add(f'<circle cx="{h / 2 + 1}" cy="{h / 2}" r="1.6" fill="{ACCENT if on else "#7d8792"}"/>')
        if on:
            svg.add(f'<circle cx="{h / 2 + 1}" cy="{h / 2}" r="3" fill="{ACCENT}" opacity="0.35"/>')
        left = h / 2 + 4
    # Between the lamp and the right end, smaller if it would not fit.
    right = w - 3
    size = min(7, 7 * (right - left) / text_path(text, 7)[1])
    svg.add(label(text, (left + right) / 2, h / 2 + size * 0.37, size, INK))
    svg.add("</g>")


# A toggle's four states, one under the other: normal, pressed, on, on and pressed.
STATES = ((False, False), (True, False), (False, True), (True, True))


def toggle_states(svg, ox, w, h, text, oy=0):
    for k, (down, on) in enumerate(STATES):
        pill_face(svg, ox, oy + k * (h + 2), w, h, text, down, on)


def toggle_look(file, x, w, h, y=0):
    keys = ("normal", "pressed", "on", "on_pressed")
    return {key: part(file, x, y + k * (h + 2), w, h) for k, key in enumerate(keys)}


def thumb_face(svg, ox, oy, w, h, down):
    svg.add(f'<g transform="translate({ox},{oy})">')
    svg.add(rrect(0.5, 0.5, w - 1, h - 1, min(w, h) / 2 - 0.5, svg.grad(FACE_DOWN if down else FACE), RING))
    svg.add(f'<line x1="{w / 2}" y1="2.5" x2="{w / 2}" y2="{h - 2.5}" stroke="{RING}" opacity="0.6"/>' if w > h else
            f'<line x1="2.5" y1="{h / 2}" x2="{w - 2.5}" y2="{h / 2}" stroke="{RING}" opacity="0.6"/>')
    svg.add("</g>")


def groove_frame(svg, ox, oy, w, h, k, count, vertical):
    """A groove filled to k/(count-1)."""
    glow = svg.grad(GLOW, *((1, 0) if vertical else (0, 1)))
    svg.add(f'<g transform="translate({ox},{oy})">')
    if vertical:
        gx, gw = w / 2 - 2, 4
        svg.add(rrect(gx, 0.5, gw, h - 1, 2, "#202a34", "#ffffff", 0.6))
        f = (h - 2) * k / max(count - 1, 1)
        if f > 0:
            svg.add(rrect(gx + 0.5, h - 1 - f, gw - 1, f, 1.5, glow))
    else:
        gy, gh = h / 2 - 2, 4
        svg.add(rrect(0.5, gy, w - 1, gh, 2, "#202a34", "#ffffff", 0.6))
        f = (w - 2) * k / max(count - 1, 1)
        if f > 0:
            svg.add(rrect(1, gy + 0.5, f, gh - 1, 1.5, glow))
    svg.add("</g>")


def thumb_pair(svg, oy, w, h):
    for i in (0, 1):
        thumb_face(svg, i * (w + 2), oy, w, h, i == 1)


def thumb_look(file, oy, w, h):
    return {"normal": part(file, 0, oy, w, h), "pressed": part(file, w + 2, oy, w, h)}


VOL_THUMB_Y = VOL_H * VOL_STEPS + 2
BAL_THUMB_Y = VOL_H + 2
EQ_THUMB_Y = BAND_H + 2


def controls_art():
    xs, width = transport_x()
    s = Svg(width, TRANSPORT_PRESSED_Y + 22)
    for name, d, size in TRANSPORT:
        for down in (False, True):
            round_face(s, xs[name][0], TRANSPORT_PRESSED_Y if down else 0, d, name, size, down)
    s.save("controls/transport.svg")

    s = Svg(len(TOGGLES) * (TOGGLE_W + 2) - 2, 4 * (TOGGLE_H + 2) - 2)
    for i, (_, text, _, _, _) in enumerate(TOGGLES):
        toggle_states(s, i * (TOGGLE_W + 2), TOGGLE_W, TOGGLE_H, text)
    s.save("controls/toggles.svg")

    s = Svg(VOL_W, VOL_THUMB_Y + VOL_H)
    for k in range(VOL_STEPS):
        groove_frame(s, 0, k * VOL_H, VOL_W, VOL_H, k, VOL_STEPS, False)
    thumb_pair(s, VOL_THUMB_Y, VOL_H, VOL_H)
    s.save("controls/volume.svg")

    s = Svg(2 * VOL_H + 2, BAL_THUMB_Y + VOL_H)
    groove_frame(s, 0, 0, BAL_W, VOL_H, 0, 1, False)
    thumb_pair(s, BAL_THUMB_Y, VOL_H, VOL_H)
    s.save("controls/balance.svg")

    w, h = SEEK_THUMB
    s = Svg(2 * w + 2, h)
    thumb_pair(s, 0, w, h)
    s.save("controls/position.svg")

    s = Svg(BAND_W * VOL_STEPS, EQ_THUMB_Y + EQ_THUMB_H)
    for k in range(VOL_STEPS):
        groove_frame(s, k * BAND_W, 0, BAND_W, BAND_H, k, VOL_STEPS, True)
    thumb_pair(s, EQ_THUMB_Y, BAND_W, EQ_THUMB_H)
    s.save("controls/eq-slider.svg")

    s = Svg(4 * (EQ_BUTTONS[1][1] + 2), len(EQ_BUTTONS) * (4 * (TOGGLE_H + 2)))
    for row, (_, w, text, states) in enumerate(EQ_BUTTONS):
        for k in range(states):
            down, on = STATES[k]
            pill_face(s, k * (w + 2), row * (TOGGLE_H + 2), w, TOGGLE_H, text, down, on if states == 4 else None)
    s.save("controls/eq-buttons.svg")


# The equalizer's buttons in controls/eq-buttons.svg, one row each: name, width, label, how many states.
EQ_BUTTONS = (("on", 28, "ON", 4), ("auto", 36, "AUTO", 4), ("presets", 52, "PRESETS", 2))


def eq_button_look(row, states):
    _, w, _, _ = EQ_BUTTONS[row]
    keys = ("normal", "pressed", "on", "on_pressed")[:states]
    return {key: part("controls/eq-buttons.svg", k * (w + 2), row * (TOGGLE_H + 2), w, TOGGLE_H) for k, key in enumerate(keys)}


def transport_buttons(mode, places, play_cmd="play", play_tip="Play"):
    """The transport, each button at `places[name]` = (x, y) or edges."""
    xs, _ = transport_x()
    for name, d, _ in TRANSPORT:
        x, _ = xs[name]
        look = {"normal": part("controls/transport.svg", x, 0, d, d),
                "pressed": part("controls/transport.svg", x, TRANSPORT_PRESSED_Y, d, d)}
        act, menu, tip = TRANSPORT_ACTS[name]
        if name == "play":
            act, tip = dict(act, click=play_cmd), play_tip
        place = places(name, d)
        T.el(mode, type="button", **place, **look, hit=look["normal"], **act, menu=menu, tip=tip)


def toggle_buttons(mode, places):
    for i, (name, _, flag, cmd, menu) in enumerate(TOGGLES):
        kv = dict(type="toggle", **places(name), **toggle_look("controls/toggles.svg", i * (TOGGLE_W + 2), TOGGLE_W, TOGGLE_H),
                  flag=flag, click=cmd)
        if menu:
            kv["menu"] = menu
        T.el(mode, **kv)


def volume_slider(mode, place):
    T.el(mode, type="slider", **place, value="volume",
         track={"file": "controls/volume.svg", "first": [0, 0, VOL_W, VOL_H], "step": [0, VOL_H], "count": VOL_STEPS},
         thumb=thumb_look("controls/volume.svg", VOL_THUMB_Y, VOL_H, VOL_H), thumb_len=VOL_H, reset=200, wheel_step=8,
         cursor="volbal", tip="Volume")


def balance_slider(mode, x, y):
    T.el(mode, type="image", rect=[x, y, BAL_W, VOL_H], normal=part("controls/balance.svg", 0, 0, BAL_W, VOL_H))
    T.el(mode, type="slider", rect=[x, y, BAL_W, VOL_H], value="balance",
         thumb=thumb_look("controls/balance.svg", BAL_THUMB_Y, VOL_H, VOL_H), thumb_len=VOL_H, reset=0, detent=16,
         cursor="volbal", tip="Balance")


def seek_slider(mode, place):
    w, h = SEEK_THUMB
    T.el(mode, type="slider", **place, value="position", thumb=thumb_look("controls/position.svg", 0, w, h), thumb_len=w,
         live=False, show="seekable", cursor="posbar", menu="seek")


# --- main window -----------------------------------------------------------------
MAIN_W, MAIN_H = 275, 116
# The transport's left ends, spread to the volume box.
MAIN_TRANSPORT_X = {"prev": 8, "play": 33, "pause": 60, "stop": 85, "next": 110, "eject": 135}
MAIN_TRANSPORT_MID = 92
# Toggles beside the display: shuffle, repeat, EQ, PL.
MAIN_TOGGLES = {"shuffle": (209, 33), "repeat": (239, 33), "eq": (209, 19), "pl": (239, 19)}
ONTOP = (209, 47, 58, TOGGLE_H)


def main_body(s):
    panel(s, 8, 19, 196, 40)
    # Display furniture.
    s.add(f'<line x1="92" y1="23" x2="92" y2="55" stroke="{LCD_DIM}"/>')
    s.add(label("KBPS", 113, 49.5, 5.5, LCD_DIM, "start"))
    s.add(label("KHZ", 152, 49.5, 5.5, LCD_DIM, "start"))
    # Seek groove: under the thumb (8 px from y=64), centred on it.
    s.add(rrect(8.5, 65, 258, 6, 3, "#28323c", "#ffffff", 0.8))
    # Volume and balance captions.
    s.add(label("VOLUME", 197, 85, 6, "#59636f"))
    s.add(label("BAL", 249, 85, 6, "#59636f"))
    s.add(rrect(158.5, 76.5, 108, 32, 5, "none", "#9aa2ac", 1, ' opacity="0.6"'))


def main_art():
    body_art("main/body.svg", MAIN_W, MAIN_H, main_body)
    x, y, w, h = ONTOP
    s = Svg(w, 4 * (h + 2) - 2)
    toggle_states(s, 0, w, h, "ON TOP")
    s.save("main/ontop.svg")
    s = Svg(56, 14)
    for row, text in enumerate(("STEREO", "MONO")):
        for i, color in enumerate((LCD_DIM, LCD_TEXT)):
            s.add(label(text, i * 28 + 14, row * 7 + 6, 6.2, color))
    s.save("main/stereo-mono.svg")
    status_art()


def status_art():
    """Status icons 9 x 9: playing, paused, stopped."""
    st = Svg(27, 9)
    st.add(f'<path d="M1.5 0.5 L8.5 4.5 L1.5 8.5 Z" fill="{LCD_TEXT}"/>')
    st.add(f'<path d="M10 1 h2.5 v7 h-2.5 Z M14 1 h2.5 v7 h-2.5 Z" fill="{LCD_TEXT}"/>')
    st.add(f'<rect x="19.5" y="1.5" width="6" height="6" fill="{LCD_TEXT}"/>')
    st.save("main/status.svg")


def status_icons(mode, x, y):
    for flag, sx in (("playing", 0), ("paused", 9), ("stopped", 18)):
        T.el(mode, type="image", rect=[x, y, 9, 9], normal=part("main/status.svg", sx, 0, 9, 9), show=flag)


def main_toml():
    W, H = MAIN_W, MAIN_H
    window_head("main window", id="main", placement="free", empty_press="move")
    normal_view([W, H], "main", see_through=True)
    n = "normal"
    T.el(n, type="image", rect=[0, BAR, W, H - BAR], normal="main/body.svg")
    T.el(n, type="drag", rect=[0, 0, W, BAR], double="toggle-windowshade", cursor="titlebar")
    # Display.
    status_icons(n, 14, 25)
    T.el(n, type="clock", rect=[26, 21, 63, 18], align="right", hide="stopped")
    T.el(n, type="button", rect=[26, 21, 63, 18], press="toggle-time-mode", menu="time")
    T.el(n, type="vis", rect=[13, 40, 76, 16])
    T.el(n, type="button", rect=[13, 40, 76, 16], press="cycle-vis-mode", menu="vis")
    T.el(n, type="marquee", rect=[96, 22, 104, 12], area=[2, 1, 100, 10], double="file-info", cursor="songname",
         tip="Song Title (right-click for options)", menu="song-title")
    T.el(n, type="text", rect=[97, 43, 15, 8], text="kbps")
    T.el(n, type="text", rect=[139, 43, 12, 8], text="khz")
    for row, (flag, x) in enumerate((("stereo", 96), ("mono", 126))):
        T.el(n, type="image", rect=[x, 51, 28, 7], normal=part("main/stereo-mono.svg", 0, row * 7, 28, 7),
             on=part("main/stereo-mono.svg", 28, row * 7, 28, 7), lit=flag)
    toggle_buttons(n, lambda name: {"rect": [*MAIN_TOGGLES[name], TOGGLE_W, TOGGLE_H]})
    x, y, w, h = ONTOP
    T.el(n, type="toggle", rect=[x, y, w, h], **toggle_look("main/ontop.svg", 0, w, h), flag="always-on-top",
         click="toggle-always-on-top", tip="Toggle Always-On-Top")
    seek_slider(n, {"rect": [9, 64, 257, SEEK_THUMB[1]]})
    transport_buttons(n, lambda name, d: {"rect": [MAIN_TRANSPORT_X[name], MAIN_TRANSPORT_MID - d // 2, d, d]})
    volume_slider(n, {"rect": [164, 89, VOL_W, VOL_H]})
    balance_slider(n, 244, 89)
    main_shade_view()


def main_bar_buttons():
    menu_button()
    bar_button("right", THIRD_AT, small("min"), gap=[6, 0], click="minimize", cursor="min", tip="Minimize")
    shade_button(SECOND_AT, "toggle-windowshade", "winbut")
    close_button("exit")


def main_shade_view():
    T.table("[window.shade]", see_through=True, size=[MAIN_W, BAR], cursor="wsnormal", shade_bar="main")
    main_bar_buttons()


# --- the shade bar -----------------------------------------------------------------
# Every shaded window is this silver strip, rounded at both ends; a display
# can be set into it from three pieces.
SHADE_LCD = (2, 10)  # its top and height


def shade_end(name, right):
    w, r = CORNER, 6
    s = Svg(w, BAR)
    if right:
        fill = f"M0 0 H{w - r} A{r} {r} 0 0 1 {w} {r} V{BAR - r} A{r} {r} 0 0 1 {w - r} {BAR} H0 Z"
        edge = f"M0 0.5 H{w - r} A{r - 0.5} {r - 0.5} 0 0 1 {w - 0.5} {r} V{BAR - r} A{r - 0.5} {r - 0.5} 0 0 1 {w - r} {BAR - 0.5} H0"
    else:
        fill = f"M{w} 0 H{r} A{r} {r} 0 0 0 0 {r} V{BAR - r} A{r} {r} 0 0 0 {r} {BAR} H{w} Z"
        edge = f"M{w} 0.5 H{r} A{r - 0.5} {r - 0.5} 0 0 0 0.5 {r} V{BAR - r} A{r - 0.5} {r - 0.5} 0 0 0 {r} {BAR - 0.5} H{w}"
    s.add(f'<path d="{fill}" fill="{s.grad(BODY)}"/>')
    s.add(f'<path d="{edge}" fill="none" stroke="{EDGE}"/>')
    s.save(name)


def lcd_slice(w, h, cap=None, r=2):
    """A slice of a display: its left or right end, or a middle part to tile."""
    s = Svg(w, h)
    edge = {
        "left": f"M{w} 0.5 H{r + 0.5} a{r} {r} 0 0 0 -{r} {r} V{h - 0.5 - r} a{r} {r} 0 0 0 {r} {r} H{w}",
        "right": f"M0 0.5 H{w - r - 0.5} a{r} {r} 0 0 1 {r} {r} V{h - 0.5 - r} a{r} {r} 0 0 1 -{r} {r} H0",
        None: f"M0 0.5 H{w} M0 {h - 0.5} H{w}",
    }[cap]
    fill = {"left": f"M{w} 0 H{r} a{r} {r} 0 0 0 -{r} {r} V{h - r} a{r} {r} 0 0 0 {r} {r} H{w} Z",
            "right": f"M0 0 H{w - r} a{r} {r} 0 0 1 {r} {r} V{h - r} a{r} {r} 0 0 1 -{r} {r} H0 Z",
            None: f"M0 0 H{w} V{h} H0 Z"}[cap]
    s.add(f'<path d="{fill}" fill="{s.grad(LCD)}"/>')
    s.add(f'<path d="{edge}" fill="none" stroke="#3a4450"/>')
    return s


def shade_art():
    shade_end("shade/left.svg", right=False)
    shade_end("shade/right.svg", right=True)
    s = Svg(8, BAR)
    s.add(f'<rect width="8" height="{BAR}" fill="{s.grad(BODY)}"/>')
    for y in (0.5, BAR - 0.5):
        s.add(f'<line x1="0" y1="{y}" x2="8" y2="{y}" stroke="{EDGE}"/>')
    s.save("shade/fill.svg")
    _, h = SHADE_LCD
    lcd_slice(3, h, "left").save("shade/lcd-left.svg")
    lcd_slice(8, h).save("shade/lcd-mid.svg")
    lcd_slice(3, h, "right").save("shade/lcd-right.svg")
    s = Svg(45, 8)
    for i, name in enumerate(("prev", "play", "pause", "stop", "next")):
        s.add(f'<g transform="translate({i * 9},1)">' + ICONS[name](4, 6).replace(ACCENT, INK) + "</g>")
    s.save("shade/transport.svg")


def shade_bar_toml(key, double, cursor=None):
    piece = lambda name, w: {"normal": part(f"shade/{name}.svg", 0, 0, w, BAR)}  # noqa: E731
    fill = piece("fill", 8)
    T.table(f"[shade_bars.{key}]", height=BAR, left=piece("left", CORNER), left_buttons=fill, fill=fill, right_buttons=fill,
            right=piece("right", CORNER))
    kv = {"cursor": cursor} if cursor else {}
    T.table(f"[[shade_bars.{key}.element]]", type="drag", edges=[0, 0, "end", BAR], double=double, **kv)


def shade_el(key, **kv):
    T.el(f"[[shade_bars.{key}.element]]", **kv)


def inset(edge, by):
    """`edge` (a number or "end-n") moved `by` to the right."""
    return edge + by if isinstance(edge, int) else f"end-{int(edge[4:]) - by}"


def shade_lcd(key, left, right):
    """A display in a shade bar from `left` to `right` (numbers or "end-n")."""
    top, h = SHADE_LCD
    head = f"[[shade_bars.{key}.element]]"
    T.el(head, type="image", edges=[left, top, inset(left, 3), top + h], normal="shade/lcd-left.svg")
    T.el(head, type="image", edges=[inset(left, 3), top, inset(right, -3), top + h], normal="shade/lcd-mid.svg", fill="tile")
    T.el(head, type="image", edges=[inset(right, -3), top, right, top + h], normal="shade/lcd-right.svg")


def main_shade():
    shade_bar_toml("main", "toggle-windowshade")
    shade_el("main", type="image", rect=[20, 3, 45, 8], normal="shade/transport.svg")
    for i, cmd in enumerate(("previous", "play", "pause", "stop", "next")):
        shade_el("main", type="button", rect=[20 + i * 9, 3, 8, 8], press=cmd)
    shade_lcd("main", 70, 202)
    shade_el("main", type="text", rect=[73, 3, 126, 8], text="title")


# --- bar ---------------------------------------------------------------------------
# A strip across the screen: the transport on the left, the display stretching
# in the middle, the volume and the toggles on the right. Placed at the bottom
# of the screen by default. It is as high as the controls need.
BAR_VIEW_H = 24
# The display inside the bar, from its top to its bottom.
LCD_TOP, LCD_BOTTOM = 2, 22
BAR_TRANSPORT_X = 16
# The fixed display: play state, time and vis.
BAR_DISPLAY_X, BAR_DISPLAY_W = 148, 136
# The stretching display, from the bar's left end to its right end counted from the bar's right end.
BAR_SPAN = (BAR_DISPLAY_X + BAR_DISPLAY_W + 6, 220)


def bar_window():
    bar_art()
    bar_toml()


def bar_art():
    body = Svg(8, BAR_VIEW_H)
    body.add(f'<rect width="8" height="{BAR_VIEW_H}" fill="{body.grad(BODY)}"/>')
    for y in (0.5, BAR_VIEW_H - 0.5):
        body.add(f'<line x1="0" y1="{y}" x2="8" y2="{y}" stroke="{EDGE}"/>')
    body.save("bar/body.svg")
    h = LCD_BOTTOM - LCD_TOP
    d = Svg(BAR_DISPLAY_W, h)
    panel(d, 0.5, 0.5, BAR_DISPLAY_W - 1, h - 1, 2)
    d.add(f'<line x1="77.5" y1="3" x2="77.5" y2="{h - 3}" stroke="{LCD_DIM}"/>')
    d.save("bar/display.svg")
    lcd_slice(4, h, "left").save("bar/lcd-left.svg")
    tile = lcd_slice(8, h)
    tile.add(f'<rect x="0" y="{h - 6}" width="8" height="2" fill="#28323c"/>')
    tile.save("bar/lcd-tile.svg")
    lcd_slice(4, h, "right").save("bar/lcd-right.svg")


def bar_toml():
    H = BAR_VIEW_H
    top, bottom = LCD_TOP, LCD_BOTTOM
    left, right = BAR_SPAN
    T.lines.append("\n# --- the main window as a bar ---")
    T.table("[window.bar]", edge="bottom", size=[640, H])
    n = "bar"
    T.el(n, type="image", edges=[0, 0, "end", H], normal="bar/body.svg", fill="tile")
    T.el(n, type="button", rect=[3, 7, 10, 10], **small("menu"), menu_press="main", cursor="mainmenu", tip="Main Menu")
    xs, x = {}, BAR_TRANSPORT_X
    for name, d, _ in TRANSPORT:
        xs[name] = x
        x += d + 1
    transport_buttons(n, lambda name, d: {"rect": [xs[name], (H - d) // 2, d, d]})
    # Fixed display.
    dx = BAR_DISPLAY_X
    T.el(n, type="image", rect=[dx, top, BAR_DISPLAY_W, bottom - top], normal="bar/display.svg")
    status_icons(n, dx + 4, 7)
    T.el(n, type="clock", rect=[dx + 14, 3, 60, 18], align="right", hide="stopped")
    T.el(n, type="button", rect=[dx + 14, 3, 60, 18], press="toggle-time-mode", menu="time")
    T.el(n, type="vis", rect=[dx + 81, 5, 51, 14])
    T.el(n, type="button", rect=[dx + 81, 5, 51, 14], press="cycle-vis-mode", menu="vis")
    # Stretching display: the title over a seek bar.
    T.el(n, type="image", edges=[left, top, left + 4, bottom], normal="bar/lcd-left.svg")
    T.el(n, type="image", edges=[left + 4, top, f"end-{right + 4}", bottom], normal="bar/lcd-tile.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{right + 4}", top, f"end-{right}", bottom], normal="bar/lcd-right.svg")
    T.el(n, type="marquee", edges=[left + 4, 3, f"end-{right + 4}", 13], double="file-info", cursor="songname",
         tip="Song Title (right-click for options)", menu="song-title")
    seek_slider(n, {"edges": [left + 3, 13, f"end-{right + 3}", 13 + SEEK_THUMB[1]]})
    # Volume, toggles and Close.
    volume_slider(n, {"edges": [f"end-{right - 6}", 7, f"end-{right - 6 - VOL_W}", 7 + VOL_H]})
    order = ("eq", "pl", "shuffle", "repeat")
    toggle_buttons(n, lambda name: {"edges": [f"end-{132 - (TOGGLE_W + 1) * order.index(name)}", 6,
                                              f"end-{132 - (TOGGLE_W + 1) * order.index(name) - TOGGLE_W}", 6 + TOGGLE_H]})
    T.el(n, type="button", edges=["end-13", 7, "end-3", 17], **small("close"), click="exit", cursor="close", tip="Close")


# --- equalizer -------------------------------------------------------------------
BANDS = ("60", "170", "310", "600", "1K", "3K", "6K", "12K", "14K", "16K")
GRAPH = (86, 16, 113, 19)


def eq_body(s):
    panel(s, 8, 33, 259, 77)
    # Scale and band captions.
    for y, t in ((44, "+12"), (73.5, "0"), (103, "-12")):
        s.add(label(t, 41, y + 2, 5.5, LCD_TEXT, "end"))
        s.add(f'<line x1="44" y1="{y}" x2="262" y2="{y}" stroke="{LCD_DIM}" stroke-dasharray="1 2"/>')
    s.add(label("PRE", 22, 108.5, 5.5, LCD_TEXT))
    for i, b in enumerate(BANDS):
        s.add(label(b, 58 + i * 20 + 7, 108.5, 5.5, LCD_TEXT))


def graph_art():
    """The equalizer curve's ground, its colour from top to bottom and the preamp's line."""
    _, _, w, h = GRAPH
    s = Svg(w + 3, h + 3)
    s.add(f'<rect width="{w}" height="{h}" fill="{s.grad(LCD)}"/>')
    s.add(f'<line x1="0" y1="{h / 2}" x2="{w}" y2="{h / 2}" stroke="{LCD_DIM}" stroke-dasharray="1 2"/>')
    s.add(f'<rect x="{w + 2}" y="0" width="1" height="{h}" fill="{s.grad(GLOW)}"/>')
    s.add(f'<rect x="0" y="{h + 2}" width="{w}" height="1" fill="{LCD_DIM}"/>')
    s.save("eq/graph.svg")


def eq_window():
    W, H = 275, 116
    body_art("eq/body.svg", W, H, eq_body)
    graph_art()

    window_head("equalizer", id="equalizer", placement="docked", empty_press="move")
    normal_view([W, H], "eq", see_through=True, cursor="eqnormal")
    n = "normal"
    T.el(n, type="image", rect=[0, BAR, W, H - BAR], normal="eq/body.svg")
    T.el(n, type="drag", rect=[0, 0, W, BAR], double="toggle-eq-shade", cursor="eqtitle")
    T.el(n, type="toggle", rect=[9, 19, 28, TOGGLE_H], **eq_button_look(0, 4), flag="eq-on", click="toggle-eq")
    T.el(n, type="toggle", rect=[40, 19, 36, TOGGLE_H], **eq_button_look(1, 4), flag="eq-autoload", click="toggle-eq-autoload")
    x, y, w, h = GRAPH
    T.el(n, type="eq-graph", rect=[x, y, w, h], ground=part("eq/graph.svg", 0, 0, w, h), line=part("eq/graph.svg", w + 2, 0, 1, h),
         preamp=part("eq/graph.svg", 0, h + 2, w, 1))
    T.el(n, type="button", rect=[214, 19, 52, TOGGLE_H], **eq_button_look(2, 2), menu_press="eq-presets", menu="eq-presets")
    sliders = [("preamp", 15)] + [(f"eq-band-{i + 1}", 58 + i * 20) for i in range(10)]
    for value, x in sliders:
        T.el(n, type="slider", rect=[x, 38, BAND_W, BAND_H], value=value, vertical=True,
             track={"file": "controls/eq-slider.svg", "first": [0, 0, BAND_W, BAND_H], "step": [BAND_W, 0], "count": VOL_STEPS,
                    "per_row": VOL_STEPS, "map": "falling"},
             thumb=thumb_look("controls/eq-slider.svg", EQ_THUMB_Y, BAND_W, EQ_THUMB_H), thumb_len=EQ_THUMB_H, reset=31,
             wheel_step=-2, cursor="eqslid", menu="eq-presets")
    T.table("[window.shade]", see_through=True, size=[W, BAR], cursor="eqnormal", shade_bar="eq")
    shade_button(SECOND_AT, "toggle-eq-shade", None, last=True)
    close_button("toggle-eq-window", "eqclose")


def eq_shade():
    """The shaded equalizer, as in the classic skins: its name, the volume and the balance."""
    shade_bar_toml("eq", "toggle-eq-shade", "eqtitle")
    shade_el("eq", type="image", rect=[10, 0, name_width(NAMES["eq"]), BAR], normal="title/name-eq.svg")
    volume_slider("[[shade_bars.eq.element]]", {"rect": [90, 2, VOL_W, VOL_H]})
    balance_slider("[[shade_bars.eq.element]]", 172, 2)


# --- playlist --------------------------------------------------------------------
def side(name, w):
    s = Svg(w, 29)
    s.add(f'<rect x="0" y="0" width="{w}" height="29" fill="{s.grad(BODY[1:], 1, 0)}"/>')
    edge = 0.5 if name.endswith("left.svg") else w - 0.5
    s.add(f'<line x1="{edge}" y1="0" x2="{edge}" y2="29" stroke="{EDGE}"/>')
    s.save(name)


def groove():
    """The playlist's scroll groove, laid over the right side."""
    s = Svg(8, 29)
    s.add('<rect x="0" y="0" width="8" height="29" fill="#1d2731"/>')
    s.save("pl/groove.svg")


def cornered(w, h, corner, r=7):
    """Path of a w x h rectangle with one rounded corner: bl or br."""
    return {
        "bl": f"M0 0 H{w} V{h} H{r} A{r} {r} 0 0 1 0 {h - r} Z",
        "br": f"M0 0 H{w} V{h - r} A{r} {r} 0 0 1 {w - r} {h} H0 Z",
        None: f"M0 0 H{w} V{h} H0 Z",
    }[corner]


def bottom(name, w, draw=None, corner=None, folder="pl"):
    s = Svg(w, 38)
    s.add(f'<path d="{cornered(w, 38, corner)}" fill="{s.grad(BODY[1:])}"/>')
    x0, x1 = (7 if corner == "bl" else 0), (w - 7 if corner == "br" else w)
    s.add(f'<line x1="{x0}" y1="37.5" x2="{x1}" y2="37.5" stroke="{EDGE}"/>')
    s.add(f'<line x1="0" y1="0.5" x2="{w}" y2="0.5" stroke="#ffffff" opacity="0.7"/>')
    if draw:
        draw(s)
    s.save(f"{folder}/{name}.svg")


def pl_pill(s, x):
    s.add(rrect(x + 0.5, 8.5, 24, 18, 4, s.grad(FACE), RING))


def pill_text(s, x, text):
    s.add(label(text, x + 12.5, 20, 6.5, INK))


def bottom_left(s):
    s.add(f'<path d="M0.5 0 V31 a6.5 6.5 0 0 0 6.5 6.5" fill="none" stroke="{EDGE}"/>')


PL_PILLS = ((12, "ADD"), (40, "REM"), (68, "SEL"), (96, "MISC"))


def menus():
    """The playlist's ADD, REM, SEL and MISC, laid over the bottom left."""
    s = Svg(125, 38)
    for x, text in PL_PILLS:
        pl_pill(s, x)
        pill_text(s, x, text)
    s.save("pl/menus.svg")


def pill_label(path, text):
    """The text on the bottom right pill; each window has its own."""
    s = Svg(25, 38)
    pill_text(s, 0, text)
    s.save(path)


def bottom_right(s):
    s.add(f'<path d="M149.5 0 V31 a6.5 6.5 0 0 1 -6.5 6.5" fill="none" stroke="{EDGE}"/>')
    panel(s, 7, 6, 86, 10, 2)
    panel(s, 68, 21, 30, 10, 2)
    for i, name in enumerate(("prev", "play", "pause", "stop", "next", "eject")):
        s.add(f'<g transform="translate({6 + i * 9},22)">' + ICONS[name](4, 7) + "</g>")
    pl_pill(s, 106)
    for k in (1, 2, 3):
        s.add(f'<path d="M{147 - 3 * k} 35 L147 {35 - 3 * k}" stroke="{RING}"/>')


# Popup items, 22 x 18: normal and pressed side by side.
def item(name, text):
    s = Svg(44, 18)
    for i, face in enumerate((FACE, FACE_DOWN)):
        s.add(f'<g transform="translate({i * 22},0)">')
        s.add(rrect(0.5, 0.5, 21, 17, 3, s.grad(face), RING))
        s.add(label(text, 11, 12, 6, INK))
        s.add("</g>")
    s.save(f"pl/item-{name}.svg")


PL_MENUS = (
    ("add", 12, [("file", "FILE", {"click": "pl-add-files"}), ("dir", "DIR", {"click": "pl-add-folder"}),
                 ("url", "URL", {"click": "pl-add-url"})]),
    ("rem", 40, [("rmisc", "MISC", {"menu_release": "playlist-remove-misc"}), ("rsel", "SEL", {"click": "pl-remove-selected"}),
                 ("crop", "CROP", {"click": "pl-crop-selected"}), ("rall", "ALL", {"click": "clear-playlist"})]),
    ("sel", 68, [("sall", "ALL", {"click": "select-all"}), ("snone", "NONE", {"click": "select-none"}),
                 ("sinv", "INV", {"click": "invert-selection"})]),
    ("misc", 96, [("mopt", "OPTS", {"menu_release": "playlist-misc"}), ("minfo", "INFO", {"click": "file-info"}),
                   ("msort", "SORT", {"menu_release": "playlist-sort"})]),
    ("list", None, [("lnew", "NEW", {"click": "clear-playlist"}), ("lsave", "SAVE", {"click": "playlist-save"}),
                    ("lload", "LOAD", {"click": "playlist-open"})]),
)


def playlist_window():
    side("pl/left.svg", 12)
    side("pl/right.svg", 20)
    groove()
    bottom("bottom-left", 125, bottom_left, "bl")
    bottom("bottom-tile", 25)
    bottom("bottom-right", 150, bottom_right, "br")
    menus()
    pill_label("pl/list.svg", "LIST")
    s = Svg(18, 18)
    thumb_pair(s, 0, 8, 18)
    s.save("pl/scroll-thumb.svg")
    for _, _, items in PL_MENUS:
        for key, text, _ in items:
            item(key, text)
    playlist_toml()


SCROLL_THUMB = {"normal": part("pl/scroll-thumb.svg", 0, 0, 8, 18), "pressed": part("pl/scroll-thumb.svg", 10, 0, 8, 18)}


def frame(n, pill):
    """The frame under the title bar the playlist and the library share, with the window's own pill text."""
    T.el(n, type="image", edges=[0, BAR, 12, "end-38"], normal="pl/left.svg", fill="tile")
    T.el(n, type="image", edges=["end-20", BAR, "end", "end-38"], normal="pl/right.svg", fill="tile")
    T.el(n, type="image", edges=[125, "end-38", "end-150", "end"], normal="pl/bottom-tile.svg", fill="tile")
    T.el(n, type="image", edges=[0, "end-38", 125, "end"], normal="pl/bottom-left.svg")
    T.el(n, type="image", edges=["end-150", "end-38", "end", "end"], normal="pl/bottom-right.svg")
    T.el(n, type="image", edges=["end-44", "end-38", "end-19", "end"], normal=pill)


def playlist_toml():
    window_head("playlist", id="playlist", placement="docked", empty_press="nothing", wheel_scrolls_list=True)
    normal_view([275, 116], "playlist", resize_step=[25, 29], see_through=True, cursor="pnormal")
    n = "normal"
    frame(n, "pl/list.svg")
    T.el(n, type="image", edges=["end-15", BAR, "end-7", "end-38"], normal="pl/groove.svg", fill="tile")
    T.el(n, type="image", edges=[0, "end-38", 125, "end"], normal="pl/menus.svg")
    T.el(n, type="drag", edges=[0, 0, "end", BAR], double="toggle-pl-shade", cursor="ptbar")
    T.el(n, type="list", edges=[12, BAR, "end-20", "end-38"], menu="playlist-row")
    T.el(n, type="list-scroll", edges=["end-15", BAR, "end-7", "end-38"], thumb=SCROLL_THUMB, cursor="pvscroll")
    T.el(n, type="text", edges=["end-141", "end-31", "end-59", "end-23"], text="playlist-time")
    T.el(n, type="text", edges=["end-80", "end-16", "end-54", "end-8"], text="playlist-clock", hide="stopped")
    T.el(n, type="resize", edges=["end-12", "end-12", "end", "end"], cursor="psize")
    for i, cmd in enumerate(("previous", "play", "pause", "stop", "next", "open-file")):
        T.el(n, type="button", edges=[f"end-{144 - i * 9}", "end-16", f"end-{136 - i * 9}", "end-8"], click=cmd)
    for name, left, items in PL_MENUS:
        l, r = ((left, left + 25) if left is not None else ("end-44", "end-19"))
        T.el(n, type="popup", edges=[l, "end-30", r, "end-12"], above=True)
        for key, _, act in items:
            T.lines.append("[[window.normal.element.item]]")
            T.lines.append(f'normal = {val(part(f"pl/item-{key}.svg", 0, 0, 22, 18))}')
            T.lines.append(f'pressed = {val(part(f"pl/item-{key}.svg", 22, 0, 22, 18))}')
            for k, v in act.items():
                T.lines.append(f"{k} = {val(v)}")
    T.table("[window.shade]", see_through=True, size=[275, BAR], resize_step=[25, 0], cursor="pnormal", shade_bar="playlist")
    shade_button(SECOND_AT, "toggle-pl-shade", "pwinbut", last=True)
    close_button("toggle-playlist-window", "pclose")


def playlist_shade():
    """The shaded playlist, as in the classic skins: the song and the time on a display as wide as the window."""
    shade_bar_toml("playlist", "toggle-pl-shade", "ptbar")
    shade_lcd("playlist", 8, "end-38")
    shade_el("playlist", type="text", edges=[11, 3, "end-82", 11], text="title")
    shade_el("playlist", type="text", edges=["end-78", 3, "end-42", 11], text="playlist-clock", hide="stopped")


# --- media library ---------------------------------------------------------------
# The playlist's frame under the title bar. Under the title bar a display with the song and the visualizer; over
# the bottom a band with the position bar; in the bottom the status, the main window's transport in the middle, the
# volume and the pill that opens the library's menu. The right side has no scroll groove: each list in the
# window has its own scroll bar. What is inside the frame the player draws itself, in the [playlist] colours.

ML_STRIP_TOP, ML_STRIP_H = BAR, 48
ML_LIST_TOP = ML_STRIP_TOP + ML_STRIP_H
ML_PANEL = (12, 3, 42)  # the display from the window's left, its top in the strip, its height
ML_PANEL_END = 12  # the display's right end from the window's end
ML_LEFT, ML_RIGHT, ML_TILE = 220, 20, 8
ML_SEEK_H = 14  # the band over the bottom
ML_CLOCK = (28, ML_STRIP_TOP + 6)
ML_TITLE_ROW = ML_STRIP_TOP + 26
ML_RATE_ROW = ML_STRIP_TOP + 36
ML_VIS_X = ML_LEFT - 8  # the visualizer from here to the display's right, a line before it


def ml_piece(name, w, h, left=False, right=False, draw=None):
    """A piece of the band or the strip: the playlist's side metal, the window's edge at either end."""
    s = Svg(w, h)
    s.add(f'<rect x="0" y="0" width="{w}" height="{h}" fill="{s.grad(BODY[1:], 0, 1)}"/>')
    for on, x in ((left, 0.5), (right, w - 0.5)):
        if on:
            s.add(f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{EDGE}"/>')
    if draw:
        draw(s)
    s.save(f"ml/{name}.svg")


def band(x0, y, x1, h, r, left, right):
    """The outline of a band from `x0` to `x1`: rounded at the ends it has, open at the others."""
    if left and right:
        return area_of(x0, y, x1, h, r, True, True)
    if left:
        return f"M{x1} {y} H{x0 + r} a{r} {r} 0 0 0 -{r} {r} V{y + h - r} a{r} {r} 0 0 0 {r} {r} H{x1}"
    if right:
        return f"M{x0} {y} H{x1 - r} a{r} {r} 0 0 1 {r} {r} V{y + h - r} a{r} {r} 0 0 1 -{r} {r} H{x0}"
    return f"M{x0} {y} H{x1} M{x0} {y + h} H{x1}"


def area_of(x0, y, x1, h, r, left, right):
    """The band's inside, for its fill."""
    a, b = (x0 + r if left else x0), (x1 - r if right else x1)
    d = f"M{a} {y}"
    d += f"H{b} a{r} {r} 0 0 1 {r} {r} V{y + h - r} a{r} {r} 0 0 1 -{r} {r}" if right else f"H{x1} V{y + h}"
    d += f"H{a} a{r} {r} 0 0 1 -{r} -{r} V{y + r} a{r} {r} 0 0 1 {r} -{r} Z" if left else f"H{x0} Z"
    return d


def ml_display(s, x0, x1, left=False, right=False):
    """The display from `x0` to `x1`, rounded where it ends, open where it goes on into the next piece."""
    _, py, ph = ML_PANEL
    a, b = (x0 + 0.5 if left else x0), (x1 - 0.5 if right else x1)
    s.add(f'<path d="{band(a - 1, py - 1, b + 1, ph + 2, 4, left, right)}" fill="none" stroke="#ffffff" opacity="0.8"/>')
    s.add(f'<path d="{area_of(a, py, b, ph, 3, left, right)}" fill="{s.grad(LCD)}"/>')
    s.add(f'<path d="{band(a, py, b, ph, 3, left, right)}" fill="none" stroke="#3a4450"/>')
    s.add(f'<line x1="{x0}" y1="{ML_STRIP_H - 0.5}" x2="{x1}" y2="{ML_STRIP_H - 0.5}" stroke="{RULE}"/>')


def ml_strip_left(s):
    ml_display(s, ML_PANEL[0], ML_LEFT, left=True)
    py, ph = ML_PANEL[1], ML_PANEL[2]
    s.add(f'<line x1="{ML_VIS_X - 3.5}" y1="{py + 4}" x2="{ML_VIS_X - 3.5}" y2="{py + ph - 4}" stroke="{LCD_DIM}"/>')
    row = ML_RATE_ROW - ML_STRIP_TOP + 6.5
    s.add(label("KBPS", 33, row, 5.5, LCD_DIM, "start"))
    s.add(label("KHZ", 72, row, 5.5, LCD_DIM, "start"))


def ml_groove(s, x0, x1, left=False, right=False):
    """The position bar's groove, as the main window's: rounded where it ends."""
    a, b = (x0 + 0.5 if left else x0), (x1 - 0.5 if right else x1)
    s.add(f'<path d="{area_of(a, 4.5, b, 6, 3, left, right)}" fill="#28323c"/>')
    s.add(f'<path d="{band(a, 4.5, b, 6, 3, left, right)}" fill="none" stroke="#ffffff" stroke-width="0.8"/>')
    s.add(f'<line x1="{x0}" y1="0.5" x2="{x1}" y2="0.5" stroke="{RULE}"/>')


def ml_bottom_left(s):
    bottom_left(s)
    panel(s, 12, 12, 100, 12, 2)


def ml_bottom_right(s):
    s.add(f'<path d="M149.5 0 V31 a6.5 6.5 0 0 1 -6.5 6.5" fill="none" stroke="{EDGE}"/>')
    pl_pill(s, 106)
    for k in (1, 2, 3):
        s.add(f'<path d="M{147 - 3 * k} 35 L147 {35 - 3 * k}" stroke="{RING}"/>')


def library_art():
    pill_label("ml/menu.svg", "MENU")
    h, end = ML_STRIP_H, ML_RIGHT - ML_PANEL_END
    ml_piece("strip-left", ML_LEFT, h, left=True, draw=ml_strip_left)
    ml_piece("strip-mid", ML_TILE, h, draw=lambda s: ml_display(s, 0, ML_TILE))
    ml_piece("strip-right", ML_RIGHT, h, right=True, draw=lambda s: ml_display(s, 0, end, right=True))
    ml_piece("seek-left", ML_LEFT, ML_SEEK_H, left=True, draw=lambda s: ml_groove(s, ML_PANEL[0], ML_LEFT, left=True))
    ml_piece("seek-mid", ML_TILE, ML_SEEK_H, draw=lambda s: ml_groove(s, 0, ML_TILE))
    ml_piece("seek-right", ML_RIGHT, ML_SEEK_H, right=True, draw=lambda s: ml_groove(s, 0, end, right=True))
    bottom("bottom-left", 125, ml_bottom_left, "bl", folder="ml")
    bottom("bottom-right", 150, ml_bottom_right, "br", folder="ml")


def ml_row(n, name, top, h):
    """A row of the library's pieces `h` high: `name`-left, `name`-mid tiled and `name`-right."""
    bottom = top + h if isinstance(top, int) else f"end-{int(top[4:]) - h}"
    T.el(n, type="image", edges=[0, top, ML_LEFT, bottom], normal=f"ml/{name}-left.svg")
    T.el(n, type="image", edges=[ML_LEFT, top, f"end-{ML_RIGHT}", bottom], normal=f"ml/{name}-mid.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{ML_RIGHT}", top, "end", bottom], normal=f"ml/{name}-right.svg")


def centre(dx):
    """A place `dx` from the window's middle."""
    return f"center+{dx}" if dx >= 0 else f"center-{-dx}"


# The library's transport, each button's left end from the first's.
ML_TRANSPORT_X = {"prev": 0, "play": 23, "pause": 48, "stop": 71, "next": 94, "eject": 117}
ML_TRANSPORT_W = 117 + 20


def library_window():
    library_art()
    window_head("media library", id="library", placement="docked", empty_press="nothing", wheel_scrolls_list=True)
    normal_view([400, 232], "library", resize_step=[25, 29], see_through=True, cursor="pnormal")
    n, top, low = "normal", ML_LIST_TOP, f"end-{38 + ML_SEEK_H}"
    ml_row(n, "strip", ML_STRIP_TOP, ML_STRIP_H)
    T.el(n, type="image", edges=[0, top, 12, low], normal="pl/left.svg", fill="tile")
    T.el(n, type="image", edges=["end-20", top, "end", low], normal="pl/right.svg", fill="tile")
    ml_row(n, "seek", low, ML_SEEK_H)
    T.el(n, type="image", edges=[125, "end-38", "end-150", "end"], normal="pl/bottom-tile.svg", fill="tile")
    T.el(n, type="image", edges=[0, "end-38", 125, "end"], normal="ml/bottom-left.svg")
    T.el(n, type="image", edges=["end-150", "end-38", "end", "end"], normal="ml/bottom-right.svg")
    T.el(n, type="image", edges=["end-44", "end-38", "end-19", "end"], normal="ml/menu.svg")
    T.el(n, type="drag", edges=[0, 0, "end", BAR], double="toggle-library-maximize", cursor="ptbar")
    # the display: the play state, the clock, the song, the rates and the visualizer
    cx, cy = ML_CLOCK
    status_icons(n, 16, cy + 4)
    T.el(n, type="clock", rect=[cx, cy, 63, 18], align="right", hide="stopped")
    T.el(n, type="button", rect=[cx, cy, 63, 18], press="toggle-time-mode", menu="time")
    T.el(n, type="marquee", rect=[15, ML_TITLE_ROW, ML_VIS_X - 23, 12], area=[2, 1, ML_VIS_X - 27, 10], double="file-info",
         cursor="songname", tip="Song Title (right-click for options)", menu="song-title")
    T.el(n, type="text", rect=[16, ML_RATE_ROW, 15, 8], text="kbps")
    T.el(n, type="text", rect=[57, ML_RATE_ROW, 12, 8], text="khz")
    py, ph = ML_STRIP_TOP + ML_PANEL[1], ML_PANEL[2]
    vis = [ML_VIS_X, py + 3, f"end-{ML_PANEL_END + 3}", py + ph - 3]
    T.el(n, type="vis", edges=vis)
    T.el(n, type="button", edges=vis, press="cycle-vis-mode", menu="vis")
    T.el(n, type="library", edges=[12, top, "end-12", low], menu="library", thumb=SCROLL_THUMB)
    # the position bar along the band's groove
    y0 = 38 + ML_SEEK_H - 3
    seek_slider(n, {"edges": [ML_PANEL[0], f"end-{y0}", f"end-{ML_PANEL_END}", f"end-{y0 - SEEK_THUMB[1]}"]})
    T.el(n, type="text", edges=[16, "end-25", 110, "end-15"], text="library-status")
    # the main window's transport in the middle; Play plays the track picked in the library
    half = ML_TRANSPORT_W // 2

    def place(name, d):
        x, y = ML_TRANSPORT_X[name] - half, 19 + d // 2
        return {"edges": [centre(x), f"end-{y}", centre(x + d), f"end-{y - d}"]}

    transport_buttons(n, place, play_cmd="library-play", play_tip="Play the picked track")
    volume_slider(n, {"edges": ["end-132", "end-24", f"end-{132 - VOL_W}", f"end-{24 - VOL_H}"]})
    T.el(n, type="button", edges=["end-44", "end-30", "end-19", "end-12"], menu_release="library", tip="Library Menu")
    T.el(n, type="resize", edges=["end-12", "end-12", "end", "end"], cursor="psize")
    bar_button("right", SECOND_AT, small("max"), gap=[6, 0], click="toggle-library-maximize", tip="Maximize")
    close_button("toggle-library-window", "pclose")


# --- plug-in windows -----------------------------------------------------------------
# The frame of every plug-in window: the title bar, thin sides and a bottom, rounded at its corners.
PLUGIN_SIDE, PLUGIN_BOTTOM = 5, 8


def plugin_art():
    side("plugin/left.svg", PLUGIN_SIDE)
    side("plugin/right.svg", PLUGIN_SIDE)
    for name, w, corner in (("bottom-left", CORNER, "bl"), ("bottom-mid", 8, None), ("bottom-right", CORNER + 8, "br")):
        s = Svg(w, PLUGIN_BOTTOM)
        s.add(f'<path d="{cornered(w, PLUGIN_BOTTOM, corner)}" fill="{s.grad(BODY[1:])}"/>')
        h = PLUGIN_BOTTOM
        if corner == "bl":
            s.add(f'<path d="M0.5 0 V{h - 7} a6.5 6.5 0 0 0 6.5 6.5 H{w}" fill="none" stroke="{EDGE}"/>')
        elif corner == "br":
            s.add(f'<path d="M0 {h - 0.5} H{w - 7} a6.5 6.5 0 0 0 6.5 -6.5 V0" fill="none" stroke="{EDGE}"/>')
            for k in (1, 2):
                s.add(f'<path d="M{w - 3 - 3 * k} {h - 2} L{w - 3} {h - 2 - 3 * k}" stroke="{RING}"/>')
        else:
            s.add(f'<line x1="0" y1="{h - 0.5}" x2="{w}" y2="{h - 0.5}" stroke="{EDGE}"/>')
        s.save(f"plugin/{name}.svg")


def plugin_window():
    plugin_art()
    window_head("plug-in windows", id="plugin", placement="docked", empty_press="nothing")
    normal_view([100, 50], resize_step=[1, 1], cursor="pnormal", see_through=True)
    n, s, b = "normal", PLUGIN_SIDE, PLUGIN_BOTTOM
    T.el(n, type="image", edges=[0, BAR, s, f"end-{b}"], normal="plugin/left.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{s}", BAR, "end", f"end-{b}"], normal="plugin/right.svg", fill="tile")
    T.el(n, type="image", edges=[0, f"end-{b}", CORNER, "end"], normal="plugin/bottom-left.svg")
    T.el(n, type="image", edges=[CORNER, f"end-{b}", f"end-{CORNER + 8}", "end"], normal="plugin/bottom-mid.svg", fill="tile")
    T.el(n, type="image", edges=[f"end-{CORNER + 8}", f"end-{b}", "end", "end"], normal="plugin/bottom-right.svg")
    T.el(n, type="drag", edges=[0, 0, "end", BAR], cursor="ptbar")
    T.el(n, type="content", edges=[s, BAR, f"end-{s}", f"end-{b}"])
    T.el(n, type="resize", edges=["end-10", "end-10", "end", "end"], cursor="psize")
    close_button("close-window", "pclose", gap=6)


def main():
    T.lines.append("# Popamp Modern: a skin with round buttons and rounded windows, for Popamp 1.4.0.")
    T.lines.append("# Own artwork; labels are DejaVu Sans Condensed Bold outlines. Written by tools/gen_modern_skin.py.")
    T.table("[meta]", name="Popamp Modern", author="Popamp", format_version=1, min_popamp="1.4.0")
    T.table("[colors.Blue]", **BLUE)
    for name, degrees in OTHER_SETS:
        T.table(f"[colors.{name}]", **{key: turned(color, degrees) for key, color in BLUE.items()})
    T.table("[text]", size=7, color=named(LCD_TEXT))
    T.table("[clock]", size=16, color=named(LCD_TEXT))
    T.table("[title]", size=8, color=INK)
    T.table("[playlist]", current=WHITE, **{key: named(color) for key, color in LIST.items()})
    T.table("[vis]", colors=[named(color) for color in VIS])
    title_art()
    shade_art()
    controls_art()
    title_bar_toml()
    main_shade()
    eq_shade()
    playlist_shade()
    main_window_toml_and_bar()
    eq_window()
    playlist_window()
    library_window()
    plugin_window()
    T.save()


def main_window_toml_and_bar():
    main_art()
    main_toml()
    # Right after the main window: its bar view is part of the same window.
    bar_window()


main()
