#!/usr/bin/env python3
"""Generates the vector sources of the Snack Smash app icon (original art, no brands, no text):
a striped toy ball bursting through flying snacks on a sunny blue sky.
  tools/ui/app_icon/icon.svg                  full-bleed 1024 icon (iOS / legacy Android / store)
  tools/ui/app_icon/adaptive_foreground.svg   Android adaptive foreground (art inside the 66 % safe zone)
  tools/ui/app_icon/adaptive_background.svg   Android adaptive background (sky + rays)
Rasterise with:  tools/sandbox.sh ui run -s res://tools/ui/build_app_icon.gd   (then copy the PNGs back)
"""
import math, pathlib

OUT = pathlib.Path(__file__).resolve().parent / "app_icon"
OUT.mkdir(parents=True, exist_ok=True)


def star(cx, cy, r_out, r_in, n, rot=0.0):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + math.pi * i / n
        pts.append(f"{cx + r * math.sin(a):.1f},{cy - r * math.cos(a):.1f}")
    return " ".join(pts)


def rays(cx, cy, n, r, alpha):
    out = []
    step = 2 * math.pi / n
    for i in range(0, n, 2):
        a0, a1 = i * step, (i + 1) * step
        out.append(f'<path d="M{cx},{cy} L{cx + r * math.cos(a0):.1f},{cy + r * math.sin(a0):.1f} '
                   f'L{cx + r * math.cos(a1):.1f},{cy + r * math.sin(a1):.1f} Z" fill="#fff" fill-opacity="{alpha}"/>')
    return "\n".join(out)


def background():
    return f'''<defs><radialGradient id="sky" cx="50%" cy="46%" r="75%">
<stop offset="0" stop-color="#63D2F7"/><stop offset="0.55" stop-color="#2AA0E4"/><stop offset="1" stop-color="#1668C4"/></radialGradient></defs>
<rect width="1024" height="1024" fill="url(#sky)"/>
{rays(512, 540, 20, 1100, 0.11)}'''


def sparkle(x, y, s, color="#fff"):
    return f'<polygon points="{star(x, y, s, s * 0.28, 4)}" fill="{color}"/>'


def art():
    cx, cy = 512, 560
    parts = []
    # burst
    parts.append(f'<polygon points="{star(cx, cy + 22, 452, 318, 13, 0.12)}" fill="#D9740F"/>')
    parts.append(f'<polygon points="{star(cx, cy, 452, 318, 13, 0.12)}" fill="#FFC92E"/>')
    parts.append(f'<polygon points="{star(cx, cy - 6, 372, 262, 13, 0.12)}" fill="#FFE77A"/>')
    # ice block (top left)
    parts.append('''<g transform="translate(236 246) rotate(-20)">
<rect x="-118" y="-70" width="236" height="166" rx="30" fill="#1B76BD"/>
<rect x="-118" y="-88" width="236" height="160" rx="30" fill="#49BDF2"/>
<rect x="-98" y="-72" width="196" height="38" rx="19" fill="#fff" fill-opacity=".45"/>
<path d="M-40 30 L-10 -4 L18 22 L52 -16" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></g>''')
    # crisps tube (top right)
    parts.append('''<g transform="translate(786 236) rotate(24)">
<rect x="-84" y="-118" width="168" height="262" rx="38" fill="#A84A08"/>
<rect x="-84" y="-134" width="168" height="258" rx="38" fill="#F58A1F"/>
<rect x="-84" y="-134" width="168" height="62" rx="31" fill="#FFF1D2"/>
<ellipse cx="0" cy="26" rx="50" ry="34" fill="#FFD23F"/>
<path d="M-34 22 Q0 -6 34 22" fill="none" stroke="#E8A21A" stroke-width="9" stroke-linecap="round"/>
<rect x="-62" y="-52" width="22" height="150" rx="11" fill="#fff" fill-opacity=".3"/></g>''')
    # jam jar (right, lower)
    parts.append('''<g transform="translate(842 706) rotate(16)">
<rect x="-78" y="-56" width="156" height="150" rx="34" fill="#9E2A22"/>
<rect x="-78" y="-70" width="156" height="148" rx="34" fill="#E54E42"/>
<rect x="-86" y="-100" width="172" height="54" rx="18" fill="#FFF1D2"/>
<rect x="-86" y="-64" width="172" height="18" rx="9" fill="#E2C592"/>
<circle cx="0" cy="12" r="38" fill="#FFF1D2"/><circle cx="0" cy="12" r="20" fill="#E54E42"/>
<rect x="-58" y="-34" width="18" height="92" rx="9" fill="#fff" fill-opacity=".3"/></g>''')
    # fizzy can (left, lower)
    parts.append('''<g transform="translate(176 716) rotate(-24)">
<rect x="-72" y="-96" width="144" height="216" rx="30" fill="#1B3F9A"/>
<rect x="-72" y="-112" width="144" height="214" rx="30" fill="#2F6FE0"/>
<rect x="-72" y="-112" width="144" height="40" rx="20" fill="#DCE6EE"/>
<path d="M14 -52 L-30 8 H-2 L-12 62 L34 -4 H6 Z" fill="#FFD23F" stroke="#FFD23F" stroke-width="10" stroke-linejoin="round"/>
<rect x="-52" y="-58" width="18" height="140" rx="9" fill="#fff" fill-opacity=".3"/></g>''')
    # the ball
    r = 238
    parts.append(f'''<defs><clipPath id="ballclip"><circle cx="{cx}" cy="{cy}" r="{r - 14}"/></clipPath></defs>
<circle cx="{cx}" cy="{cy + 24}" r="{r}" fill="#8E3220"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="#B9462F"/>
<circle cx="{cx}" cy="{cy}" r="{r - 14}" fill="#FFF4DE"/>
<g clip-path="url(#ballclip)" fill="none" stroke="#E7523C" stroke-width="92">
<path d="M{cx - 330} {cy - 110} Q {cx - 60} {cy - 290} {cx + 230} {cy - 370}"/>
<path d="M{cx - 320} {cy + 150} Q {cx} {cy - 110} {cx + 330} {cy - 200}"/>
<path d="M{cx - 160} {cy + 340} Q {cx + 110} {cy + 100} {cx + 370} {cy + 50}"/>
</g>
<path d="M{cx - 190} {cy + 60} A{r - 30} {r - 30} 0 0 0 {cx + 60} {cy + 200}" fill="none" stroke="#B9462F" stroke-opacity=".18" stroke-width="26" stroke-linecap="round"/>
<ellipse cx="{cx - 92}" cy="{cy - 118}" rx="74" ry="40" fill="#fff" fill-opacity=".88" transform="rotate(-38 {cx - 92} {cy - 118})"/>
<circle cx="{cx - 150}" cy="{cy - 40}" r="14" fill="#fff" fill-opacity=".8"/>''')
    parts.append(sparkle(512, 118, 46))
    parts.append(sparkle(96, 470, 34))
    parts.append(sparkle(934, 468, 30))
    parts.append(sparkle(512, 936, 38))
    return "\n".join(parts)


def svg(body, size=1024):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 1024 1024">\n{body}\n</svg>\n'


(OUT / "icon.svg").write_text(svg(background() + "\n" + art()))
# adaptive: keep all art inside the central 66 % (launchers crop the rest)
(OUT / "adaptive_foreground.svg").write_text(svg(f'<g transform="translate(512 512) scale(0.7) translate(-512 -560)">\n{art()}\n</g>', 432))
(OUT / "adaptive_background.svg").write_text(svg(background(), 432))
print("wrote", ", ".join(p.name for p in sorted(OUT.glob("*.svg"))))
