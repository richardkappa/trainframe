# Special and steam trains in 2027

Checked on 28 December 2026, on the page of each operator. `trainframe/data/specials.json` has the dated trains. The app uses the stations in your settings to find which ones are near you.
Dates, routes and locomotives can change. Look at the source page before you go.
"Not named" means that the page does not give the locomotive.

## 1. Steam trains from London Victoria

The British Pullman leaves at about 10:55 and comes back at about 16:10 [38]. The page with the exact times does not have these dates yet, so the app says "check time".
The diary of Clan Line [1], read again on 28 December, has all nine dates. It says that Clan Line is the planned engine, but it can change. All the dates agree with the calendar of an agent [2][3].

| Date | Train | Locomotive | Route |
|---|---|---|---|
| Fri 12 February | British Pullman, The Golden Age of Travel by Steam | Clan Line, if available | Victoria to Dover and back [1][2] |
| Fri 19 March | same | Clan Line, if available | same [1] |
| Fri 2 April | same | Clan Line, if available | same [1][3] |
| Wed 7 April | same | Clan Line, if available | same [1][3] |
| Wed 14 April | The Sussex Belle | Steam, not named. Diesel from Eastbourne to Hastings | Victoria 10:50, East Croydon, Lewes, Eastbourne, Hastings. Return by Tunbridge Wells, Sevenoaks and Swanley, Victoria 18:40 [4] |
| Sat 8 May | British Pullman, The Golden Age of Travel by Steam | Clan Line, if available | Victoria to Dover and back [1] |
| Thu 30 September | same | Clan Line, if available | same [1] |
| Fri 22 October | same | Clan Line, if available | same [1] |
| Sat 6 November | same | Clan Line, if available | same [1] |
| Sat 13 November | same | Clan Line, if available | same [1] |

- **Kent to Chester, Wed 28 April:** Tonbridge 06:45, Sevenoaks 07:00, Orpington 07:15, Bromley South 07:30, Kensington Olympia 08:15. A steam engine pulls it only from West London to Chester [6].
- **British Pullman, 31 December 2026:** one train. It leaves Victoria on New Year's Eve and comes back on 1 January. The times are not published [39]. No train leaves on New Year's Day.

### Routes

`LINES` in `trainframe/data/heritage.py` has the stations. The routes of 2027 can be different.

- **Victoria to Dover:** from logs of 11 May, 8 August, 24 October and 7 November 2024 [5]. Three of the four trains went out by Denmark Hill, Catford, Bromley South and Chatham, and came back by Folkestone, Tonbridge, Orpington, Beckenham Junction and Herne Hill. In May the train went out by Herne Hill, and came back by Redhill, East Croydon and Tulse Hill.
- **Sussex Belle:** the page gives the main places [4]. Logs of 19 November 2025 and 15 April 2026 [40] give the London part: out by Herne Hill, Crystal Palace and East Croydon; back by Bromley South, Catford and Denmark Hill.
- **White Rose:** by Peterborough, Spalding, Sleaford, Lincoln and Doncaster [7], not by Grantham.
- **Swanage Belle, Dorset Coast Express:** by Barnes, Feltham, Staines and Woking [8][10]. The stations between them are from the 2025 plan of the same train [41].

## 2. Steam trains from other London stations and lines

| Date | Train | Start | Goes to | Source |
|---|---|---|---|---|
| Sat 13 February | The Valentines White Rose | King's Cross 07:15 | York | [7] |
| Wed 19 May | The Swanage Belle | Victoria 08:45, Staines, Woking | Swanage | [8] |
| Sat 22 May | The Atlantic Coast Express | Waterloo 07:15, Woking | Exeter, back by Bristol | [42] |
| Thu 17 June, Thu 19 August | The Spirit of Summer Lunch | Paddington 10:15 | Oxford and the Chiltern Hills, back at 14:30 | [9] |
| Thu 17 June, Thu 19 August | The Sunset Steam Express | Paddington 18:15 | The Chiltern Hills, back at 22:00 | [9] |
| Sat 19 June, Sat 14 August, Sat 18 September | The West Somerset Steam Express | Paddington 07:15, Slough, Reading | Minehead | [43] |
| Sat 17 July | The White Rose | King's Cross 07:15 | York. Steam back only to Peterborough | [44] |
| Wed 21 July, Wed 22 September | The Dorset Coast Express | Victoria 08:45, Staines, Woking | Weymouth, back to Waterloo 22:40 | [10] |
| Wed 15 September | The Swanage Belle | Victoria 08:45, Staines, Woking | Swanage | [45] |

| Fri 9 July | The End of Southern Steam | Victoria 08:45, Woking, Basingstoke | Yeovil and Weymouth, back to Waterloo 22:10. Engine: **Clan Line** | [58] |
| Tue 21 September | Northumberland Coast and Castles (4 days) | King's Cross 08:30 | Morpeth | [9] |

The other locomotives are not named.

These trains start in London with a blue Class 86 electric engine. Steam starts far from London, so their `kind` is `other`:

- Weardale Explorer, 10 April: King's Cross 06:08, steam from York [46].
- The Cumbrian Coast Express, 3 April and 3 July: Euston 06:45, steam from Carnforth [47].
- The Cumbrian Mountain Express, 6 and 27 February, 20 March, 15 May, 12 June, 7 August, 11 September and 9 October: Euston 06:35, Watford Junction 07:05, steam from Carnforth to Carlisle [58].
- The Whitby Flyer, 13 March: King's Cross 06:00, steam from York [58].

The Yorkshire Coast Explorer, 31 July, starts at King's Cross at 06:00 with an electric engine. The page does not give its class [58].

### Trains near London

| Date | Train | Start | Goes to | Source |
|---|---|---|---|---|
| Wed 21 April | East Anglia to Bath | Bury St Edmunds 07:00, Stratford 08:40 | Bath. Steam from West London | [9] |
| Sat 1 May | English Riviera Express | High Wycombe 05:40, Oxford | Kingswear | [59] |
| Wed 12 May | Shoeburyness to Portsmouth | Shoeburyness 07:30, Stratford 09:15 | Portsmouth. Steam from West London | [9] |
| Sat 15 May | English Riviera Express | Northampton 05:20, Watford Junction 06:30, Slough 07:30 | Kingswear | [59] |
| Wed 26 May | Surrey and West Sussex to Bath | Epsom 07:30, Dorking, Horsham | Bath. Steam all the way | [9] |
| Wed 30 June | The Great Western | Milton Keynes 05:35, Watford Junction 06:25, Slough 07:30 | Plymouth, with two Great Western engines | [59] |
| Sat 24 July | English Riviera Express | Woking 06:55, Guildford | Kingswear | [59] |
| Sat 7 August | English Riviera Express | Bedford 05:30, St Albans 06:15, Slough 07:30 | Kingswear | [59] |
| Sat 28 August | English Riviera Express | Three Bridges 06:15, Haywards Heath, Hove | Kingswear | [59] |

The pages of Saphos Trains [59] say "steam hauled", but not where the steam engine starts. It is possibly not at the first station.

Not in `specials.json`: the Steam Dreams trains to Paignton and Kingswear (Victoria, 19 June, and Paddington, 10 July) have steam only from Taunton [9].

## 3. Steam railways: opening days and visits

| Date | Railway | What | Source |
|---|---|---|---|
| 31 December 2026, 1 and 2 January | Kent and East Sussex Railway, Tenterden | Steam into the New Year. On 2 January a diesel train does some of the trips | [12] |
| Sat 16 January | Spa Valley Railway, Tunbridge Wells | First trains of 2027. Steam timetable on Sun 17 and 24 January, and Sun 7 and 21 February | [13] |
| 9 to 11 April | Spa Valley Railway | Steam, Beer and Cider Festival | [13] |
| 22 May to 6 June | Bluebell Railway, Sussex | Flying Scotsman visit | [20] |
| 28 December 2026 to 3 January | Ravenglass and Eskdale Railway | Winter Warmer Trains | [15] |
| 13 to 21 February | Lakeside and Haverthwaite Railway | Trains run | [16] |
| 24 March to 31 October | Lakeside and Haverthwaite Railway | Trains run | [16] |
| Sat 14 August | The Cumbrian Coast Express | Main line trip, Crewe 08:00 to Ravenglass. Steam from Carnforth. Locomotive not named | [47] |
| 1 to 3 January | Bluebell Railway, Sussex | New Years Steam Up. Planned engines: Fenchurch, Beachy Head, 41313, Sir Archibald Sinclair | [48] |
| 28 to 30 December 2026 | Spa Valley Railway | The Polar Express. The page does not say which engine pulls it | [49] |
| 29 December 2026 to 2 January | Watercress Line | Steam Illuminations, a steam train with lights | [50] |
| Fri 1 and Sun 3 January | Chinnor and Princes Risborough Railway | Winter Warmers, with an American S160 steam engine | [51] |
| Sat 2 January | Didcot Railway Centre | Last day of engine 4144 before its repairs | [52] |

- The Bluebell Railway gives only the dates of the visit. A news site says that Flying Scotsman pulls public trains from 29 May to 2 June [14]. The railway does not confirm this yet, so this is not in `specials.json`.

### Added on 28 December, after a second search

| Date | Railway | What | Source |
|---|---|---|---|
| Wed 30 December 2026 | Romney, Hythe and Dymchurch Railway | Winter Warmer trains start. The page does not give the last day, or say "steam" | [60] |
| Thu 31 December 2026 | Bluebell Railway | Golden Arrow New Year's Eve dinner train | [61] |
| Fri 1 January | Didcot Railway Centre | Steam into the New Year. Steam days: 13, 14, 17, 20 and 21 February, 26 to 29 March, 3 April, 1 to 3, 30 and 31 May | [62] |
| 23, 30 and 31 January, 6, 13 and 14 February, 7 March, 26 to 29 March | Spa Valley Railway | Steam and old diesel trains | [13] |
| 13, 14, 17, 20 and 21 February, 12 and 13 June | Epping Ongar Railway, Essex | Steam and diesel trains | [63] |
| Sun 14 February | Bluebell Railway | Golden Arrow Valentine's lunch, 12:25 | [61] |
| 12 to 14 March | Bluebell Railway | Spring Steam Gala. Visitors: 13268 and 1054 | [61] |

- Didcot has more steam days from June to October: see its calendar [62].

## 4. One-off trains

| Date | Train | Where | Source |
|---|---|---|---|
| To 7 January | Flying Scotsman | On display at the National Railway Museum, York | [14] |
| 5 April to 29 October, each day | The Jacobite, morning train | Fort William to Mallaig | [17] |
| 3 May to 24 September, each day | The Jacobite, afternoon train | Fort William to Mallaig | [17] |
| 16 to 18 April | Tornado | Three day trips: York to Scarborough, Skipton to Carlisle, York to Newcastle | [18] |
| Sat 29 May | Tornado, The Whistling Ghost | Birmingham Snow Hill to Bishops Lydeard, for Minehead. It is in the list "2027 tours" | [18] |
| 10 to 18 July | Tornado | West Somerset Railway | [19] |
| 12 to 27 June | Flying Scotsman | Nene Valley Railway, Peterborough. It pulls trains on 12, 13, 19 and 20 June | [64][65] |
| 10 to 19 September | Flying Scotsman | East Somerset Railway. It pulls trains on 11, 12, 17, 18 and 19 September | [64][66] |
| 23 October to 11 November | Flying Scotsman | Peak Rail, Derbyshire | [64] |

### More main line trains from other cities

| Date | Train | Start | Goes to | Source |
|---|---|---|---|---|
| Sat 30 January | The Winter Cumbrian Mountain Express | Manchester Victoria 07:22 | Carlisle. Steam from the start | [58] |
| Sat 13 February | The Buxton Spa Express | Carnforth 08:50 | Buxton | [58] |
| Sat 13 February | The Valentine Belle, with **Clun Castle** | Birmingham New Street. The page gives different times | Leicester | [67] |
| Sat 6 March | The 1X83, with **Clun Castle** | Banbury | Chester | [67] |
| Sat 20 March | The Mayflower, with **Clun Castle** and Earl of Mount Edgcumbe | Birmingham Snow Hill, diesel to Bristol | Plymouth | [67] |
| Sat 3 April | The Stratford Flyer | Cleethorpes 07:15 | Stratford-upon-Avon | [58] |
| 10 April, 5 June | The Edinburgh Flyer | York 07:25 | Edinburgh | [58] |
| 24 April, 29 May, 5 and 12 June, 17 July | Northern Belle, Settle and Carlisle Steam Special | Liverpool (two times), Hull, Manchester, York | Carlisle. The page does not say where steam starts | [68] |
| Sat 1 May | The North Wales Coast Express | Birmingham New Street 08:39 | Llandudno | [67] |
| Sat 15 May | The Shap Mountaineer | Birmingham New Street 06:56 | Carlisle | [67] |
| 22 May, 3 July, 14 August, 11 September | English Riviera Express | Poole, Shrewsbury, Crewe, Wolverhampton | Kingswear | [59] |
| 30 May, 27 June, 25 July, 29 August, 26 September | The Royal Duchy | Bristol Temple Meads 08:50 | Par, Cornwall | [58] |
| 3 June, 15 September | The William Shakespeare Express | Paignton, Poole. Diesel first | Stratford-upon-Avon | [59] |
| 9 June, 7 July, 25 August | Settle and Carlisle Fellsman | Crewe | Carlisle. One of Royal Scot, Blue Peter and Britannia | [59] |
| 23 June, 11 August | Edinburgh Summer Explorer | York 06:30, Stafford 06:10 | Edinburgh. Steam from Carlisle | [59] |
| Sat 26 June | The Coast to Coast Express | Liverpool Lime Street 06:20 | Scarborough | [58] |
| Sat 10 July | The Cumbrian Mountain Express | Crewe 07:45. Steam from Carnforth | Carlisle | [58] |
| Sun 11 July | The North Wales Coast Express | Liverpool Lime Street 10:00 | Holyhead | [58] |
| 18 July, 8 and 22 August, 12 September | The Waverley | York 09:50 | Carlisle | [58] |
| Wed 8 September | The Great Western | Severn Tunnel Junction 05:50 | Plymouth | [59] |
| Sun 28 November | Forth Bridge Lunchtime Tour | Edinburgh 11:15 | Fife | [9] |

## 5. More steam railways, from the site of each operator

Each page was read again on 28 December 2026. An engine is in `specials.json` only if the page names it and we have its drawing. For the other trains, the app shows an engine of that railway. If there is no such drawing, it shows a Black Five.
The box then says which engine is in the picture. It does not say that this engine pulls the train.
All the railways, also those with no dated event, are in [heritage-lines.md](heritage-lines.md).

| Date | Railway | What | Source |
|---|---|---|---|
| 27 December 2026 to 3 January | Keighley and Worth Valley Railway | Mince Pie Specials, steam | [21] |
| 27 December 2026 to 3 January | Gloucestershire Warwickshire Steam Railway | Festive Steam Specials | [22] |
| 27 December 2026 to 1 January | Talyllyn Railway | Festive Steam | [23] |
| 27 December 2026 to 3 January | Great Central Railway | Steam trains each day. Engine to 31 December: 92134 | [24] |
| 27 December 2026 to 3 January | North Norfolk Railway | Mince Pie Specials, steam | [53] |
| 27 December 2026 to 3 January | North Yorkshire Moors Railway | Winter Steamer | [54] |
| 1 to 3 January | South Devon Railway | Winter Steam Gala | [55] |
| Fri 1 January | Peak Rail, Rowsley South | Steam trains at 11:00, 13:00 and 15:00 | [56] |
| 2 and 3 January | Severn Valley Railway | Winter Steam Gala. Hagley Hall and Black Five 45110 are in the list | [57] |
| 2 and 3 January | Swanage Railway | Winter Warm Up, steam and diesel | [25] |
| 23 and 24 January | Watercress Line | Last trips of engine 41312 before its repairs | [26] |
| 28 to 31 January | Great Central Railway | Winter Steam Gala | [27] |
| 13 to 15, and 19 to 21 February | Watercress Line | Magic of Locomotion | [28] |
| Sat 20 February | East Lancashire Railway | Lancashire and Yorkshire engines | [29] |
| 12 to 14 March | East Lancashire Railway | Spring Steam Gala. Visitor: Duke of Gloucester | [30] |
| 18 to 21 March | Keighley and Worth Valley Railway | Steam Gala. Visitors: 62005 and 80078. Bahamas is not in the list | [31] |
| Sat 20 March | Vale of Rheidol Railway | The main season starts. Short trips also run from 6 to 14 February | [32] |
| 2 to 4 April | Llangollen Railway | Branch Line Gala. Engines 7754 and 3802 | [33] |
| 30 April to 3 May | West Somerset Railway | Spring Steam Spectacular | [34] |
| Mon 3 May | Snowdon Mountain Railway | Steam trains start again | [35] |
| 29 to 31 May | Gloucestershire Warwickshire Steam Railway | Steam Gala | [36] |
| 23 to 26 September | North Yorkshire Moors Railway | Steam Gala | [37] |

More trains, added on 28 December after a second search:

| Date | Railway | What | Source |
|---|---|---|---|
| 27 December 2026 to 2 January | Llangollen Railway | Mince Pie Specials, steam | [69] |
| 27 December 2026 to 3 January | Bure Valley Railway, Aylsham | Mince Pie Special, steam | [70] |
| 27 December 2026 to 5 January | Strathspey Railway, Aviemore | Mince Pie Specials. Usually steam | [71] |
| 28 December 2026, 1 January | West Somerset Railway | Twixmas steam trains | [72] |
| 30 and 31 December 2026, 2 and 3 January | Bo'ness and Kinneil Railway | Black Bun Specials, steam | [73] |
| 31 December 2026, 1 January | Battlefield Line, Shackerstone | Mince Pie trains with the steam engine Fred | [74] |
| Thu 31 December 2026 | Great Central Railway | The Night Rider, 18:30, with 92134 and a diesel engine | [75] |
| Fri 1 January | Swindon and Cricklade Railway | New Year's Day steam train | [76] |
| Fri 1 January | Lincolnshire Wolds Railway, Ludborough | Steam Up with three engines | [77] |
| Fri 1 January | Middleton Railway, Leeds | Mince Pie Specials with Sir Berkeley, from 11:15 | [78] |
| Sat 2 January | Great Central Railway | Deltic Scotsman Farewell, with the diesel engine Tulyar | [79] |
| Sat 2 January | West Somerset Railway | One train with two engines and 14 coaches, Bishops Lydeard 11:30. The page does not name the engines. Few tickets | [80] |
| 2 and 3 January | East Somerset Railway, Cranmore | New Year Steaming Weekend | [81] |
| 9 and 10 January | Battlefield Line, Shackerstone | Steam engines Florence and Fred | [74] |
| Sun 10 January | Nene Valley Railway, Wansford | Winter Warmers with Pendennis Castle | [82] |
| 13 and 14 March | Severn Valley Railway | Branchline Weekend. Engines 45110, Bradley Manor, 1450 and 7714 | [83] |
| 11, 18 and 25 April, 2, 9 and 23 May, 19 and 26 September | Talyllyn Railway | Victorian Train, 11:00, with Talyllyn or Dolgoch | [84] |
| 9 to 11 July | Swanage Railway | End of Southern Steam Weekend | [85] |
| 9 and 10 October | Nene Valley Railway | Steam Gala | [86] |

Engines that the pages name for galas: Swanage 2 and 3 January: Eddystone, 31806 and T3 563 [25]. South Devon 1 to 3 January: 1369 and 2807 [55]. Great Central 28 to 31 January: visitors T3 563 and Canadian Pacific [27]. Llangollen April: 7754 and 3802, visitor 813 [33].

These pages have a date, but do not say clearly that the trains are steam. They are not in `specials.json`:
New Year's Day at the Romney, Hythe and Dymchurch Railway and at the Isle of Wight Steam Railway, and St David's Day (28 February) at the Talyllyn Railway.
The Severn Valley Railway also runs from 27 December to 1 January, but not on 29 December (read on 27 December).

## Not found

- No heritage Tube train dates for 2027.
- No 2027 dates yet: Dalesman, Scarborough Spa Express and Muncaster Express of West Coast Railways; UK Railtours; Railway Preservation Society of Ireland (about March); North Norfolk, Foxfield, Nottingham and Caledonian (Brechin) railways.
- Not in `specials.json`, because the page does not say clearly that the train is steam: New Year's Day at the Avon Valley and Chasewater railways, Shakespeare Express of Vintage Trains (25 April to 31 October, "heritage locomotive"), The Snowdonian of the Ffestiniog Railway (24 and 25 April), Hunslet Gala at Embsay (22 to 24 October).
- Not in `specials.json`, because they are diesel trains and we have no drawing: Western Tribute (27 February, Birmingham) and the diesel galas.
- The Lincolnshire Wolds Railway has many more steam days from 7 March: see its site.
- British Pullman trips without the word "steam" are not in this list. Trips on other dates can use a diesel or electric locomotive.

## Sources

1. https://www.clan-line.org.uk/diary/
2. https://www.luxury-trains.co.uk/belmond-british-pullman/calendar/february-2027.htm
3. https://www.luxury-trains.co.uk/belmond-british-pullman/calendar/april-2027.htm
4. https://www.railwaytouring.net/sb-14-04-27
5. https://sixbellsjunction.co.uk/20s/241107bp.htm (also 241024bp, 240808bp and 240511bp)
6. https://steamdreams.co.uk/journey/kent-to-chester/
7. https://www.railwaytouring.net/vwr-13-02-27
8. https://www.railwaytouring.net/sb-19-05-27
9. https://steamdreams.co.uk/journeys/
10. https://www.railwaytouring.net/dce-21-07-27
11. https://www.railwaytouring.net/uk-day-trips-2027
12. https://kesr.org.uk/steam-into-the-new-year/
13. https://spavalleyrailway.co.uk
14. https://raillynews.com/2026/12/flying-scotsman-to-run-on-four-historic-railways-in-2027/
15. https://ravenglass-railway.co.uk/events
16. https://www.lakesiderailway.co.uk/
17. https://westcoastrailways.co.uk/jacobite
18. https://a1steam.com/tornado/where-to-travel/railtour-dates
19. https://www.a1steam.com/tornado/where-to-travel/heritage-line-visits
20. https://www.bluebell-railway.com/special/flying-scotsman-2027/
21. https://kwvr.co.uk/events/mince-pie-specials/
22. https://gwsr.com/whats-on/festive-steam-specials/
23. https://www.talyllyn.co.uk/events/festive-steam-h8apsa6
24. https://www.gcrailway.co.uk/visit/events/20261227-betwixtmas-days/
25. https://www.swanagerailway.co.uk/events/view/winter-warm-up
26. https://watercressline.co.uk/special-days/ivatt-farewell-weekend/
27. https://www.gcrailway.co.uk/visit/events/
28. https://watercressline.co.uk/special-days/magic-of-locomotion
29. https://www.eastlancsrailway.org.uk/events-activities/lancashire-yorkshire-running-days/
30. https://www.eastlancsrailway.org.uk/events-activities/spring-steam-gala/
31. https://kwvr.co.uk/events/thesteamgala/
32. https://vor.wales/timetable-fares/
33. https://llangollen-railway.co.uk/branchline-gala/
34. https://www.west-somerset-railway.co.uk/events/
35. https://snowdonrailway.co.uk/news/spring-2027-on-snowdon/
36. https://gwsr.com/whats-on/whats-on-2027/
37. https://www.nymr.co.uk/tickets-experiences/whats-on/
38. https://www.belmond.com/en/trains/europe/uk/british-pullman/journeys/the-golden-age-of-travel-by-steam
39. https://www.belmond.com/en/trains/europe/uk/british-pullman/departure-information
40. https://sixbellsjunction.co.uk/20s/260415rt.htm (also 251119rt)
41. https://sixbellsjunction.co.uk/20s/250918rt.htm
42. https://www.railwaytouring.net/ace-22-05-27
43. https://www.railwaytouring.net/wsse-19-06-27 (also wsse-14-08-27 and wsse-18-09-27)
44. https://www.railwaytouring.net/wr-17-07-27
45. https://www.railwaytouring.net/sb-15-09-27
46. https://www.railwaytouring.net/we-10-04-27
47. https://www.railwaytouring.net/cce-03-04-27 (also cce-03-07-27 and cce-14-08-27)
48. https://www.bluebell-railway.com/special/new-years-steam-up-2027/
49. https://spavalleyrailway.co.uk/events/the-polar-express-train-ride/
50. https://watercressline.co.uk/special-days/steam-illuminations/
51. https://www.chinnorrailway.co.uk/product.php/525/winter-warmers-post-festive-treat
52. https://didcotrailwaycentre.org.uk/section.php/2/1/whats-on
53. https://nnrailway.co.uk/mince-pie-specials-2026/
54. https://www.nymr.co.uk/tickets-experiences/whats-on/winter-steamer/
55. https://www.southdevonrailway.co.uk/whats-on/
56. https://www.peakrail.co.uk/events/new-years-day-services/
57. https://svr.co.uk/specialevents/winter-steam-gala/
58. https://www.railwaytouring.net/uk-day-trips-2027 (each train has its own page: see `specials.json`)
59. https://saphostrains.com/trips-tours/ (each train has its own page)
60. https://www.rhdr.org.uk/
61. https://www.bluebell-railway.com/whats-on/ (each event has its own page)
62. https://didcotrailwaycentre.org.uk/calendar.php
63. https://www.eorailway.co.uk/events/
64. https://www.railwaymuseum.org.uk/flying-scotsman/events
65. https://nvr.org.uk/product.php/825/flying-scotsman-celebrating-50-years-of-the-nene-valley-railway
66. https://eastsomersetrailway.com/events/view/flying-scotsman-10th-19th-september
67. https://vintagetrains.co.uk/journeys/
68. https://northernbelle.co.uk/journeys/steam-journeys
69. https://llangollen-railway.co.uk/mince-pie-specials/
70. https://www.burevalleyrailway.co.uk/whats-on/
71. https://www.strathspeyrailway.co.uk/
72. https://www.west-somerset-railway.co.uk/twixmas-services/
73. https://www.bkrailway.co.uk/events
74. https://www.battlefieldline.co.uk/timetable
75. https://www.gcrailway.co.uk/visit/events/the-nightrider/
76. https://swindon-cricklade-railway.org/event/new-years-day-train-service/
77. https://lincolnshirewoldsrailway.co.uk/whats-on/2027-01-01-new-years-day-steam-running-day/
78. https://middletonrailway.org.uk/etn/mince-pie-specials/
79. https://www.gcrailway.co.uk/visit/events/deltic-scotsman-farewell/
80. https://www.west-somerset-railway.co.uk/double-headed-memorial-service/
81. https://eastsomersetrailway.com/events/view/new-year-steaming-weekend
82. https://nvr.org.uk/product.php/361/winter-warmers
83. https://svr.co.uk/events/branchline-weekend-d2ddmeh/
84. https://www.talyllyn.co.uk/events/victorian-train-day-1kexd05
85. https://www.swanagerailway.co.uk/events/view/the-end-of-steam-weekend-60-years-on
86. https://nvr.org.uk/product.php/708/steam-gala
