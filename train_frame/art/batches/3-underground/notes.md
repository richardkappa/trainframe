# Notes of batch 3: London Underground and Docklands Light Railway

Checked on 27 December 2026. The shapes are in `art/shapes/tube.py` and `art/shapes/dlr.py`.

## Drawings

| Folder | Title | Train | Background | Why this colour | Contrast with the front |
|---|---|---|---|---|---|
| `piccadilly-1973` | Piccadilly | 1973 Stock | Cream, dark blue title | Title: dark blue of the line | 5.3 |
| `central-1992` | Central | 1992 Stock, Central line | White, red title | Title: red of the line | 5.7 |
| `waterloo-city-1992` | Bank | 1992 Stock, Waterloo and City line | Light blue | Nearest ink to the turquoise of the line | 2.9 |
| `northern-1995` | Northern | 1995 Stock | Ivory, black title | Title: black of the line | 5.5 |
| `jubilee-1996` | Jubilee | 1996 Stock | Grey | Silver of the line | 4.7 |
| `victoria-2009` | Victoria | 2009 Stock | Light blue | Light blue of the line | 2.9 |
| `s-stock` | Circle | S7 Stock and S8 Stock | Yellow | Yellow of the Circle line | 5.1 |
| `dlr-b92` | Beckton | B92, also B90 and B2K | White, blue title | Blue of the train | 13.7 |
| `dlr-b07` | Lewisham | B07 | Cream, blue title | Blue of the train | 12.8 |

- The two DLR drawings show the complete car of 28 metres. The second half is the first half, mirrored.
- The other drawings show the first car.

## Operator codes

These lines have no code on the departure board. The codes are the line names of the TfL data in capital letters:
`PICCADILLY`, `CENTRAL`, `WATERLOO-CITY`, `NORTHERN`, `JUBILEE`, `VICTORIA`, `METROPOLITAN`, `CIRCLE`, `DISTRICT`,
`HAMMERSMITH-CITY`. `BAKERLOO` and `DLR` are the codes of batch 0. Batch 0 had no rule for `BAKERLOO`; the rule is here.

- One type runs on each Underground line, so the class is sure. The rule for DLR has three possible types, so the app shows no class name.
- `usual` for DLR is still B23, from batch 0. The app uses it only if no rule agrees.

## Sources of the shapes and colours

We looked at these pages only. No photo or drawing is in the project.

- Sizes, positions of doors, windows and wheels, and photos: [Rolling Stock Information Sheets, 4th edition](https://foi.tfl.gov.uk/FOI-0237-2223/RS%20Info%20Sheets%204%20Edition.pdf), London Underground. The page for the S7 is a draft.
- B92 side and livery: [DLR train graphic standard, issue 5](https://content.tfl.gov.uk/dlr-train-graphics-standard-92-07-stock-issue-05.pdf), pages 50 and 52. It has the old red front. The black front is from photos.
- Photos of B07 and B92: [B07 page](https://topstastic.blogspot.com/2018/05/docklands-light-railway-b07-stock.html).
- Photos of the Tube trains: pages for the [1992](https://topstastic.blogspot.com/2016/05/lu-1992-tube-stock-central-line.html), [1995](https://topstastic.blogspot.com/2017/01/lu-1995-tube-stock.html), [1996](https://topstastic.blogspot.com/2017/02/lu-1996-tube-stock.html), [2009](https://topstastic.blogspot.com/2017/04/lu-2009-tube-stock.html) and [S Stock](https://topstastic.blogspot.com/2017/03/lu-s7s8-stock.html), and [this 1996 Stock page](https://www.squarewheels.org.uk/rly/stock/1996tubeStock/).
- Two photos of the 1973 Stock in Wikimedia Commons: Ickenham and Acton Town.
- Front of the 1992 Stock: most Central line trains have new red panels, and the Waterloo and City line trains do not ([source](https://en.wikipedia.org/wiki/London_Underground_1992_Stock)).

## What is not exact or not verified

- The cab of each Tube train is a little longer than the real one, so that its colours are clear. On the 1973 Stock, the first two windows are smaller for this reason.
- The boxes below the floor are not exact on any train. The boxes are the only difference between the 1995 and 1996 drawings: the real bodies are the same on the outside.
- We found no side drawing of the B07. Its window and door positions come from photos and the length. The bogie positions of the two DLR trains are an estimate.
- The turquoise edge of the blue wave on the B07 is light blue here. There is no turquoise ink.
- Waterloo and City line: the only photo of today's colours is in the information sheet, after the work of 2006. We found no later photo.
- The livery of a Central line train after the present improvement work was not seen. The page with photos did not open.
- S7 and S8 look the same from the side at the front. The picture shows the name S7 on the poster; the app uses the facts of S8 for the Metropolitan line.
- B90 and B2K have no facts. The rules never give these classes.
- B92 trains leave when B23 trains arrive. We did not check how many are in use.

## Limits of the facts

- The pages were read through a web reading tool. Most facts have one source.
- Sources do not agree on the number of people that a Tube train can carry: Wikipedia sometimes gives the number of standing people as the total. We did not use these numbers.
- 1995 Stock: the first day is 12 June 1998 in Wikipedia, but the information sheet says 1997 to 2000.
- 1973 Stock: Wikipedia gives the new inside from 1996 to 2001, and the information sheet gives 1995 to 2000.
- 1996 Stock: 234 seats is without the seats to lean on.
- No live times were checked for these lines.

## Fun facts about colour, number, age, material and speed (added 27 December 2026)

- Colours are checked against our drawing. The source is the page or photo of the livery; we did not look at the photos again.
- The number of wheels comes from the wheel arrangement of the class: two bogies with two axles for each car.
- The pages were read through a web reading tool. Each fact has one source.
- B07: Wikipedia gives 36 tonnes, but it does not say if this is for one car. We found no second source, so there is no weight fact.
