# For developers

## Folders

This repository is an app repository of Home Assistant. `repository.yaml` is at the top. The app is in `train_frame/`.
Do all the commands on this page in the folder `train_frame`. Home Assistant shows an update only if `version` in `config.yaml` changes.
`DOCS.md` is the **Documentation** tab in Home Assistant. If you change the steps in the `README.md` at the top, change it too.

## Use without Home Assistant

You must have Python 3.12 or newer, `rsvg-convert` and `fontconfig`.
```
pip install -r requirements.txt
python3 -m trainframe
```
The pictures are at `http://localhost:8765/screen/1920x1080.png`. The settings are at `http://localhost:8099`, only on that computer.

## Parts of the program

| Path | Contents |
|---|---|
| `art/` | The train drawings, their facts and the class rules. To add a train, read `art/README.md`. The program finds new batches automatically. |
| `trainframe/data/` | Stations, times, special trains |
| `trainframe/render/` | `scene.py` (what to show), `styles/` (how to draw it), `raster.py` (six colours, grays) |
| `trainframe/panels.py` | The panels of the frames, and what a frame reports |
| `trainframe/frames.py`, `frame_types.py` | The list of frames, and what a person can add |
| `trainframe/server.py` | The two web servers |
| `tests/` | `python3 -m pytest tests`. With `pytest-xdist`, add `-n auto`: it is faster. The tests cannot use the network. |
| `samples/` | `python3 -m tools.make_samples` |

To add a style: copy `render/styles/orange_side`, change it, and add it to `STYLES` in `render/__init__.py`.
