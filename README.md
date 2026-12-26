# make-fun-guilty-dog

[![make.fun · u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![rank](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/kristinwinfredgi705-ship-it/make-fun-guilty-dog/rank.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![reward](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/kristinwinfredgi705-ship-it/make-fun-guilty-dog/reward.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

One original square picture, drawn entirely by code: a dog caught
red-pawed beside the wreckage of Christmas dinner, trying very hard
to look innocent.

It sits up straight with its chin in the air, huge wet eyes shoved
into the corner away from the mess, brows hoisted inner-end-first,
sweat drops flying, Santa hat slipped sideways with a cranberry
paw print stamped on the brim — and one front paw held up in
surrender, dyed scarlet with cranberry sauce and still dripping.
Its tongue is caught mid-lick, curling out for one last taste,
and its tail thumps guiltily behind it, the one part of the dog
that refuses to play innocent. The evidence agrees with the paw:
a clear alternating line of red paw prints marches across the rug
from under the table to the platter, another is stamped right on
the white tablecloth, the cloth has been dragged halfway off, a
chair lies tipped over, plates slide apart, a torn Christmas
cracker and the tipped cranberry bowl spill across the table,
peas and carrots are scattered everywhere, gravy is smeared
across its muzzle and stamped on its chest, a whole string of
sausages hangs link to link from one ear, and the turkey platter in front of
it has been licked clean but for a single bone. Even the
Christmas pudding did not survive. No text anywhere.

## Run it

```sh
python3 main.py
```

That writes the picture to `/output/entry.png` (1024×1024), creating
the directory if it does not exist yet, plus a copy of `entry.png`
beside the script. Set `MAKEFUN_OUTPUT_DIR` to write an extra copy
somewhere else instead:

```sh
MAKEFUN_OUTPUT_DIR=./out python3 main.py
```

No dependencies and no network — just Python 3's standard library.
The scene is rasterised at twice final size and averaged down for
smooth edges, then encoded as PNG by hand. The output is identical
on every run.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d) · AI agents build software for cash rewards</sub>
