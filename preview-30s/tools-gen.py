"""Writes the HyperFrames scene files for the 30 s preview. Output is plain HTML."""
import math, os, sys

OUT = sys.argv[1]
W, H = 1280, 720
os.makedirs(f"{OUT}/compositions", exist_ok=True)

INK = "#0b0b12"
YOU = "#f08a24"      # orange hoodie (you)
YOU_D = "#c0661a"
SIS = "#2fb4a6"      # teal hoodie (sister)
SIS_D = "#1f867b"
BEANIE = "#8e5bd6"

DEFS = """
<defs>
  <filter id="{p}-rim" x="-30%" y="-30%" width="160%" height="160%">
    <feDropShadow dx="0" dy="0" stdDeviation="3" flood-color="#ffd9a8" flood-opacity="0.55"/>
  </filter>
  <filter id="{p}-glow" x="-100%" y="-100%" width="300%" height="300%">
    <feGaussianBlur stdDeviation="10"/>
  </filter>
  <radialGradient id="{p}-lamp" cx="50%" cy="0%" r="100%">
    <stop offset="0" stop-color="#ffcf8a" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#ffcf8a" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="{p}-vig" cx="50%" cy="50%" r="75%">
    <stop offset="0.55" stop-color="#000" stop-opacity="0"/>
    <stop offset="1" stop-color="#000" stop-opacity="0.75"/>
  </radialGradient>
</defs>"""


def kid(cid, color, dark, x, y, s, facing=1, sit=False, back=False, beanie=False,
        lids=False, smile=False, arm_r=0, arm_l=0):
    """Stick-figure kid. Origin = feet. Animated parts are inner groups with ids:
    {cid} (whole, animate squash/move), {cid}-armF (front arm), {cid}-armB, {cid}-eyes,
    {cid}-mouth, {cid}-lids."""
    f = facing
    if sit:
        legs = (f'<path d="M{-6*f},-58 L{38*f},-58 L{40*f},0" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="M{6*f},-58 L{48*f},-56 L{52*f},0" stroke="{INK}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        legs = (f'<g id="{cid}-legs"><line x1="-11" y1="0" x2="-9" y2="-60" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
                f'<line x1="11" y1="0" x2="9" y2="-60" stroke="{INK}" stroke-width="8" stroke-linecap="round"/></g>')
    body = f'<path d="M-36,-58 Q-40,-120 -28,-146 Q0,-158 28,-146 Q40,-120 36,-58 Z" fill="{color}"/>'
    pocket = f'<path d="M-18,-82 L18,-82 L14,-66 L-14,-66 Z" fill="{dark}" opacity="0.6"/>'
    hood = f'<ellipse cx="0" cy="-176" rx="45" ry="43" fill="{dark}"/>'
    head = f'<circle cx="{3*f if not back else 0}" cy="-174" r="35" fill="{INK}"/>'
    face = ""
    if not back:
        ex = 6 * f
        face = (f'<g id="{cid}-eyes"><ellipse cx="{ex-12}" cy="-180" rx="6.5" ry="9" fill="#fff"/>'
                f'<ellipse cx="{ex+12}" cy="-180" rx="6.5" ry="9" fill="#fff"/></g>')
        if lids:
            face += (f'<g id="{cid}-lids"><rect x="{ex-20}" y="-191" width="16" height="8" fill="{INK}"/>'
                     f'<rect x="{ex+4}" y="-191" width="16" height="8" fill="{INK}"/></g>')
        face += (f'<path id="{cid}-mouth" d="M{ex-9},-160 Q{ex},{-152 if smile else -158} {ex+9},-160" '
                 f'stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity="{1 if smile else 0.8}"/>')
    else:
        hood = f'<ellipse cx="0" cy="-174" rx="46" ry="44" fill="{dark}"/>'
        head = f'<circle cx="0" cy="-178" r="34" fill="{INK}"/>'
        body = f'<path d="M-38,-58 Q-42,-122 -30,-148 Q0,-162 30,-148 Q42,-122 38,-58 Z" fill="{color}"/>'
        pocket = ""
    hat = ""
    if beanie:
        hat = (f'<path d="M-36,-188 Q-34,-226 0,-228 Q34,-226 36,-188 Z" fill="{BEANIE}"/>'
               f'<rect x="-38" y="-194" width="76" height="12" rx="6" fill="#6d3fb5"/>'
               f'<circle cx="0" cy="-232" r="9" fill="{BEANIE}"/>')

    def arm(aid, side, rot):
        sx = 28 * side
        return (f'<g id="{aid}" style="transform-box:view-box" data-sx="{sx}">'
                f'<g transform="translate({sx},-134)"><g id="{aid}-r" data-rot="{rot}">'
                f'<line x1="0" y1="0" x2="0" y2="58" stroke="{color}" stroke-width="13" stroke-linecap="round"/>'
                f'<circle cx="0" cy="62" r="7" fill="{INK}"/></g></g></g>')
    armB = arm(f"{cid}-armB", -f, arm_l)
    armF = arm(f"{cid}-armF", f, arm_r)
    return (f'<g transform="translate({x},{y}) scale({s})"><g id="{cid}" filter="url(#{{p}}-rim)">'
            f'{armB}{legs}{body}{pocket}{hood}{head}{hat}{face}{armF}</g></g>')


def scene(sid, dur, svg_body, js, bg="#120d18"):
    svg_body = svg_body.replace("{p}", sid)
    defs = DEFS.replace("{p}", sid)
    html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; background: {bg}; overflow: hidden; }}
    #{sid}-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    <svg id="{sid}-svg" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
      {defs}
      <g id="{sid}-cam" transform="translate(0 0) scale(1)">
{svg_body}
      </g>
      <rect width="{W}" height="{H}" fill="url(#{sid}-vig)" pointer-events="none"/>
    </svg>
  </div>
  <script>
    (function () {{
    const tl = gsap.timeline({{ paused: true }});
    const S = "#{sid}";
    // set every arm's starting rotation from its data-rot
    document.querySelectorAll('[id^="{sid}"][data-rot]').forEach(function (el) {{
      tl.set(el, {{ rotation: parseFloat(el.dataset.rot), transformOrigin: "50% 0%" }}, 0);
    }});
{js}
    window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""
    open(f"{OUT}/compositions/{sid}.html", "w").write(html)


def cam(sid, t, scale, cx, cy, dur=0, ease="power2.inOut"):
    """Frame (cx,cy) in the centre at `scale`. dur 0 = hard cut. Drives the SVG transform attribute."""
    x = W / 2 - cx * scale
    y = H / 2 - cy * scale
    tr = f"translate({x:.1f} {y:.1f}) scale({scale})"
    if dur == 0:
        return f'    tl.set("#{sid}-cam", {{ attr: {{ transform: "{tr}" }} }}, {t});\n'
    return f'    tl.to("#{sid}-cam", {{ attr: {{ transform: "{tr}" }}, duration: {dur}, ease: "{ease}" }}, {t});\n'


def blink(cid, t):
    return (f'    tl.to("#{cid}-eyes", {{ scaleY: 0.1, svgOrigin: "0 -180", duration: 0.06 }}, {t});\n'
            f'    tl.to("#{cid}-eyes", {{ scaleY: 1, svgOrigin: "0 -180", duration: 0.08 }}, {t+0.08});\n')


def aim_angle(shoulder, target):
    """rotation (deg) that turns a downward arm toward target."""
    a = math.degrees(math.atan2(target[1] - shoulder[1], target[0] - shoulder[0]))
    return a - 90


def hand_of(x, y, s, side, rot):
    sx, sy = x + 28 * side * s, y - 134 * s
    r = math.radians(rot + 90)
    return sx + 62 * s * math.cos(r), sy + 62 * s * math.sin(r)


# ---------- shared set pieces ----------
def living_room(lamp_x=200):
    return f"""
    <rect width="{W}" height="{H}" fill="#241a2c"/>
    <rect y="520" width="{W}" height="200" fill="#17111d"/>
    <rect x="760" y="120" width="230" height="170" rx="6" fill="#1b2238"/>
    <rect x="770" y="130" width="210" height="150" fill="#2c3a63" opacity="0.7"/>
    <circle cx="940" cy="170" r="16" fill="#f5e7c4" opacity="0.8"/>
    <line x1="875" y1="130" x2="875" y2="280" stroke="#1b2238" stroke-width="6"/>
    <polygon points="{lamp_x-160},720 {lamp_x+160},720 {lamp_x+40},210 {lamp_x-40},210" fill="url(#{{p}}-lamp)"/>
    <line x1="{lamp_x}" y1="520" x2="{lamp_x}" y2="220" stroke="#0e0a12" stroke-width="7"/>
    <path d="M{lamp_x-40},225 L{lamp_x+40},225 L{lamp_x+26},180 L{lamp_x-26},180 Z" fill="#e8b46a"/>
    <circle cx="{lamp_x}" cy="215" r="34" fill="#ffcf8a" opacity="0.35" filter="url(#{{p}}-glow)"/>
    <rect x="960" y="330" width="210" height="14" fill="#3a2a3e"/>
    <rect x="975" y="344" width="10" height="176" fill="#2d2133"/>
    <rect x="1145" y="344" width="10" height="176" fill="#2d2133"/>
"""


def couch(x, w=420):
    return f"""
    <rect x="{x}" y="430" width="{w}" height="70" rx="22" fill="#3c2a4d"/>
    <rect x="{x+10}" y="480" width="{w-20}" height="60" rx="16" fill="#4a3560"/>
    <rect x="{x-20}" y="455" width="45" height="95" rx="18" fill="#3c2a4d"/>
    <rect x="{x+w-25}" y="455" width="45" height="95" rx="18" fill="#3c2a4d"/>
"""


def phone_svg(pid, x, y, s=1):
    return (f'<g transform="translate({x},{y}) scale({s})"><g id="{pid}">'
            f'<circle id="{pid}-halo" r="40" fill="#7fd1ff" opacity="0.35" filter="url(#{{p}}-glow)"/>'
            f'<rect x="-13" y="-24" width="26" height="48" rx="5" fill="#101018"/>'
            f'<rect id="{pid}-screen" x="-10" y="-20" width="20" height="40" rx="3" fill="#7fd1ff"/>'
            f'<rect x="-5" y="-6" width="10" height="16" rx="1.5" fill="none" stroke="#101018" stroke-width="2"/>'
            f'<rect id="{pid}-bat" x="-3" y="2" width="6" height="6" fill="#101018"/>'
            f'</g></g>')


def street():
    houses = ""
    for i, (hx, hw, hh) in enumerate([(40, 160, 200), (230, 140, 170), (690, 180, 220), (900, 150, 190), (1080, 200, 210)]):
        houses += f'<rect x="{hx}" y="{560-hh}" width="{hw}" height="{hh}" fill="#1b1424"/>'
        houses += f'<polygon points="{hx-10},{560-hh} {hx+hw/2},{560-hh-60} {hx+hw+10},{560-hh}" fill="#160f1e"/>'
        for k in range(2):
            houses += f'<rect x="{hx+25+k*(hw-70)}" y="{560-hh+40}" width="26" height="32" fill="#f7c66b" opacity="{0.85 if (i+k)%2 else 0.25}"/>'
    sky = "".join(f'<rect x="{x}" y="{430-h}" width="{w}" height="{h}" fill="#2a1f3a"/>'
                  for x, w, h in [(0, 70, 160), (80, 50, 220), (150, 90, 130), (420, 60, 250), (500, 80, 180),
                                  (600, 50, 210), (820, 70, 170), (1000, 60, 240), (1190, 90, 150)])
    return f"""
    <defs><linearGradient id="{{p}}-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1a1230"/><stop offset="0.6" stop-color="#5a2f52"/><stop offset="1" stop-color="#c46a4a"/>
    </linearGradient></defs>
    <rect width="{W}" height="{H}" fill="url(#{{p}}-sky)"/>
    <circle cx="1100" cy="110" r="38" fill="#f6e6c8" opacity="0.9"/>
    {''.join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#fff" opacity="0.7"/>' for x, y in [(90,60),(300,40),(520,90),(700,30),(880,70),(1230,50),(400,150),(980,160),(160,170)])}
    {sky}
    {houses}
    <rect y="560" width="{W}" height="160" fill="#120d18"/>
    <rect y="600" width="{W}" height="14" fill="#2a2233"/>
"""


def lamppost(x, top=240):
    return f"""
    <polygon points="{x-170},720 {x+170},720 {x+18},{top+10} {x-18},{top+10}" fill="url(#{{p}}-lamp)"/>
    <line x1="{x}" y1="612" x2="{x}" y2="{top}" stroke="#0b0910" stroke-width="10"/>
    <path d="M{x},{top} Q{x-10},{top-30} {x-45},{top-30}" stroke="#0b0910" stroke-width="8" fill="none"/>
    <circle cx="{x-45}" cy="{top-18}" r="14" fill="#ffe3a6"/>
    <circle cx="{x-45}" cy="{top-18}" r="46" fill="#ffd27a" opacity="0.5" filter="url(#{{p}}-glow)"/>
"""


# ================= S1 room (3.8s): the phone is far away =================
sid = "room"
body = living_room(160) + couch(220) + phone_svg("room-ph", 1065, 300) + \
    kid("room-you", YOU, YOU_D, 430, 548, 1.05, back=True, sit=False)
js = cam(sid, 0, 1.0, 640, 360) + cam(sid, 0.01, 1.08, 640, 380, 1.9, "sine.inOut")
js += '    tl.fromTo("#room-fade", { opacity: 1 }, { opacity: 0, duration: 0.6, ease: "power1.out" }, 0);\n'
js += cam(sid, 2.0, 3.2, 1065, 300)  # cut: "Charging."
js += '    tl.fromTo("#room-ph-bat", { scaleY: 1 }, { scaleY: 0.3, svgOrigin: "0 8", duration: 0.5, ease: "steps(3)" }, 2.0);\n'
js += '    tl.fromTo("#room-ph-halo", { opacity: 0.35 }, { opacity: 0.7, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut" }, 2.0);\n'
js += '    tl.to("#room-ph", { rotation: 10, svgOrigin: "0 20", duration: 0.08, yoyo: true, repeat: 5, ease: "sine.inOut" }, 2.65);\n'
body += f'<rect id="room-fade" width="{W}" height="{H}" fill="#000"/>'
scene(sid, 3.8, body, js)

# ================= S2 zip (6.2s): thread fetches the phone =================
sid = "zip"
kx, ky, ks = 250, 600, 1.15
ph = (1065, 300)
sh = (kx + 28 * ks, ky - 134 * ks)
rot = aim_angle(sh, ph)
hx, hy = hand_of(kx, ky, ks, 1, rot)
body = living_room(620) + couch(130, 360) + \
    kid("zip-you", YOU, YOU_D, kx, ky, ks, facing=1, sit=True, arm_r=10, arm_l=15) + \
    f'<line id="zip-line" x1="{hx:.1f}" y1="{hy:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#eef3ff" stroke-width="3" stroke-linecap="round" filter="url(#zip-rim)"/>' + \
    phone_svg("zip-ph", 0, 0) + \
    f'<circle id="zip-hit" cx="{ph[0]}" cy="{ph[1]}" r="30" fill="none" stroke="#fff" stroke-width="4" opacity="0"/>'
js = cam(sid, 0, 1.0, 640, 360)
js += f'    tl.set("#zip-ph", {{ x: {ph[0]}, y: {ph[1]} }}, 0);\n'
js += blink("zip-you", 0.15)
js += f'    tl.to("#zip-you-armF-r", {{ rotation: 40, transformOrigin: "50% 0%", duration: 0.18, ease: "power2.in" }}, 0.35);\n'
js += f'    tl.to("#zip-you-armF-r", {{ rotation: {rot:.1f}, transformOrigin: "50% 0%", duration: 0.22, ease: "back.out(2.4)" }}, 0.53);\n'
js += f'    tl.to("#zip-you", {{ x: 6, duration: 0.2, ease: "power2.out" }}, 0.53);\n'
js += f'    tl.to("#zip-line", {{ attr: {{ x2: {ph[0]}, y2: {ph[1]} }}, duration: 0.22, ease: "expo.out" }}, 1.35);\n'
js += f'    tl.fromTo("#zip-hit", {{ opacity: 1, scale: 0.4, svgOrigin: "{ph[0]} {ph[1]}" }}, {{ opacity: 0, scale: 1.8, svgOrigin: "{ph[0]} {ph[1]}", duration: 0.35, ease: "power2.out" }}, 1.57);\n'
js += f'    tl.to("#zip-ph", {{ rotation: -8, duration: 0.06, yoyo: true, repeat: 3 }}, 2.5);\n'
js += cam(sid, 2.7, 1.25, 700, 380, 0.5, "power2.out")
js += f'    tl.to("#zip-ph", {{ x: {hx:.1f}, y: {hy:.1f}, rotation: -540, duration: 0.42, ease: "expo.in" }}, 3.1);\n'
js += f'    tl.to("#zip-line", {{ attr: {{ x2: {hx:.1f}, y2: {hy:.1f} }}, duration: 0.42, ease: "expo.in" }}, 3.1);\n'
js += f'    tl.set("#zip-line", {{ opacity: 0 }}, 3.53);\n'
js += f'    tl.to("#zip-you", {{ scaleY: 0.92, scaleX: 1.05, transformOrigin: "50% 100%", duration: 0.07 }}, 3.52);\n'
js += f'    tl.to("#zip-you", {{ scaleY: 1, scaleX: 1, transformOrigin: "50% 100%", duration: 0.35, ease: "elastic.out(1,0.4)" }}, 3.59);\n'
js += cam(sid, 4.3, 2.3, kx + 40, ky - 170)   # punch-in on the grin
js += f'    tl.to("#zip-you-mouth", {{ attr: {{ d: "M-3,-160 Q6,-148 15,-160" }}, opacity: 1, duration: 0.25, ease: "back.out(3)" }}, 4.35);\n'
js += f'    tl.to("#zip-you-armF-r", {{ rotation: -150, transformOrigin: "50% 0%", duration: 0.4, ease: "power2.out" }}, 4.35);\n'
js += f'    tl.to("#zip-ph", {{ x: {hx-20:.1f}, y: {hy-95:.1f}, rotation: -720, duration: 0.4, ease: "power2.out" }}, 4.35);\n'
js += blink("zip-you", 5.3)
scene(sid, 6.2, body, js)

# ================= S3 sister (1.8s): "Okay. Do that again." =================
sid = "sis"
body = living_room(980) + couch(300) + \
    kid("sis-her", SIS, SIS_D, 640, 760, 2.6, facing=-1, sit=False, beanie=True, lids=True)
js = cam(sid, 0, 1.0, 640, 360) + cam(sid, 0.01, 1.07, 640, 330, 1.7, "sine.inOut")
js += '    tl.to("#sis-her-mouth", { attr: { d: "M-15,-158 L-3,-158" }, duration: 0.1 }, 0.2);\n'
js += '    tl.to("#sis-her-lids", { y: 4, duration: 0.3, ease: "power2.inOut" }, 0.6);\n'
js += '    tl.to("#sis-her-eyes", { x: 8, duration: 0.2, ease: "power2.out" }, 0.9);\n'
scene(sid, 1.8, body, js)

# ================= kitchen helper =================
def kitchen(sid):
    return f"""
    <rect width="{W}" height="{H}" fill="#1e2330"/>
    <rect y="0" width="{W}" height="40" fill="#151923"/>
    <rect x="80" y="90" width="300" height="130" fill="#262c3d"/>
    <rect x="410" y="90" width="300" height="130" fill="#262c3d"/>
    <polygon points="460,720 820,720 690,40 590,40" fill="url(#{{p}}-lamp)"/>
    <line x1="640" y1="0" x2="640" y2="40" stroke="#0b0910" stroke-width="5"/>
    <path d="M610,40 L670,40 L655,20 L625,20 Z" fill="#e8b46a"/>
    <circle cx="640" cy="45" r="40" fill="#ffd27a" opacity="0.4" filter="url(#{{p}}-glow)"/>
    <rect y="560" width="{W}" height="160" fill="#141721"/>
"""

def table(x, w):
    return (f'<rect x="{x}" y="470" width="{w}" height="18" rx="4" fill="#6b4a36"/>'
            f'<rect x="{x+20}" y="488" width="12" height="130" fill="#4d3427"/>'
            f'<rect x="{x+w-32}" y="488" width="12" height="130" fill="#4d3427"/>')

def bowl(bid, x, y):
    return (f'<g transform="translate({x},{y})"><g id="{bid}">'
            f'<path d="M-34,0 Q-30,30 0,32 Q30,30 34,0 Z" fill="#e9e4da"/>'
            f'<ellipse cx="0" cy="0" rx="34" ry="8" fill="#f4d58a"/>'
            + "".join(f'<circle id="{bid}-c{i}" cx="{dx}" cy="{dy}" r="5" fill="#d8962f"/>'
                      for i, (dx, dy) in enumerate([(-16, -3), (-4, -6), (9, -2), (19, -5), (2, 2)]))
            + '</g></g>')

# ================= S4 cereal (2.6s) =================
sid = "cereal"
yx, yy, ys = 300, 640, 1.2
bw = (830, 456)
sh = (yx + 28 * ys, yy - 134 * ys)
rot = aim_angle(sh, bw)
hx, hy = hand_of(yx, yy, ys, 1, rot)
body = kitchen(sid) + \
    kid("cer-you", YOU, YOU_D, yx, yy, ys, facing=1, arm_r=5, arm_l=10) + \
    kid("cer-her", SIS, SIS_D, 960, 640, 1.2, facing=-1, beanie=True, lids=True, arm_r=-30, arm_l=10) + \
    table(700, 400) + bowl("cer-bowl", 0, 0) + \
    f'<line id="cer-line" x1="{hx:.1f}" y1="{hy:.1f}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#eef3ff" stroke-width="3" stroke-linecap="round"/>'
js = cam(sid, 0, 1.0, 640, 380)
js += f'    tl.set("#cer-bowl", {{ x: {bw[0]}, y: {bw[1]} }}, 0);\n'
js += f'    tl.to("#cer-you-armF-r", {{ rotation: 35, transformOrigin: "50% 0%", duration: 0.12, ease: "power2.in" }}, 0.25);\n'
js += f'    tl.to("#cer-you-armF-r", {{ rotation: {rot:.1f}, transformOrigin: "50% 0%", duration: 0.2, ease: "back.out(2.4)" }}, 0.37);\n'
js += f'    tl.to("#cer-line", {{ attr: {{ x2: {bw[0]}, y2: {bw[1]} }}, duration: 0.18, ease: "expo.out" }}, 1.0);\n'
js += f'    tl.to("#cer-bowl", {{ x: {hx+25:.1f}, y: {hy+10:.1f}, rotation: -200, duration: 0.4, ease: "expo.in" }}, 1.35);\n'
js += f'    tl.to("#cer-line", {{ attr: {{ x2: {hx+25:.1f}, y2: {hy+10:.1f} }}, duration: 0.4, ease: "expo.in" }}, 1.35);\n'
for i, (dx, dy) in enumerate([(-80, -160), (-30, -220), (40, -190), (90, -140), (10, -120)]):
    js += f'    tl.to("#cer-bowl-c{i}", {{ x: {dx}, y: {dy}, duration: 0.45, ease: "power2.out" }}, {1.4 + i*0.03:.2f});\n'
    js += f'    tl.to("#cer-bowl-c{i}", {{ y: {dy+260}, duration: 0.5, ease: "power2.in" }}, {1.85 + i*0.03:.2f});\n'
js += '    tl.to("#cer-her-lids", { y: -12, duration: 0.12, ease: "power2.out" }, 1.45);\n'
js += '    tl.to("#cer-her-eyes", { scale: 1.25, svgOrigin: "-6 -180", duration: 0.15, ease: "back.out(3)" }, 1.45);\n'
js += '    tl.to("#cer-her-armF-r", { rotation: -60, transformOrigin: "50% 0%", duration: 0.25, ease: "back.out(2)" }, 1.55);\n'
js += cam(sid, 1.9, 1.5, 820, 360, 0.6, "power2.out")
scene(sid, 2.6, body, js)

# ================= S5 spoon (3.9s) =================
sid = "spoon"
sx0, sy0 = 700, 400
body = kitchen(sid) + \
    kid("sp-her", SIS, SIS_D, 640, 690, 1.6, facing=1, beanie=True, lids=True, arm_r=-150, arm_l=10) + \
    table(380, 520) + bowl("sp-bowl", 560, 450) + \
    f'<g id="sp-spoon"><rect x="-3" y="-30" width="6" height="40" rx="3" fill="#cfd6e4"/><ellipse cx="0" cy="-36" rx="9" ry="12" fill="#cfd6e4"/></g>' + \
    f'<line id="sp-line" x1="-40" y1="250" x2="-40" y2="250" stroke="#eef3ff" stroke-width="3" stroke-linecap="round"/>' + \
    f'<g id="sp-splat" opacity="0"><circle cx="0" cy="0" r="14" fill="#eef3ff"/><circle cx="-14" cy="6" r="7" fill="#eef3ff"/><circle cx="15" cy="5" r="8" fill="#eef3ff"/></g>'
# her raised hand position
hx, hy = hand_of(640, 690, 1.6, 1, -150)
js = cam(sid, 0, 1.0, 640, 380)
js += f'    tl.set("#sp-spoon", {{ x: {hx:.1f}, y: {hy-4:.1f} }}, 0);\n'
js += f'    tl.set("#sp-splat", {{ x: {hx+30:.1f}, y: 44 }}, 0);\n'
js += f'    tl.to("#sp-line", {{ attr: {{ x2: {hx:.1f}, y2: {hy-40:.1f} }}, duration: 0.18, ease: "expo.out" }}, 0.7);\n'
js += f'    tl.to("#sp-spoon", {{ x: {hx+30:.1f}, y: 76, rotation: 180, duration: 0.28, ease: "expo.in" }}, 1.15);\n'
js += f'    tl.to("#sp-line", {{ attr: {{ x1: {hx+30:.1f}, y1: 40, x2: {hx+30:.1f}, y2: 40 }}, duration: 0.28, ease: "expo.in" }}, 1.15);\n'
js += f'    tl.to("#sp-splat", {{ opacity: 1, duration: 0.05 }}, 1.43);\n'
js += f'    tl.fromTo("#sp-splat", {{ scale: 0.3, svgOrigin: "0 0" }}, {{ scale: 1, svgOrigin: "0 0", duration: 0.3, ease: "back.out(3)" }}, 1.43);\n'
js += f'    tl.to("#sp-spoon", {{ rotation: 196, duration: 0.12, yoyo: true, repeat: 3, ease: "sine.inOut" }}, 1.5);\n'
js += '    tl.to("#sp-her-eyes", { y: -7, duration: 0.25, ease: "power2.out" }, 2.0);\n'
js += '    tl.to("#sp-her-lids", { y: -12, duration: 0.25, ease: "power2.out" }, 2.0);\n'
js += '    tl.to("#sp-her-armF-r", { rotation: -170, transformOrigin: "50% 0%", duration: 0.5, ease: "power1.inOut" }, 2.0);\n'
js += cam(sid, 2.3, 1.35, 700, 230, 0.9, "power2.inOut")
js += blink("sp-her", 3.3)
scene(sid, 3.9, body, js)

# ================= S6 roof (5.9s) =================
sid = "roof"
LP = 1020
body = street() + lamppost(LP, 230) + f"""
    <rect x="80" y="300" width="380" height="260" fill="#241a30"/>
    <polygon points="60,300 270,190 480,300" fill="#1c1426"/>
    <rect x="150" y="360" width="120" height="110" fill="#f7c66b"/>
    <rect x="150" y="360" width="120" height="110" fill="none" stroke="#1c1426" stroke-width="8"/>
    <line x1="210" y1="360" x2="210" y2="470" stroke="#1c1426" stroke-width="6"/>
""" + kid("rf-you", YOU, YOU_D, 0, 0, 0.75, facing=1, arm_r=5, arm_l=10)
# kid path: inside window (210,470) -> roof ridge on right slope (400,262)
js = ''
js += '    tl.set("#rf-you", { x: 280, y: 628 }, 0);\n'  # combined with the outer translate(0,0) scale(.75): world = 0.75*(x,y)
js += cam(sid, 0.0, 2.0, 220, 380)
js += blink("rf-you", 0.5)
js += '    tl.to("#rf-you-eyes", { x: 6, y: -4, duration: 0.25 }, 0.7);\n'
js += cam(sid, 1.5, 1.0, 640, 360)
js += '    tl.to("#rf-you", { x: 400, y: 520, duration: 0.5, ease: "power2.out" }, 1.6);\n'
js += '    tl.to("#rf-you", { x: 520, y: 400, duration: 0.6, ease: "power1.inOut" }, 2.1);\n'
js += '    tl.to("#rf-you", { x: 560, y: 352, duration: 0.3, ease: "power2.out" }, 2.7);\n'
sh = (0.75 * 560 + 28 * 0.75, 0.75 * 352 - 134 * 0.75)
rot = aim_angle(sh, (LP - 45, 212))
js += f'    tl.to("#rf-you-armF-r", {{ rotation: {rot:.1f}, transformOrigin: "50% 0%", duration: 0.25, ease: "back.out(2.4)" }}, 3.15);\n'
js += cam(sid, 3.2, 1.25, 700, 280, 1.4, "sine.inOut")
js += '    tl.to("#rf-you", { scaleY: 0.85, scaleX: 1.08, transformOrigin: "50% 100%", duration: 0.35, ease: "power2.in" }, 4.75);\n'
js += '    tl.to("#rf-you", { scaleY: 1.1, scaleX: 0.95, y: 230, x: 640, duration: 0.5, ease: "power2.out" }, 5.15);\n'
scene(sid, 5.9, body, js)

# ================= S7 fly (2.9s) =================
sid = "fly"
PX, PY = 640, 40
L = 360
body = street() + f"""
    <g id="fly-par">{lamppost(640, 70).replace('{p}', '{p}')}</g>
    <g transform="translate({PX},{PY})"><g id="fly-swing">
      <line id="fly-line" x1="0" y1="0" x2="0" y2="{L-165}" stroke="#eef3ff" stroke-width="3"/>
      {kid("fly-you", YOU, YOU_D, 0, L, 0.85, facing=1, smile=True, arm_r=180, arm_l=175)}
    </g></g>
    <g id="fly-speed" opacity="0">
      {''.join(f'<line x1="{x}" y1="{y}" x2="{x+90}" y2="{y}" stroke="#fff" stroke-width="2" opacity="0.5"/>' for x, y in [(120,300),(260,420),(160,520),(980,260),(1080,380),(1000,480)])}
    </g>
"""
js = cam(sid, 0, 1.0, 640, 360)
js += '    tl.fromTo("#fly-swing", { rotation: -62, svgOrigin: "0 0" }, { rotation: 48, svgOrigin: "0 0", duration: 2.35, ease: "sine.inOut" }, 0);\n'
js += '    tl.fromTo("#fly-par", { x: 220 }, { x: -60, duration: 2.6, ease: "none" }, 0);\n'
js += '    tl.fromTo("#fly-speed", { opacity: 0, x: 60 }, { opacity: 1, x: -60, duration: 0.6, ease: "power1.out" }, 0.6);\n'
js += '    tl.to("#fly-speed", { opacity: 0, duration: 0.5 }, 1.6);\n'
js += '    tl.to("#fly-you-legs", { rotation: 25, svgOrigin: "0 -60", duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut" }, 0.2);\n'
js += cam(sid, 1.2, 1.35, 700, 380, 1.0, "sine.inOut")
js += '    tl.set("#fly-line", { opacity: 0 }, 2.35);\n'  # thread snaps
js += '    tl.to("#fly-you-mouth", { attr: { d: "M-3,-156 Q6,-168 15,-156" }, duration: 0.1 }, 2.35);\n'
js += '    tl.to("#fly-you-eyes", { scale: 1.3, svgOrigin: "6 -180", duration: 0.1 }, 2.35);\n'
js += f'    tl.to("#fly-you", {{ x: 420, y: 520, rotation: 70, svgOrigin: "0 -120", duration: 0.5, ease: "power2.in" }}, 2.4);\n'
scene(sid, 2.9, body, js, bg="#1a1230")

# ================= S8 hedge (2.9s) =================
sid = "hedge"
bumps = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in
                [(470, 520, 70, "#1f4a2c"), (560, 480, 80, "#245a33"), (660, 470, 85, "#2a6638"),
                 (760, 485, 80, "#245a33"), (850, 520, 70, "#1f4a2c"), (520, 560, 70, "#2a6638"),
                 (640, 545, 80, "#2f7340"), (780, 555, 72, "#2a6638")])
leaves = "".join(f'<ellipse id="hd-leaf{i}" cx="660" cy="470" rx="9" ry="5" fill="#3d8a4f" opacity="0"/>' for i in range(10))
body = street() + f"""
    <rect x="380" y="600" width="560" height="30" fill="#1a1420"/>
    <g transform="translate(1000,560)"><rect x="-4" y="0" width="8" height="70" fill="#3a2a2a"/>
      <rect x="-40" y="-40" width="80" height="44" rx="10" fill="#36506e"/>
      <text x="0" y="-12" font-family="Oswald" font-size="17" fill="#e7eef7" text-anchor="middle" letter-spacing="2">OKAFOR</text></g>
    <g id="hd-legs" opacity="0">
      <line x1="640" y1="440" x2="610" y2="360" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
      <line x1="670" y1="440" x2="690" y2="365" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>
      <ellipse cx="608" cy="356" rx="14" ry="8" fill="{INK}"/><ellipse cx="692" cy="361" rx="14" ry="8" fill="{INK}"/>
    </g>
    <g id="hd-bush">{bumps}</g>
    {leaves}
""" + kid("hd-you", YOU, YOU_D, 0, 0, 0.9, facing=1, arm_r=-160, arm_l=160) + \
    f'<rect id="hd-fade" width="{W}" height="{H}" fill="#000" opacity="0"/>'
js = cam(sid, 0, 1.0, 640, 380)
js += '    tl.fromTo("#hd-you", { x: 40, y: -200, rotation: 120, svgOrigin: "0 -100" }, { x: 640, y: 520, rotation: 200, svgOrigin: "0 -100", duration: 0.45, ease: "power2.in" }, 0.1);\n'
js += '    tl.set("#hd-you", { opacity: 0 }, 0.55);\n'
js += '    tl.set("#hd-legs", { opacity: 1 }, 0.55);\n'
js += '    tl.fromTo("#hd-bush", { scaleY: 0.82, scaleX: 1.08, svgOrigin: "660 600" }, { scaleY: 1, scaleX: 1, svgOrigin: "660 600", duration: 0.6, ease: "elastic.out(1,0.35)" }, 0.55);\n'
import random
rng = random.Random(7)
for i in range(10):
    dx, dy = rng.uniform(-260, 260), rng.uniform(-230, -60)
    js += f'    tl.set("#hd-leaf{i}", {{ opacity: 1 }}, 0.55);\n'
    js += f'    tl.to("#hd-leaf{i}", {{ x: {dx:.0f}, y: {dy:.0f}, rotation: {rng.randint(-300,300)}, svgOrigin: "660 470", duration: 0.5, ease: "power2.out" }}, 0.55);\n'
    js += f'    tl.to("#hd-leaf{i}", {{ y: {dy+300:.0f}, opacity: 0, duration: 0.9, ease: "power1.in" }}, 1.05);\n'
js += cam(sid, 0.55, 1.03, 640, 385)
js += cam(sid, 0.62, 1.0, 640, 380)
js += '    tl.to("#hd-legs", { rotation: 4, svgOrigin: "655 445", duration: 0.18, yoyo: true, repeat: 5, ease: "sine.inOut" }, 1.3);\n'
js += cam(sid, 1.3, 1.25, 650, 420, 1.2, "sine.inOut")
js += '    tl.to("#hd-fade", { opacity: 1, duration: 0.35, ease: "power1.in" }, 2.5);\n'
scene(sid, 2.9, body, js)

# ================= index.html =================
SCENES = [("room", 0, 3.8), ("zip", 3.8, 6.2), ("sis", 10.0, 1.8), ("cereal", 11.8, 2.6),
          ("spoon", 14.4, 3.9), ("roof", 18.3, 5.9), ("fly", 24.2, 2.9), ("hedge", 27.1, 2.9)]
import subprocess
VO = [(l, st, float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{OUT}/assets/vo/{l}.wav"]))) for l, st in [("l1", 0.3), ("l2", 3.8), ("l3", 10.05), ("l4", 11.8), ("l5", 14.4), ("l6", 18.3), ("l7", 24.2), ("l8", 27.15)]]
VO = [(l, st, round(d, 3)) for l, st, d in VO]
hosts = "\n".join(
    f'      <div id="{s}" data-composition-id="{s}" data-composition-src="compositions/{s}.html" '
    f'data-start="{st}" data-duration="{d}" data-track-index="1" data-track-kind="graphics" '
    f'data-width="{W}" data-height="{H}"></div>' for s, st, d in SCENES)
auds = "\n".join(
    f'      <audio id="vo-{l}" class="clip" src="assets/vo/{l}.wav" data-start="{st}" data-duration="{d}" data-track-index="2" data-volume="1"></audio>'
    for l, st, d in VO)
index = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="30" data-width="{W}" data-height="{H}" data-fps="24">
{hosts}
{auds}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{OUT}/index.html", "w").write(index)
print("ok")
