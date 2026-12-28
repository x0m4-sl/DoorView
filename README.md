# DoorView

View a USB dashcam on a phone over home Wi-Fi. A Windows laptop captures the camera feed and serves the latest image to the phone. The dashcam only needs a USB webcam mode.

## Quick start

1. Download the project using **Code → Download ZIP** and extract the files together. Install [Python 3.11 or newer](https://www.python.org/downloads/windows/) with the Python launcher. No pip packages are required.
2. Connect the camera by USB and select **PC camera**. Close Windows Camera and any other apps using the lens.
3. Connect both devices to the same trusted home network. Run **Start.bat** or `py -3 door.py`. Allow firewall access on private networks only. If prompted, select the laptop's Wi-Fi address shown by `ipconfig`.
4. In Chrome or Edge on the laptop, click **Preview camera** and allow access. Cover the dashcam lens briefly to verify the selected camera. Adjust rotation and brightness as needed.
5. Click **Share on Wi-Fi**. Open the displayed HTTP address on your phone, including port 8765, and enter the six-digit code. Keep the laptop awake with its preview tab visible.
6. Click **Stop & clear** to end sharing and clear the server's images. Close the terminal to shut down. Restarting generates a new code.

## How it works

[host.html](host.html) captures JPEG frames, optionally rotates them 180° and compares consecutive frames for motion. [door.py](door.py) holds the latest frame and up to 12 motion snapshots in memory. [view.html](view.html) requests fresh frames and skips missed ones so a slow viewer can catch up.

| Stream setting | Maximum width | When to use |
| --- | ---: | --- |
| Fast | 640 px | Start here |
| Weak Wi-Fi | 400 px | High transfer times |
| Detail | 960 px | More detail on a fast connection |

If the laptop interval spikes, keep the preview tab in front and check power saving. If transfer time spikes, try a lower width or move closer to the router. These readings exclude delay inside the camera and the final screen refresh.

## Privacy and limitations

- HTTP carries the access code and images without encryption. Use only a trusted private network. Never forward port 8765 to the internet.
- GitHub hosts the source code. Run the Python server locally. GitHub Pages cannot run it.
- Video only. Motion snapshots can be triggered by shadows or changes in light. There is no physical doorbell trigger, automatic phone alert or dedicated IR control.
- Keep indoor hardware dry and aim the lens only at your own entrance.
