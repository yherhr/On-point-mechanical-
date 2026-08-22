# Photos — status

Every image slot on the site is now filled with a real photo from the shoot.
Drop new files into `gen/img/` and reference them in `gen/data.py`, then rebuild.

## How images are handled

Photos go into `gen/img/` and the build produces cropped, resized, optimised
derivatives into `docs/assets/img/`. Nothing in `docs/` should be hand-edited.

- **Masters, not originals.** `gen/img/` holds 2400px masters (11MB total).
  The full-resolution camera files were 197MB, which has no business in a git
  repo and is five times more resolution than any slot needs. Keep the
  originals in your own archive.
- **Deliberate crops.** Six of the shoot photos are portrait and lose two
  thirds of their height going into a landscape slot. `FOCUS` in `gen/data.py`
  moves the crop window per file — centre-cropping the PDR shot lands on a
  wheel instead of Blake.
- **Customer plates.** `REDACT` in `gen/data.py` blurs number plates on
  customer vehicles. Currently one entry: the LandCruiser. The orange
  Commodore ute is the shop's own signed vehicle, so it is left alone. Delete
  the entry and rebuild if Blake would rather it stayed visible.

## Still worth capturing

| Shot | Why | When |
|---|---|---|
| Hail-damaged panel, before and after | The hail damage page currently borrows a dent photo. Its own damage would be stronger. | After the next storm |
| Exterior of the Main Street shop | There is no street-front shot. It is the first thing people look for when deciding to drive over. | Any clear day |
| Locked-off before/after pair | See below. | Next suitable dent job |

## The before/after slider

The dent removal page shows the two PDR shots side by side rather than in a
drag slider. The pair was shot handheld from slightly different positions —
aligning them computationally leaves only 7% of the frame usable, at a 3.7:1
aspect, with a 32-level exposure gap. A slider built on that would swim.

The slider code is still there and switches on the moment a proper pair exists.
To shoot one: camera on a tripod, framed on the damage, one frame before the
job and one after, and **the tripod does not move in between**. Fill
`COMPARE` in `gen/data.py` with the two filenames and rebuild.
