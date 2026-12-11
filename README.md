# Live Network Monitor

This program watches network packets going to and from this computer. It shows
the traffic in a local web page and raises alerts when packet counts get
unusually high.

It does **not** use a downloaded dataset or a trained model. It does **not**
block traffic. Alerts are simple warning signs, not proof that an attack or
malware is present.

## What you need

- A Linux computer (these instructions are for Ubuntu or Debian).
- An internet connection.
- A terminal.
- Your computer account password, if Linux asks for it to allow packet capture.

## 1. Install the basic tools

Open a terminal and paste these commands one at a time:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
```

If Linux asks for your password, type it and press Enter. The password may not
appear on the screen while you type; that is normal.

## 2. Download the project

```bash
git clone https://github.com/Subhamrana007/network-monitor.git
cd network-monitor
```

Keep this terminal open. The next commands must be run inside the project folder.

## 3. Set up the project

Paste these commands:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The `(.venv)` text at the beginning of your terminal prompt means the project
environment is active.

## 4. Find your network interface

Run:

```bash
ip -brief address
```

Look for the interface marked `UP` that is connected to your network. Common
names look like `wlp4s0` (Wi-Fi) or `eth0`/`enp...` (wired). Do not choose `lo`;
that is the computer talking to itself.

## 5. Start monitoring

Replace `wlp4s0` below with the interface name you found:

```bash
python main.py --interface wlp4s0
```

The program may ask for your Linux password to start packet capture. Enter it
in the terminal. Leave this terminal open while monitoring.

## 6. Open the dashboard

Open a web browser on the same computer and go to:

<http://localhost:8501>

The dashboard refreshes every few seconds and shows recent incoming and outgoing
traffic, packet protocols, and alerts. It only displays the latest minute of
traffic. If it says no live data is available, make sure the terminal running
the monitor is still open and that you selected the correct network interface.

To stop monitoring, go back to the terminal and press **Ctrl+C**.

## Alerts and privacy

The detector checks packet counts over a rolling 10-second period. Its default
warning limits are:

- More than 1,000 packets total.
- More than 200 packets from one source address.
- More than 100 TCP SYN packets.
- More than 200 UDP packets.

These are basic traffic-volume rules. They can produce false alarms and cannot
confirm whether traffic is malicious. You can adjust the limits in
`detection/analyzer.py`.

The monitor records packet metadata only: IP addresses, protocol, packet size,
time, and direction. It does not save packet contents. The current run is
written to `data/traffic_live.csv` and that file is reset each time monitoring
starts. The older `data/traffic.csv` file, if present, is not used by the
dashboard.

## If something goes wrong

- **`git`, `python3`, or `ip` is not found:** repeat Step 1, then close and reopen
  the terminal.
- **Permission or password message:** run the program from a normal terminal
  and complete the password prompt there.
- **No live data:** stop the program with Ctrl+C, check the interface name with
  `ip -brief address`, then start it again with that name.
- **The page does not open:** make sure the monitor is still running in the
  terminal and try <http://localhost:8501> again.
- **Port 8501 is already in use:** stop any other running copy of this project
  with Ctrl+C, then start the monitor once.

## Run the checks

With the project environment active, run:

```bash
python test_live_capture.py
python test_all_detection.py
python test_syn_detection.py
```
