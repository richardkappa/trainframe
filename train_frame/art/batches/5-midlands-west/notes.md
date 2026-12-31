# Notes of batch 5-midlands-west: Midlands, Wales and the West

Checked on 27 December 2026. 21 drawings.

**Important: no photos were seen.** The tools of this session could not show pictures. README step 1 (look at two photos) is not done. The shapes come from general knowledge and from the lengths in the sources. The colours come from general knowledge and from the written descriptions below. Compare each drawing with photos before you say that a livery is correct.

## Shapes

| Shape | Where | Used for |
|---|---|---|
| Class 150 and 153 | `shapes/sprinter.py` (new) | 150 with and without a front door, 153. Batch 6 can use it |
| Civity with a front door | `shapes/civity.py` (new) | 196, 197 |
| Class 158, D-Train, FLIRT | `drawings.py` of this batch | 158, 230, 231, 756 |
| Class 139, 175, 398, 67 | `drawings.py` of this batch | One drawing each |
| Turbostar, Aventra | Files that existed | 170, 172, 730 |

The Class 172 with a front door is the Turbostar car with a different front outline.

## Colours: what a written source says

| Drawings | Colours in the drawing | What a source says | Verified? |
|---|---|---|---|
| West Midlands Railway: 139, 172, 172/0, 196, 730 | Very dark blue; orange front, doors and car ends | 172: purple side; gold cab front, doors and ends [1]. Orange doors and ends [2]. 196 and 730: orange and purple [3][4]. Nothing for the 139 | In words only. **The real side is purple** |
| Great Western: 150, 158, 175, 230 | Dark green, one white line, grey doors | Dark green, white stripes, grey doors [5]. Nothing for the 175 and the 230. The page said that the 150 waits for green paint | In words only, for the operator |
| Transport for Wales: 150, 398 | White, red cab and doors, grey or black band | 150: white, red and grey [6]. 398: white, red and black [7] | In words only. **Which part is red: not verified** |
| Transport for Wales: 153, 158, 197, 230, 231, 756 | The same | Nothing found | **No** |
| Transport for Wales: 67 | Black, red ends and low band | Black and red for 67016, 67020 and 67022; other engines are red and white, or silver and red [8] | In words only. **Which part is red: not verified** |
| Mark 4 coach behind the 67 | Black, red doors and low band | Nothing found | **No** |
| East Midlands: 158, 170 | Very dark blue, white stripes, light doors | Purple and white for the operator [9]. Many 158 were still white in the older livery | **No.** The stripes and the doors come from Batch 4 |
| London Northwestern: 150 | Dark green cab, light green doors, grey side | Green and grey [10] | In words only. **Which part is green: not verified** |

- **There is no purple ink.** West Midlands and East Midlands trains use `MIDNIGHT`, as in Batch 4. A new ink, for example `"PLUM": ("#4b2a5e", mix(B,K,R,K,K))`, can correct this in the two batches.
- The gold of West Midlands Railway is `ORANGE`.
- Yellow fronts: not verified for each train. Red fronts of the 231 and 756: not verified.
- Fun facts about colour are only there if a source gives the colour. The app does not say that the West Midlands or East Midlands trains are blue.

## Shapes: not verified

- The number and the position of the windows, the boxes below the floor, the roof parts, and the form of all the new fronts.
- Class 139: two axles, and one double door in the middle. The source gives only the length, the height and the wheel size. The picture has a smaller scale than the other trains.
- Class 230: two doors on each side of a car. The source says this for the trains of London Northwestern only.
- Class 231: the real train has two cars, the engine car and two cars. The picture leaves out the second car at each side, as for the other long trains.
- Class 231 has one door in the first car and Class 756 has two. This is our conclusion from the total of 6 and 7 doors on one side.
- Class 756: the pantograph is on the second car (the source: a "PTS" or "PTSW" car). Thus only the wide picture shows it.
- Class 398: length of the first section, position of the pantograph.
- Class 730: the shape of the 710, thus 21.5 m and not 24 m.

## Facts

- Class 158 has its full facts here, because there were none. **Batch 2 also draws a 158.** Only one batch can have the key `158`: remove one after the merge. The test "is in two batches" finds this.
- `172/0` is a class name of this project for the 172 without a front door, because one operator and one class can have only one drawing. The app never says that a train is a 172/0; it is only a possible picture.
- **Rule of the user: numbers in fun facts are below 25.** All fun facts here agree.
- **Lorry:** 460 horsepower. A trade magazine says that 450 to 500 is usual in the UK, and that 460 is the most popular engine of one maker [11].
- **"Enough power to pull N elephants: its own weight":** the engines move the train, thus at least its own weight. We did not calculate the largest load.
- An elephant is 6 tonnes, a bus 11.23 m, a whale 25 m, a puffin 50, a swift 69, a cheetah 65 and an ostrich 43 miles per hour, as in `art/README.md`.
- The name Charles Darwin (196): the operator said in 2022 that the first train gets it. The name on the train was not checked.
- Animals along the line: red kites (Heart of Wales), herons and egrets (Looe), ospreys (Dyfi Junction) and dolphins (Cambrian coast) are in the sources of the line or of the area. For Thetford Forest and Attenborough, one source gives the animals and a different source gives the line or the stop.
- Kinds of 172 and speeds: the source does not agree with itself for the 172/0 (75 or 100 miles per hour), so there is no speed fact.
- Accidents and fires are not in the facts.

## Rules

- No live departure was checked. Operator codes are from the plan.
- `LM` is the code of West Midlands Railway and of London Northwestern Railway. **Thus `LM` + `730` can have only one drawing.** This batch has it in the West Midlands colours. If Batch 2 also has a 730 for `LM`, the test fails: use a different code or remove one.
- There is no `usual` train for `LM`: Batch 2 decides (350). A `usual` line here would win over Batch 2.
- Sure classes: Stourbridge Town (139), Marston Vale (150), Cross-City (730), Shrewsbury (196), the lines to Looe, St Ives, Falmouth and Gunnislake (150), Conwy Valley (197). All the others are `one_of`, without a class name.
- Greenford: the battery train runs on Saturdays only. The rule gives 165 or 230. Until the 165 of Great Western is drawn (Batch 2), the picture is always the 230.
- Class 398: out of service since September 2026; no date for the return. The rule for Cardiff Bay gives 150 or 398.
- The Class 175 of Great Western has a smaller timetable since September 2026. Its rule needs 2 or 3 coaches.

## For the person who merges

- Look for the same family in Batch 2: 158, D-Train (484) and FLIRT (745). One shape for each family is sufficient.
- Run `make_poster.py`. Until then `test_poster_has_every_drawing_and_is_up_to_date` fails.
- `test_poster_with_many_more_drawings[4]` permits 8 pages. With these 21 drawings it makes 9 pages: change the limit.

## Sources

1. https://www.railwaymagazine.co.uk/6595/coming-up-in-the-september-2018-issue-of-the-rm-more-west-midlands-multiple-units-receive-a-fresh-new-look/
2. https://www.rmweb.co.uk/forums/topic/157988-new-west-midlands-trains-livery-ck-up/
3. https://busandtrainuser.com/2022/11/15/new-trains-for-west-midlands/
4. https://busandtrainuser.com/2023/11/21/class-730s-start-running-for-lnwr/
5. https://en.wikipedia.org/wiki/Great_Western_Railway_(train_operating_company)
6. https://www.bachmann.co.uk/product/class-150-2-2-car-dmu-150213-transport-for-wales/32-945db
7. https://www.britishtramsonline.co.uk/fleets/southwales.html
8. https://en.wikipedia.org/wiki/British_Rail_Class_67
9. https://en.wikipedia.org/wiki/East_Midlands_Railway
10. https://railsofsheffield.com/products/bachmann-32-943sd-class-150-1-2-car-dmu-150139-london-northwestern-railway
11. https://www.transportengineer.org.uk/article-images/251031/Downsizing.pdf

Classes: https://en.wikipedia.org/wiki/British_Rail_Class_139 and the same address with 150, 153, 158, 172, 175, 196, 197, 230, 231, 398, 67, 730 and 756. The other sources are in `facts.json`. Pages were read through a tool that gives a summary.
