# Alpine 9245 · early and late Heavy in Lite

The private fixture keeps the six grounded Alpine 9230 products and increases the quota from five to six. Both strict observations (210 and 1,200 ticks) finished READY with six intact objects, 0.00 mm maximum displacement and 0.00° maximum tilt. Both fresh Godot 4.6 Linux Lite rounds cleared all six in four shots for 2★, with three rounds left. Each isolated stock purchase supplied one owned Heavy. The observed four-shot routes spent it once each.

| Heavy timing | Cumulative credit masks | Actual fourth READY | Fourth first report and sole new credit |
| --- | --- | --- | --- |
| Early, shot 1 | {p01}, {p01,p02,p03}, {p01,p02,p03,p04,p05}, all six | f267, p06 live and undamaged, 0 Heavy | Normal first reported p06 f276, fall credit f314 |
| Late, shot 4 | {p03,p06}, {p02,p03,p06}, {p02,p03,p04,p05,p06}, all six | f581, p01 live and undamaged, 1 Heavy | Heavy first reported p01 f591, destruction credit same frame, saved Heavy 0 |

All five prefire camera rays found the appropriate remaining target. The early target sweep entered p06 at 134.082 ms, with the padded tabletop later at 224.349 ms and no padded product on that sampled path. The late target sweep entered p01 at 158.073 ms, with neither padded world nor padded products entering during the sampled sweep. All phase timings are local to the same sequential observer. The actual first three launch vectors, contacts and cumulative credits in both arms matched the archived 9230 Lite counterparts. The stock VICTORY callbacks were f319 and f658.

These routes establish two ways to spend the same single owned Heavy while clearing the same quota in four shots. Their order differs. The test did not determine whether Heavy was necessary, whether these exact routes transfer to Full, or whether a 3★ route exists for 9245.

The [portable receipts](lab_crate_last_9245/lite-receipts.tar.gz) have SHA-256 `b8f60f53e14924b1e1dc69c0a662ca1d993d71cfdf7537354df199e900b481bf`. Receipt SHA-256 `5a7b7f5710c8d9e63f73bb6c8ea8320d8396379d4e91e8629c51a35f0ec6bd13` records 1,189 pinned source blobs unchanged, the private fixture/observer removed and the native scope released. With the Git objects of source `0da66ba6d29b5ae2523e7e9f51770e89ad7ce2b2` available, validate raw logs and compare their readback byte-for-byte.

```sh
set -eu
repo="$PWD"
work="$(mktemp -d)"
tar -xzf "$repo/docs/verification/lab_crate_last_9245/lite-receipts.tar.gz" -C "$work"
(
  cd "$work"
  sha256sum -c SHA256SUMS
  mkdir tape
  tar -xzf tape.tar.gz -C tape
  (cd tape && sha256sum -c SHA256SUMS)
  python3 -B tape/run.py readback --repo "$repo" \
    --manifest-sha256 1384bfac5196d85e8f38a6e1245ea6cac59298811ee36366f2e2a53d05b63e59 \
    --receipts receipts > derived.json
  cmp receipts/terminal.json derived.json
)
```

## Normal control at the late Heavy aim

A third fresh Lite world began with seven Normal rounds and an empty stock wallet. The S → L → R prefix matched the archived late-Heavy launch vectors, first reports p06 → p02 → p04, and credit masks. It reached READY 5/6 at frame 261. All five stock rays at the same H coordinate named the remaining p01. The sweep entered p01 at 158.073 ms, with a clear padded path to it.

The fourth launch origin and velocity matched the Heavy trial at binary32 precision. The p01 starting position differed by 0.000209 mm, while credited departing p03 and p06 differed by 16.943 mm and 69.251 mm. The Normal hit p01 first at frame 271, and the next sample showed damage. Its peak movement was 340.874 mm and 17.003°. P01 remained collidable, sleeping, damaged and uncredited at READY frame 318. The result was 5/6 with three rounds left. The archived Heavy shot at that coordinate credited p01 and won 2★. Other Normal aims and later recovery remain unmeasured. [Lite raw comparison and replay instructions](lab_crate_last_9245/normal-control-receipts.tar.gz)

Import and observation exited zero on `48687089a7f895e2fb26b3007a647e3bf8b50a71`. The portable SHA-256 is `d237e389e4fac14b4e4cab5cd1b2441d9042e727e44a15d3e18ac4f9b11dfff0` and the derived terminal SHA-256 is `83ab9fcc8a3153f97e4d0d390bf1845683a0463d94117baf376fe60dac61680e`.
