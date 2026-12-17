# Deny Everything: The Cat on the Keyboard

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/cryptokom-tech/deny-everything-cat/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/cryptokom-tech/deny-everything-cat/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A make.fun bounty entry: a pure-stdlib Python program that draws **one**
funny picture — an orange tabby sitting on a laptop keyboard, caught in
the act, wearing a wide-eyed innocent denying face with one paw still
planted on the keys, while the screen glows with the gibberish it just
typed (`asdfghjkl;`, `qwertyuiop`, `meow meow`…) and a pop-up asks
**DELETE EVERYTHING?** with two YES buttons and no NO button.

## Run it

```sh
python3 -P -s main.py
# writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

The program needs no network, no files and no third-party libraries:
a small software rasterizer (rects, ellipses, polygons, arcs, thick
lines, a 5×7 pixel font) renders the scene at 2×, downsamples to
1024×1024 and encodes the PNG with `zlib`. Two runs are byte-identical
and take ~3 s each.

## The picture

`main.py` generates `entry.png` at run time (1024×1024 PNG, ~37 KB):
the cat, the keyboard with its paw planted on the keys, the gibberish
on the screen, and the DELETE EVERYTHING? pop-up with two YES buttons.

## License

MIT — see [LICENSE](LICENSE).
