# Live Network Monitor

This program watches network packets going to and from this computer. It shows
the traffic in a local web page and raises alerts when packet counts get
unusually high.

It does **not** use a downloaded dataset or a trained model. It does **not**
block traffic. Alerts are simple warning signs, not proof that an attack or
malware is present.

## What you need

- A Windows 10/11 or Linux computer.
- An internet connection.
- Git and 64-bit Python 3.13.
- Packet-capture permission:
  - Linux: your account password for `sudo`.
  - Windows: Npcap and an Administrator terminal.

## Windows 10/11

### 1. Install the required programs

Install these before continuing:

1. **Python 3.13, 64-bit:** <https://www.python.org/downloads/windows/>. During
   setup, select **Add python.exe to PATH**.
2. **Git for Windows:** <https://git-scm.com/download/win>.
3. **Npcap:** <https://npcap.com/#download>. Scapy needs Npcap to capture
   packets. Use the normal Npcap installation options; Scapy advises turning
   **off** WinPcap API-compatible mode. Restart Windows if the installer asks.

### 2. Download the project and install its Python packages

Open PowerShell (a normal, non-Administrator window is fine for this step) and
paste these commands:

```powershell
git clone https://github.com/Subhamrana007/network-monitor.git
cd network-monitor
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Find the name of your network interface

In the same PowerShell window, run:

```powershell
.\.venv\Scripts\python.exe -c "from scapy.all import get_if_list; print(*get_if_list(), sep='\n')"
```

Copy the name of the Wi-Fi or Ethernet interface connected to your network.
Use that exact name in the next step. Do not select a loopback interface; it is
the computer talking to itself.

### 4. Start monitoring as Administrator

1. Open the Start menu.
2. Type **PowerShell**.
3. Right-click **Windows PowerShell** and choose **Run as administrator**.
4. In that window, go to the project folder. If you cloned it into your home
   folder, run:

   ```powershell
   cd "$HOME\network-monitor"
   ```

5. Start the monitor, replacing the example name with the interface name you
   copied:

   ```powershell
   .\.venv\Scripts\python.exe main.py --interface "YOUR_INTERFACE_NAME"
   ```

Keep the Administrator PowerShell window open while monitoring. This project
currently starts both packet capture and the dashboard from that window, so
both run with Administrator permissions. Only run code you trust, and close
the monitor when you are finished.

## Linux (Ubuntu or Debian)

### 1. Install the required programs

Open a terminal and paste:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
```

If Linux asks for your password, type it and press Enter. The password may not
appear on the screen while you type; that is normal.

### 2. Download the project and install its Python packages

```bash
git clone https://github.com/Subhamrana007/network-monitor.git
cd network-monitor
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Find your network interface

Run:

```bash
ip -brief address
```

Look for the interface marked `UP` that is connected to your network. Common
names look like `wlp4s0` (Wi-Fi) or `eth0`/`enp...` (wired). Do not choose `lo`;
that is the computer talking to itself.

### 4. Start monitoring

Replace `wlp4s0` with the interface name you found:

```bash
python main.py --interface wlp4s0
```

The program asks for your Linux password to start packet capture. Enter it in
the terminal and leave the terminal open while monitoring.

## Open the dashboard and stop monitoring

On either system, open a web browser on the same computer and go to:

<http://localhost:8501>

The dashboard refreshes every few seconds and shows recent incoming and
outgoing traffic, packet protocols, and alerts. It only displays the latest
minute of traffic. To stop monitoring, go back to the terminal running the
program and press **Ctrl+C**.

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

- **Windows: `Npcap` or interface errors:** install Npcap, restart Windows if
  needed, and run the interface-list command again.
- **Windows: permission error:** start PowerShell with **Run as administrator**
  and run the monitor command from there.
- **Linux: `git`, `python3`, or `ip` is not found:** repeat the Linux install
  step, then close and reopen the terminal.
- **No live data:** stop the program with Ctrl+C, check that the correct
  network interface is selected, and start it again.
- **The page does not open:** make sure the monitor is still running and try
  <http://localhost:8501> again.
- **Port 8501 is already in use:** stop other running copies of this project
  with Ctrl+C, then start the monitor once.

## Run the checks

Linux, with the virtual environment active:

```bash
python test_live_capture.py
python test_all_detection.py
python test_syn_detection.py
```

Windows, from the project folder:

```powershell
.\.venv\Scripts\python.exe test_live_capture.py
.\.venv\Scripts\python.exe test_all_detection.py
.\.venv\Scripts\python.exe test_syn_detection.py
```
