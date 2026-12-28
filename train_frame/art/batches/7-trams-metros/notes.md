# Notes of batch 7-trams-metros: trams and city metros outside London

Checked on 28 December 2026. 10 drawings. The low-floor trams use the new file `art/shapes/tram.py`.

## Photos

We looked at photos on Wikimedia Commons (small previews, not full size) and did not copy or trace them. The search words on Commons were the name of the train and the city.

| Drawing | What the photos show | Number of photos seen |
|---|---|---|
| Manchester M5000 | Yellow cab, silver side, black window band, black doors, yellow dots behind the cab | More than 5 |
| Sheffield Siemens-Duewag | Red cab, orange curve, blue side, orange doors, white line at the roof | More than 5 |
| Sheffield 399 | Black screen, red cab, yellow curve, blue side, orange doors | More than 5 |
| West Midlands Urbos 3 | Blue, silver line round the black front | 5, from about 2022 to 2024 |
| Edinburgh Urbos 3 | White, dark red above the windows, black front | More than 5 |
| Nottingham Incentro | Dark blue-green roof line, silver side, grey panel round the wheels | Front: photo with the older white and green livery. Side: photo from 2022 |
| Nottingham Citadis | Blue-green front and roof line, silver side | More than 5 |
| Blackpool Flexity 2 | Purple front, white side with purple lines | More than 5 |
| Tyne and Wear 555 | Yellow, black windows, grey panels, grey cab door | 5, and the side drawing in the Wikipedia article for the doors |
| Glasgow Subway | White, black front, orange doors | More than 5 |

## Not verified

- **Incentro front in the livery of today.** Wikipedia says that it now matches the Citadis. We found no photo of that front, so its colours are a conclusion.
- Exact lengths of the sections, positions of windows, wheels, roof boxes and pantographs. The cut-out of a low-floor tram has the first two sections.
- Glasgow: two doors in the end cars and one in the middle cars. This is a conclusion from the total of 6 on one side and from the photos.
- Sheffield: the operator can change the liveries during the refurbishment that is planned until 2027.
- Many trams have advertisements. The drawings show the standard livery.
- Colours are the nearest ink. The blue of West Midlands is brighter, the dark red of Edinburgh is darker, and the yellow of Tyne and Wear has more orange. The small toy trams use solid inks: green for Nottingham and blue for West Midlands.
- Large stations for the night picture: Rotherham Central for the 399, and railway stations near the tram lines for the others. The trams stop near these stations, not always in them.

## Type in the app

All ten have `"category": "trams"`. The Glasgow Subway and the Tyne and Wear Metro are light metros. There is no better type: "London Underground" is wrong for them.

## Codes and rules

These systems have no code of the departure board. The codes are names of this project: `METROLINK`, `SYS` (South Yorkshire Supertram), `WMM` (West Midlands Metro), `EDT` (Edinburgh Trams), `NET` (Nottingham), `BPT` (Blackpool), `TWM` (Tyne and Wear), `SPT` (Glasgow). The app has no times for them now. The stations in the examples of `rules.json` are there only because a test needs a station code.

`URBOSWM` and `URBOSED` are names of this project, because the two Urbos 3 types have different facts. The Sheffield tram-train goes to Rotherham Parkgate; for other places the type is not sure. In Nottingham the two types use all lines.

## Facts

- Each fact has its page in `facts.json`. Most are Wikipedia only; there was no second source.
- The values for comparisons (elephant, bus, puffin and others) are from `art/README.md`. We did not read those pages again.
- Citadis: the source gives two numbers of people (202 and 274), so there is no fact about this.
- Supertram: "4 doors on each side" is from the text "all four entrances" and from the photos.
- Colour facts are about the picture. Accidents are not in the facts.
