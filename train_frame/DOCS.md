# Train Frame

## 1. Select your trains

1. Open **Train Frame** in the sidebar, and select **Settings**.
2. Write your postcode, select **Find stations**, and select a maximum of 3 stations.
3. Below **Live times**, write your key. Set **Show example trains** to off.
4. Select **Save**. Then select **Test the live times**.

All the other settings are optional. For example:

- Below **Picture**, select the layout and what each box shows.
- Below **Advanced**, select the types of train for Train Fact.

## 2. Link your frame

1. In Train Frame, select **Frames**, and open **Add a frame**. It shows an **Image URL** and an **Access token**.
2. Open the web page of the frame, and go to its schedule settings. Add a schedule with the source **URL**.
3. Copy the **Image URL** and the **Access token** into the fields with the same names. If the frame does not find `homeassistant.local`, use the IP address: `http://IP-OF-HOME-ASSISTANT:8765/frame.png`.
4. Give the schedule these two rules. The frame then gets a picture each 15 minutes from 06:00 to 21:00:

   ```
   */15 6-20 *
   0 21 *
   ```

5. Make sure that the time zone of the frame is correct. Put the frame in the portrait position with no rotation.
6. Start a rotation on the frame. The frame then shows on the **Frames** page, with "Access token: correct".
7. When all your frames show this text, set **Require the token** to on in **Add a frame**.

If you change the times in Train Frame, change the rules on the frame too.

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
