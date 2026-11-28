"""Procedural tiling textures shared by all worlds (no external sources).
  grain.png  512x512 L8  - wood grain multiplier (0.5 = neutral), streaks along U
  noise.png  256x256 RGB - three independent tileable value-noise channels for the water shader
Written to tools/environment/_build/shared/ ; build_world.gd converts them to mip-mapped ImageTexture .res."""
import os
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_build', 'shared')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)


def filtered_noise(h, w, sig_u, sig_v, seed_rng):
    """tileable gaussian-filtered noise; sig_* = correlation length in pixels along u (x) / v (y)"""
    n = seed_rng.normal(size=(h, w))
    F = np.fft.fft2(n)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    filt = np.exp(-2 * (np.pi ** 2) * ((fx * sig_u) ** 2 + (fy * sig_v) ** 2))
    r = np.real(np.fft.ifft2(F * filt))
    r -= r.mean()
    r /= (r.std() + 1e-9)
    return r


def grain():
    s = 512
    g = filtered_noise(s, s, 180, 1.2, rng) * 0.50      # long fibres
    g += filtered_noise(s, s, 60, 3.5, rng) * 0.45       # broader bands
    g += filtered_noise(s, s, 400, 9.0, rng) * 0.35      # growth-ring tone
    g += filtered_noise(s, s, 6, 0.8, rng) * 0.12        # fine pores
    # a few knots: dark ellipses with a ring that bends the fibres visually
    yy, xx = np.mgrid[0:s, 0:s]
    for _ in range(5):
        cx, cy = rng.uniform(0, s, 2)
        rx, ry = rng.uniform(16, 30), rng.uniform(6, 10)
        dx = ((xx - cx + s / 2) % s - s / 2) / rx
        dy = ((yy - cy + s / 2) % s - s / 2) / ry
        d = np.sqrt(dx * dx + dy * dy)
        g += -1.6 * np.exp(-(d ** 2) * 1.5) + 0.7 * np.exp(-((d - 1.5) ** 2) * 6.0) - 0.5 * np.exp(-((d - 2.3) ** 2) * 6.0)
    g = np.tanh(g * 0.55)
    img = 0.5 + g * 0.115
    img = np.clip(img, 0.2, 0.8)
    img = img / img.mean() * 0.5
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'L').save(os.path.join(OUT, 'grain.png'))


def noise():
    s = 256
    ch = []
    for sig in (9, 6, 22):
        n = filtered_noise(s, s, sig, sig, rng) * 0.7 + filtered_noise(s, s, sig / 3, sig / 3, rng) * 0.3
        n = (n - n.min()) / (n.max() - n.min())
        # flatten histogram so thresholds in the shader are predictable
        flat = np.argsort(np.argsort(n.reshape(-1))).reshape(s, s) / (s * s - 1)
        ch.append(flat)
    img = np.stack(ch, axis=2)
    Image.fromarray((img * 255).astype(np.uint8), 'RGB').save(os.path.join(OUT, 'noise.png'))


if __name__ == '__main__':
    grain()
    noise()
    print('textures written to', OUT)
