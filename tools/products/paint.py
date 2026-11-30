"""Vector-ish texture painter + atlas packer for the Snack Smash product library (Pillow + numpy).

Every product paints one or more `Sheet`s (albedo + PBR mask) in logical pixels; `Atlas.pack()` shelf-packs
all sheets into one albedo atlas and one mask atlas:
    albedo  RGB  (sRGB)
    mask    R = gloss mask (drives rim light + fake inner glow for glass / ice / jam)
            G = roughness
            B = metallic
No text, no logos, no brand layouts - only bold original shapes.
"""
from __future__ import annotations
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SCALE = 0.9      # global texel-density multiplier for every sheet
SS = 3           # supersampling used while drawing

# (gloss, roughness, metallic) presets
CARD = (0.0, 0.72, 0.0)
PRINT = (0.0, 0.50, 0.0)
GLOSSY = (0.05, 0.30, 0.0)
PAPER = (0.0, 0.62, 0.0)
FOIL = (0.10, 0.26, 0.35)
PAINTED_METAL = (0.10, 0.27, 0.55)
METAL = (0.0, 0.30, 0.72)
GOLD = (0.0, 0.28, 1.0)
GLASS = (1.0, 0.10, 0.0)
PLASTIC = (0.45, 0.22, 0.0)
ICE = (0.85, 0.14, 0.0)
CLOTH = (0.0, 0.88, 0.0)
WOOD = (0.0, 0.68, 0.0)
MATTE = (0.0, 0.85, 0.0)
CREAM_FILL = (0.0, 0.55, 0.0)


def hx(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(round(x)) for x in c[:3])


def mix(a, b, t):
    a, b = hx(a), hx(b)
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def lighten(c, t):
    return mix(c, (255, 255, 255), t)


def darken(c, t):
    return mix(c, (0, 0, 0), t)


def _pbr_rgb(p):
    return tuple(int(round(max(0.0, min(1.0, x)) * 255)) for x in p)


# ---- point helpers ------------------------------------------------------------------------------------
def ellipse_pts(cx, cy, rx, ry, rot=0.0, n=48, a0=0.0, a1=360.0):
    t = np.radians(np.linspace(a0, a1, n, endpoint=(a1 - a0) < 359.9))
    x, y = rx * np.cos(t), ry * np.sin(t)
    r = math.radians(rot)
    return [(cx + x[i] * math.cos(r) - y[i] * math.sin(r), cy + x[i] * math.sin(r) + y[i] * math.cos(r))
            for i in range(len(t))]


def bezier(p0, p1, p2, p3, n=16):
    out = []
    for i in range(n + 1):
        t = i / n
        a = (1 - t) ** 3
        b = 3 * (1 - t) ** 2 * t
        c = 3 * (1 - t) * t * t
        d = t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def xf(pts, cx=0.0, cy=0.0, s=1.0, rot=0.0, sx=None, sy=None):
    sx = s if sx is None else sx
    sy = s if sy is None else sy
    r = math.radians(rot)
    c, si = math.cos(r), math.sin(r)
    return [(cx + (x * sx) * c - (y * sy) * si, cy + (x * sx) * si + (y * sy) * c) for x, y in pts]


def smooth_closed(pts, n=6):
    """Catmull-Rom smoothing of a closed polygon."""
    pts = np.asarray(pts, dtype=float)
    k = len(pts)
    out = []
    for i in range(k):
        p0, p1, p2, p3 = pts[(i - 1) % k], pts[i], pts[(i + 1) % k], pts[(i + 2) % k]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
                                    (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    return out


def star_pts(cx, cy, r_out, r_in, n, rot=0.0):
    out = []
    for i in range(2 * n):
        a = math.radians(rot) + math.pi * i / n
        r = r_out if i % 2 == 0 else r_in
        out.append((cx + r * math.sin(a), cy - r * math.cos(a)))
    return out


class Sheet:
    def __init__(self, name, w, h, base="#ffffff", pbr=CARD):
        self.name = name
        self.w, self.h = w, h                    # logical size (drawing coordinates)
        self.k = SS * SCALE                      # logical -> canvas pixels
        self.W = int(round(w * SCALE)) * SS
        self.H = int(round(h * SCALE)) * SS
        self.alb = Image.new("RGB", (self.W, self.H), hx(base))
        self.orm = Image.new("RGB", (self.W, self.H), _pbr_rgb(pbr))
        self._da = None
        self._do = None
        self.rect = None                         # filled by the atlas: (x, y, w, h) px

    # ---- low level ------------------------------------------------------------------------------------
    @property
    def da(self):
        if self._da is None:
            self._da = ImageDraw.Draw(self.alb, "RGBA")
        return self._da

    @property
    def do(self):
        if self._do is None:
            self._do = ImageDraw.Draw(self.orm)
        return self._do

    def _inval(self):
        self._da = None
        self._do = None

    def _s(self, pts):
        k = self.k
        return [(x * k, y * k) for x, y in pts]

    def _col(self, col, a):
        c = hx(col)
        return c + (int(round(a * 255)),)

    # ---- shapes ---------------------------------------------------------------------------------------
    def poly(self, pts, col, pbr=None, a=1.0):
        p = self._s(pts)
        if col is not None:
            self.da.polygon(p, fill=self._col(col, a))
        if pbr is not None:
            self.do.polygon(p, fill=_pbr_rgb(pbr))

    def rect_(self, x0, y0, x1, y1, col, pbr=None, a=1.0):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, pbr, a)

    def rrect(self, x0, y0, x1, y1, r, col, pbr=None, a=1.0):
        k = self.k
        box = (x0 * k, y0 * k, x1 * k, y1 * k)
        if col is not None:
            self.da.rounded_rectangle(box, radius=r * k, fill=self._col(col, a))
        if pbr is not None:
            self.do.rounded_rectangle(box, radius=r * k, fill=_pbr_rgb(pbr))

    def ell(self, cx, cy, rx, ry=None, col=None, pbr=None, a=1.0, rot=0.0):
        ry = rx if ry is None else ry
        if rot != 0.0:
            self.poly(ellipse_pts(cx, cy, rx, ry, rot, 40), col, pbr, a)
            return
        k = self.k
        box = ((cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k)
        if col is not None:
            self.da.ellipse(box, fill=self._col(col, a))
        if pbr is not None:
            self.do.ellipse(box, fill=_pbr_rgb(pbr))

    def ring(self, cx, cy, r, width, col, pbr=None, a=1.0):
        k = self.k
        box = ((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k)
        wd = max(1, int(round(width * k)))
        if col is not None:
            self.da.ellipse(box, outline=self._col(col, a), width=wd)
        if pbr is not None:
            self.do.ellipse(box, outline=_pbr_rgb(pbr), width=wd)

    def line(self, pts, width, col, pbr=None, a=1.0, closed=False):
        p = self._s(pts)
        if closed:
            p = p + [p[0]]
        wd = max(1, int(round(width * self.k)))
        r = wd / 2
        if col is not None:
            c = self._col(col, a)
            if a >= 0.999:
                self.da.line(p, fill=c, width=wd, joint="curve")
                for x, y in (p[0], p[-1]) if not closed else ():
                    self.da.ellipse((x - r, y - r, x + r, y + r), fill=c)
            else:
                self._alpha_line(p, wd, col, a)
        if pbr is not None:
            self.do.line(p, fill=_pbr_rgb(pbr), width=wd, joint="curve")

    def _alpha_line(self, p, wd, col, a):
        m = Image.new("L", (self.W, self.H), 0)
        d = ImageDraw.Draw(m)
        d.line(p, fill=255, width=wd, joint="curve")
        r = wd / 2
        for x, y in (p[0], p[-1]):
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        self._comp(m, col, a)

    def _comp(self, mask, col, a=1.0, pbr=None):
        if a < 0.999:
            mask = mask.point(lambda v: int(v * a))
        self.alb.paste(Image.new("RGB", (self.W, self.H), hx(col)), (0, 0), mask)
        if pbr is not None:
            self.orm.paste(Image.new("RGB", (self.W, self.H), _pbr_rgb(pbr)), (0, 0), mask)
        self._inval()

    # ---- soft shapes ----------------------------------------------------------------------------------
    def soft(self, draw_fn, blur, col, a=1.0, pbr=None, clip=None):
        """draw_fn(sheet_like) draws opaque shapes onto a mask; it is blurred and composited.
        clip: optional function drawing the clip mask the same way."""
        m = self._mask(draw_fn)
        if blur > 0:
            m = m.filter(ImageFilter.GaussianBlur(blur * self.k))
        if clip is not None:
            cm = self._mask(clip)
            m = Image.fromarray((np.asarray(m, dtype=np.uint16) * np.asarray(cm, dtype=np.uint16) // 255)
                                .astype(np.uint8))
        self._comp(m, col, a, pbr)

    def _mask(self, draw_fn):
        tmp = _MaskSheet(self)
        draw_fn(tmp)
        return tmp.m

    def glow(self, cx, cy, r, col, a=1.0, ry=None):
        ry = r if ry is None else ry
        self.soft(lambda m: m.ell(cx, cy, r * 0.55, ry * 0.55), max(r, ry) * 0.3, col, a)

    # ---- numpy fills ----------------------------------------------------------------------------------
    def grad_v(self, x0, y0, x1, y1, top, bot, pbr=None, a=1.0, power=1.0):
        k = self.k
        X0, Y0, X1, Y1 = [int(round(v * k)) for v in (x0, y0, x1, y1)]
        X0, Y0 = max(0, X0), max(0, Y0)
        X1, Y1 = min(self.W, X1), min(self.H, Y1)
        if X1 <= X0 or Y1 <= Y0:
            return
        t = (np.linspace(0, 1, Y1 - Y0) ** power)[:, None, None]
        g = (np.array(hx(top))[None, None, :] * (1 - t) + np.array(hx(bot))[None, None, :] * t)
        arr = np.asarray(self.alb).copy()
        blk = np.broadcast_to(g, (Y1 - Y0, X1 - X0, 3))
        arr[Y0:Y1, X0:X1] = (arr[Y0:Y1, X0:X1] * (1 - a) + blk * a).astype(np.uint8)
        self.alb = Image.fromarray(arr)
        self._inval()
        if pbr is not None:
            self.rect_(x0, y0, x1, y1, None, pbr)

    def grad_h(self, x0, y0, x1, y1, left, right, a=1.0):
        k = self.k
        X0, Y0, X1, Y1 = [int(round(v * k)) for v in (x0, y0, x1, y1)]
        X0, Y0 = max(0, X0), max(0, Y0)
        X1, Y1 = min(self.W, X1), min(self.H, Y1)
        if X1 <= X0 or Y1 <= Y0:
            return
        t = np.linspace(0, 1, X1 - X0)[None, :, None]
        g = (np.array(hx(left))[None, None, :] * (1 - t) + np.array(hx(right))[None, None, :] * t)
        arr = np.asarray(self.alb).copy()
        blk = np.broadcast_to(g, (Y1 - Y0, X1 - X0, 3))
        arr[Y0:Y1, X0:X1] = (arr[Y0:Y1, X0:X1] * (1 - a) + blk * a).astype(np.uint8)
        self.alb = Image.fromarray(arr)
        self._inval()

    def apply(self, fn, x0=0, y0=0, x1=None, y1=None):
        """fn(X, Y, rgb float array (h,w,3)) -> rgb. X,Y are logical-pixel coordinate grids."""
        k = self.k
        x1 = self.w if x1 is None else x1
        y1 = self.h if y1 is None else y1
        X0, Y0, X1, Y1 = [int(round(v * k)) for v in (x0, y0, x1, y1)]
        X0, Y0 = max(0, X0), max(0, Y0)
        X1, Y1 = min(self.W, X1), min(self.H, Y1)
        if X1 <= X0 or Y1 <= Y0:
            return
        arr = np.asarray(self.alb).astype(np.float32)
        ys, xs = np.mgrid[Y0:Y1, X0:X1]
        out = fn((xs + 0.5) / k, (ys + 0.5) / k, arr[Y0:Y1, X0:X1])
        arr[Y0:Y1, X0:X1] = np.clip(out, 0, 255)
        self.alb = Image.fromarray(arr.astype(np.uint8))
        self._inval()

    def apply_pbr(self, fn, x0=0, y0=0, x1=None, y1=None):
        k = self.k
        x1 = self.w if x1 is None else x1
        y1 = self.h if y1 is None else y1
        X0, Y0, X1, Y1 = [int(round(v * k)) for v in (x0, y0, x1, y1)]
        X0, Y0 = max(0, X0), max(0, Y0)
        X1, Y1 = min(self.W, X1), min(self.H, Y1)
        if X1 <= X0 or Y1 <= Y0:
            return
        arr = np.asarray(self.orm).astype(np.float32) / 255.0
        ys, xs = np.mgrid[Y0:Y1, X0:X1]
        out = fn((xs + 0.5) / k, (ys + 0.5) / k, arr[Y0:Y1, X0:X1])
        arr[Y0:Y1, X0:X1] = np.clip(out, 0, 1)
        self.orm = Image.fromarray((arr * 255).astype(np.uint8))
        self._inval()

    def speckle(self, x0, y0, x1, y1, n, rmin, rmax, cols, seed=1, a=1.0, pbr=None):
        rng = np.random.default_rng(seed)
        for _ in range(n):
            x = rng.uniform(x0, x1)
            y = rng.uniform(y0, y1)
            r = rng.uniform(rmin, rmax)
            c = cols[int(rng.integers(len(cols)))]
            self.ell(x, y, r, r * rng.uniform(0.7, 1.0), c, pbr, a)

    # ---- output ---------------------------------------------------------------------------------------
    def final(self):
        size = (self.W // SS, self.H // SS)
        return self.alb.resize(size, Image.LANCZOS), self.orm.resize(size, Image.LANCZOS)

    def uv(self, x, y):
        return (x / self.w, y / self.h)

    def r(self, x0, y0, x1, y1):
        """logical px rect -> normalised sheet rect"""
        return (x0 / self.w, y0 / self.h, x1 / self.w, y1 / self.h)


class _MaskSheet:
    """Duck-typed subset of Sheet that draws white shapes on an L mask."""

    def __init__(self, parent):
        self.k = parent.k
        self.m = Image.new("L", (parent.W, parent.H), 0)
        self.d = ImageDraw.Draw(self.m)

    def poly(self, pts, v=255):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=v)

    def ell(self, cx, cy, rx, ry=None, v=255, rot=0.0):
        ry = rx if ry is None else ry
        if rot:
            self.poly(ellipse_pts(cx, cy, rx, ry, rot, 40), v)
            return
        k = self.k
        self.d.ellipse(((cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k), fill=v)

    def rect_(self, x0, y0, x1, y1, v=255):
        k = self.k
        self.d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), fill=v)

    def rrect(self, x0, y0, x1, y1, r, v=255):
        k = self.k
        self.d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), radius=r * k, fill=v)

    def line(self, pts, width, v=255):
        self.d.line([(x * self.k, y * self.k) for x, y in pts], fill=v, width=max(1, int(round(width * self.k))),
                    joint="curve")


class Swatches:
    """Flat colour cells (16 logical px) for untextured parts; returns a constant uv."""

    def __init__(self, name="swatches", cols=16, rows=6):
        self.sheet = Sheet(name, cols * 16, rows * 16, "#808080", CARD)
        self.cols, self.rows = cols, rows
        self.items = {}

    def get(self, key, col=None, pbr=CARD):
        if key not in self.items:
            assert col is not None, key
            i = len(self.items)
            assert i < self.cols * self.rows, "swatch sheet full"
            cx, cy = i % self.cols, i // self.cols
            self.sheet.rect_(cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16, col, pbr)
            self.items[key] = ((cx * 16 + 8) / self.sheet.w, (cy * 16 + 8) / self.sheet.h)
        return self.items[key]


class Atlas:
    def __init__(self, size=2048, gutter=6):
        self.size = size
        self.gutter = gutter
        self.sheets = {}
        self.extra_sheets = {}
        self.extra = False
        self.late = False          # while True, added sheets are "late": packed after (never among) the others
        self.late_names = set()
        self.late2_names = set()   # late == 2: a third pass (Rooftop Fair) placed after the candy pass, same rule

    def add(self, sheet):
        assert sheet.name not in self.sheets and sheet.name not in self.extra_sheets, sheet.name
        if self.extra:
            self.extra_sheets[sheet.name] = sheet
            return sheet
        self.sheets[sheet.name] = sheet
        if self.late == 2:
            self.late2_names.add(sheet.name)
        elif self.late:
            self.late_names.add(sheet.name)
        return sheet

    def pack(self):
        """Shelf packing. Returns (albedo image, mask image, {sheet: (ou, ov, su, sv)})."""
        g = self.gutter
        items = []
        for s in self.sheets.values():
            if s.name in self.late_names or s.name in self.late2_names:
                continue
            a, o = s.final()
            items.append((s, a, o))
        items.sort(key=lambda it: (-it[1].size[1], -it[1].size[0]))
        A = Image.new("RGB", (self.size, self.size), (128, 128, 128))
        O = Image.new("RGB", (self.size, self.size), (0, 180, 0))
        x = y = 0
        shelf_h = 0
        rects = {}
        used = 0
        free = []                  # leftover rects (x, y, w, h) for the late sheets: shelf ends, then the bottom band
        for s, a, o in items:
            w, h = a.size
            if x + w + 2 * g > self.size:
                free.append((x, y, self.size - x, shelf_h))
                x = 0
                y += shelf_h
                shelf_h = 0
            if y + h + 2 * g > self.size:
                raise RuntimeError(f"atlas overflow while placing {s.name} ({w}x{h}) at y={y}")
            pa = np.pad(np.asarray(a), ((g, g), (g, g), (0, 0)), mode="edge")
            po = np.pad(np.asarray(o), ((g, g), (g, g), (0, 0)), mode="edge")
            A.paste(Image.fromarray(pa), (x, y))
            O.paste(Image.fromarray(po), (x, y))
            s.rect = (x + g, y + g, w, h)
            rects[s.name] = ((x + g) / self.size, (y + g) / self.size, w / self.size, h / self.size)
            used += (w + 2 * g) * (h + 2 * g)
            x += w + 2 * g
            shelf_h = max(shelf_h, h + 2 * g)
        free.append((x, y, self.size - x, shelf_h))
        free.append((0, y + shelf_h, self.size, self.size - y - shelf_h))
        # late sheets (added while self.late was True) only use the space the first pass left over, so the
        # rects of the earlier sheets - and every mesh that references them - stay byte-identical
        free.sort(key=lambda r: r[2] * r[3])
        state = [[fx, fy, 0] for fx, fy, _, _ in free]     # cursor x, shelf y, shelf height per free rect
        # each later pass (candy, then fair) is sorted on its own and continues on the cursors the previous pass
        # left, so adding a pass never moves the sheets of an earlier one
        for names in (self.late_names, self.late2_names):
            late = [self.sheets[n] for n in self.sheets if n in names]
            late = [(s,) + s.final() for s in late]
            late.sort(key=lambda it: (-it[1].size[1], -it[1].size[0]))
            for s, a, o in late:
                w, h = a.size
                for (fx, fy, fw, fh), st in zip(free, state):
                    if st[0] + w + 2 * g > fx + fw:             # next shelf inside this free rect
                        nx, ny, nh = fx, st[1] + st[2], 0
                    else:
                        nx, ny, nh = st
                    if nx + w + 2 * g > fx + fw or ny + h + 2 * g > fy + fh:
                        continue
                    pa = np.pad(np.asarray(a), ((g, g), (g, g), (0, 0)), mode="edge")
                    po = np.pad(np.asarray(o), ((g, g), (g, g), (0, 0)), mode="edge")
                    A.paste(Image.fromarray(pa), (nx, ny))
                    O.paste(Image.fromarray(po), (nx, ny))
                    s.rect = (nx + g, ny + g, w, h)
                    rects[s.name] = ((nx + g) / self.size, (ny + g) / self.size, w / self.size, h / self.size)
                    used += (w + 2 * g) * (h + 2 * g)
                    st[0], st[1], st[2] = nx + w + 2 * g, ny, max(nh, h + 2 * g)
                    break
                else:
                    raise RuntimeError(f"atlas overflow while placing late sheet {s.name} ({w}x{h})")
        self.free_left = [(st[0], st[1], fx + fw - st[0], st[2], fy + fh - st[1] - st[2])
                          for (fx, fy, fw, fh), st in zip(free, state)]   # (x, y, w left on shelf, shelf h, h below)
        self.fill = used / (self.size * self.size)
        self.height_used = max([y + shelf_h] + [st[1] + st[2] for st in state])
        return A, O, rects


class ProductPages:
    """Append complete products in catalogue order. Page 1 is the released atlas."""
    def __init__(self, atlas, released, sheets):
        self.size = atlas.size
        self.gutter = atlas.gutter
        self.sheets = sheets
        self.images = [released[:2]]
        self.rects = [released[2]]
        self.cursor = (0, 0, 0)

    def _layout(self, names, cursor):
        x, y, shelf = cursor
        positions = []
        g = self.gutter
        # The name breaks size ties independently of Python hash order.
        for s in sorted((self.sheets[n] for n in names), key=lambda s: (-s.H, -s.W, s.name)):
            w, h = s.W // SS + 2 * g, s.H // SS + 2 * g
            if x + w > self.size:
                x, y, shelf = 0, y + shelf, 0
            if w > self.size or y + h > self.size:
                return None
            positions.append((s, x, y))
            x += w
            shelf = max(shelf, h)
        return positions, (x, y, shelf)

    def assign(self, names):
        names = set(names)
        for i, rects in enumerate(self.rects):
            if names.issubset(rects):
                return i
        layout = None
        if len(self.images) > 1:
            layout = self._layout(names.difference(self.rects[-1]), self.cursor)
        if layout is None:
            layout = self._layout(names, (0, 0, 0))
            if layout is None:
                raise ValueError(f"Product sheets cannot fit together on an empty page: {sorted(names)}")
            dims = (self.size, self.size)
            self.images.append((Image.new("RGB", dims, (128, 128, 128)), Image.new("RGB", dims, (0, 180, 0))))
            self.rects.append({})
        positions, self.cursor = layout
        g = self.gutter
        for s, x, y in positions:
            a, o = s.final()
            for out, source in zip(self.images[-1], (a, o)):
                padded = np.pad(np.asarray(source), ((g, g), (g, g), (0, 0)), mode="edge")
                out.paste(Image.fromarray(padded), (x, y))
            self.rects[-1][s.name] = tuple(v / self.size for v in (x + g, y + g, a.width, a.height))
        return len(self.images) - 1
