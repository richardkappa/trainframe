# Build contract (version 1)

Goal: a server draws local train pictures for a 1200x1600 Spectra 6 e-ink frame (aitjcize/esp32-photoframe firmware, URL rotation) and for PC screen savers (1920x1080, 2560x1440, and portrait). Pictures first, times second. The art style is NOT final, so art must be swappable (a "style" module).

Python 3.12, minimal dependencies (Pillow, and rsvg-convert for SVG). Runs as a Home Assistant OS add-on (app) and also with plain `python -m trainframe`.

## Modules and owners
- trainframe/model.py  (shared, already written: do not change field names)
- trainframe/data/     (DATA owner) postcode, stations, walk filter, departures, special trains, train-type rules
- trainframe/render/   (APP owner) layout and styles; trainframe/server.py, settings, web page; addon files; PC scripts

## Interface
trainframe.data.get_snapshot(settings: Settings, now: datetime) -> Snapshot
trainframe.data.nearby_stations(postcode: str, walk_minutes: int) -> list[Station]
get_snapshot must never raise for network or key problems: it returns a Snapshot with `error` set. With settings.demo it returns sample data with no network.
Keys (Rail Data Marketplace, Realtime Trains) come from Settings. Never log them, never send them to the browser after saving.
