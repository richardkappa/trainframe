# Train Frame

## 1. Select your trains

1. Open **Train Frame** in the sidebar, and select **Settings**.
2. Under **My Stations**, select **change** and write your postcode. Add a maximum of 3 stations, from the suggestions or by name.
3. Below **Live times**, write your key. Set **Show example trains** to off.
4. Select **Save**. Then select **Test the live times**.

All the other settings are optional. For example:

- Below **Picture**, select the layout and what each box shows.
- Below **Advanced**, select the types of train for Train Fact.

## 2. Link your frame

1. In Train Frame, select **Frames**, and open **Add a frame**. It shows an **Image URL**, an **Access token** and the **Rules** for your times.
2. Push the wake button of the frame, and open its web page. In **Settings > Auto Rotate**, change the schedule to the source **URL**. Remove the schedules that you do not use.
3. Copy the **Image URL** and the **Access token** into the fields with the same names. If the frame does not find `homeassistant.local`, use the IP address: `http://IP-OF-HOME-ASSISTANT:8765/frame.png`.
4. In the schedule, select **Advanced (cron)**, and copy the **Rules** into it. For a picture each 15 minutes from 06:00 to 21:00, they are:

   ```
   */15 6-20 *
   0 21 *
   ```

5. Set these on the frame, and save:
   - **Settings > General**: the time zone **Europe/London** (a new frame has UTC), the orientation in which the frame hangs, and no rotation.
   - **Settings > Power**: deep sleep on.
   - In the schedule: **Save downloaded images** off, and **Let this server manage the frame's settings** off.
6. Start a rotation on the frame. The frame then shows on the **Frames** page, with its panel and "Access token: correct". Red text there tells you what to correct.
7. When all your frames show this text, set **Require the token** to on in **Add a frame**.

If you change the times in Train Frame, copy the new rules to the frame too.

To see a different train immediately, push the rotate button of the frame, if it has one.

## Panels

The app operates with all the panels of the esp32-photoframe firmware: six colours, 16 or 4 grays, and black and white, in portrait or landscape. The frame tells the app which panel it has, so there is no setting for this. A small panel (800 x 480 or 960 x 540) shows the large train, its words, and one or two boxes.

If the picture is on its side, change the orientation in **Settings > General** of the frame.

## Safety

- The token is a password for the pictures. Until you set **Require the token** to on, all devices on your home network can get the pictures, and the pictures show your stations.
- Do not open port 8765 to the internet, also not with the token. The connection has no encryption.
- The settings page opens only in Home Assistant.
- Home Assistant backups contain your keys and the token. Encrypt your backups.
- To find stations, the app sends your postcode to postcodes.io, and its position to an OpenStreetMap walking-route service.

## More information

- [Details of the settings and the frame](https://github.com/richardkappa/trainframe/blob/main/train_frame/docs/SETTINGS.md)
- [Pictures on a Linux or Windows computer](https://github.com/richardkappa/trainframe/blob/main/train_frame/pc/README.md)
- [For developers, and use without Home Assistant](https://github.com/richardkappa/trainframe/blob/main/train_frame/docs/DEVELOPERS.md)
- [Add a train drawing](https://github.com/richardkappa/trainframe/blob/main/train_frame/art/README.md)
- [Data sources and terms](https://github.com/richardkappa/trainframe/blob/main/train_frame/docs/DATA.md)

Train times: powered by National Rail Enquiries and TfL Open Data. Walking routes: © OpenStreetMap contributors. Stations: trainline-eu/stations and davwheat/uk-railway-stations, ODbL 1.0. Font: TeX Gyre Heros, GUST Font License.
