# Notes of batch 12-work: more work trains

Checked on 28 December 2026. Five drawings: stoneblower, rail grinding train, long welded rail train, overhead wire train and Windhoff multi-purpose vehicle. Doctor Yellow, the Japanese test train, is in batch 11-world.

## They are never in a timetable

- No line in `trains.json` has `classes`, `operators` or `key`, and `rules.json` is empty. Thus the app cannot select them for a departure or as a stand-in. **Do not add a class number.**
- `"category": "work"` puts them in the type "Work trains". The Train Fact box and the night picture show them.
- They have no toy train. They all have `strip.svg` for the Train Fact box.
- `drawings.py` uses the shared parts (buffers, doors, grilles, stones, Class 66) of batch 10. Do not remove that batch.
- The poster was not made again: run `make_poster.py` after the batches are joined.

## Drawings

Photos were seen for all five, but not from directly at the side. The drawings are original and simplified. There are no logos and no names. The sources give few measurements, so most lengths are estimates.

| Folder | From a photo or a source | Our choice, or not verified |
|---|---|---|
| `stoneblower` | Length 32.2 m, two vehicles, all yellow, folded crane above the first cab, hopper, long smooth second vehicle | The place and the shape of the red unit with the pipes. The real hopper has a curved cover: we show the stones. Place of the bogies. |
| `rail-grinder` | Loram C44: yellow, grey roof, sloped windscreen below a dark edge, white pipe along the side, red water cannon, two units of four stones on each side of a car | The first car is shorter than the real one, so that the stones are nearer to the front. The sparks are larger. Length of the cars. |
| `rail-train` | Brown rails in layers, across flat wagons with posts; rollers, clamp and outlet channel (described for a similar Dutch train) | Colours of the posts and the clamp, only two short wagons, blue and orange Class 66. The wagon comes first, because a rail slides off it. |
| `wire-train` | Windhoff cab, all yellow, white roof, white railings, wire drums, steel masts | The arm, the platform and their order on the vehicle. The real train has these things on different vehicles. The wire is lower than the real one, so that it is in the picture. |
| `windhoff-mpv` | Short blue cab with a yellow front, railings, long grey tank, box with equipment, second vehicle with a cab at the other end | Place of the spray. Length 20 m is that of the German CargoSprinter, from which it was developed. |

Photos: https://www.ontrackplant.com/otp/80217 (stoneblower), https://loram.com/en-gb/track-maintenance/rail-grinding/production-rail-grinding/c44/ (grinder), https://www.geograph.org.uk/photo/8146176 (rails), https://commons.wikimedia.org/wiki/File:Creech_St_Michael_-_HOPS_DR76922.JPG (wire train), https://commons.wikimedia.org/wiki/File:York_-_Network_Rail_MPV_DR98955-98905.JPG (multi-purpose vehicle).

`station`: Doncaster, Swindon and Salisbury are in photos or sources. The Warwick photo shows a different stoneblower of the same type. Derby is the base of Loram in Britain.

## Limits of the facts

- The facts about how the machines work were read through a tool that gives a summary. Rail train: the rollers, clamps, locks and the unloading are from the page about the Dutch train.
- The source pages were read in full. Most facts have one source. The pages of the usual comparisons (elephant, bus, whale, pitch, cheetah, lorry) were not read again: the values are those in `art/README.md`.
- Stoneblower: length, weight and speed are those of the first type of 1997. The machine of 1997 did over 350 metres in an hour; 440 is the design value.
- Rail grinder: the texts are of 2017. One text says 16 stones per rail on each car, and also 32 in all. We use only the totals, 32 and 64: Loram gives the same ones.
- Rail train: the British method to unload was not checked.
- Wire train: sources give 35 and 40 million pounds, and three or five parts. The 1.6 kilometres and the 30 masts for each night were plans.
- Multi-purpose vehicle: one page gives 25 pairs and then 7 more (32 pairs). The 355 horsepower are for the usual pair, with one powered vehicle.
- Paddington 2: the date (10 November 2017) is from a cinema page in the search results; the page in `compare` was not read.
- "Like a banana", "like a blue tit" and the speed of a person who walks are general knowledge.
