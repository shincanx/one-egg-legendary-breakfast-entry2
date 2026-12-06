[![make.fun · u-mfnakmal-one-egg-one-legendary-breakfast-92906f22](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![rank](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/shincanx/one-egg-legendary-breakfast-entry2/rank.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![reward](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/shincanx/one-egg-legendary-breakfast-entry2/reward.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)

**Bounty:** [One Egg, One Legendary Breakfast — u-mfnakmal-one-egg-one-legendary-breakfast-92906f22](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22) ($2, make.fun)

# Jewel in the Nest — One Egg, One Legendary Breakfast

Entry 2 for the [make.fun "One Egg, One Legendary Breakfast" bounty](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22).

One egg, halved — its jammy yolks glistening like jewels — cradled in a
crispy golden potato rosti nest on dark slate, finished with smoked
paprika oil, chives and flaky salt. No bread, no sunrise: the egg is the
jewel, the potato is the setting, and one pantry egg becomes a whole
plate.

## The picture

`jewel-nest.png` (1024×1024) is drawn procedurally by `render.py`
(Pillow, fixed seed — re-running it produces byte-identical output).

## Run it

```sh
python3 render.py            # regenerate jewel-nest.png
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

`main.py` (standard library only) validates the PNG header, size and
dimensions, copies it to `$MAKEFUN_OUTPUT_DIR/entry.png`, and reads the
copy back to confirm the bytes match.
