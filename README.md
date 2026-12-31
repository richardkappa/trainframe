# Train Frame

Train Frame is an app for Home Assistant. It makes pictures of the next trains at your local stations for an e-ink photo frame, in colour, in grays, or in black and white. The train is large, and the times are small.

| Day | Night |
|---|---|
| ![Day picture](train_frame/samples/frame-how-it-looks.png) | ![Night picture](train_frame/samples/night_frame.png) |

## Features

- A large drawing of the next train: where it goes, its time, its line and type, and a train fact.
- The next trains from a maximum of 6 stations in Great Britain. London Trams can be one of them.
- A layout that you select: 1 to 4 boxes below the large train, or a train list. Each box shows one or more stations, a special train or a Train Fact.
- The large picture shows the next train or a train fact. Give the minutes to get to each station, and the large train is one that you can catch.
- **Train Fact:** a train from anywhere, shown from front to back, with a fun or nerdy fact. You select the types of train.
- More than 200 drawings: local, high speed, Underground, tram, sleeper, freight and steam trains, famous trains of the world, and work trains old and new.
- Special trains, for example steam trains, from a built-in list.
- A night picture with three trains and no times.
- Your own photos at the times that you select.

## What you must have

- **Home Assistant** with apps (Home Assistant OS), on a 64-bit computer (`amd64` or `aarch64`).
- **An e-ink frame** with the [esp32-photoframe](https://github.com/aitjcize/esp32-photoframe) firmware, on the same home network. The app operates with all its panels, and the frame can hang in portrait or landscape. See [Panels](#panels).
- **A free key for live train times** from the [Rail Data Marketplace](https://raildata.org.uk) (product "Live Departure Board"). You can install the app without a key: it then shows example trains. All times that are not live say EXAMPLE TIMES ONLY. London Trams need no key.

## 1. Install the app

[![Add this repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Frichardkappa%2Ftrainframe)

Select the button, or do these steps:

1. In Home Assistant, go to **Settings > Apps > Install app**.
2. In the menu with three dots, select **Repositories**, and then **Add**.
3. Write `https://github.com/richardkappa/trainframe` and select **Add**.
4. Open **Train Frame** in the list, and select **Install**. Home Assistant builds the app on your computer, so this can take some minutes.
5. Select **Start**, and set **Show in sidebar** to on.

If you do not see the app, refresh the page. Then look in **Settings > System > Logs > Supervisor**.

**To update:** Home Assistant shows when there is a new version. Open the app and select **Update**. Your settings stay. To look for a new version immediately, go to **Settings > Apps > Install app**, open the menu with three dots, and select **Check for updates**.

HACS and the Marketplace of Home Assistant cannot install this app, because they do not install apps.

## 2. Select your trains

1. Open **Train Frame** in the sidebar, and select **Settings**.
2. In **Train times**, write your key. Set **Show example trains** to off.
3. Select **Save**. Then select **Test the data sources**.
4. Select **Frames**, and open **My frame**. Under **Stations**, type the name of a station and select it. Add your stations: 4 is a good number, and 6 is the maximum. Select **Save**.

All the other settings are optional. For example:

- Below **Picture**, add boxes and select what each box shows. A box can show one station or some stations.
- Below **Picture > Advanced**, select the types of train for Train Fact.
- Add more frames, computer screens or a print on A4 paper with **Frames > Add a frame**. Each one has its own settings.

## 3. Link your frame

1. In Train Frame, open **My frame** in the list, and select **Frame**. **Connect this frame** shows an **Image URL**, an **Access token** and the **Times**.
2. Push the wake button of the frame, and open its web page. In **Settings > Auto Rotate**, change the schedule to the source **URL**. Remove the schedules that you do not use.
3. Copy the **Image URL** and the **Access token** into the fields with the same names. If the page asks for the home address of Home Assistant, give its IP address, for example `192.168.0.5`.
4. In the schedule, select **Advanced (cron)**, and copy the **Times** into it. For a picture each 15 minutes from 06:00 to 21:00, they are:

   ```
   */15 6-20 *
   0 21 *
   ```

5. Set these on the frame, and save:
   - **Settings > General**: the time zone **Europe/London** (a new frame has UTC), the orientation in which the frame hangs, and no rotation.
   - **Settings > Power**: deep sleep on.
   - In the schedule: **Save downloaded images** off, and **Let this server manage the frame's settings** off.
6. Start a rotation on the frame. Train Frame then shows "Connected". Red text on the card of the frame tells you what to correct.
7. When all your frames have their token, set **Settings > Require the token** to on.

If you change the times in Train Frame, copy the new times to the frame too.

To see a different train immediately, push the rotate button of the frame, if it has one.

## Panels

The frame tells the app which panel it has and how it hangs. Select the model in the list, so that the app shows the correct size.

| Panel | Pixels | Colours | Picture |
|---|---|---|---|
| 13.3 inch | 1200 x 1600 | six colours | large train, words, and the boxes of your layout |
| 10.3 inch | 1872 x 1404 | 16 grays | the same |
| 7.3 inch | 800 x 480 | six colours | large train, words, and one or two boxes |
| 7.5 inch | 800 x 480 | 4 grays, or black and white | the same |
| 4.7 inch | 960 x 540 | 16 grays | the same |
| 4.26 inch | 800 x 480 | black and white | the same |

The app was made for the 13.3-inch panel in portrait. The pictures for the other panels are new, and were not yet tested on a real frame.

## Safety

- The token is a password for the pictures. Until you set **Require the token** to on, all devices on your home network can get the pictures, and the pictures show your stations.
- Do not open port 8765 to the internet, also not with the token. The connection has no encryption.
- The settings page opens only in Home Assistant.
- Home Assistant backups contain your keys and the token. Encrypt your backups.

## More information

- [Details of the settings and the frame](train_frame/docs/SETTINGS.md)
- [Pictures on a Linux or Windows computer](train_frame/pc/README.md)
- [For developers, and use without Home Assistant](train_frame/docs/DEVELOPERS.md)
- [Add a train drawing](train_frame/art/README.md)
- [Data sources and terms](train_frame/docs/DATA.md)

Train times: powered by National Rail Enquiries and TfL Open Data. Stations: trainline-eu/stations and davwheat/uk-railway-stations, ODbL 1.0. Font: TeX Gyre Heros, GUST Font License.
