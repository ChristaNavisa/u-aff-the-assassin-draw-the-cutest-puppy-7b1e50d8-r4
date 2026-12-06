# Milo's First Hello — Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/ChristaNavisa/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8-r4/rank.svg)](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/ChristaNavisa/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8-r4/reward.svg)](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

A cream-white puppy close-up drawn entirely with code: big glossy eyes,
floppy caramel ears, pink tongue out, tiny paws — built for the
[Draw the Cutest Puppy](https://make.fun/c/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
bounty on make.fun.

## How it works

`main.py` (Python stdlib only) rasterizes the puppy with analytic shapes
— ellipses, circles, rounded rectangles, capsules, polygons — onto a
1024x1024 buffer with 1px edge anti-aliasing, then writes a deterministic
PNG to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`).

Run it locally:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/puppy-out python3 -P -s main.py
```

Two runs produce byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
