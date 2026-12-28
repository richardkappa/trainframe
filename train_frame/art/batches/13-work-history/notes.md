# Notes of batch 13-work-history: old and special work trains

Checked on 28 December 2026. Eight drawings: mail train, Mail Rail, steam breakdown crane, hand pump trolley, rotary snow plough, track-laying machine, tunnel cleaning train and Swiss fire and rescue train.

## They are never in a timetable

- No line in `trains.json` has `classes`, `operators` or `key`, and `rules.json` is empty. Thus the app cannot select them for a departure or as a stand-in. **Do not add a class number.**
- `"category": "work"` puts them in the type "Work trains". The Train Fact box and the night picture show them.
- They have no toy train. They all have `strip.svg` for the Train Fact box.
- `drawings.py` uses the shared parts of batches 10 and 12. Do not remove those batches.

## Drawings

The drawings are original and simplified. There are no logos and no names. Most lengths are estimates.

| Folder | From a photo or a source | Our choice, or not verified |
|---|---|---|
| `mail-train` | Red coach, small high windows, two yellow lines, net, arms with bags, post box | The order of these parts. The coach at the end comes first and has the tail lamp; the engine is not in the picture. The open door shows the work inside. The yellow of the post box. |
| `mail-rail` | Type of 1980: red box with grilles, hand wheel, yellow bumper, low red wagon, containers | **Two times too large**: the real train is very small. The length, and the bags and envelopes. |
| `steam-crane` | Arm with a bend on its own wagon, two small weight wagons, four axles, boiler at the rear | Red: other cranes of this sort are red, but the 45-ton crane in the photo is dark. The holes, the gears and the red van. The arm is shorter than the real one. |
| `pump-trolley` | Orange planks, black wheels with spokes, frame like a tower, beam | **One and a half times too large.** The people, the tool trolleys and the other colours. |
| `rotary-plough` | Number 1 of the White Pass railway: black body, red front, doors and windows, dark blades | We turn the wheel a little to us: from the side you cannot see it. The light blades, the snow that goes to the front and the black engine. |
| `track-layer` | All yellow, long low frame, cranes on the top, wagons with sleepers | A model of the work, not of the real machine: it is much shorter and simpler. The red parts, the cab and the order. |
| `tunnel-cleaner` | First car: old 1938 car, yellow, grey roof, large grilles. Five cars: the fan car is in the middle | The first two cars are too short. **No photo of the three middle cars was good enough**: their shape comes from a text. |
| `fire-train` | Red cab, silver tank, red pump box, red wagon with ribs and a white top | The place and the shape of the water cannon, and the doors. The tank wagon is often in the middle. |

Photos: https://commons.wikimedia.org (searches for "Travelling Post Office railway", "Mail Rail 1980 stock Postal Museum", "handcar railroad", "SBB XTmas LRZ"), https://bluebell-railway.co.uk/bluebell/wagon/rs1083.html (crane), https://www.encirclephotos.com/image/rotary-snowplow-1-in-skagway-alaska/ (snow plough), https://www.ontrackplant.com/otp/78802 (track machine), https://www.flickr.com/photos/36844288@N00/51217745997 (tunnel cleaner). The Commons photos were seen as small pictures only.

`station`: Paddington, Skagway, Derby and Olten are in the sources. Peterborough is near the Nene Valley Railway. Crewe, Swindon and Ealing are our choice.

## Limits of the facts

- The facts about how the machines work were read through a tool that gives a summary. "Rocky" (45-ton crane) and "Winston" (Wickham trolley, with a motor) are from TV Tropes only.
- The source pages were read. Most facts have one source. The pages of most comparisons were not read again: the values are those in `art/README.md`. The page of the ostrich was read.
- Mail train: the first article says "from 1830 to 1996" at the top, but its text and two other sources give 2004. Some facts there have "citation needed": we did not use them.
- Mail Rail: one infobox says 9 stations and the text says 8. We use 8. Four million letters and parcels a day is from a report of 2003.
- Crane: all the facts are for the 45-ton type of Ransomes & Rapier, except the first and the fifth fun fact (breakdown cranes in general).
- Pump trolley: 13,000 is a calculation in the source. The record may be broken now. We found no good source for the weight.
- Rotary plough: the first name is Elliott or Elliot. The 3 metres, the 400 turns and the 16 km/h are for the design of Orange Jull. The picture is of a different one.
- Track machine: 350 metres in an hour is the planned speed. 138 metres is from a text of 2004, before the machine was ready.
- Tunnel cleaner: the sources give 1976, 1977 and 1978. It was completed in 1977 and began work in 1978 (Wikipedia). It does not work now. The train of 2012 is not the one in the picture.
- Fire train: the numbers are for the type of 2018. The number of trains is 16 (2025) or 15 (2026). The sources give 45,000, 48,000 and 50,000 litres for different types.
- Things that everybody knows, such as the colour of a strawberry, have no source.
