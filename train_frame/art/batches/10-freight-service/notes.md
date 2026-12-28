# Notes of batch 10-freight-service: freight locomotives and work trains

Checked on 27 December 2026. Twelve drawings: six freight locomotives and six work trains.

## They are never in a timetable

- No line in `trains.json` has `classes`, `operators` or `key`, and `rules.json` is empty. Thus the app has no way to select them for a departure, as the large train, or as a stand-in for a train that is not known.
- No special train has a link to these folders (`trainframe/specials.py` uses only the group "Special Trains").
- The app shows them only from `all_trains()`: the "facts" box, and the night picture, which also shows random trains.
- **Do not add a class number to these lines.** `drawings()` uses all lines with a class. Then the app can select them for the large picture.
- They have no toy train, because the departure list cannot use one. They all have `strip.svg`: the facts box uses it. That box is short: it shows about 16 metres, so the wagons are only on the large pictures.

## Two sets of facts

Each entry in `facts.json` has two lists. `facts` is the nerdy set (8 or more, 80 characters or less), as before. `fun` is the easy set (4 or more, 75 characters or less).

    {"tamper": {"name": "Tamper", "facts": [{"text", "source"}], "fun": [{"text", "source", "sum", "compare"}]}}

`sum` and `compare` are only in comparisons: the calculation, and the source of the value that we compare with. This is the format that the main branch gets, with the same values (elephant 6 tonnes, bus 11.23 m, cheetah 65 miles per hour, bath 80 litres). An app version without the two sets does not read `fun`.

Films and television: no source named a film or a programme with one of these trains, so there is no such fact.

The fun set also has colours ("like a parrot"), counts (wheels and legs) and ages (the same year as a film). Each date and number was checked. A colour fact is only there if the colour has a source, so there is none for the 68, 88, 99, leaf train, tamper and crane. A fact with "This one" is about the colours in our drawing. "As old as" is about the first ones: the same year.

## Drawings

**No photo was seen.** The photo sites were not available to this session. The shapes and the colours come from descriptions in words, from measurements in the sources, and from general knowledge. A person must compare them with photos.

| Folder | Shape: from a source | Colours |
|---|---|---|
| `freight-class66` | Length, height, roof like a shed, 3 + 3 axles | Blue and orange (GB Railfreight). The colours are from a source; their places are not. |
| `freight-class70` | Length, footway outside, low sloped front, large air inlets | Green and yellow (Freightliner). Same limit. |
| `freight-class68` | 2 + 2 axles, wheel size | Dark blue with light blue and green (Direct Rail Services). **From memory.** |
| `freight-class88` | As the 68, with a pantograph | Blue with light blue and white bands. **From memory.** |
| `freight-class92` | Length, height, 3 + 3 axles | The first colours: two greys and a dark blue roof. Many have other colours now. |
| `freight-class99` | Length 23 m, two pantographs, 3 + 3 axles | Blue and orange of GB Railfreight. **From memory.** |
| `leaf-train` | A locomotive with water tanks, pump and gel | Red locomotive; blue tanks and yellow frames. **Not verified.** |
| `measurement-train` | Power car 17.79 m, then the coaches | All yellow: from a source |
| `tamper` | Type 09-3X: works on three sleepers at a time. The other parts are simplified. | Yellow; red tamping units. **Not verified.** |
| `rail-crane` | Kirow 1200. Length about 14 m (108 t / 7.7 t per metre). 8 axles (108 t / 13.5 t). These two are our conclusions. | Yellow. **Not verified.** |
| `snow-plough` | Beilhack: six wheels, heavy box, V blade. The mirror half of the V is not visible from the side. | Black, yellow blade, red buffers: from a source |
| `ballast-cleaner` | Chain, shaking box and conveyors. Much shorter and simpler than the real 800 m train. | Yellow: from a source. The red and orange parts help to show how it works. |

- The locomotives that push the plough are Class 66. This is our choice. A source says that two or more locomotives are necessary.
- The containers and wagons have no names and no logos. Their colours are our choice.
- The leaf train starts with its wagon, because the wagon does the work and a small box shows only the first 16 metres. The locomotive is behind it. On the real train there is usually also a locomotive in front (from general knowledge).
- Stations and titles are places that agree with the work of the train. From a source: Peterborough, Derby, York, Newark, Rugby, Euston and Inverness (snow plough of a different type). Our choice: Southampton, Crewe, Carlisle, Ipswich, and the title Folkestone (Channel Tunnel).

## For the person who joins the batches

- `group` must be one of `GROUPS` in `art/make_poster.py`, and a batch cannot change that file. So these trains are now in the group of their station. We recommend a new group "Freight and work trains".
- The poster was not made again.

## Limits of the facts

- The steps of the tamper and of the ballast cleaner are for these machines in general, not for one type.
- All pages were read through a tool that gives a summary. Most facts have one source.
- Class 66: the page gives 480 for Britain and also "more than 500" in all.
- Class 70: one source gives 37 built, a second one also gives 36.
- Leaf trains: the number changes each year, so the fact has its year. "Ctrl Alt Deleaf" is the name of one leaf-cleaning vehicle at one depot, not of this drawing.
- "As far as the Moon and back twice" is from Network Rail (1.04 million miles in 2021).
- The 8 wheels of the front power car come from general knowledge (two bogies with two axles). The Three Bears and the yellow of a banana are common knowledge: those two pages were not read.
- Crane: the weight of 108 tonnes is from the data sheet of the operator. The sheet does not say if all the weight at the rear is included. The real load depends on the reach.
- Ballast cleaner: length, weight and work in one night are those of the third system, from a text of 2008.
- Snow plough: the sources give 1984 to 1989 and 1984 to 1990.
- New Measurement Train: the page does not say if 115,000 miles is the same each year.

## Sources

The address of each source is with its fact in `facts.json`. Main ones:

- Classes: https://en.wikipedia.org/wiki/British_Rail_Class_66 and the same address with 68, 70_(diesel), 88, 92, 99, 43_(HST)
- Work trains: https://www.networkrail.co.uk/our-work/looking-after-the-railway/our-fleet-machines-and-vehicles/ and its pages
- Colours: https://www.modelraildatabase.com/classes/details/12 (70), https://www.modelraildatabase.com/locomotives/details/614 (66), https://world-of-railways.co.uk/news/zza-beilhack-snow-ploughs-join-the-accurascale-range (plough)
- Crane: https://www.volkerrail.co.uk/sites/vw_uk_rail/files/2024-07/Kirow%201200%20crane.pdf
