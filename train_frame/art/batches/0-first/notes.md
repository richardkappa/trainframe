# Notes of batch 0-first: the first 29 trains

These notes were in `art/README.md`. The three old sheets `art/contact-sheet*.png` show these trains. `sheet.png` here is the new one.

Limits of the facts:

- The facts were read on 27 December 2026. Most come from Wikipedia. The text was read through a web reading tool, not checked against a second source for each fact.
- The Class 376 number of 1,440 people is from 2004, before the new interior.
- The speed of Clan Line in 1961 (104 miles per hour) is not an official record.
- Not found, so not included: the number of seats for Class 377, and the train length for Classes 375, 376, 377 and 465.

## Background colours

Each background is a colour from the colour set of the operator, or from the livery of the train.
It is also different from the train body, so that the train stands out.
The server reads the background and the title colour from `portrait.svg`. You do not have to change the server.

The ink colours are the nearest ones that the frame can print. They are not the exact brand colours.
"Contrast" compares the background with the main colour of the train front, on the six-colour panel. A higher number is better. 1.0 is no contrast. The numbers are calculated, not measured on a frame.

| Folder | Background | Why this colour | Contrast | Print |
|---|---|---|---|---|
| `class378-overground` | Orange | London Overground orange [12] | 3.2 | Dots |
| `class377-southern` | White, green title | Southern uses greens, pale cream and white [13] | 3.1 | Flat |
| `class465-southeastern` | Blue | Southeastern dark blue [14], made lighter | 5.5 | Flat |
| `class375-southeastern` | Yellow | Southeastern yellow [14] | 7.6 | Flat |
| `class376-southeastern` | Light blue | Southeastern light blue [14], made paler | 4.4 | Dots |
| `class700-thameslink` | Pink | Thameslink pink [15] | 2.9 | Dots |
| `clan-line` | Cream | British Railways coaches were crimson and cream [16] | 6.1 | Dots |
| `british-pullman` | Gold (yellow) | The gold letters and lines on Pullman coaches [17] | 6.8 | Flat |
| `class390-avanti`, `class805-avanti` | Orange | The Avanti triangle is orange [18] | 2.7 | Dots |
| `class195-northern`, `class156-northern` | Yellow | Yellow on Northern trains, from photos [19] | 7.6 | Flat |
| `class374-eurostar` | Light blue | Eurostar uses bright blue and navy [20], made paler | 3.2 | Dots |
| `class373-eurostar` | White, blue title | White on the older Eurostar livery, from a drawing [21] | 6.2 | Flat |

- Orange looks brown-orange on the frame, because the frame has no orange ink. For the 378, `RED` is a good second choice. It is the colour of the Windrush line [22], and it prints flat.
- To change a background, change the two ink names in `TRAINS` or `AWAY` in `art/trains.py`, or `MORE` in `art/more_trains.py`. Then run `make_all.py` and `make_poster.py`.

## The first 8 trains (checked 27 December 2026)

| Folder | Where it runs | Confidence |
|---|---|---|
| `class378-overground` | London Overground, Windrush line [22] | High |
| `class377-southern` | Southern, London to the south coast | High |
| `class465-southeastern` | Southeastern, London and Kent [5] | High |
| `class376-southeastern` | Southeastern, London [9] | High |
| `class375-southeastern` | Southeastern, London to Ramsgate and Dover [4] | High |
| `class700-thameslink` | Thameslink, Bedford to Brighton [6] | High |
| `clan-line` | British Pullman steam trips, Victoria to Dover and back [7][8] | Medium |
| `british-pullman` | The coaches of the same special train [7] | Medium |

## Six more trains (checked 27 December 2026)

| Folder | Title | Where it runs | Confidence |
|---|---|---|---|
| `class390-avanti` | Oxenholme | Avanti, London to Glasgow [18]. Change at Oxenholme for Windermere [23]. | High |
| `class805-avanti` | Holyhead | Avanti, London to Chester and Holyhead [18] | High |
| `class195-northern` | Windermere | Northern, Oxenholme to Windermere [24] | High |
| `class156-northern` | Ulverston | Northern, Furness line through Ulverston [25] | Medium |
| `class374-eurostar` | Paris | London to Paris and Brussels [26] | High |
| `class373-eurostar` | Eurostar | Eight were still in use in June 2025 [26] | Medium |

- The Class 195 also runs on the Furness line [25].
- The Avanti Class 807 is almost the same as the 805, but it has 7 cars and no diesel engines. It has no picture. Do not show the 805 facts for it.

What is not verified for these trains:

- We did not find side drawings of the 390, 374 and 805. We drew their shapes from photos and from the train length. The positions of windows, doors and underfloor boxes are not exact.
- The real Avanti front is a dark blue-green. The frame cannot print that colour, so it is dark blue here.
- Some Eurostar trains can have a newer livery. The pictures show the blue and yellow one.
- No live timetable was checked. Operators can change the trains on a route.

## More lines and steam trains, batch 1 (checked 27 December 2026)

The app uses all the drawings in the night picture. In the list and as the large train, it uses each drawing that has a class in `trains.json`.

| Folder | Title | Where it runs | Background and why |
|---|---|---|---|
| `tram-cr4000` | Wimbledon | London Trams, all lines [27] | Blue: the tram colours are blue, white and green [27] |
| `tram-variobahn` | Croydon | London Trams [27][40] | Yellow: different from the CR4000 |
| `bus-routemaster` | London | Rail replacement buses [41] | Ivory: the red bus stands out |
| `dlr-b23` | Woolwich | DLR, back in use since September 2026 [28] | Blue: TfL blue [12] |
| `elizabeth-class345` | Abbey Wood | Elizabeth line [29] | Violet blue: nearest ink to the Elizabeth line purple [12] |
| `bakerloo-1972` | Bakerloo | Bakerloo line [30] | White, with a title in Bakerloo brown [12] |
| `swr-class701` | Waterloo | South Western Railway [31] | Yellow: the line round the cab window [a] |
| `gwr-class800` | Paddington | Great Western Railway [32] | Ivory: used with green on Great Western trains from 1996 [33] |
| `lner-class801` | King's Cross | LNER, London to Edinburgh [34] | Light grey: a colour on the train [a] |
| `flying-scotsman` | Scotsman | Visits to steam railways, see `docs/SPECIALS.md` | Cream: British Railways coaches [16] |
| `tornado` | Tornado | Main line trips, see `docs/SPECIALS.md` | Crimson red: British Railways coaches [16] |
| `jacobite` | Jacobite | Fort William to Mallaig, April to October [35] | Red: the coaches are maroon [35] |
| `bluebell-stepney` | Bluebell | **Does not run now.** On display at the Bluebell Railway [36] | Green: the engine has a dark green edge [b] |
| `lakeside-42073` | Lakeside | Lakeside and Haverthwaite Railway [37] | Cream: the coaches are red and cream [a] |
| `ravenglass-river-irt` | Ravenglass | Ravenglass and Eskdale Railway [38] | Yellow: the lines on the engine [a] |

[a] Seen in a photo or drawing, not in a brand document. [b] General knowledge, no source page was read.

What is not verified for these trains:

- The steam locomotives were drawn from photos, general knowledge and known sizes (length, wheel diameter). We did not find side drawings. The rods and pipes are simplified.
- The front of River Irt and the green wheels are a guess. We found a photo of the rear only. The picture is not to the same scale as the others: the real engine is much smaller.
- The turquoise of the DLR and the bright green of the tram do not exist as inks. The pictures use the nearest green.
- **New Routemaster:** the app shows it for each replacement bus. The real bus can be a different type. It is drawn at 0.9 of the scale of the trains.
- **Variobahn and New Routemaster:** drawn from general knowledge and known sizes, not from a side drawing.
- **Jacobite:** the operator does not promise a locomotive. 45407 was used for many years. On some days a diesel pulls the train [39].
- **42073:** one page says its boiler certificate ends in 2024. Another page does not show an end date. It is possible that it does not run in 2027.
- **Class 345 and 1972 stock:** the names Aventra, Arterio and Black Five are common names. The app must not show 1972 facts for other Tube trains.

### Classes that are not drawn

- **Class 466:** the app uses the 465 picture. It has the same cab.
- **Class 707:** the app uses the 465 picture until there is a drawing. The 707 is different.
- **Class 387:** the app uses the 377 picture, which has Southern colours, until there is a drawing.
- **Class 800 of LNER:** it looks the same as the 801.

### Plain train

`plain-train` is for a train with no drawing. It has no operator colours, and it is not a real train. It is not in the night picture and not on the poster.

### Trains that the app now shows for a departure

- **345:** the only class on the Elizabeth line.
- **701 and Great Western 800:** the usual picture of the operator. The app shows no class name and no fact, because the operator also has other trains.
- **DLR B23 and 1972 Stock:** ready to use, with the operator codes `DLR` and `BAKERLOO`. The app has no source of times for these lines yet. These drawings can also come when no train is due (only the 1972 Stock) and in the night picture.

## What is not verified

- **No live check.** Realtime Trains did not open. The Southeastern unit plan [4] is for 15 December 2025 to 14 May 2026. A newer plan was not found. We read most of that plan, but not all of it.
- **Clan Line:** the route of its trips can change.
- **Clan Line dates for 2027:** 12 February, 19 March, 2 and 7 April, 8 May, 30 September, 22 October, 6 and 13 November [10]. The society says that another locomotive can take its place.
- **Colours and details:** the 465 has the white and dark blue livery. The 376 has the new blue livery. In November 2025 only the first train was complete, and work continues to 2027 [11]. Many can still be white with yellow doors.
- **Simplified parts:** the bogies, the underfloor boxes, the Clan Line valve gear and the nameplate are not exact. The Pullman coach is a general type, not one named coach. It was drawn from general knowledge, not from a side drawing.
- **Real panel:** we did not test the pictures on a frame.

## Sources

1. (Not used)
2. (Not used)
3. (Not used)
4. Southeastern Carriage Working Notice, December 2025: https://www.southeasternrailway.co.uk/-/media/goahead/southeastern/documents/freedom-of-information-act/december-2025/dec25-cwn-for-fsx-1.pdf
5. Southeastern rolling stock 2023: https://www.southeasternrailway.co.uk/-/media/goahead/southeastern/documents/accessibility-and-atp/accessible-travel-policy-2023/southeastern-rolling-stock-2023.pdf
6. https://en.wikipedia.org/wiki/Thameslink
7. Trip report, 31 October 2026: https://www.clan-line.org.uk/news/golden-age-of-travel-31st-october-2026/
8. Route and times, 7 November 2024: https://sixbellsjunction.co.uk/20s/241107bp.htm
9. https://www.southeasternrailway.co.uk/about-us/major-programmes/train-improvements
10. https://www.clan-line.org.uk/diary/
11. https://newsroom.southeasternrailway.co.uk/news/first-fully-refreshed-class-376-train-comes-into-customer-service
12. https://blog.tfl.gov.uk/2022/12/22/digital-colour-standard/
13. https://www.southernrailway.com/ (colours seen on the site)
14. Southeastern brand guidelines: https://www.southeasternrailway.co.uk/-/media/goahead/southeastern/documents/brand-hub/se-brand-guidelines.pdf
15. https://www.thameslinkrailway.com/ (colours seen on the site)
16. https://en.wikipedia.org/wiki/British_Rail_corporate_liveries
17. https://en.wikipedia.org/wiki/Pullman_train_(UK)
18. https://en.wikipedia.org/wiki/Avanti_West_Coast
19. https://en.wikipedia.org/wiki/File:Class_156_in_the_bay_platform_at_Preston_-_geograph.org.uk_-_8067462.jpg
20. https://bpando.org/2023/02/07/eurostar-by-design-studio/
21. https://commons.wikimedia.org/wiki/File:E300_Class_373_Three_Capitals.png
22. https://blog.tfl.gov.uk/2024/03/08/london-overground-lines/
23. https://en.wikipedia.org/wiki/Oxenholme_Lake_District_railway_station
24. https://en.wikipedia.org/wiki/Windermere_branch_line
25. https://en.wikipedia.org/wiki/Furness_line
26. https://en.wikipedia.org/wiki/British_Rail_Class_374
27. https://en.wikipedia.org/wiki/Tramlink and https://en.wikipedia.org/wiki/Bombardier_CR4000
28. https://en.wikipedia.org/wiki/Docklands_Light_Railway_B23_Stock
29. https://en.wikipedia.org/wiki/Elizabeth_line
30. https://en.wikipedia.org/wiki/London_Underground_1972_Stock
31. https://en.wikipedia.org/wiki/British_Rail_Class_701
32. https://en.wikipedia.org/wiki/British_Rail_Class_800
33. https://en.wikipedia.org/wiki/Great_Western_Railway_(train_operating_company)
34. https://en.wikipedia.org/wiki/British_Rail_Class_801
35. https://en.wikipedia.org/wiki/The_Jacobite_(steam_train)
36. https://en.wikipedia.org/wiki/LB%26SCR_A1X_class_55_Stepney
37. https://en.wikipedia.org/wiki/Lakeside_and_Haverthwaite_Railway
38. https://en.wikipedia.org/wiki/Ravenglass_and_Eskdale_Railway
39. https://westcoastrailways.co.uk/jacobite
40. https://en.wikipedia.org/wiki/Stadler_Variobahn
41. https://en.wikipedia.org/wiki/New_Routemaster

Pictures used only to check shapes and colours (not copied or traced):

- The Class 378 drawing from the start of this project.
- Accurascale, Class 375 and 377: https://www.accurascale.com/collections/electrostar-class-375-377-379-387
- Hornby, Clan Line: https://uk.hornby.com/products/br-rebuilt-merchant-navy-35028-clan-line-preserved-r30490
- WestRail642fan on Wikimedia Commons (CC BY-SA 4.0), Class 376, 465 and 700 side views, for example: https://commons.wikimedia.org/wiki/File:Southeastern_Class_465.png
- WestRail642fan on Wikimedia Commons, Class 195 and Class 800: https://commons.wikimedia.org/wiki/File:Northern_Class_195-0.png and https://commons.wikimedia.org/wiki/File:GWR_Class_800-0.png
- Class 156 shape: https://commons.wikimedia.org/wiki/File:East_Midlands_Railway_Class_156_Purple.png
- Class 390 photo: https://en.wikipedia.org/wiki/File:Half_of_a_Class_390_in_new_livery.jpg
- Class 374 photo: https://en.wikipedia.org/wiki/File:Eurostar_spécial_Alpes-Paris_suite_COVID-19_le_16_mars_2020_en_Savoie.JPG
- Batch 1, all on Wikimedia Commons: `Croydon Tramlink (geograph 1991410).jpg`, `DLR B23 at Pontoon Dock.jpg`, `Elizabeth Line Class 345 at Reading.jpg`, `1972 stock at South Kenton Au Morandarte.jpg`, `SWR Class 701-5.png`, `LNER Class 800 2.png`, `Lakeside ^ Haverthwaite Railway - geograph.org.uk - 4399262.jpg`, `'River Irt' (15088791569).jpg`

## Fun facts about colour, number, age, material and speed (added 27 December 2026)

- Colours are checked against our drawing. The source is the page or photo of the livery; we did not look at the photos again.
- The number of wheels comes from the wheel arrangement of the class: two bogies with two axles for each car.
- The pages were read through a web reading tool. Each fact has one source.
- The number of doors of the 375, 376 and 377 is not in a page that we could read, so there is no door fact.
- The two Wikipedia pages do not agree on the doors of the B23, so there is no door fact.
- The first story with the name Winnie-the-Pooh is from 24 December 1925, and the first book is from 1926.

## Shapes corrected (31 December 2026)

- CR4000: the side drawing of the maker shows a very short part on the middle wheels, and one pantograph: https://foi.tfl.gov.uk/FOI-4043-2324/FLEXITY_Swift_Croydon_0965_LRV_Feb06_en.pdf
- Variobahn: the side drawing of the maker shows five parts. The ends and the middle part have wheels: https://foi.tfl.gov.uk/FOI-4043-2324/Stadler%20Website%20Croydon%20Variobahn%20Spec%20Sheet.pdf
- Class 373: most carriages share their wheels with the next one. The first carriage has its own wheels next to the engine: https://en.wikipedia.org/wiki/British_Rail_Class_373
