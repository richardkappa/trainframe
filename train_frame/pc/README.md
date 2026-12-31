# Pictures on a computer

These scripts get one picture each 30 minutes and put it in `Pictures/TrainFrame/train.png`.

The size (for example `1920x1080`) gives the picture with the settings of the main frame. If you added a computer screen in Train Frame, write its **Name of the picture for the scripts** in the place of the size. It has its own token.

## Linux Mint
```
./get-train-picture.sh http://homeassistant.local:8765 1920x1080 --install
```
Cinnamon has no photo screen saver. Select one of these:
- **Easy:** add `--wallpaper`. The script makes the picture the desktop background. The lock screen of Cinnamon uses the same background.
- **Full screen saver:** install `xscreensaver`, `xscreensaver-gl` and `xscreensaver-gl-extra`. Set the built-in screen saver to off. In XScreenSaver settings, set **Advanced > Choose random image** to the folder `Pictures/TrainFrame`. Select **GLSlideshow**.

If Train Frame requires its access token, write `TRAIN_TOKEN=your-token` before the command, one time. The script saves the token in a file that only you can read.

To stop: `./get-train-picture.sh --remove`

## Windows
1. Put `get-train-picture.ps1` in a folder that you will not move. Read the script before you use it.
2. Right-click the file, select **Properties**, and select **Unblock** if you see it.
3. Open PowerShell in that folder:
```
powershell -ExecutionPolicy RemoteSigned -File .\get-train-picture.ps1 -Server http://homeassistant.local:8765 -Size 2560x1440 -Install
```
4. Search for **Change screen saver**. Select **Photos**. In **Settings**, select the folder `Pictures\TrainFrame`.

If Train Frame requires its access token, add `-Token your-token`, one time.

To stop: use the same command with only `-Remove`.
