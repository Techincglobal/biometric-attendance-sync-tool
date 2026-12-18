# Attendance Sync (Biometric → ERPNext)

A Windows desktop app that pulls punch logs from biometric attendance devices on your local network and posts them to ERPNext / Frappe HR as **Employee Checkin** records.

Supported devices:

- **ZKTeco** (via pyzk, default port 4370)
- **Hikvision** (via ISAPI, default port 80). Tested on site: punches arrive in ERPNext as Employee Checkins.

**Latest version:** see [Releases](../../releases/latest). The version a PC is running is shown under the app name in the sidebar (from v1.1.0).

---

## Table of contents

1. [How it works](#how-it-works)
2. [Download](#download)
3. [ERPNext setup (do this first)](#erpnext-setup-do-this-first)
4. [Install on a client PC](#install-on-a-client-pc)
5. [Connect the device to the PC](#connect-the-device-to-the-pc)
6. [Using the app](#using-the-app)
7. [First sync checklist](#first-sync-checklist)
8. [Settings reference](#settings-reference)
9. [Where files are stored](#where-files-are-stored)
10. [Troubleshooting](#troubleshooting)
11. [Building the EXE](#building-the-exe)
12. [Running from source (developers)](#running-from-source-developers)
13. [License](#license)

---

## How it works

```
Biometric device(s)  ──LAN──▶  PC running Attendance Sync  ──HTTPS──▶  ERPNext
```

The app runs on a Windows PC that is on the **same LAN / Wi-Fi as the devices**. Every few minutes (or when you click *Sync now*) it reads new punches from each device and creates an **Employee Checkin** in ERPNext for each one. If shifts are mapped, it also updates *Last Sync of Checkin* on the matching **Shift Type** so auto-attendance can run.

Do **not** expose the devices to the public internet. Only the PC needs internet access, to reach ERPNext.

---

## Download

Download `AttendanceSync.exe` from the [latest release](../../releases/latest). Release files can be downloaded by anyone, no GitHub account needed. The latest version is always at this link:

```
https://github.com/Techincglobal/biometric-attendance-sync-tool/releases/latest/download/AttendanceSync.exe
```

No Python install is needed on the client PC. The EXE is self-contained.

Every push to `new-ui` also builds a test EXE under [Actions](../../actions) → *Build Windows EXE* → **Artifacts**. Those are for testing only: they need a GitHub sign-in to download and expire after 90 days. Install only release versions at client sites.

### Updating to a new version

1. Right-click the tray icon → **Exit** (closing the window only hides it in the tray).
2. Replace `AttendanceSync.exe` with the new one, in the same folder and with the same name.
3. Open the app. Settings, devices and logs are kept (they live in `%LOCALAPPDATA%\AttendanceSync\`, not next to the EXE).
4. Check the version under the app name in the sidebar, and that the service is running.

---

## ERPNext setup (do this first)

### 1. Create an API user

1. In ERPNext, create a user such as `attendance.sync@yourcompany.com` (or use an existing system user).
2. Give it a role with at least:
   - **Create** permission on **Employee Checkin**
   - **Write** permission on **Shift Type**
3. Open the user → **Settings** → **API Access** → **Generate Keys**. Copy the **API Key** and **API Secret**. The secret is shown only once.

### 2. Link employees to device user IDs

For every employee, open **Employee** → *Attendance & Leave Details* and set **Attendance Device ID (Biometric/RF tag ID)** to the **user ID / employee number enrolled on the device** (on Hikvision this is the *Employee No.* in the device's person list). Punches whose ID doesn't match an active employee are skipped and logged.

### 3. (Optional) Shift Types

To use auto-attendance, set up your **Shift Types** in ERPNext and note their exact names. You will enter a shift name per device in the app.

---

## Install on a client PC

1. Copy `AttendanceSync.exe` to the PC, for example `C:\Program Files\AttendanceSync\` or the Desktop.
2. Make sure the PC can reach the device: `ping <device IP>` from Command Prompt.
3. Double-click `AttendanceSync.exe`.
   - If Windows SmartScreen shows "Windows protected your PC", click **More info → Run anyway**.
   - If antivirus quarantines it, add an exclusion for the EXE.
4. On first launch the app opens the **Connection** page with an empty ERPNext URL. Continue with [Using the app](#using-the-app).

### Start automatically with Windows

The sync only runs while the app is open (it keeps running in the system tray when you close the window). From **v1.1.0**, turn on both options in **Settings → Automation** and click **Save settings**:

- **Start Attendance Sync when Windows starts (opens in the tray)**
- **Start the sync service when the app opens**

After a reboot the app then opens in the tray and starts syncing with nobody touching it.

On **v1.0.0**, which doesn't have these options, use the Startup folder instead: press `Win + R`, type `shell:startup`, put a shortcut to `AttendanceSync.exe` there, and click **Start service** after each reboot. If you later upgrade and turn on the new option, delete that shortcut, or two copies of the app will run.

---

## Connect the device to the PC

The app talks to the device over the local network, so the PC and the device must be in the **same IP range** (for example both `192.168.1.x`). There are two ways to set this up.

### Option A: same office network (Wi-Fi or router)

If the device and the PC are on the same Wi-Fi or plugged into the same router, nothing else is needed. Check:

1. On the device, find its IP: **Menu → Comm. → Ethernet / Wireless** (or the network page of its web panel).
2. On the PC, open Command Prompt and run `ipconfig`. Compare the IPv4 address with the device's: the first three numbers should match.
3. Run `ping <device IP>`. Replies mean the PC can reach the device.

Tip: give the device a **fixed IP** (static, or a DHCP reservation on the router) so it doesn't change after a restart.

### Option B: cable straight from the device to the PC

Use this when the device isn't on the office network. The PC keeps using **Wi-Fi for internet / ERPNext** and the **cable only for the device**.

1. Plug a network cable from the device into the PC's Ethernet port. Windows will show it as *Unidentified network, No network access*. That is normal for a direct cable.
2. Find the device's Ethernet IP on the device (for example `192.168.1.201`).
3. On the PC, set a static IP on the Ethernet adapter:

   a. Open **Control Panel** and click **Network and Internet**.

   <img src="docs/screenshots/network/1797578242388_image.png" alt="Control Panel" width="600">

   b. Click **Network and Sharing Center**.

   <img src="docs/screenshots/network/1797578247335_image.png" alt="Network and Internet" width="600">

   c. You'll see two networks: the Wi-Fi (with internet) and an *Unidentified network* on **Ethernet** (the device cable). Click **Ethernet**.

   <img src="docs/screenshots/network/1797578252974_image.png" alt="Network and Sharing Center with Wi-Fi and Ethernet" width="600">

   d. In **Ethernet Status**, click **Properties**. (*Received* at `0` here means the PC can't talk to the device yet.)

   <img src="docs/screenshots/network/1797578260261_image.png" alt="Ethernet Status" width="320">

   e. Double-click **Internet Protocol Version 4 (TCP/IPv4)**.

   <img src="docs/screenshots/network/1797578265599_image.png" alt="Ethernet Properties" width="340">

   f. Choose **Use the following IP address** and fill it in as in the table below.

   <img src="docs/screenshots/network/1797578270841_image.png" alt="IPv4 Properties" width="380">

| Field | Value (if the device is `192.168.1.201`) |
|---|---|
| IP address | `192.168.1.100` (same first three numbers, different last number) |
| Subnet mask | `255.255.255.0` |
| Default gateway | *leave blank* |
| DNS servers | *leave blank* |

4. Click **OK**. Leaving the gateway blank keeps internet traffic on Wi-Fi, so the app can still reach ERPNext.
5. Check the connection: `ping <device IP>`, or for Hikvision, open `http://<device IP>` in a browser. If the device's admin page opens, the PC can reach it.

Notes:
- **Hikvision devices ship with the IP `192.0.0.64`.** For a direct cable to a new Hikvision device, set the PC's Ethernet to `192.0.0.1`, subnet `255.255.255.0`, and use `192.0.0.64` in the app (or change the device's IP first).
- If your Wi-Fi already uses the same range (for example Wi-Fi is `192.168.1.x`), set the device and the cable to a different range such as `192.168.10.201` / `192.168.10.100`.
- In **Ethernet Status**, *Received* packets staying at `0` means the PC and the device are still in different ranges.

### Clocks and time zone (PC and device)

- **The PC's time zone must be right.** In Windows, go to **Settings → Time & Language → Date & time**, pick your time zone (for example **(UTC+05:30) Sri Jayawardenepura**) and turn on **Set time automatically**. For Hikvision, the app asks the device for punches up to the PC's current time and converts times to the PC's time zone, so a wrong PC time zone means punches are missed or posted with the wrong time.
- Set the **device's date, time and time zone** to match (Hikvision web panel: **Configuration → System → Time Settings**).

### On the device itself

- Note each person's **Employee No.**; it must match the *Attendance Device ID* in ERPNext.

---

## Using the app

The sidebar has five pages: Dashboard, Devices, Connection, Live logs and Settings.

### Connection

| Field | Example |
|---|---|
| ERPNext URL | `https://erp.yourcompany.com` (no trailing slash) |
| API key | from the ERPNext user |
| API secret | from the ERPNext user |

Click **Test ERPNext** (this doesn't create any records). A working setup shows *Connected successfully as: &lt;your API user&gt;*. Then click **Save connection**.

![Connection page](docs/screenshots/1797576438064_image.png)

A successful test looks like this:

![ERPNext connection test passed](docs/screenshots/1797578235012_image.png)

### Devices

Click **Add device** and fill in:

| Field | Notes |
|---|---|
| Device ID | Unique name, letters and numbers only, **no spaces**, e.g. `FrontDoor` |
| LAN IP / hostname | e.g. `192.168.1.201` |
| Device type | `zkteco` or `hikvision` |
| Port | ZKTeco `4370`, Hikvision `80` (or `443` for HTTPS) |
| Username / Password | Hikvision only: the device's admin login |
| Hikvision major / minor | Event type filter; leave at `5` / `0` unless told otherwise |
| ERPNext shift | Exact Shift Type name (optional) |
| Punch direction | `None` (recommended; ERPNext shifts decide IN/OUT), `IN` or `OUT` for an entry-only or exit-only door. `AUTO` only works with ZKTeco in/out codes; on Hikvision it behaves like `None`. |
| Clear device records after successful push | ⚠️ Leave **off** unless you are sure. It deletes punches from the device. |

Example of a Hikvision device on a direct cable (factory IP `192.0.0.64`). Use an ID without spaces, such as `FrontDoor`, and *Punch direction* `None`:

<img src="docs/screenshots/1797580001527_image.png" alt="Add device dialog" width="420">

Click **Save**. The device appears in the list, and its **Status** turns **Online** when the PC can reach it:

![Device list with device online](docs/screenshots/1797580009837_image.png)

Select the device's row and click **Test selected**. A Hikvision device should answer *Hikvision device responded successfully*:

![Device test passed](docs/screenshots/1797580146215_image.png)

Then click **Save configuration**. You'll see *Configuration saved*:

![Configuration saved](docs/screenshots/1797580152109_image.png)

### Dashboard

- **Sync now**: one-off sync of new punches.
- **Backfill device data**: re-reads older data from the devices (for example, after first install). Use it together with *Import start date* in Settings.
- **Start service / Stop service**: turns on timed syncing every *Pull frequency* minutes.
- **Open live logs**: jumps to the Live logs page.

After a **Sync now**, the dashboard shows the device count, the **Last successful sync** time, the number of errors, and each device's last sync and status:

![Dashboard after a manual sync](docs/screenshots/1797580159133_image.png)

Reading the cards:

- **Service: Stopped** means automatic syncing is off. You can still sync by hand with **Sync now**. Click **Start service** to turn on automatic syncing every *Pull frequency* minutes; the card then shows **Running** and the bottom-left shows a green **● Service running**.
- From **v1.1.0** the small captions under the cards are live: how many devices are online, how long ago the last sync ran, whether any errors are logged, and when the next automatic sync is due (for example *every 15 min · next ~14:30*). In v1.0.0 they were fixed labels.

### Live logs

Pick a log from the drop-down: **Service log** (`logs.log`), **Error log** (`error.log`), the manual sync and worker consoles, and an **ERPNext audit** log per device. Check here first when something isn't syncing.

A healthy Hikvision sync in the **Service log** looks like this (example values, one block per sync):

```
INFO Cleared for lift off!
INFO Processing Device: FrontDoor
INFO Hikvision returned 2 attendance event(s) for device FrontDoor between 2026-12-18 12:05:56 and 2026-12-18 14:06:56: 1001 at 2026-12-18 13:41:07 (serial 812), 1002 at 2026-12-18 13:52:30 (serial 813)
INFO Hikvision search status for device FrontDoor: OK (total matches: 2)
INFO Successfully processed Device: FrontDoor
INFO Mission Accomplished!
```

How to read it:

| Line | Meaning |
|---|---|
| `Hikvision returned N attendance event(s) … between A and B` | The punches the device sent for that time window. `A` and `B` should be recent times in your local time zone. |
| `Hikvision search status … OK` / `MORE` (total matches: N) | The device found N events (from v1.0.0). |
| `… NO MATCH (total matches: 0)` | The device has no punches in that window. Check the device clock and its own Event Search. |
| `No new attendance records found` | Nothing new to send. Normal when nobody has punched since the last sync. |
| `Successfully processed Device` / `Mission Accomplished!` | The sync finished. Each punch sent is now an Employee Checkin in ERPNext. |
| `Skipped N Hikvision events without valid employee attendance data` | Events with no Employee No. (for example door alarms or failed face matches). Usually harmless. |

The **Error log** should be empty. A *No Employee found* line there means a person's Employee No. on the device isn't set as an **Attendance Device ID** in ERPNext. The **ERPNext audit** log shows the exact request and result for each check-in sent.

### Settings

See [Settings reference](#settings-reference). Click **Save settings** after changing anything. If the service is running, it restarts automatically so the new settings take effect (from v1.1.0).

![Settings page](docs/screenshots/1797576457496_image.png)

---

## First sync checklist

1. The PC's and the device's **time zone and clock** are correct ([details](#clocks-and-time-zone-pc-and-device)).
2. **Connection** page: test passes, connection saved.
3. **Devices** page: device added, **Test selected** passes, **Save configuration** clicked.
4. **Settings** page: **Import start date** set (for example `20261201`), **Save settings** clicked.
5. At least one employee in ERPNext has an **Attendance Device ID** matching their number on the device.
6. That person punches on the device. Click **Sync now** on the Dashboard.
7. Check **Employee Checkin** in ERPNext for the new record, and **Live logs → error.log** in the app if it's missing.
8. Once it works, click **Start service** and set up [auto start](#start-automatically-with-windows).

---

## Settings reference

| Setting | Default | Meaning |
|---|---|---|
| Pull frequency (minutes) | 60 | How often the service syncs |
| Import start date (YYYYMMDD) | empty | Only push punches after this date. Format `YYYYMMDD`, e.g. `20260101`. Useful when the device holds years of old punches. |
| Hikvision late-event overlap (minutes) | 240 | Re-reads this window on each Hikvision sync to catch late events |
| Archive logs after (MB) | 2 | A log file is archived when it reaches this size |
| Delete archived logs after (days) | 30 | Archived logs older than this are deleted |
| Start the sync service when the app opens | off | From v1.1.0. Starts automatic syncing as soon as the app opens |
| Start Attendance Sync when Windows starts | off | From v1.1.0. Opens the app in the tray when the user signs in to Windows |

For daily use, set **Pull frequency** to 5–15 minutes. 1 minute is handy while testing but adds load on the device and ERPNext.

These errors from ERPNext are ignored by default, and the sync continues:
1. No employee found for the device user ID
2. Employee is inactive
3. Duplicate Employee Checkin

---

## Where files are stored

When running the EXE, everything is under:

```
%LOCALAPPDATA%\AttendanceSync\
├── local_config.py      ← all settings, devices and credentials
└── logs\                ← logs.log, error.log, status.json, archives
```

- To **move a setup to another PC**, copy `local_config.py` into the same folder on the new PC.
- To **start fresh**, close the app (tray → Exit) and delete the folder.
- `local_config.py` holds the API secret and device passwords in **plain text**. Don't share it, and limit who can log in to the PC.

---

## Troubleshooting

| Problem | What to check |
|---|---|
| Device shows offline / test fails | PC and device in the same IP range? `ping` the IP (see [Connect the device to the PC](#connect-the-device-to-the-pc)). Correct port? Firewall allowing outbound to that port? For Hikvision, check username/password and that ISAPI is enabled. |
| ERPNext test fails | URL correct (with `https://`)? Key/secret correct? User has the permissions above? |
| Punches not appearing in ERPNext | Look at **Live logs → error.log**. Most often the employee's *Attendance Device ID* doesn't match the device user ID. |
| Old punches flooding in | Set **Import start date**. |
| Sync stopped after reboot | Turn on both **Automation** options in Settings (v1.1.0+). On v1.0.0, open the app and click **Start service**. See [Start automatically with Windows](#start-automatically-with-windows). |
| Settings changed but the service still uses the old ones | On v1.0.0, click **Stop service** then **Start service** after saving. v1.1.0 restarts it for you. |
| Duplicate check-ins after deleting logs | Deleting `logs\status.json` makes the app re-send punches; duplicates are ignored by default. |
| Ethernet shows *Unidentified network*, 0 packets received | Direct cable with the PC and device in different IP ranges. Set a static IP on the PC's Ethernet in the device's range ([Option B](#option-b-cable-straight-from-the-device-to-the-pc)). |
| ERPNext stops working after setting a static IP | A default gateway or DNS was entered on the Ethernet adapter. Leave them blank so internet stays on Wi-Fi. |
| Sync runs with 0 errors but today's punches never arrive, or check-in times are hours off | The PC's time zone or clock is wrong. Fix it in Windows **Date & time** settings ([details](#clocks-and-time-zone-pc-and-device)), then **Sync now** again. |
| Antivirus deletes the EXE | Add an exclusion. This is common with PyInstaller apps. |

---

## Building the EXE

### Automatically (GitHub Actions)

`.github/workflows/build-exe.yml` builds `AttendanceSync.exe` on a Windows runner:

- on every push to `new-ui`
- manually from **Actions → Build Windows EXE → Run workflow**
- on a tag like `v1.0.0`, which also creates a **Release** with the EXE attached. Before tagging, set `APP_VERSION` in `version.py` to the same number. The easiest way is **Releases → Draft a new release**, create the tag on `new-ui`, and publish; or from the command line:

```bash
git tag v1.0.0
git push origin v1.0.0
```

### Manually (on Windows)

Requires Python 3.10 or 3.11 (64-bit).

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
build_exe.bat
```

The output is `dist\AttendanceSync.exe`.

---

## Running from source (developers)

```bash
python -m venv venv
# Windows: venv\Scripts\activate    Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python gui.py
```

When run from source, `local_config.py` and `logs/` live in the project folder (copied from `local_config.py.template` on first run).

Headless / CLI use: fill in `local_config.py` by hand and run `python erpnext_sync.py`. A classic Windows service wrapper is available via `pip install pywin32` and `python erpnext_sync_win.py install` (service name `ERPNextBiometricPushService`).

### Project layout

| File | Purpose |
|---|---|
| `gui.py` | Desktop app (PyQt5) |
| `erpnext_sync.py` | Sync engine: reads devices, posts to ERPNext |
| `hikvision.py` | Hikvision ISAPI client |
| `sync_worker.py` | Runs sync in a background process |
| `config_manager.py` | Finds/creates `local_config.py` |
| `local_config.py.template` | Config template |
| `version.py` | App version shown in the sidebar; match it to the release tag |
| `build_exe.bat` | Local EXE build script |

---

## License

GNU General Public License v3.0. See [LICENSE](LICENSE).
