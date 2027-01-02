# Train Frame

## 1. Give your key

1. Open **Train Frame** in the sidebar, and select **Settings**.
2. In **Train times**, write your key. Set **Show example trains** to off.
3. Select **Save**. Then select **Test the data sources**.

## 2. Select your trains

1. Select **Frames**, and open **My frame**. This is the main frame.
2. Under **Stations**, type the name of a station and select it. Add your stations: 4 is a good number, and 6 is the maximum.
3. Select **Save**.

All the other settings are optional. For example, below **Picture**, add boxes and select what each box shows.

## 3. Connect your frame

1. Open the frame in the list, and select **Frame**. **Connect this frame** shows an **Image URL**, an **Access token** and the **Times**. If the page asks for the home address of Home Assistant, give its IP address, for example `192.168.0.5`.
2. Push the wake button of the frame, and open its web page. In **Settings > Auto Rotate**, change the schedule to the source **URL**. Remove the schedules that you do not use.
3. Copy the **Image URL** and the **Access token** into the fields with the same names.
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

If you change the times in Train Frame, copy the new times to the frame too.

To see a different train immediately, push the rotate button of the frame, if it has one.

## More frames

Select **Frames > Add a frame**. The app asks three things: what it is, its direction, and its name. There are three types:

- **E-ink frame.** Select the model. If you do not know it, select "I do not know": the frame tells the app its size later. Then do the steps in "Connect your frame".
- **Computer screen.** Use the [scripts for Linux and Windows](https://github.com/richardkappa/trainframe/blob/main/train_frame/pc/README.md).
- **A4 print.** This is not a real frame. It shows how the picture looks on A4 paper, with the trains of now. Select **Open PDF**, **Save PDF** or **Save picture**. It is only in Home Assistant: it has no address on your home network.

Each frame has its own stations, picture, times, address and token. A new frame starts with a copy of the settings of a different frame. After that, the two are separate. The maximum is 12 frames. The stations for special trains are on the **Stations** page of each frame. The keys and the token rule in **Settings** are for all the frames.

The main frame has the addresses `/frame.png` and `/screen/1920x1080.png`. To delete a frame, select **Delete** on its card. If you delete the main frame, it does not show in the list, but its addresses continue to operate. It comes back if a frame asks for its picture. You cannot delete your only frame.

**After an update from version 0.31:** you must change nothing. The old address and the old token continue to operate. The frame that asked last is the main frame. If you had more frames, each one has its own settings now. A note on its card asks you to give it its own address.

## Panels

The app operates with the panels of the esp32-photoframe firmware: six colours, 16 or 4 grays, and black and white, in portrait or landscape. It does not operate with the PicPak board (four colours). The frame reports its panel, and the app always uses this report for the picture. If the report does not agree with the model that you selected, the card shows this. A small panel (800 x 480 or 960 x 540) shows the large train, its words, and one or two boxes.

If the picture is on its side, change the orientation in **Settings > General** of the frame.

## Safety

- A token is a password for the pictures. Each frame that you add has its own token, for its own address only. When each frame has its token, set **Settings > Require the token** to on. Until then, all devices on your home network can get the pictures, and the pictures show your stations.
- Do not open port 8765 to the internet, also not with the token. The connection has no encryption.
- The settings page opens only in Home Assistant.
- Home Assistant backups contain your keys and the tokens. Encrypt your backups.

## More information

- [Details of the settings and the frame](https://github.com/richardkappa/trainframe/blob/main/train_frame/docs/SETTINGS.md)
- [Pictures on a Linux or Windows computer](https://github.com/richardkappa/trainframe/blob/main/train_frame/pc/README.md)
- [For developers, and use without Home Assistant](https://github.com/richardkappa/trainframe/blob/main/train_frame/docs/DEVELOPERS.md)
- [Add a train drawing](https://github.com/richardkappa/trainframe/blob/main/train_frame/art/README.md)
- [Data sources and terms](https://github.com/richardkappa/trainframe/blob/main/train_frame/docs/DATA.md)

Train times: powered by National Rail Enquiries and TfL Open Data. Stations: trainline-eu/stations and davwheat/uk-railway-stations, ODbL 1.0. Font: TeX Gyre Heros, GUST Font License.
