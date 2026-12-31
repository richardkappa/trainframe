# Notes of batch 9-heritage: engines of steam railways

Thomas facts: City of Wells is in the first shape, the same as Rebecca. "Cousin": the 8F comes from the Black Five (Henry), and the S15 is the goods type of the N15 (Merlin). Wikipedia marks the classes of Spencer and Rebecca "citation needed"; other pages agree.

Checked on 27 December 2026. 29 drawings: 11 narrow gauge or very old engines, and 18 standard gauge engines.
The list of the railways is in `docs/heritage-lines.md`.

**These trains are never selected from a timetable.** They have no `classes`, no `operators`, no `key`, no toy picture and no `rules.json`.
The app can show them as the large drawing and at night. A special train shows one of them if its title has the name of the engine, or if it starts at that railway (`trainframe/specials.py`).

## Colours and photos

Photos were small pictures in the search pages of Wikimedia Commons (one page for each engine), and pictures on the sites of two railways.
No picture was copied or traced. The small pictures show the main colour, but not the thin lines.

| Colour | Engines |
|---|---|
| Main colour agrees with photos **and** with a text | `ffestiniog-fairlie`, `welsh-highland-garratt`, `rheidol-prince-of-wales`, `romney-green-goddess`, `moors-sir-nigel-gresley`, `somerset-odney-manor`, `wight-calbourne`, `bluebell-323`, `north-norfolk-b12`, `lynton-lyn`, `boness-419`, `talyllyn-no1` (one photo) |
| Main colour agrees with photos only | `snowdon-wyddfa`, `welshpool-the-earl`, `bala-maid-marian`, `severn-hagley-hall`, `worth-valley-bahamas`, `swanage-m7`, `watercress-506`, `great-central-48305`, `strathspey-828`, `dartmouth-goliath`, `slieve-gullion` (light blue, old photos), `beamish-steam-elephant` |
| **Not verified** | See below |

Not verified against photos:

- `leighton-chaloner`: only one dark photo and one black and white photo. The source says black with lines. The red wheels, the red cylinders and the yellow bands are a guess.
- `didcot-fire-fly`: the brown boiler and frame agree. The colour of the wheels and of the tender, and the bright yellow of the firebox, are not sure.
- `worth-valley-5775`: the source says brown. In the two photos the brown is lighter (between yellow and orange). There is no such ink, so the drawing is too dark.
- `moors-repton`: the photos show green in two different shades. The text says malachite green. The ink `GREEN` is darker.
- `east-lancs-city-of-wells`: most photos are old or black and white. The green is from the text.
- `boness-419`: blue in the photos, with two different blues. The owner planned red for 2025. We do not know the colour today.
- `slieve-gullion`: the source says "newly painted" in 2024, and does not name the colour.
- All engines: the thin lines, the colour of the wheels, of the frames and of the buffer beams, the copper and brass parts, and the text on tanks and tenders. Also all the coaches and wagons behind the engines: they are typical, not real trains.
- The names on the red or black plates are plain text. The crests of the railways are not drawn.

## Shapes

- Sizes of wheels, and lengths, are from the sources if they give them. The distance between the wheels is an estimate.
- Narrow gauge engines are drawn about two times larger than the others, as River Irt is. `cut()` in `drawings.py` makes engines with a high chimney a little smaller, so that the chimney is in the cut-out. Steam Elephant (0.70) and Fire Fly (0.84) are therefore too small next to other engines.
- Wyddfa: the source says that the boiler has a slope of 9 degrees; the drawing has 8. The toothed rail is simplified.
- David Lloyd George is a double Fairlie. The drawing has the same shape at the two ends. The real engine has small differences.

## Facts

- `fun` has no number of 25 or more. Comparisons use the values in the table of `art/README.md`.
- "In the picture" is in a colour fact if the real engine can have a different colour.
- Accidents and wars are not in the facts.
- Sources that do not agree: Maid Marian was built in 1903 (Wikipedia) or 1904 (the railway), so there is no year. Snowdon: 4.7 miles or 7.5 kilometres, so "almost 5 miles".
- 419 and 828 can move to other railways as guests. In 2025, 828 was at the Spa Valley Railway.
- Pages were read as text in the browser, or through a tool that gives a summary.

## For the person who merges

- Run `make_poster.py`: `poster-specials` now has 37 drawings and needs more than one page. The poster tests fail until then.
  `make_poster.py` compares only page 1 of `poster-specials` in the test: look if the other pages are there.
- `trainframe/specials.py` reads the names from `facts.json`, and the `station`, `label` and `names` from `trains.json`. No list in the code is necessary.
- `test_poster_with_many_more_drawings[4]` permits 8 pages. With these 29 drawings it makes 10 pages: change the limit.
