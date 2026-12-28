# Notes of batch 4-fast: fast trains and sleepers

Checked on 27 December 2026. 18 drawings: 9 new shapes and 9 versions.

**Important: no photos were seen.** The tools of this session could not open pictures. The shapes and the colours come from general knowledge and from the written descriptions below. Compare each drawing with photos before you say that a livery is correct. README step 1 (look at two photos) is not done.

| Folder | Shape | Colours | What a source says about the colours |
|---|---|---|---|
| `class91-lner` | New | Dark red, white and red stripes, yellow nose | Red, oxblood, grey and white, with stripes |
| `class807-avanti` | `T.class805`, no change | As the 805 | Nothing found |
| `class222-emr`, `class810-emr`, `class360-emr` | New | Very dark blue, white stripes and doors | "Purple and white"; 360: with a white stripe |
| `class222-lumo`, `class803-lumo` | 222 / 800 | Blue, light doors | Blue |
| `class802-hull-trains` | 800 | Dark blue, dark grey nose, pink band | Dark blue, grey and black nose; a band below the windows, with a different colour on each car |
| `class802-transpennine`, `class185-transpennine`, `class397-transpennine` | 800 / new / new | Silver, sloping stripes, dark blue doors | Silver (802 only) |
| `class220-crosscountry`, `class170-crosscountry` | New / `turbostar` | Silver, dark red, pink doors | Nothing found. This is the livery from before 2025 |
| `class221-grand-central`, `class180-grand-central` | 220 / new | Black, orange line and doors | Black and orange |
| `class92-caledonian-sleeper`, `class73-caledonian-sleeper` | New | Dark green | Dark green, light grey coach doors |
| `class57-night-riviera` | New | Dark green | GWR green |

## Not correct, or not verified

- **East Midlands Railway is purple, but there is no purple ink.** The drawings use `MIDNIGHT` (very dark blue). A new ink in `trainart.py`, for example `"PLUM": ("#4b2a5e", mix(B,K,R,K,K))`, can correct this. Then change `MIDNIGHT` in `class222_emr`, `class810`, `class360`, the toys and `front`.
- The dark red of LNER and CrossCountry is `UMBER`. It looks brown. A dark red ink is better.
- Not verified: the door colours; the stripes of TransPennine and East Midlands (number, order, position); the yellow front of the Lumo 222, the Class 91 and the sleeper engines; the pink band (we do not know which colour is on the first Hull car).
- CrossCountry has a new livery on trains from its new refurbishment programme. It is not drawn.
- Boxes below the floor, grilles, roof equipment and bogies are simplified. Car lengths are from the sources.
- The Class 221 of CrossCountry uses the picture and the facts of the 220 (it is the first class of the drawing), but the app shows no class name there.

## Facts: the two sets

`facts.json` has the two sets in each entry. It is the same format as in the main worktree on 27 December 2026 (not yet committed there):

- `facts`: the nerdy set. `{"text", "source"}`, up to 80 characters.
- `fun`: the easy set. `{"text", "source"}`, up to 75 characters. A comparison also has `sum` (the calculation) and `compare` (the source of the other number).

The code of this branch ignores `fun`; the new code in the main worktree reads it. Each class has 8 nerdy facts or more and 4 fun facts or more. Keys with an operator (`802-HT`, `222-LD`, `57-GW` and others) have extra facts.

- Comparisons use the values in the table of the new README: llama = 2 seats, elephant 6 tonnes, bus 11.23 m, whale 25 m, pitch 105 m, giraffe 5 m, cheetah 65 miles per hour. The Moon: 238,900 miles (our average of the source, 238,854).
- "About as old as": the year of the train and of the character are near each other, not the same day.
- Colour facts are only there if a written source gives the colour and the drawing has it. There are none for East Midlands Railway and CrossCountry.
- Films and TV: Skyfall was a special livery on a Class 91 (the train is not in the film). The Smurfs and Eurovision were also special liveries. Thunderbirds: names of 57301 to 57316, not of the sleeper engines.
- The sources do not agree on: the record of the Class 91 (161.7 or 162.8 miles per hour; the fact says "more than 161"), the seats of the 807 (453 or 451), the weight of the 180 (no fact).
- Accidents are not in the facts.

## Rules

- No live departure was checked. Operator codes are from the plan.
- LNER: York trains can be 801 or 91. A 91 to Newcastle runs one time each day, and the rule there still says 801.
- Avanti: 7 cars = 807 and 5 cars = 805. This is from the train lengths.
- East Midlands: main line = 222 or 810, no class name. There is no rule for the local trains; they show the plain train until Batch 5.
- CrossCountry: `one_of` with one class. The picture is probable, not sure.
- Caledonian Sleeper: 92 in the south and 73 in the Highlands. A Class 67 is also possible to Inverness and Aberdeen.
- Night Riviera: Great Western, to Penzance, 7 or 8 coaches. Day trains have 5, 9 or 10. If the number of coaches is not known, the app shows no sleeper. There is no rule for the train to London.

## For the person who merges

- `tests/app/test_app_select.py` expects the plain train for Hull Trains (`HT`). Now there is a drawing: change the test.
- `test_poster_with_many_more_drawings[4]` permits 5 pages. With these 18 drawings it makes 7 pages: change the limit.
- `tests/data/test_data.py::test_parse_board` has an LNER train with 8 coaches at York and expects the 801. Now it can be 801 or 91. No LNER train that we know has 8 coaches: use 5 in the test data.
- Run `make_poster.py`.

## Sources

- Classes: https://en.wikipedia.org/wiki/British_Rail_Class_91 and the same address with 57, 73, 92, 170, 180, 185, 220, 221, 222, 360, 397, 802, 803, 807, 810
- Operators: the Wikipedia pages of each operator, InterCity 225, Night Riviera, Caledonian Sleeper, West Highland Line
- Colours: https://www.railvolution.net/news/new-livery-for-lner-s-intercity-225-fleet, https://www.railvolution.net/news/lumo-s-newly-refurbished-train-unveiled, https://busandtrainuser.com/2020/03/03/a-paragon-of-a-ride/, https://grandcentralrail.com/customer-service/our-trains, https://transportdesigned.com/?p=2563, https://www.pressreader.com/uk/model-rail-uk/20230301/282991109059461
- Pages were read through a tool that gives a summary.
