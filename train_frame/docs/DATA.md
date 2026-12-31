# Data module (`trainframe/data/`)

## Public functions
- `get_snapshot(settings, now)`: never raises. `error` can be set while departures are also present (for example if only the special trains fail). `error` never contains a key.
- Times are London time. They are naive if `now` is naive, and aware if `now` is aware. A naive `now` is read as London time, so a server that runs in UTC must send an aware `now`.
- The `zoneinfo` module needs time-zone data. In a small container or on Windows, install the `tzdata` package.

## Behaviour
- `expected` is `None` for a cancelled train and for "Delayed" with no time.
- `list_mode="window"`: trains that leave in the next `window_minutes` (maximum 120).
- `list_mode="count"`: the first `per_direction` trains for each station and direction, in the next 120 minutes. "Direction" is an estimate: does the train end nearer to central London than the station is?
- `specials`: all the special trains (Realtime Trains, `manual_specials`, and `specials.json` if `builtin_specials` is on). `special` is only the next one, for the check on the settings page.
- `trainframe/specials.py` selects the train for the picture. A train with `near=True` stays from `special_hold_hours` before its time until it has gone past: 15 minutes after its time if `time_known`, else at `special_until_hour` on that day. At other times, each refresh shows a different train at random. Past trains are not shown.
- `specials.json` comes from `docs/SPECIALS.md`. A train is near you if it starts at one of your stations, or if its `line` has a station less than 1.5 km from one of them. The full route is not published before the day, so the picture then says "MAY PASS".
- Not in `specials.json`: displays, and trains with no exact date.
- `manual_specials` can also contain `near: true/false`. If it is absent, `near` is true when `place` is one of the stations.

## Environment variables
| Name | Use |
|---|---|
| `TRAINFRAME_CACHE_DIR` | Folder for `geo.json` (tram stops and line data). Default `~/.cache/trainframe`. Set it to `/data` in the add-on. |
| `TRAINFRAME_ROUTING=off` | Do not send the home position to the routing service. Use the estimate. |
| `TRAINFRAME_LDBWS_URL` | Replace the departure address, up to and including `/api/20220120`. |

## Sources
| Data | Source | Terms |
|---|---|---|
| Stations | `stations_gb.csv` from [davwheat/uk-railway-stations](https://github.com/davwheat/uk-railway-stations) commit `c7e9e73`, from [trainline-eu/stations](https://github.com/trainline-eu/stations) | ODbL 1.0. See `stations_gb.LICENCE.txt`. |
| Departures | [Rail Data Marketplace, Live Departure Board](https://raildata.org.uk/dataProduct/P-d81d6eaf-8060-4467-a339-1c833e50cbbe/overview) | Free, with a key. |
| Trams, and the timetable when the live services fail | [TfL Unified API](https://api.tfl.gov.uk) | Free, no key. Credit TfL Open Data. |
| Special trains, and train times | [Realtime Trains API](https://github.com/realtimetrains/api-specification) | Free for personal, non-commercial use. The token must stay on the server. A public page must credit Realtime Trains with a link. |




## Departures (LDBWS)
- `GET https://api1.raildata.org.uk/1010-live-departure-board-dep1_2/LDBWS/api/20220120/GetDepartureBoard/{CRS}?numRows=50&timeWindow=…`, header `x-apikey: <consumer key>`.
- The path contains the product version. `dep1_2` is from two public projects of December 2026; the older `dep` is from the Open Rail Data forum. The code tries both. If the Specification tab shows a different address, set `TRAINFRAME_LDBWS_URL`.
- If the simple board answers 404 or 500, the code uses `GetDepBoardWithDetails` with 9 rows (public code reports a limit below 10).
- Fields are from the official [OpenAPI file](https://realtime.nationalrail.co.uk/LDBWS/static/ldbws.json). `length` 0 means "not known", then the code counts `formation.coaches`.

## Stops of the large train
- Only for the train in the large picture: one request, and the answer stays with the data of that refresh. If it fails, the picture has no line of stops.
- Realtime Trains: `GET /gb-nr/service?uniqueIdentity=…`. The stops are the locations after the station with `displayAs` "CALL" or "TERMINATES" and an advertised arrival.
- Live Departure Board: `GetDepBoardWithDetails/{CRS}?filterCrs=…&filterType=to`, `subsequentCallingPoints`. Not tried with a real key.
- TfL timetable: `path.stopPoints` of the journey, only if the journey goes to the last stop of the train. No more requests.
- The stops must end at the destination of the train. If not, they are not used. A train with two destinations has no stops.
- Example trains: real stations in the correct order (`demo.py`). The times are invented.

## Timetable as the third source (TfL journey planner, no key)
- Used for a station less than 40 km from the centre of London when the live services fail or do not answer in 8 seconds. A maximum of 3 requests for each station, and each answer stays for 10 minutes.
- It asks about the trains to the 3 most usual destinations of the last live board, or to the stations in `timetable_places`, or to Victoria and London Bridge.
- `Snapshot.backup` has the codes of these stations. The picture says that these times are not live.

## London Trams (TfL Unified API, no key)
- `Line/tram/StopPoints`: the tram stops, kept for 30 days. The app asks for them only if a tram stop is selected.
- `StopPoint/{stop}/Arrivals`: the next trams, usually for 30 minutes. Times are UTC.
- At the last stop of a line, TfL gives only the trams that arrive. The app shows "Trams that arrive here", because the next destination is not known.
- The shapes were read on the live pages. The program itself has not called TfL (the build machine blocks it).

## Replacement buses
- National Rail: each entry in `busServices`, or with `serviceType` "bus". The board does not say if a bus replaces a train or is a normal bus.
- Trams: if a stop has no trams, the app reads `Line/tram/Status`. "Bus Service" (8), or "replacement bus" in the reason, shows "Buses replace trams". TfL gives no times for these buses.

## Departures (Realtime Trains)

Used when there is no Rail Data Marketplace key, or when that board fails. `GET /gb-nr/location` for each station, from now to the end of the time window. The app keeps each answer for 3 minutes and sends a maximum of 9 requests in one minute. The picture credits Realtime Trains.

## Special trains (Realtime Trains)
- `GET /api/get_access_token` with the refresh token gives a short token. A long-life access token also works.
- `GET /gb-nr/location` for the first 4 stations and for up to 3 stations that the user watches for special trains, for the next 24 hours. Then `/gb-nr/service` for a maximum of 2 trains, to see if they use a local station. This is at most 9 requests (one more if the time window is refused), kept for 3 hours. The free limit since October 2026 is 10 a minute, 100 an hour, 1000 a day.
- A train is "special" if it carries passengers and its operator is not a normal timetable operator. This is our rule. The API has no "charter" or "steam" field.
- **Free tier.** The specification says that tokens have no extra entitlements by default. The plans page says that free covers "all mainline passenger services" in simple mode. Neither page says if charters or passing times are included. Specials that start at Victoria can possibly be seen; a train that only *passes* your station can possibly be missing. Detailed mode (Hobbyist, £4 a month) shows internal times and is the more probable way to get passing times. The code uses detailed mode automatically if the token allows it. Test the free token first.
- `near` stays `None` if a simple-mode answer does not show a local station.
- The API does not say if a train is steam. Use `manual_specials` for steam trains; no open calendar with a data feed was found.

## Train class (an estimate)
The rules are in `art/batches/*/rules.json` (see `art/README.md`). This table is about the first batch.

| Operator, place | Class | Source and confidence |
|---|---|---|
| LO, Windrush line | 378 | Wikipedia: Windrush line, Class 378 (all five-car). High. |
| SN | 377 | Wikipedia: Southern fleet. Not correct for the diesel (171) lines. |
| SE, local stops | 465 | Wikipedia: stations on that line (465 and 466). Medium. |
| SE, same stops, 5 or 10 coaches | 707 | Our inference from unit length (707 has 5 cars, 465 has 4). Low. |
| TL | 700 | Wikipedia: Class 700, the only Thameslink fleet. High. |
| GR | 801 | Wikipedia: LNER fleet. The 800 looks the same; some trains are older. Medium. |
| Tram, fleet number 2530 to 2553 | CR4000 | British Trams Online, fleet list. High. |
| Tram, fleet number 2554 to 2565 | VARIO | British Trams Online, fleet list. High. |
| Bus services on the board | BUS | See below. |
| GX | 387 | Wikipedia: Govia Thameslink Railway fleet. |
| XR | 345 | The only Elizabeth line fleet: see `art/batches/0-first/notes.md`. High. |
| Others | none | Not estimated. SW and GW get the picture of a 701 and an 800, with no class name. An operator with no drawing gets a plain train. |


## Not verified
No keys exist, so no live call was made to the departure board or to Realtime Trains. The tests use invented answers in the shape of the specifications. The departure parser was also run once on answers that another public project captured on 2026-12-12 (from a related Darwin product); it read all departure rows. The program itself has not called postcodes.io or the routing service (the build machine blocks them); their answers were read with a different tool.

## Tests
`python3 -m pytest tests/data`
