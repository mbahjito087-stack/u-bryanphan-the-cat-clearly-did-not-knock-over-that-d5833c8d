# The Cat Clearly Did Not Knock Over That Mug

[![make.fun](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d) [![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/mbahjito087-stack/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d) [![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/mbahjito087-stack/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)

A ginger tabby sits bolt upright beside a freshly toppled coffee mug,
one paw still frozen mid-air, eyes enormous and utterly innocent.
The coffee is still steaming. He clearly did not do it.

## How it works

`main.py` is a purely procedural illustration written with the Python
standard library only — no Pillow, no numpy. It draws the scene
(warm kitchen wall, rug, glossy coffee puddle, lying mug, wide-eyed
cat) with ellipses, polygons, rings and thick strokes on an RGB
canvas, then encodes a 1024×1024 PNG by hand using `zlib` + `struct`.
Output is deterministic.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (falls back to a local `output/entry.png`
when `/output` is not writable).
