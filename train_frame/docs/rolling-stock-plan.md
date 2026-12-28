# Plan: pictures of the trains of the full country

Checked on 27 December 2026.

**Status:** Batch 0 (code) is done. Section 2 shows the app before Batch 0. How to add a drawing: `art/README.md`.

**Decisions of the user:** operator colours of today; draw old trains that can leave soon; Great Britain first; keep the PNG files in git.

## 1. Summary

| Item | Number |
|---|---|
| Passenger operators in Great Britain | 36: 25 on the main lines, 11 metros and tram systems |
| Operators in Northern Ireland | 1 |
| Drawings that exist | 29: 20 types in normal service, 8 steam or special trains, 1 bus |
| Drawings necessary for Great Britain | 104: 50 new shapes and 54 versions |
| Drawings for Northern Ireland (separate) | 3: 2 new shapes and 1 version |
| Steam railways (optional) | 12 proposed |

- **New shape:** we must draw the train from zero.
- **Version:** we use a shape that exists and change the colours. Sometimes we also change small parts, for example the front door.
- One picture is for one train type and one operator. Thus "Class 158" has six pictures but only one new shape.
- The choice of "new shape" or "version" is our estimate. Look at photos before you start each train.

**Most important result:** more pictures do not help until the app can select them. Do Batch 0 (code) first.

## 2. What the app does now

### 2.1 Drawings that exist

- Trains in normal service (20): 156 and 195 (Northern), 345, 373, 374, 375, 376, 377, 378, 390, 465, 700, 701, 800 (Great Western), 801 (LNER), 805, 1972 Stock, DLR B23, tram CR4000, tram Variobahn.
- Steam and special trains (8): Clan Line, British Pullman, Flying Scotsman, Tornado, The Jacobite, Stepney, 42073, River Irt.
- Bus (1): New Routemaster.

### 2.2 How the app selects a class

1. `trainframe/data/classes.py` makes an estimate from the operator, the station and the number of coaches. It has rules for 6 operators only: LO, SN, TL, GR, GX and SE (one line).
2. `key_for` in `trainframe/render/art.py` finds the drawing: first the class, then a similar class (`SIMILAR`), then the usual train of the operator (`OPERATOR`, 11 entries).
3. If it finds nothing, it uses the Class 378 (London Overground).

### 2.3 Problems that we found

We ran `key_for` to check these points.

- **The wrong train for most operators.** Great Western, South Western, ScotRail, Greater Anglia, c2c and Hull Trains all show the orange Class 378.
- **Five drawings are never used for a departure:** 345, 701, Great Western 800, DLR B23 and 1972 Stock. The folder name must start with `class` and three digits, or be in the list `MORE`. An Elizabeth line train thus shows the Class 378. These drawings show only in the night picture and on the poster.
- **One class can have only one drawing.** The key is the class number. If there are two folders for Class 158, the app uses the first and ignores the second. A Great Western Class 800 shows the LNER train.
- **Facts belong to a folder.** Six pictures of Class 158 would need the same facts six times.

### 2.4 Cost of one new drawing

| Work | New shape | Version |
|---|---|---|
| Drawing function (`art/trains.py` or `more_trains.py`) | About 25 to 35 lines | A few lines, if the function accepts colours |
| Line in the list of trains (title, two colours, position) | 1 | 1 |
| Small toy train (`art/icons.py`) | A new shape or a line in `TOYS` | 1 line |
| Facts, each with a source | 10 to 12 | 0, if facts are for each class (Batch 0) |
| Large station for the night picture (`MAJOR` in `night.py`) | 1 | 1 |
| Class rule | 1 or more | 1 or more |
| Notes and sources in `art/README.md` | 1 row | 1 row |
| Made by the scripts | 8 files | 8 files |
| Tests | Most tests find new folders automatically. Add one test for each class rule | Same |

## 3. Main line operators and their trains

`*` = this picture exists. `(a)` = same look as another picture; it needs only its own name and facts.
The codes are from the code of this project or from general knowledge. Check the codes with the first live answers.
The main source is the linked page. Stored copies were from October to December 2026.

| Operator | Code | Lines | Trains in passenger service | Not verified |
|---|---|---|---|---|
| [Southeastern](https://en.wikipedia.org/wiki/Southeastern_(train_operating_company)) | SE | High Speed 1; Chatham, Maidstone, Hastings and South Eastern main lines; Medway Valley; London metro lines | 375 *, 376 *, 465 *, 466 (a), 707, 377, 395 |  |
| [Greater Thameslink Railway: Southern](https://en.wikipedia.org/wiki/Greater_Thameslink_Railway) | SN | London to the south coast; Uckfield; Ashford to Eastbourne; south London metro lines | 377 *, 387, 171 |  |
| [Greater Thameslink Railway: Thameslink](https://en.wikipedia.org/wiki/Greater_Thameslink_Railway) | TL | Bedford to Brighton and other cross-London lines | 700 * |  |
| [Greater Thameslink Railway: Great Northern](https://en.wikipedia.org/wiki/Greater_Thameslink_Railway) | GN | King's Cross to Cambridge, Ely and King's Lynn; Moorgate lines | 387, 379, 717 |  |
| [Greater Thameslink Railway: Gatwick Express](https://en.wikipedia.org/wiki/Greater_Thameslink_Railway) | GX | Victoria to Gatwick and Brighton | 387 |  |
| [South Western Railway and Island Line](https://en.wikipedia.org/wiki/South_Western_Railway_(train_operating_company)) | SW, IL | Waterloo to Weymouth, Portsmouth, Exeter, Reading, Windsor; suburban lines; Isle of Wight | 701 *, 444, 450, 158, 159, 458 (leaves), 484 | The number of 458 in use is not clear: two pages do not agree |
| [London Overground](https://en.wikipedia.org/wiki/British_Rail_Class_710) | LO | Windrush, Mildmay, Lioness, Weaver, Suffragette, Liberty lines | 378 *, 710 | The sources do not agree on the mix on the Mildmay and Lioness lines |
| [Elizabeth line](https://en.wikipedia.org/wiki/List_of_companies_operating_trains_in_the_United_Kingdom) | XR | Reading and Heathrow to Shenfield and Abbey Wood | 345 * | Fleet: from the drawing notes in this project |
| [c2c](https://en.wikipedia.org/wiki/C2c) | CC | Fenchurch Street to Southend and Shoeburyness; Tilbury line | 357, 720 |  |
| [Greater Anglia and Stansted Express](https://en.wikipedia.org/wiki/Greater_Anglia) | LE, SX | Liverpool Street to Norwich, Cambridge, Stansted, Southend, Clacton; lines in East Anglia | 720, 745, 755 |  |
| [Chiltern Railways](https://en.wikipedia.org/wiki/Chiltern_Railways) | CH | Marylebone to Birmingham, Aylesbury, Oxford and Stratford-upon-Avon | 165, 168, 68 with Mark 5A | Oxford to Milton Keynes has not started |
| [Great Western Railway](https://en.wikipedia.org/wiki/Great_Western_Railway_(train_operating_company)) | GW | Paddington to Bristol, Wales, Devon and Cornwall; Thames Valley; branch lines; Night Riviera | 800 *, 802 (a), 387, 165, 166, 150, 158, 175, 230, 57 with Mark 3 | The number of 175 in use in December is not known |
| [Heathrow Express](https://en.wikipedia.org/wiki/Heathrow_Express) | HX | Paddington to Heathrow | 387 |  |
| [West Midlands Trains: London Northwestern Railway](https://en.wikipedia.org/wiki/West_Midlands_Trains) | LM | Euston to Birmingham and Crewe; Birmingham to Liverpool; Abbey and Marston Vale lines | 350, 730, 150 |  |
| [West Midlands Trains: West Midlands Railway](https://en.wikipedia.org/wiki/West_Midlands_Trains) | LM | Cross-City, Snow Hill, Chase, Camp Hill, Shrewsbury and Hereford lines; Stourbridge | 730, 196, 172, 139 | Some 350 on the Chase line |
| [Avanti West Coast](https://en.wikipedia.org/wiki/Avanti_West_Coast) | VT | Euston to Birmingham, Manchester, Liverpool, North Wales, Blackpool, Glasgow, Edinburgh | 390 *, 805 *, 807 |  |
| [LNER](https://en.wikipedia.org/wiki/InterCity_225) | GR | King's Cross to Leeds, York, Newcastle, Edinburgh, Aberdeen, Inverness | 801 *, 800 (a), 91 with Mark 4 |  |
| [East Midlands Railway](https://en.wikipedia.org/wiki/East_Midlands_Railway) | EM | St Pancras to Nottingham, Sheffield, Corby; lines in the East Midlands; Liverpool to Norwich | 810, 222, 360, 158, 170 | The number of 222 that stay in use is not known |
| [CrossCountry](https://en.wikipedia.org/wiki/CrossCountry) | XC | Plymouth, Bournemouth and Bristol to the North; Cardiff to Nottingham; Birmingham to Stansted | 220, 221 (a), 170 |  |
| [TransPennine Express](https://en.wikipedia.org/wiki/TransPennine_Express) | TP | Liverpool and Manchester to Leeds, Hull, Newcastle, Scotland, Cleethorpes | 185, 802, 397 |  |
| [Northern](https://en.wikipedia.org/wiki/Northern_Trains) | NT | Local lines in the north of England | 150, 155, 156 *, 158, 170, 195 *, 323, 331, 333, 769 |  |
| [Merseyrail](https://en.wikipedia.org/wiki/Merseyrail) | ME | Northern and Wirral lines | 777 |  |
| [Transport for Wales](https://en.wikipedia.org/wiki/Transport_for_Wales_Rail) | AW | All of Wales; the Marches; South Wales Metro; Wrexham to Bidston | 150, 153, 158, 197, 230, 231, 756, 398, 67 with Mark 4 | 398: see section 9 |
| [ScotRail](https://en.wikipedia.org/wiki/ScotRail) | SR | All of Scotland | 43 with Mark 3, 153, 156, 158, 170, 318, 320, 334, 380, 385 |  |
| [Caledonian Sleeper](https://en.wikipedia.org/wiki/Caledonian_Sleeper) | CS | Euston to Glasgow, Edinburgh, Aberdeen, Inverness, Fort William | 92, 73/9, 67, Mark 5 | The source does not agree with itself about the 67 |
| [Eurostar](https://en.wikipedia.org/wiki/Eurostar) | ES | St Pancras to Paris, Brussels, Amsterdam | 374 *, 373 * | The number of 373 in use is not known (8 or 11) |
| [Grand Central](https://en.wikipedia.org/wiki/Grand_Central_(train_operating_company)) | GC | King's Cross to Sunderland and Bradford | 180, 221 |  |
| [Hull Trains](https://en.wikipedia.org/wiki/Hull_Trains) | HT | King's Cross to Hull and Beverley | 802 |  |
| [Lumo](https://en.wikipedia.org/wiki/Lumo_(train_operating_company)) | LD | King's Cross to Edinburgh and Glasgow; Euston to Stirling | 803, 222 |  |

The table has 29 rows for 25 operators, because two operators have more than one brand. [Source for the list of operators](https://en.wikipedia.org/wiki/List_of_companies_operating_trains_in_the_United_Kingdom).

## 4. Metros and trams

| System | Lines | Trains in service | Not verified |
|---|---|---|---|
| [London Underground](https://en.wikipedia.org/wiki/London_Underground_rolling_stock) | Eleven lines | 1972 *, 1973, 1992, 1995, 1996, 2009, S7, S8 | The table in the source is from 2024. The new Piccadilly trains come in 2027 |
| [DLR](https://en.wikipedia.org/wiki/Docklands_Light_Railway_rolling_stock) | Bank, Tower Gateway and Stratford to Lewisham, Beckton, Woolwich | B90, B92, B2K, B07, B23 * | B23 came back on 7 September 2026, one train at first |
| London Trams | Wimbledon, Croydon, New Addington | CR4000 *, Variobahn * | From the drawing notes in this project; not checked again |
| [Manchester Metrolink](https://en.wikipedia.org/wiki/Manchester_Metrolink) | Eight lines | M5000 |  |
| [Sheffield Supertram](https://en.wikipedia.org/wiki/South_Yorkshire_Supertram) | Blue, Purple, Yellow, Tram-Train | Siemens-Duewag, 399 | Part of the Blue route is closed |
| [West Midlands Metro](https://en.wikipedia.org/wiki/West_Midlands_Metro) | Wolverhampton to Birmingham Edgbaston | Urbos 3 | Dudley opens in 2027 |
| [Nottingham Express Transit](https://en.wikipedia.org/wiki/Nottingham_Express_Transit) | Lines 1 and 2 | Incentro, Citadis |  |
| [Blackpool Tramway](https://en.wikipedia.org/wiki/Blackpool_Tramway) | Starr Gate to Fleetwood; North Station | Flexity 2 | No regular old trams in 2026 |
| [Edinburgh Trams](https://en.wikipedia.org/wiki/Edinburgh_Trams) | Airport to Newhaven | Urbos 3 |  |
| [Tyne and Wear Metro](https://en.wikipedia.org/wiki/Tyne_and_Wear_Metro) | Green and Yellow lines | 555 | The old trains stopped on 26 June 2026 |
| [Glasgow Subway](https://en.wikipedia.org/wiki/Glasgow_Subway_rolling_stock) | One circle | Stadler trains |  |

## 5. Northern Ireland (separate)

[NI Railways](https://en.wikipedia.org/wiki/NI_Railways) has lines to Bangor, Larne, Derry~Londonderry, Portrush and Newry, and the Enterprise to Dublin. The trains are Class 3000, Class 4000, and 201 Class engines with De Dietrich coaches.
The times are not in the National Rail boards. We did not look for a free source of times.

## 6. Recent changes that matter

- **Do not draw (withdrawn):** Class 455 (last ran 20 March 2026), Great Western "Castle" High Speed Train (13 December 2025), Avanti Class 221 (December 2024), West Midlands Class 323 (September 2024), Merseyrail 507 and 508, the old Tyne and Wear trains, the old Glasgow trains.
- **New in service:** Class 810 (December 2025), Class 175 at Great Western (December 2025), Class 68 with Mark 5A at Chiltern (January 2026), Lumo Class 222 (May 2026), DLR B23 again (September 2026).
- **Wait, do not draw yet:**

| Train | Why |
|---|---|
| Piccadilly line 2024 Stock | [First passengers in 2027](https://www.ianvisits.co.uk/articles/no-new-piccadilly-line-trains-for-christmas-as-launch-slips-into-2027-95037/) |
| South Western Class 458 | [It will be withdrawn](https://en.wikipedia.org/wiki/British_Rail_Class_458) when more Class 701 trains arrive |
| Chiltern Class 196, Oxford to Milton Keynes | [The service has not started](https://chilternrailways.co.uk/node/143401) |
| Northern Class 350 | [Planned for early 2028](https://railway-news.com/northern-to-introduce-refurbished-class-350-trains-in-2028/) |
| ScotRail Class 222 | [Planned for late 2027](https://en.wikipedia.org/wiki/ScotRail) |
| Grand Central Class 820, LNER Class 897 | Planned for 2028 |

- **New national colours.** Great British Railways has a red, white and blue livery. The first trains are a [Class 387](https://en.wikipedia.org/wiki/British_Rail_Class_387) and four trains in [East Anglia and Essex](https://www.networkrailmediacentre.co.uk/news/first-great-british-railways-trains-for-anglia-unveiled-as-integrated-railway-delivers-early-benefits) (two Class 357, two Class 720). The change is gradual. The colours of most state operators will thus become old. Keep colours separate from shapes.

## 7. Drawings that are necessary

The column "Base" shows the drawing to start from.

### Batch 1: Suburban lines of south and east London, Kent, Sussex (10: 3 new shapes, 7 versions)

| Train | Operator | Type | Base | Note |
|---|---|---|---|---|
| Class 395 Javelin | Southeastern | New shape |  | High Speed 1 |
| Class 707 City Beam | Southeastern | Version | 700 | Now it shows the 465 picture |
| Class 377 | Southeastern | Version | 377 | Southeastern colours |
| Class 171 Turbostar | Southern | New shape |  | Diesel. First of the Turbostar family |
| Class 387 | Southern | Version | 377 | Almost the same shape as the 377 |
| Class 387 | Gatwick Express | Version | 377 | Red |
| Class 387 | Great Northern | Version | 377 |  |
| Class 379 | Great Northern | Version | 377 |  |
| Class 717 | Great Northern | Version | 700 | It has a door in the front |
| Class 710 Aventra | London Overground | New shape |  | First of the Aventra family. All lines but Windrush |

### Batch 2: Other London main line stations (17: 6 new shapes, 11 versions)

| Train | Operator | Type | Base | Note |
|---|---|---|---|---|
| Class 444 Desiro | South Western Railway | New shape |  | First of the Desiro UK family |
| Class 450 Desiro | South Western Railway | Version | 444 |  |
| Class 158 and 159 | South Western Railway | New shape |  | First of the 158 family |
| Class 484 | Island Line | New shape |  | Old Underground train. First of the D-Train family |
| Class 357 Electrostar | c2c | Version | 376 | No door in the front |
| Class 720 Aventra | c2c | Version | 710 |  |
| Class 720 Aventra | Greater Anglia | Version | 710 |  |
| Class 745 FLIRT | Greater Anglia | New shape |  | First of the FLIRT family |
| Class 755 FLIRT | Greater Anglia | Version | 745 | It has a short engine car |
| Class 165 | Chiltern | New shape |  | First of the Networker Turbo family |
| Class 168 Clubman | Chiltern | Version | 171 |  |
| Class 68 and Mark 5A coaches | Chiltern | New shape |  | In use since January 2026 |
| Class 165 and 166 | Great Western Railway | Version | 165 |  |
| Class 387 | Great Western Railway | Version | 377 |  |
| Class 387 | Heathrow Express | Version | 377 |  |
| Class 350 Desiro | London Northwestern Railway | Version | 444 |  |
| Class 730 Aventra | London Northwestern Railway | Version | 710 |  |

### Batch 3: London Underground and DLR (9: 7 new shapes, 2 versions)

| Train | Operator | Type | Base | Note |
|---|---|---|---|---|
| 1973 Stock | Piccadilly line | New shape |  | Draw it soon: new trains replace it from 2027 |
| 1992 Stock | Central line | New shape |  |  |
| 1992 Stock | Waterloo and City line | Version | 1992 Stock | Different front colours |
| 1995 Stock | Northern line | New shape |  |  |
| 1996 Stock | Jubilee line | Version | 1995 Stock |  |
| 2009 Stock | Victoria line | New shape |  |  |
| S Stock | Metropolitan, Circle, District, Hammersmith and City lines | New shape |  | One picture for S7 and S8 |
| B92 Stock | DLR | New shape |  | One picture for B90, B92 and B2K. New trains replace them |
| B07 Stock | DLR | New shape |  |  |

### Batch 4: Fast trains and sleepers (18: 9 new shapes, 9 versions)

| Train | Operator | Type | Base | Note |
|---|---|---|---|---|
| Class 91 and Mark 4 coaches | LNER | New shape |  | InterCity 225. Eight sets |
| Class 807 Evero | Avanti West Coast | Version | 805 |  |
| Class 222 Meridian | East Midlands Railway | New shape |  | It leaves soon |
| Class 222 | Lumo | Version | 222 | London Euston to Stirling |
| Class 803 | Lumo | Version | 800 |  |
| Class 802 | Hull Trains | Version | 800 |  |
| Class 802 | TransPennine Express | Version | 800 |  |
| Class 810 Aurora | East Midlands Railway | New shape |  | In service since December 2025 |
| Class 360 Desiro | East Midlands Railway | New shape |  | First of the flat-front Desiro family |
| Class 185 Desiro | TransPennine Express | Version | 360 |  |
| Class 397 Civity | TransPennine Express | Version | 195 | The front is different; check photos |
| Class 220 and 221 Voyager | CrossCountry | New shape |  |  |
| Class 221 | Grand Central | Version | 220 |  |
| Class 180 Adelante | Grand Central | New shape |  |  |
| Class 170 Turbostar | CrossCountry | Version | 171 |  |
| Class 92 and Mark 5 coaches | Caledonian Sleeper | New shape |  | London to Scotland |
| Class 73/9 | Caledonian Sleeper | New shape |  | Highland lines |
| Class 57 and Mark 3 coaches | Night Riviera (Great Western Railway) | New shape |  | London to Penzance |

### Batch 5: Midlands, Wales and the West (21: 7 new shapes, 14 versions)

| Train | Operator | Type | Base | Note |
|---|---|---|---|---|
| Class 158 | East Midlands Railway | Version | 158 |  |
| Class 170 Turbostar | East Midlands Railway | Version | 171 |  |
| Class 172 with front door | West Midlands Railway | Version | 378 |  |
| Class 172 without front door | West Midlands Railway | Version | 171 |  |
| Class 196 Civity | West Midlands Railway | New shape |  | Civity with a front door |
| Class 730 Aventra | West Midlands Railway | Version | 710 |  |
| Class 139 People Mover | West Midlands Railway | New shape |  | Stourbridge. Very small |
| Class 150 Sprinter | Great Western Railway | New shape |  | First of the 150 family |
| Class 150 Sprinter | London Northwestern Railway | Version | 150 | Marston Vale line |
| Class 150 Sprinter | Transport for Wales | Version | 150 |  |
| Class 158 | Great Western Railway | Version | 158 |  |
| Class 158 | Transport for Wales | Version | 158 |  |
| Class 175 Coradia | Great Western Railway | New shape |  | Devon and Cornwall |
| Class 230 D-Train | Transport for Wales | Version | 484 | Wrexham to Bidston |
| Class 230 battery train | Great Western Railway | Version | 484 | Greenford line, Saturdays |
| Class 153 Super Sprinter | Transport for Wales | New shape |  | One car. Heart of Wales line |
| Class 197 Civity | Transport for Wales | Version | 196 |  |
| Class 231 FLIRT | Transport for Wales | Version | 745 |  |
| Class 756 FLIRT | Transport for Wales | Version | 745 | It has a pantograph |
| Class 398 tram-train | Transport for Wales | New shape |  | Stopped in autumn 2026; return not verified |
| Class 67 and Mark 4 coaches | Transport for Wales | New shape |  |  |

### Batch 6: North of England and Scotland (19: 10 new shapes, 9 versions)

| Train | Operator | Type | Base | Note |
|---|---|---|---|---|
| Class 150 Sprinter | Northern | Version | 150 |  |
| Class 155 Super Sprinter | Northern | Version | 153 | Two cars |
| Class 158 | Northern | Version | 158 |  |
| Class 170 Turbostar | Northern | Version | 171 |  |
| Class 323 | Northern | New shape |  | Other trains replace it from 2028 |
| Class 331 Civity | Northern | Version | 195 | It has a pantograph |
| Class 333 | Northern | New shape |  |  |
| Class 769 Flex | Northern | New shape |  |  |
| Class 777 | Merseyrail | New shape |  |  |
| Class 43 High Speed Train | ScotRail | New shape |  | It leaves from late 2027. Draw it first in this batch |
| Class 153 | ScotRail | Version | 153 |  |
| Class 156 | ScotRail | Version | 156 |  |
| Class 158 | ScotRail | Version | 158 |  |
| Class 170 Turbostar | ScotRail | Version | 171 |  |
| Class 318 | ScotRail | New shape |  |  |
| Class 320 | ScotRail | New shape |  |  |
| Class 334 Juniper | ScotRail | New shape |  |  |
| Class 380 Desiro | ScotRail | New shape |  |  |
| Class 385 | ScotRail | New shape |  |  |

### Batch 7: Trams and light metros outside London (10: 8 new shapes, 2 versions)

| Train | Operator | Type | Base | Note |
|---|---|---|---|---|
| M5000 tram | Manchester Metrolink | New shape |  |  |
| Siemens-Duewag tram | Sheffield Supertram | New shape |  |  |
| Class 399 tram-train | Sheffield Supertram | Version | 398 | If 398 is not drawn, this is the new shape |
| Urbos 3 tram | West Midlands Metro | New shape |  |  |
| Urbos 3 tram | Edinburgh Trams | Version | Urbos 3 | Longer |
| Incentro tram | Nottingham Express Transit | New shape |  |  |
| Citadis tram | Nottingham Express Transit | New shape |  |  |
| Flexity 2 tram | Blackpool Tramway | New shape |  |  |
| Class 555 | Tyne and Wear Metro | New shape |  |  |
| Stadler train | Glasgow Subway | New shape |  |  |

### Total for Great Britain

| Batch | Drawings | New shapes | Versions |
|---|---|---|---|
| 1 | 10 | 3 | 7 |
| 2 | 17 | 6 | 11 |
| 3 | 9 | 7 | 2 |
| 4 | 18 | 9 | 9 |
| 5 | 21 | 7 | 14 |
| 6 | 19 | 10 | 9 |
| 7 | 10 | 8 | 2 |
| **Total** | **104** | **50** | **54** |

### Families that give the most versions

| Family | Versions in the plan |
|---|---|
| Electrostar | 8 |
| Turbostar | 6 |
| Aventra | 4 |
| Class 158 | 5 |
| Class 150 | 3 |
| Hitachi (800) | 4 |
| FLIRT | 3 |
| Desiro | 3 |
| Class 700 | 2 |
| Civity | 3 |

### No new drawing, but a name and facts

466, LNER 800, Great Western 802, CrossCountry 221, South Western 159, Great Western 166, S7 and S8, DLR B90 and B2K. The 466 already uses the picture of the 465.

### Batch 8: Northern Ireland (3, separate decision)

Class 3000 (new shape), Class 4000 (version of the 3000), Enterprise (new shape).

### Batch 9: steam railways and special trains (optional, 12 proposed)

The [full list](https://en.wikipedia.org/wiki/List_of_British_heritage_and_private_railways) has too many railways to draw all of them. This is a first selection from general knowledge. Before you draw an engine, check that it runs in 2027.

1. Ffestiniog and Welsh Highland Railways: double engine
2. Talyllyn Railway
3. Snowdon Mountain Railway
4. Vale of Rheidol Railway
5. Severn Valley Railway
6. North Yorkshire Moors Railway
7. West Somerset Railway
8. Great Central Railway
9. Keighley and Worth Valley Railway
10. Romney, Hythe and Dymchurch Railway
11. Swanage Railway
12. Great Orme Tramway

Also possible: the Royal Scotsman (its [engines change in 2027](https://en.wikipedia.org/wiki/Belmond_Royal_Scotsman)) and the old Blackpool trams ([none in 2026](https://www.britishtramsonline.co.uk/news/?p=64392)).

## 8. Order of work

### Batch 0: code, before new pictures

1. **Use the five drawings that the app does not use now.** This gives the correct train for the Elizabeth line, the South Western suburban lines and the fast Great Western trains.
2. **New key:** operator and class together, for example `SR-158`. If there is no such drawing, use the same class with a different operator. Then use a similar class.
3. **No Class 378 as the last choice.** For an operator with no drawing, use a neutral train with no operator colours, and show no class name.
4. **One data file for each train type:** folder, operator, class, base shape, colours, large station, date of the last check, and "from" and "until" dates. Today this data is in five places.
5. **Facts for each class,** with extra facts for one operator if necessary. Old test rule: a fact must be for the real class only. Keep this rule.
6. **Colours as parameters** of the drawing function. Then a new livery is a small change.
7. **Class rules in a data file,** not in code (section 9).

### Then the batches

Do Batches 1 to 7 in that order. In each batch, make the new shapes first and the versions after them. Then do 8 and 9 if the user wants them.

Work in small groups of 4 to 6 trains. Release after each group. The user can then see progress and correct the style early.

**Exceptions to the order.** These old trains can leave in the next years: 1973 Stock, East Midlands 222, ScotRail High Speed Train, DLR B92, LNER Class 91 (no date found for the 91). Draw them first in their batches. If the user does not want trains that leave, remove them from the plan.

## 9. How the app can select the correct class in the full country

### 9.1 Sources of times

| Source | Where | Gives the class? | Status |
|---|---|---|---|
| TfL journey planner | London only | No | In use |
| National Rail Live Departure Board (Rail Data Marketplace) | All main line stations in Great Britain | No. It gives operator, destination and sometimes the number of coaches | Key requested |
| "NWR Passenger Train Allocation and Consist" (Rail Data Marketplace) | Many main line operators | It gives planned unit numbers. The first three digits are normally the class | Not tested |
| TfL live arrivals | Underground, DLR, trams | The line gives the type on the Underground. DLR has mixed types | Trams in use; the others need code |
| Local systems (Manchester, Newcastle and others) | One city each | The system gives the type, except Sheffield and Nottingham | No source checked |

The Live Departure Board key makes times possible for the full country. It does not solve the class.

### 9.2 The allocation feed

This feed is the best way to get the real class. It is [published with an open licence](https://groups.google.com/g/openraildata-talk/c/JfLMAm_PyzQ), but:

- It is a stream (Kafka) and not a page that we can ask. The app must stay connected, keep the data on disk, and use one more Python package.
- It is the plan. The real train can be different. Some operators can be missing, for example London Overground.
- Its key has the [train number, the timetable number and an hour](https://groups.google.com/g/openraildata-talk/c/mbvDNU7zbRs). The simple departure board possibly does not give these numbers. We must find a way to connect the two: the start station and time, or the staff version of the board.
- We could not open the product page. The licence text and the list of operators are not verified.

**Recommendation:** make the rules first (9.3). They operate with no feed. Test the feed in a separate task after the departure key arrives.

### 9.3 Rules

Give each rule: operator, optional station group, optional destination group, optional number of coaches, result, and confidence. Use the first rule that agrees.

- **Easy: one type for each operator or line.** Thameslink, Elizabeth line, Hull Trains, Merseyrail, Heathrow Express, Gatwick Express, most Underground lines, most tram systems.
- **Medium: destination or number of coaches is necessary.** South Western, Greater Anglia, Avanti, LNER, Lumo, West Midlands, CrossCountry, Southeastern, TransPennine, Caledonian Sleeper.
- **Difficult: mixed trains on the same line.** Northern, ScotRail, Transport for Wales, Great Western local lines, East Midlands main line, c2c, Mildmay and Lioness lines, DLR.

For difficult lines, the rule gives a list of possible types. The app selects one and keeps it for that train. It shows the operator name and **not** a class name. It then shows no false fact. Show a class name only if the confidence is high.

Make the rules together with the pictures of the same batch. Check each rule with 10 real trains for that operator.

### 9.4 Other necessary changes

- Add the missing operators to the operator list of the TfL planner (`tfl_rail.py`), or use codes only.
- Station search has 2,610 main line stations. It has no Underground, DLR or tram stops outside London Trams. Batches 3 and 7 need new stop lists.
- "Direction" for the list is an estimate based on central London. This is not useful in Wales or Scotland. Use the destination there.
- The night picture selects from all drawings. With more than 100 drawings, a train that is local to the user becomes rare. Select one of the three from the local operators.

**Until there is a source of times,** pictures of trams and the Underground can show only in the night picture and as "a train of the day".

## 10. Facts

- 50 new shapes and about 9 classes with no new drawing need facts. Versions of a different class (for example 387, 379, 717) also need their own facts.
- Make 8 facts for each class as a minimum. The existing trains have 10 to 12.
- Rules that exist stay the same: short sentences, a maximum of about 75 characters, read the source first, add its address.
- Do not write facts that become old quickly, for example "the newest train". Do not copy sentences from the source.
- Read a second source for speed, build years and place of manufacture. Until now most facts have one source only.

## 11. Check of each picture

1. Collect two or more photos of the correct operator livery. Look at them only. Do not copy a photo or a drawing into the project. Do not draw logos.
2. Compare: shape of the front, number and position of doors, window line, colours, pantograph or not, length of the first car.
3. Run the scripts. Look at the portrait, landscape, small and six-colour pictures.
4. Check the contrast of the background and the train on the six colours. Use the table in `art/README.md`. Do not go below 2.7, the lowest value now.
5. Put the new train next to its family. A person must see the difference between two operators at a distance of 2 metres.
6. A second person or agent, that did not draw the train, compares it with the photos.
7. Run all tests. Show the group to the user on one sheet before the release.
8. Print one train of each new background colour on the real frame.

## 12. Size and memory

We measured the project on 27 December 2026.

| Item | Now | With 133 drawings (estimate) |
|---|---|---|
| Art text files in the app image | About 1.7 MB for 29 drawings, 60 kB each | About 8.0 MB |
| Drawings in memory | 0.3 MB of text for 18 usable drawings | About 2 to 3 MB |
| Time to load the drawings | 0.008 s | Less than 0.1 s |
| Picture files (PNG) in the repository | About 330 kB for each drawing | About 44 MB |
| Folder `.git` | 30 MB | Grows each time that we make all the pictures again |
| All tests | 252 tests, 55 s | Longer: some tests run for each drawing |

- **The app is not the limit.** The PNG files are not in the app image (`.dockerignore`). Home Assistant gets only the text files. The memory change is small.
- **The repository is the limit.** Before Batch 1, stop saving the large PNG files in git. Keep only the six-colour picture or one sheet for each batch. The scripts can make the others again.
- Make only the changed trains, not all the trains.
- The poster has 29 trains on one page. For more than 100 trains, make one poster for each region.
- The allocation feed would use more memory and disk. Measure this in its test.
- The memory of the full app while it makes a picture was not measured on the Home Assistant computer.

## 13. What is not verified

- **Sources.** Most fleet data is from Wikipedia, read through a reading tool that gives a summary. A few points were checked with news pages. No operator fleet list was read, except a [plan of Transport for Wales of July 2026](https://tfw.wales/sites/default/files/2026-07/TfW-Fleet-Specification-V3_ENG.pdf). Check each train again when you draw it.
- **Transport for Wales Class 398:** it started in June 2026. It was [out of service in October 2026](https://www.railjournal.com/fleet/software-problem-halts-south-wales-metro-tram-train-fleet/) because of a software problem. We did not find a return date.
- **East Midlands Class 222:** in use in 2026 while the Class 810 arrives. The date of the last train is not known.
- **Greenford battery train:** the source says Saturdays only.
- **Caledonian Sleeper:** it is not clear if the Class 67 still pulls trains.
- **Live data:** no live departure answer was seen. The use of the number of coaches for the class is thus not tested.
- **Small railways** that are not in this plan: airport shuttles, cliff lifts, miniature railways and most steam railways.

## 14. Decisions for the user

1. **Colours:** operator colours of today (recommended), or the new national colours when they exist?
2. **Old trains that can leave soon:** draw them (recommended, there are 5), or not?
3. **How much:** Great Britain only (recommended first), or also Northern Ireland (3) and steam railways (12)?
4. **Large PNG files:** can we stop saving them in git (recommended)?
