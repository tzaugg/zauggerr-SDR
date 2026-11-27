# MeshMonitor on the Pi

This configuration runs one MeshMonitor container for the Heltec V4 USB Companion. It uses a local SQLite volume and listens only on loopback. The image is pinned to the ARM64-capable 4.17.3 release. There is no build, auto-start policy, bridge, map server or updater in this setup.

## Initial setup

Connect the Heltec running MeshCore USB Companion firmware with a data cable. Close other apps using the radio. From the repository root, run:

```sh
sudo sh meshmonitor/setup.sh
```

When several serial devices are connected, identify the Heltec with `ls -l /dev/serial/by-id/` and pass its path:

```sh
sudo sh meshmonitor/setup.sh /dev/serial/by-id/YOUR_HELTEC_DEVICE
```

The script checks the device first, installs missing packages, and creates a restricted local `.env`. Retrying preserves the saved device, session secret, and SQLite volume. Package installation and the initial image pull need internet.

Open **MeshCore → Open MeshMonitor** in the SDR dashboard, or open `http://127.0.0.1:8080` manually. The first startup seeds the USB Companion source. Set up the local account and enable **MeshCore → Packet Monitor**. Start with retention of **2,000 packets or 24 hours** and export useful captures as JSONL. The retention setting limits packet history, while the Docker log limit governs service logs.

Use `sudo docker stats --no-stream` while SDR++ is receiving and MeshMonitor is capturing to check contention and actual memory use. The initial limits are 768 MiB RAM, 0.75 CPU cores, and two 5 MiB service logs. Shut MeshMonitor down when it isn't needed:

```sh
cd meshmonitor
sudo docker compose stop
```

Run the setup script again or use `sudo docker compose start` from `meshmonitor/` to restart. SQLite history stays in the named volume. Maps and cloud feeds are optional. To confirm offline capture, disconnect internet, send a packet from a second node, and check that it appears in the packet monitor and JSONL export.

[USB Companion setup](https://meshmonitor.org/features/meshcore-setup.html) · [Packet Monitor](https://meshmonitor.org/features/meshcore-using)
