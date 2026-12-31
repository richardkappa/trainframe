# Train pictures

These are original side-view drawings of trains. They have no operator logos.

- `poster-all-trains.png` and `.svg`: an A2 poster with all the drawings. If there are too many drawings for one page, there is also `poster-all-trains-2`, and so on.
- `poster-specials.png` and `.svg`: an A2 poster with the special trains only.
- `batches/`: the data of the drawings, one folder for each batch. `sheet.png` in a batch shows its trains.

You must have Python, Pillow, numpy, `rsvg-convert` and the font TeX Gyre Heros.

## How to add drawings

You own one batch folder, for example `batches/1-example/`, and the train folders that you make. **Change no other file.** Then several people can work at the same time. The app, the scripts, the poster and the tests find your batch automatically.

A name starts with a number: `1-example`. The number gives the order of the batches.

| File in your batch | Contents |
|---|---|
| `drawings.py` | The drawing functions, and the lists `TRAINS`, `TOYS` and (for steam trains) `STRIPS` |
| `trains.json` | Operator, class, station and poster text of each drawing |
| `facts.json` | Name and facts of each **class** |
| `rules.json` | How the app finds the class of a train |
| `whole.json` | How the app makes the **complete** train for the boxes |
| `notes.md` | Your sources, and what is not verified |

### 1. Draw: `drawings.py`

    import trains as T                          # T.star_under, T.STAR, T.class377 and more
    from icons import desiro, star, FAST        # toy trains
    from trainart import Pen, recolour

    def class999():
        p = Pen(); p.rail()                     # rail() must be the first shape
        ...
        if T.FOLLOW: ...                        # the start of the next vehicle; not in the cut-out
        return "".join(p.o)

    def class998(): return recolour(T.class377(), LEAF="MIDNIGHT", FOREST="SKY")

    # folder: (function, title, background ink, title ink, portrait (scale, x), landscape (scale, x), cut-out x0, x1)
    TRAINS = {"class999-example": (class999, "Bigtown", "YELLOW", "INK", (1.45, 62), (1.18, 88), 0, 2330)}
    TOYS = {"class999-example": (lambda p: star(p, "GREEN", "GREEN"), 22, 87)}   # function, left and right end

- One unit is 1 cm of the real train. The top of the rail is y = 384. The front of the train is at x = 0 and points left. The first vehicle must be complete.
- Use only the ink names in `INKS` in `trainart.py`.
- Folder name: small letters, digits and `-`, for example `class158-scotrail`.
- `x1` is the end of the first vehicle and its bellows.
- **Vehicles must not float.** Use `p.link(x0, x1, y)` for the coupling between two vehicles. It goes behind the other shapes, so it can be a little too long.
- **Shared wheels.** Two carriages of a TGV or a Eurostar stand on one set of wheels: `T.articulated`.
- **Colours are not shapes.** For a new operator, use `recolour`. It changes each place that has that ink. If that is not sufficient, copy the function into your `drawings.py` and change it there.
- **Families.** If other batches will use your shape, put the function in `shapes/<family>.py`, with the colours as parameters. One person owns that file. Others write `from shapes import turbostar`.
- `TOYS` is necessary for each train that has a class. The toy is 108 x 44 pixels, and `icons.py` has shapes that you can use.
- `STRIPS = ("folder",)` is for a steam or special train. It makes the complete train for the special-train box.
- Look at two or more photos of the correct livery. Do not copy or trace a picture. Do not draw logos.

### 2. Describe: `trains.json`

    {"class999-example": {"classes": ["999"], "operators": ["XX"], "station": "Bigtown", "group": "Midlands",
                          "label": "Example Trains", "front": "MIDNIGHT"}}

| Key | Meaning |
|---|---|
| `classes` | The classes that look the same. The first one gives the facts. Not for a steam train. |
| `operators` | Operator codes of the departure board. Use the colours of these operators. |
| `station` | A large station that the train goes through, for the night picture |
| `group` | Area of the train: one of `GROUPS` in `make_poster.py` |
| `label` | Small text on the poster, usually the operator. For a steam engine: the full name of its railway. A special train of that railway gets this drawing, or a special steam train from `station`. |
| `names` | Only for a special train: more words in a title that mean this engine, for example its number. The app reads the name in `facts.json` also. |
| `front` | Main ink of the train front. The contrast with the background must be 2.7 or more. |

One operator and one class together can have only one drawing. Underground, DLR and tram lines have no code of the departure board: write a clear code, for example `DLR`, and explain it in `notes.md`.

### 3. Facts: `facts.json`

    {"999": {"name": "Class 999 Example",
             "facts": [{"text": "Built in Derby, England.", "source": "https://..."}],
             "fun": [{"text": "It is in the film Example.", "source": "https://..."},
                     {"text": "About 20 llamas could sit in one car, with two seats each.", "source": "https://...",
                      "sum": "160 seats / 4 cars / 2 = 20. We say that one llama needs two seats."}]},
     "158-SR": {"facts": [{"text": "It goes to Kyle of Lochalsh.", "source": "https://..."}]}}

Each class and each special train must have **the two sets**. The tests fail if one is not there.

- `facts` is the **nerdy** set: speed, place, year, number of trains.
- `fun` is the **easy** set: 4 facts or more. All persons can understand them, also when a person reads them aloud.

Rules for the two sets:

- The key is the class. Write 8 nerdy facts or more. A special train has its folder name as the key.
- **If a class has facts in a different batch, do not write them again.** Write only extra facts for your operator, with the key `class-operator`, for example `158-SR`.
- In the facts of a class, do not write things that are true for one operator only.
- Use short, plain sentences: about 75 characters, never more than 80. Do not copy sentences from the source.
- Read the source page first. If you cannot find a source, do not add the fact. Do not write facts that become old quickly.
- A fact is for the real class only. The app does not show it for a similar class.
- **Work trains: more than half of the facts in each set say how the machine works**, step by step.
- **Thomas & Friends, Studio Ghibli:** write "is this type of engine" only if a source gives this class. If not, write "is a cousin of", "is based on this real engine" or "too".
- **Books by Julia Donaldson, Emily Gravett and Richard Scarry:** good subjects. Say only what a source says about the book. No quotes.
- **Bicycles and scooters:** a bicycle has 2 wheels, a scooter for a small child can have 3, and a 16-inch wheel is 0.4 metres high.

More rules for `fun`:

- Never more than 75 characters. Use simple words. Do not write anything that can frighten a person.
- Fun is something that you can see, count or compare (doors, colours, animals). Dates, numbers built, miles and metres are nerdy.
- **Small numbers: a fun fact never has a number above 25.** Years are permitted. It is difficult to imagine 590 llamas. If the number is too big:
  1. Use a bigger thing: blue whales and not elephants, London buses and not llamas, football pitches and not buses.
  2. Or use a smaller part of the train: one car and not the full train.
  3. Or remove the number: "a long bridge with many arches".
  4. If these do not work, put the fact in `facts`. The exact big number can always go there.

  The tests check this, also for words such as "million". A name with a big number (the film 102 Dalmatians) goes in the list `BIG_NUMBER_NAMES` in `tests/art/test_batches.py`.
- **Power, style 1:** "It has about the same power as 5 lorries." Start with a power in horsepower or kilowatts that has a source, and divide by 460 horsepower. For less than 2 lorries, write "It has more power than a big lorry." If the source gives only the power of one motor and not the number of motors, do not write the fact.
- **Power, style 2:** "It has enough power to pull 5 elephants." Use it only for an engine that pulls. Best is a real load from a source ("In a test, it pulled as much as about 15 blue whales weigh."). If there is none, calculate it: elephants, wagons (half the weight of the elephants) and the engine, on a hill of 1 in 75, with 0.5% of the weight for rolling. The result must be much less than the pull or the power in the source. Write all this in `sum`. If you know only the pull (steam engines), write "strong enough".
- Good styles: "It is the same colour as a parrot." "It has the same number of doors as a spider has legs." "It is as old as Paddington Bear." Each one must be true for the train in the picture. Check the colour, the number and the year.
- More good styles: the material ("It is made of the same thing as a crane"), animals and places along the line, and speed ("as fast as a puffin can fly"). A fact about a route of one operator has the key `class-operator`.
- **Colour:** compare with the drawing. Say "In the picture" if some of the real trains have other colours. A colour of one operator has the key `class-operator`.
- **Age:** "as old as" is for the same year, "about as old as" is for a difference of 2 years or less. If not, write "older than" or "younger than". Write "the first ones" if the class was built for many years. Write the two years in `sum`.
- `sum` can say "We say that a carrot is orange" for things that everybody knows. Then `compare` is not necessary.
- **Films, television and books: only if you read a source that names this train.** Never guess. Do not use a film name or a character as decoration.
- Nicknames, names of trains, special colours, whistles, bridges and animals are good subjects.
- **Comparisons** (llamas, elephants, buses) start with a real number that has a source. Write "about" if you give a number. Write the calculation and what you assume in `sum`, and the source of the comparison in `compare`. Use the same values as the other batches:

| Comparison | Value | `compare` (Wikipedia) |
|---|---|---|
| Llama | Two seats (use one car, not the full train). Height: 1.7 to 1.8 m | For the height: `Llama` |
| Elephant, hippo | 6 tonnes, 1.5 tonnes | `African_bush_elephant`, `Hippopotamus` |
| London bus | 11.23 m long, 80 people, 62 seats | `New_Routemaster` |
| Lorry | 460 horsepower (343 kilowatts) | The Volvo FH460, tested at almost 44 tonnes: `https://truckingmag.co.uk/road-tests/road-test-volvo-fh460-globetrotter/` |
| Pendolino with 11 cars | 8,070 horsepower, 567 tonnes | `British_Rail_Class_390` |
| Blue whale, football pitch | 25 m, 105 m long. The whale weighs 100 tonnes (average: 72 to 135) | `Blue_whale`, `Football_pitch` |
| Giraffe, emperor penguin, tower of Big Ben | 5 m, 1 m, 96 m high | `Giraffe`, `Emperor_penguin`, `Big_Ben` |
| Cheetah, fastest racehorse | 65 and 44 miles per hour | `Cheetah`, `Horse` |
| Puffin, swift (not in a dive), ostrich | 50, 69 and 43 miles per hour | `Atlantic_puffin`, `Common_swift`, `Common_ostrich` |
| Legs and arms | Spider 8, octopus 8, ladybird 6 | `Spider`, `Octopus`, `Insect` |
| Aluminium body, steel body | Kitchen foil or drinks cans, a building crane | `Aluminium_foil`, `Drink_can`, `Tower_crane` |
| Full bath | 80 litres | (source in `sum`) |

### 4. Class rules: `rules.json`

    {"groups": {"example-line": ["AAA", "BBB"]},
     "similar": {"998": "999"},
     "usual": {"XX": "999"},
     "rules": [
      {"operator": "XX", "to": ["Bigtown"], "coaches": [2, 4], "class": "999", "source": "https://..."},
      {"operator": "XX", "at": ["example-line", "CCC"], "one_of": ["999", "998"], "source": "https://..."}],
     "examples": [
      {"operator": "XX", "at": "AAA", "to": "Bigtown", "coaches": 4, "class": "999"},
      {"operator": "XX", "at": "AAA", "class": null}]}

- `at`: station codes, or names of groups. `to`: names of last stations, as on the departure board. `coaches`: a list of numbers. All three are optional; without one, the rule is for all.
- `class`: you are sure. The app shows the class name and its facts. `one_of`: it can be one of these. The app selects one **for the picture only**. It shows the operator name, no class name and no facts.
- The app uses the first rule that agrees. Rules with more conditions come first, then rules of a later batch, then the order in the file.
- `usual`: the picture for an operator when no rule agrees. `similar`: the picture for a class with no drawing. The later batch wins, so you do not have to change an old batch.
- `coaches` is often not known (for example in the TfL times). A rule with `coaches` does not agree then.
- `examples` are tests. Write one or more for each operator. `class` is `null` if the class is not sure.

The app selects a drawing in this order: this class of this operator, a similar class of this operator, this class of a different operator, a similar class of a different operator, the usual train of the operator, the plain train.

### 5. The complete train: `whole.json`

The large picture shows only the front of a train. The boxes (train fact, special train) show a complete train.
The app makes it from the same drawing (`strip.svg` or `portrait.svg`), and adds coaches until the box is full.
All the numbers are x in the drawing.

| Entry | Text |
|---|---|
| `front` | `[x0, x1]`: the part that comes one time: the engine, or the vehicle with the cab |
| `back` | `true`: the front comes again at the end, as a mirror image. `x1` is then the middle of the gangway (or of the vehicle in the middle) |
| `car` | `[x0, x1]`: one coach or wagon behind the engine. The app can use it more than one time. An engine never comes two times |
| `half` | `true`: `car` is only the first half of the coach, and its mirror image is the other half. End it between two windows |
| `most` | Largest number of cars (9 if absent) |
| `top` | y of the highest part, for example the chimney |

A single vehicle (a bus, a crane, a tamper) has only `front` and `top`. A drawing with a class must have an entry.
A different drawing with no entry is shown one time, as it is.

### 6. Make the files and do the checks

    cd art && python3 make_all.py --batch 1-example          # or add folder names, to make only these
    cd .. && python3 -m pytest -q tests/art -k 1-example

Look at `batches/1-example/sheet.png`, and at `portrait.png` and `portrait-six-colour.png` of each train. Compare them with the photos. The PNG files of one train are not in git: keep the SVG files in git.

**Do not run `make_poster.py`.** One person does this after all the batches are ready, and then runs all the tests: `python3 make_poster.py`, then `python3 -m pytest -q`. Until then, the poster test fails. That person also adds 1 to `VERSION` in `trainframe/render/__init__.py` if a drawing that exists changed.

Do not write personal information in any file: no home address, no postcode, no home station, no names.

The tests make each complete train and look for: a gap between two vehicles, a vehicle with no wheels, and (for the trains in `COUNTS`) the wrong
number of wheels or pantographs. If a gap is correct, add the drawing to `GAPS` in `tests/art/test_whole_trains.py` and write the reason.

## Check the facts

A second model checks each new or changed fact. The owner looks only at the doubtful ones. Run this in `train_frame/`:

1. `python3 -m tools.check_facts list` shows how many facts are not checked, and what the automatic checks find.
2. `python3 -m tools.check_facts work /tmp/work.txt --max 100` makes a work list. Give it to a **different** model than the one that wrote the facts. It opens each source page and answers `id | ok, weak or wrong | reason`.
3. `python3 -m tools.check_facts record /tmp/answers.txt --by MODEL` saves the answers.
4. After steps 2 and 3, `python3 -m tools.check_facts page /tmp/page.html` makes a page for a phone with 20 doubtful facts or fewer. The owner taps Good or Bad, then "Copy my answers".
5. Save the copied text in a file: `record /tmp/owner.txt --by owner`. These facts do not come back until they change. Then correct the facts that are "wrong" in `list`.

The record is `tools/checked_facts.json`. Keep it in git. Do not change it by hand, and do not record a fact that nobody checked.
A fact that can become old ("now", "still", a year from 2024) is checked again after one year.

## Files

Each train folder has these files. The scripts make them; do not change them by hand.

| File | Use |
|---|---|
| `portrait.png`, `portrait.svg` | Full colour, 1200 x 1600 |
| `portrait-six-colour.png` | For the e-ink frame, 1200 x 1600. Each pixel is one of the six panel colours. |
| `landscape.png`, `landscape.svg` | PC screen saver, 1920 x 1080 |
| `cutout.png`, `cutout.svg` | One vehicle, transparent background, no rail. The PNG is 1200 pixels wide. |
| `icon.svg` | Small toy train for the departure list, 108 x 44 pixels. Put it at whole pixels. |
| `strip.svg` | Special trains only: the complete train for the special-train box |

Shared code: `trainart.py` (pen, inks, six-colour method, text), `trains.py` and `more_trains.py` (the first 29 trains), `icons.py` (toy trains), `batch_art.py` (finds the batches), `make_all.py`, `make_poster.py`. The app reads the JSON files with `trainframe/artdata.py`.

The SVG files use the font by name. If the font is not installed, the title looks different.

## How to use the six-colour files

- Send the PNG file at 1200 x 1600. Do not change its size. Do not make it a JPEG.
- If possible, set dithering to off in the frame.
- If the frame uses other RGB values for its six colours, change the line `K, W, Y, R, B, G` in `trainart.py`. Then run `make_all.py` again (all the batches).
- Backgrounds in white, green, blue, yellow and red are one flat colour. They print cleanest.
- Backgrounds in orange, light blue, pink and cream are small regular dots. They look less bright than on a PC.

The sources and notes of the first 29 trains are in `batches/0-first/notes.md`.
