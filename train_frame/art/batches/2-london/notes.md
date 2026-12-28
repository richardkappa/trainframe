# Notes of batch 2-london: the other main line stations of London

Checked on 27 December 2026. 17 drawings: 6 new shapes and 11 versions.

Photos of each train were seen on Wikimedia Commons, at a small size, on 27 December 2026. All the liveries were then corrected. No photo was copied.

| Folder | Shape | Colours, as in the photos |
|---|---|---|
| `class444-swr`, `class450-swr` | New: `shapes/desiro_uk.py` | Very dark blue in front, light grey behind, yellow edge and yellow line, light and dark doors |
| `class158-swr` (also 159) | New: `shapes/sprinter158.py` | As the 444 (photo of a 159) |
| `class484-island-line` | New: `shapes/dtrain.py` | As the 444, yellow panel below the windscreen |
| `class357-c2c` | From the 376 | White, dark blue doors, orange line |
| `class720-c2c` | `aventra` | White, pink doors and windscreen edge, yellow nose |
| `class720-greater-anglia` | `aventra` | White, red doors, corners and windscreen edge, yellow nose |
| `class745-greater-anglia`, `class755-greater-anglia` | New: `shapes/flirt.py` | As the 720, with a light grey lower side |
| `class165-chiltern` | New: `shapes/networker_turbo.py` | White, blue round the windows |
| `class168-chiltern` | `turbostar` | Silver with thin blue lines |
| `class68-chiltern` | New, in `drawings.py` | Blue ends, very dark side, light blue lines (first day of service, January 2026) |
| `class165-gwr` (also 166) | `networker_turbo` | Dark green, grey doors, yellow front (photo of a 166) |
| `class387-gwr` | `electrostar` | Dark green, grey doors, orange line |
| `class387-heathrow-express` | `electrostar` | Silver, dark purple panel with white edges. There is no purple ink, so `MIDNIGHT` (dark blue) is used |
| `class350-lnr` | `desiro_uk` | Dark green front and doors, light grey side, yellow front door. Some trains have older colours |
| `class730-lnr` | `desiro_uk` | White, dark green front and doors, light green panels, black front door |

## Not verified

- **Colours:** the side of the first coach behind the Class 68; the colours of the second half of the 484; which doors of the 158 are light or dark; the exact place of the stripes on all trains; the thin white line of the 165 and 387 of Great Western; if a 158 has the same colours as the 159 in the photo.
- The green of London Northwestern and Great Western is a little more blue than our ink. The pink of c2c is a little darker.
- Small details of the noses and the position of doors and windows. Car lengths are from the sources, except: the 745 and 755 (about 20 m, from the train length) and the 68 (20.5 m, general knowledge).
- The 484 has four doors on each side of a car, as the first District line train had. The number after the rebuild is not verified. There is no fact about its doors.
- The first Class 168 trains have a different front. We drew the later ones.
- The 730/2 has a door in the front. The Aventra shape has none, so the Desiro shape is used. Its cars are too short in the drawing (20 m, really 24 m). **Batch 5 draws its 730 with the Aventra shape: compare that with photos.**
- The 745 and the 755 look the same in the tall picture. The wide picture of the 755 shows the start of its engine car.
- Some c2c 357 and Greater Anglia 720 trains have the new national colours (July 2026). They are not drawn.

## Shapes for other batches

`desiro_uk` (350, 444, 450), `sprinter158` (158, 159), `dtrain` (230, 484), `flirt` (231, 745, 755, 756) and `networker_turbo` (165, 166). Each has `paint(p)` for more shapes.

## Facts

- Pages were read through a tool that gives a summary. Most facts have one source.
- In the fun facts, the numbers are below 25 (rule of the user), except in names.
- **Lorry:** 460 horsepower, as in all the batches (Volvo FH460; see the table in `art/README.md`).
- The power of the electric trains is the power at the wheels, and that of the diesel trains is the power of the engines.
- The 730 has no power fact: its page has no figure. `730/2` is the class of the long trains of London Northwestern. Batch 5 has the 730 of West Midlands Railway. The 387 belongs to batch 1; its page gives 2,250 horsepower (4.9 lorries).
- The source of a colour fact is a page that gives the colour, or a photo on Wikimedia Commons.
- The number of wheels is from the wheel arrangement (444, 450, 68) or from the usual two bogies for each car (350, 357, 168).
- Accidents are not in the facts.

## Rules

- No live departure was checked. Operator codes are from the plan. Island Line can be `IL` or `SW`, so the 484 is there for the two.
- Rules with a number of coaches are our conclusion from the train lengths.
- London Northwestern and West Midlands Railway have the same code, `LM`. The rules are only for stations on the line from London and for the Abbey line. Other `LM` stations show the plain train until batch 5. The class in the rules is `730/2`, not `730`.
- Chiltern: only trains to Birmingham with 2 to 4 coaches are sure (168). All others show a possible picture, with no class name.
- Great Western: the 387 is sure from Paddington with 4, 8 or 12 coaches, or to Didcot and Newbury. The rules for the 165 and 166 give a picture only.

## For the person who merges

- **Merge batch 5 (`5-midlands-west`) too.** It has the general facts of the Class 158. The files of `class158-swr` and `sheet.png` were made with batch 5 present. Until the merge, `test_facts_file[2-london]`, `test_files_are_made_by_the_scripts[2-london]` and `make_poster.py` fail, because there is no `158` in the facts.
- Run `make_poster.py`. Until then the poster test fails.
- Two tests outside this folder changed: the usual train of c2c is now the 357 (`tests/app/test_app_select.py`), and the poster test with many copies permits 12 pages (`tests/art/test_batches.py`).

## Sources

- Classes: https://en.wikipedia.org/wiki/British_Rail_Class_444 and the same address with 68, 158, 159, 165, 166, 168, 350, 357, 387, 450, 484, 720, 730, 745, 755
- Operators: the Wikipedia pages of South Western Railway, c2c, Greater Anglia, Chiltern Railways, Great Western Railway, Heathrow Express, West Midlands Trains
- Photos: https://commons.wikimedia.org/, search for the class and the operator
- Colours: https://showmethejourney.com/trains-guide/train/257-southwesternrailwaydesiro, https://tothetrains.uk/new-greater-anglia-class-720/, https://railforums.co.uk/threads/c2c-class-720-updates.228792/, https://madegooddesigns.com/chiltern-railways-brand-guidelines/, https://railforums.co.uk/goto/post?id=4404227, https://www.railforums.co.uk/goto/post?id=3612214
