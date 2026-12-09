# Version Info

----1.2.0----
Adds multi-sensor support (`inside` / `outside`) and Tailscale access notes
----1.1.0----
Adds get repository
Updates reading frequency to 60 seconds
----1.0.0----
MVP release

# Temperature Monitoring Project

A Raspberry Pi and ESP8266 temperature monitoring system using MicroPython, DS18B20 temperature sensors, Flask, and SQLite.

## Project Structure

```
temp/
├── server/
│   ├── __init__.py
│   ├── server.py
│   └── temperature_repository.py
├── esp8266/
│   ├── main.py
│   ├── logger.py
│   └── devices/
│       ├── indoor_sensor/
│       │   └── device_id.py
│       └── outdoor_sensor/
│           └── device_id.py
├── data/
│   └── temps.db
├── logs/
├── .gitignore
├── .venv/
└── requirements.txt

```

## Hardware

* Two ESP8266 boards running MicroPython (`inside` and `outside` nodes).

* DS18B20 temperature sensor per node.

* Sensor DATA connected to GPIO4 (D2).

* Sensor GND connected to GND.

* Sensor VCC connected to 3.3V.

* Pull-up resistor between DATA and 3.3V.

## Network Configuration

| Device / Role | Addressing & Endpoint | Notes | 
| ----- | ----- | ----- | 
| Indoor ESP8266 (`sensor_id`: `inside`) | DHCP (LAN) | POSTs readings to `http://10.0.0.120:5000/temperature` every 60 seconds | 
| Outdoor ESP8266 (`sensor_id`: `outside`) | DHCP (LAN) | POSTs readings to `http://10.0.0.120:5000/temperature` every 60 seconds | 
| Raspberry Pi (Flask API & SQLite) | LAN: `http://10.0.0.120:5000`  Tailscale: `http://100.78.154.36:5000` | Hosts `/temperature` and stores readings in `data/temps.db`; remote clients (such as the Flutter app off-LAN) reach the API over Tailscale | 

Flask API:

`http://10.0.0.120:5000/temperature`

Each ESP8266 sends temperature readings every 60 seconds.

## Updating the ESP8266 MicroPython Code

The ESP8266 automatically executes `main.py` whenever it powers up.

The local development files live under `esp8266/`:

* `esp8266/main.py`

* `esp8266/logger.py`

* `esp8266/devices/indoor_sensor/device_id.py`

* `esp8266/devices/outdoor_sensor/device_id.py`

The copy running on each ESP8266 is stored in its internal flash memory.

**Important:** Editing local files does not automatically update the microcontroller. You must upload them. Also unplug any other ESP8266 board first so `mpremote` targets the intended device.

### 1. Connect the ESP8266

Connect the target ESP8266 using a USB data cable.

A power-only USB cable will not work for uploading code.

### 2. Open a terminal

Navigate to the project directory:

```
cd ~/Documents/projects/python/temp

```

### 3. Activate the virtual environment

```
source .venv/bin/activate

```

Check that the correct Python environment is active:

```
which python
which mpremote

```

Both should point inside:

`.venv/bin/`

### 4. Identify the USB connection

Run:

```
ls /dev/ttyUSB*

```

The ESP8266 should normally appear as:

`/dev/ttyUSB0`

If it appears under a different device name, use that name in the following commands.

### 5. Upload Files and Reset the Board

Run these commands from the project root:

```
# Copy shared MicroPython files from esp8266/
mpremote connect /dev/ttyUSB0 cp esp8266/main.py :main.py
mpremote connect /dev/ttyUSB0 cp esp8266/logger.py :logger.py

# Copy EITHER outdoor OR indoor device_id.py onto the board's root as :device_id.py
mpremote connect /dev/ttyUSB0 cp esp8266/devices/outdoor_sensor/device_id.py :device_id.py
# mpremote connect /dev/ttyUSB0 cp esp8266/devices/indoor_sensor/device_id.py :device_id.py

# Reset the board to run the updated code
mpremote connect /dev/ttyUSB0 reset

```

This copies `main.py`, `logger.py`, and the chosen `device_id.py` into the root directory of the ESP8266 filesystem and restarts the board.

### 6. Verify the Upload

Inspect the files stored on the ESP8266:

```
mpremote connect /dev/ttyUSB0 ls

```

You should see `main.py`, `logger.py`, and `device_id.py` on the device.

You can also open the MicroPython REPL:

```
mpremote connect /dev/ttyUSB0

```

Use `Ctrl+]` to exit the REPL.

## Starting the Raspberry Pi Flask Server

Navigate to the project directory:

```
cd ~/Documents/projects/python/temp

```

Activate the virtual environment:

```
source .venv/bin/activate

```

Start Flask:

```
python -m flask --app server.server run --host=0.0.0.0 --port=5000

```

The server should be accessible on the LAN at:

`http://10.0.0.120:5000`

And over Tailscale at:

`http://100.78.154.36:5000`

Keep the terminal open while running the development server.

## Verifying Temperature Readings

Each ESP8266 should send a temperature reading every 60 seconds.

Successful requests should produce an HTTP 201 response in the Flask terminal/logs.

The API accepts JSON in this format:

```
{
    "sensor_id": "inside",
    "temp_c": 23.5
}

```

The Raspberry Pi stores readings in:

`data/temps.db`

**Important:** Never delete or recreate this database when updating the ESP8266 code.

## Important Notes

* Always edit the local files under `esp8266/` rather than editing directly on the board.

* Unplug other ESP8266 boards before flashing so you don't overwrite the wrong sensor's `device_id.py`.

* Upload changes with `mpremote` and reset the board afterward.

* The ESP8266 can operate independently using a USB power supply after programming.

* USB data connectivity is required for USB-based updates.

* Sensors must reach the Raspberry Pi over the local network, while remote clients (such as the Flutter app) can connect over Tailscale.

* Keep the SQLite database intact when making project changes.

## Quick Update Reference

For future updates to a single board, run:

```
cd ~/Documents/projects/python/temp
source .venv/bin/activate

mpremote connect /dev/ttyUSB0 cp esp8266/main.py :main.py
mpremote connect /dev/ttyUSB0 cp esp8266/logger.py :logger.py
mpremote connect /dev/ttyUSB0 cp esp8266/devices/indoor_sensor/device_id.py :device_id.py
mpremote connect /dev/ttyUSB0 reset

```

Swap in `esp8266/devices/outdoor_sensor/device_id.py` if flashing the outdoor sensor.