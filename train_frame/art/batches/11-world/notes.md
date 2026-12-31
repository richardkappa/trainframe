# Notes of batch 11-world: famous trains of the world

Checked on 28 December 2026.

## They are never in a timetable

- No line in `trains.json` has `classes`, `operators` or `key`, and `rules.json` is empty. Thus the app cannot select them for a departure or as a stand-in for a train that is not known.
- They are not in the type "Special Trains", so a special train cannot use them.
- `"category": "international"` puts them in the type "International". The Train Fact box and the night picture show them.
- **Do not add a class or an operator to these lines.**
- They have no toy train, because the departure list cannot use one. `strip.svg` is for the Train Fact box. Five trains do not have it (`TRUE_COLOURS` in `drawings.py`), because a strip changes orange to yellow and grey to white. The box then uses the normal drawing.
- `label` is the country. The Train Fact box shows it below the name.

## No photo was seen

The photo sites did not give their pictures to this session. We read only words. The shapes come from lengths and heights in the sources, and from general knowledge. **A person must compare the drawings with photos.** There are no logos and no company names on the trains.

| Folder | From a source | From memory, not verified |
|---|---|---|
| `shinkansen-0` | Length 25.15 m, white, a blue band at the windows and one at the bottom | Shape of the nose; how the blue band goes to the lamps |
| `shinkansen-n700s` | Length 27.35 m, height 3.6 m, white with blue, a nose like the bill of a duck | Two blue lines and their exact places; length of the nose |
| `shinkansen-e5` | Length 26.5 m, height 3.65 m, nose about 15 m, green above, white below, a pink line between them | Shape of the cab |
| `doctor-yellow` | Yellow with a blue line; nose, length and height of the 700 Series; raised windows to look at the wires | Place of the blue line, place and number of the windows |
| `tgv-sud-est` | Orange, grey and white. Car width and train length | Places of the bands, length of the power car (about 22 m), shape of the nose |
| `ice3` | Length 25.8 m, height 3.89 m, pale grey, red line, black band of windows, oval windows in the doors | Exact curve of the red line at the nose |
| `frecciarossa-1000` | Height 4.08 m, red, black band, silver band, dark grey roof, white lines round the doors | Length of the first car, shape of the nose, start of the silver band |
| `glacier-express` | Engine HGe 4/4 II: 14.8 m, four axles, rail with teeth. Coaches: 18.5 m, glass up to the roof | All the colours, and the white line. The sources do not say that this type of engine pulls the train. |
| `bernina-express` | Allegra ABe 8/12: end car 16.45 m, height 3.54 m | All the colours, and the white line. One source says that a different type (ABe 4/4 III) usually pulls the train. |
| `gornergrat-polaris` | Length 34.6 m (two parts), height 3.695 m, burnt orange, a black curve, a silver band, light grey below, large windows near the doors | Exact line of the curve. The real cab front is not symmetrical: a side view cannot show this. |
| `jungfrau` | Rail with teeth, three parts, two overhead wires | **All the colours** (red, a yellow line, grey), the length of one part and the shape of the front |
| `orient-express` | Dark blue coaches; a dining car that is cream, blue and gold | White roof, places of the gold lines, number of windows. The yellow discs are plain: the real badge is not drawn. |
| `shanghai-maglev` | Width 3.7 m, height 4.2 m, no wheels, it holds the edges of the track | **All the colours.** We drew a plain white train with a black band of windows. The real train can have lines in other colours. Length of the first car, shape of the nose. |
| `acela` | Power car 21.22 m long, 4.32 m high; grey, blue roof, red line at the bottom. This is the first type, not the train of 2025. | Shape of the nose, places of the grilles |
| `canadian` | Last car: 26 m long, 4.83 m high, steel without paint, dome with 24 seats | Shape of the round end, place of the dome, windows. The trains of today can have a coloured line. |
| `california-zephyr` | Lounge car: 25.91 m long, 4.93 m high, windows that go into the ceiling. Red, white and blue lines. | Number of windows, place and width of the lines |
| `rocky-mountaineer` | Glass car: 89 feet (27 m) long, two floors; dark blue and gold (a source gives these colours for the engines) | Height (about 5.3 m), the gold lines, the open platform and its place |
| `darjeeling` | Wheels 66 cm high, 2 + 2 wheels, water tank on the boiler, blue with white lines | All other parts, and the colours of the coaches |
| `the-ghan` | Engine: 22 m long, 4.25 m high, red. Coaches: stainless steel. | Shape of the cab, places of the grilles, all windows |

- **The Canadian, the California Zephyr and the Rocky Mountaineer start with the car for the view, not with an engine.** The Train Fact box and the night picture show only about 12 to 16 metres of a train. With an engine first, the glass car would not be visible. For The Canadian this is real: its dome car is the last car. For the other two it is our choice.
- These three cars are drawn smaller than the other trains (about 63% to 71%), because the Train Fact box cuts off all parts higher than about 3.5 metres. Now the glass roofs are visible. The function `small` does this, also for the Darjeeling engine.
- The Darjeeling engine is drawn about two times larger, as the narrow engines of batch 9.
- Trains on narrow rails have the same scale as the others.
- `station` is a large station on the line. The titles are places or names that agree with the train.

## Limits of the facts

- The pages were read through a tool that gives a summary, not the full text. Most facts have one source.
- Glacier Express: one page gives two dates for the first train (25 and 30 June 1930). The fact says only June 1930.
- ICE 3: the first trains were for the EXPO in Hanover, then normal service from November 2000. The fact says only the year.
- Doctor Yellow: the source gives no number of cars for T4, so there is no fact about it.
- "Like a carrot", "like a tomato" and similar colours are general knowledge.
- Shanghai: some pages give different lengths of the line (29.86 and 30.5 km). The fact says "about 30 km". The number of seats is not clear, so there is no fact about it.
- The Canadian: one page gives different times for the trip, so there is no fact about the hours.
- The Ghan: the sources give 28, 30 or 36 coaches, so there is no fact about the number.
- Orient Express: the sources do not agree about the year of some coaches. The fact uses the page of the owner (1926).
- Orient Express: a fire in a small boiler heats each coach in the cool months.
- Darjeeling: the infobox gives 84 km for the line and the text gives 88 km.
- Films and television: there is a fact only if a source names the train.

## Sources

The address of each source is with its fact in `facts.json`. Sources of the colours:

- Frecciarossa: https://ledicoferroviaire.mediarail.be/frecciarossa-trenitalia-en/
- Gornergrat: https://transportdesigned.com/?p=9507 and https://www.gornergrat.ch/en/pages/polaris
- ICE: https://en.wikipedia.org/wiki/Intercity-Express
- Acela and the lines of the Superliner cars: https://en.wikipedia.org/wiki/Amtrak_paint_schemes
- Orient Express: https://www.luxury-trains.co.uk/venice-simplon-orient-express.htm and https://www.belmond.com/stories/history-of-the-venice-simplon-orient-express
- Rocky Mountaineer: https://thedieselshop.us/RMRX.HTML
- The Canadian: https://en.wikipedia.org/wiki/Park_series
- Darjeeling: https://en.wikipedia.org/wiki/DHR_B_Class
- The Ghan: https://en.wikipedia.org/wiki/The_Ghan and https://www.railtram.com.au/the-ghan-today
- N700S: https://runwaygirlnetwork.com/2020/10/inside-japans-brand-new-n700s-shinkansen/
- Coaches of the Glacier Express: https://stadlerrail.com/api/docs/x/a09db4186b/wgex0123e-datasheet.pdf
- Allegra: https://stadlerrail.com/api/docs/x/e252f0e4a0/tmrhbbe0123e.pdf

## Lynton cliff railway and the Wuppertal hanging railway

Drawn from the usual look of the real ones; the colours and details are simple. Sources of the facts: https://en.wikipedia.org/wiki/Lynton_and_Lynmouth_Cliff_Railway and https://structurae.net/en/structures/wuppertal-suspension-railway

## Budapest funicular and Walt Disney World monorail

Simple drawings, with no logos. Sources of the facts: https://www.wikiwand.com/en/articles/Budapest_Castle_Hill_Funicular, https://en.wikipedia.org/wiki/Walt_Disney_World_Monorail_System and https://en.wikipedia.org/wiki/Walt_Disney_World_Railroad

## Great Orme Tramway

Added on 31 December 2026. It is in Britain and its type is "trams", not "international". The shape and colours are from one photo on Wikimedia Commons. There is no company name on the car.

- TGV Sud-Est: the carriages share their wheels, but the first one has its own wheels next to the engine: https://en.wikipedia.org/wiki/SNCF_TGV_Sud-Est and https://trainweb.us/tgvpages/formations.html
