# Settings and frame: details

The settings page explains each setting. This page has only the details that are not there.

## Picture

- **Layout.** In the layouts with boxes, the train stays large. A station with many destinations shows only the first ones, and "+2 more" shows how many others there are.
- **Large train.** "The next train that leaves" shows a different type than the last picture. If all the trains are the same type, it shows the next train. "Each type of train in turn" can show a later train.
- **Facts.** A nerdy fact is, for example, the top speed of the train. A fun fact compares the train with a thing that you know. The fact changes at each refresh.
- **Train Fact** is the box "Any train, with a fact". It shows a train of the types that you select in **Advanced**. It does not show a train that the picture already shows in another place.
- **Late and cancelled trains.** The word "late" or "cancelled" is behind the time, in red if the panel has colours. The time of a late train is the new time. A line goes through a cancelled time. A red bus replaces a train.
- **The line of stops** shows where the large train goes: one dot for each stop, and a ring at the last stop. The names of a maximum of 5 stops show. There is no line if the stops are not known for sure, for example for a tram or for a train that divides. There is also no line if there is not sufficient room.
- **A new setup** starts with two boxes: the times, and a special train. Saved settings do not change.
- **The train class** ("Class 378") is an estimate from the operator and the line. It can be incorrect.
- The page shows only the settings that have an effect in the selected layout. A hidden setting keeps its value.

## Data sources

- With a Rail Data Marketplace key, the train times come from there. A Realtime Trains key is then the backup.
- With only a Realtime Trains key, the train times come from Realtime Trains.
- If all the live services fail, a station in or near London gets the planned times from the timetable of TfL. The picture then says "TIMETABLE ONLY, not live". These times do not show late or cancelled trains, and some trains can be absent.
- The example trains go to the stations that you write below "Show example trains". The picture says that they are examples.

## Special trains

- Each picture shows a different special train, selected at random.
- A special train that can pass near your home stays on the picture from 24 hours before its time until it has gone past. If its time is not known, it stays until 20:00. You can change the two values in **Advanced**.
- The built-in list comes from public pages (`SPECIALS.md`). A train can change or stop. Always check with the operator.
- The Realtime Trains key is not necessary. To get one, make a free account at [api-portal.rtt.io](https://api-portal.rtt.io) and ask for a token for the new API.

## Photo times

At these times, the picture address of Train Frame gives a picture from your photo server. The frame uses one address for photos and trains. If the photo server has an access token, write it in **Times > Show your photos at some times**. The frame itself sends only the token of Train Frame. The photo settings belong to one frame, and a new frame does not copy them: a photo server can use a different address or token for each frame.

## Frame

- **Same times.** "New picture every", "First picture" and "Last picture" must agree with the schedule rules of the frame.
- **Ready before the frame asks.** The app makes each picture 3 minutes before the refresh. A frame that wakes a maximum of 3 minutes early gets the same picture. You can change this in **Settings**.
- **No change, no refresh.** If the frame asks two times for the same picture, the server answers "304" and the frame does not refresh. This is also true for a photo.
- **The rotate button.** This button, or "Rotate" on the web page of the frame, gets a new picture with the train times of now. At night, the picture does not change.
- **The frame continues to show an old picture.** If the frame cannot get a picture some times, it waits longer before each new try, to a maximum of 6 hours. Push its rotate button to try immediately.
- **Battery.** The refresh of the panel and the Wi-Fi use the most energy. A longer time between pictures has the largest effect. The "Home Assistant URL" of the frame is not necessary for Train Frame. If it is set, the frame stays awake approximately 10 seconds longer for each picture, and it gets no picture when Home Assistant does not answer.
- **The Home Assistant integration of the frame** ([ha-esp32-photoframe](https://github.com/aitjcize/ha-esp32-photoframe)) can operate together with Train Frame. Do not set its "Use HA images" to on, because this replaces the Image URL.
- **Address.** An IP address that does not change is more reliable than `homeassistant.local`.
- **Saved downloads.** If the frame saves its downloads, it keeps one train picture only, so the trains do not fill its storage.
- **Send the picture times to the frame.** This setting is off. Each frame gets each change one time; if a person then changes the frame, the app does not change it back. With new firmware, it replaces **all** the schedules on the frame. The frame must also permit it ("Let this server manage the frame's settings" in the schedule). The server can then change most settings of the frame, and the connection has no encryption. It is safer to copy the rules.
- **Colours.** The PNG contains only the exact values that the firmware uses for that panel (six colours, 16 or 4 grays, or black and white), so the frame does not change the picture. The values are in `trainframe/render/palette.py`. The "Processing" and "Calibration" settings of the frame have an effect only on photos.

## Panels

- **Which panel.** The frame sends the size, the colours and the orientation of its panel with each request. The app accepts only the panels in `trainframe/panels.py`. The **Frames** page shows the panel. Some panels of different sizes send the same report (13.3 and 7.09-inch, 7.5 and 3.97-inch), so the correct size shows only if you select the model. If the app does not know a panel, the page shows a warning.
- **Different frames.** Each frame gets the picture for its own panel, with its own stations and layout. Frames that use the old address `/frame.png` together get the settings of the main frame.
- **Orientation.** The picture agrees with the orientation in **Settings > General** of the frame. If the picture is on its side, change that setting.
- **Small panels** (800 x 480 and 960 x 540). In landscape, the first vehicle of the train is complete, and one box is at the right: the next trains at your stations. If a special train can pass near your home, the box shows that train. In portrait, there is room for the next trains and one other box. If the layout has no station, the box shows a special train or a Train Fact. The night picture in landscape has two trains.
- **Grays.** The background is light gray, and the train has a white edge, so dark and light trains are clear. The **Background** setting has no effect. On a black and white panel, dots replace the grays.
- **Empty edge.** On a small panel, the edge is in proportion to the setting, but smaller.
- **No report.** Firmware before version 2.23 does not send the type of colours. The app then uses the size, and for a gray panel of 800 x 480 it uses black and white. If a frame or a program sends no size, add the panel to the Image URL, for example `/frame.png?panel=800x480-bw-portrait`. The names have the size of the panel (`1200x1600`, `800x480`, `1872x1404`, `960x540`), its colours (`spectra6`, `gc16`, `gc4`, `bw`) and `portrait` or `landscape`.

## Files with keys

The keys and the settings of the main frame are in `/data/settings.json`, and its access token is in `/data/access-token.txt`. The other frames have `/data/settings-<id>.json` and `/data/access-token-<id>.txt`. The list of frames is in `/data/frames.json`. A Home Assistant backup contains these files.
