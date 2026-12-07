
# Version Info

----1.1.0----
Adds get repository
updates frequency of readings
----1.0.0 ---- 
MVP release




# Temperature Monitoring Project

A Raspberry Pi and ESP8266 temperature monitoring system using MicroPython, a DS18B20 temperature sensor, Flask, and SQLite.

## Project Structure

```text
temp/
├── server/
│   ├── __init__.py
│   ├── server.py
│   └── temperature_repository.py
├── esp8266/
│   └── main.py
├── data/
│   └── temps.db
├── logs/
├── .gitignore
├── .venv/
└── requirements.txt
```

## Hardware

- ESP8266 running MicroPython.
- DS18B20 temperature sensor.
- Sensor DATA connected to GPIO4 (D2).
- Sensor GND connected to GND.
- Sensor VCC connected to 3.3V.
- Pull-up resistor between DATA and 3.3V.

## Network Configuration

| Device | IP Address |
|---|---|
| ESP8266 | `10.0.0.90` |
| Raspberry Pi | `10.0.0.120` |

Flask API:

`http://10.0.0.120:5000/temperature`

The ESP8266 sends temperature readings every 10 seconds.

---

## Updating the ESP8266 MicroPython Code

The ESP8266 automatically executes `main.py` whenever it powers up.

The local development copy is:

`esp8266/main.py`

The copy running on the ESP8266 is stored in its internal flash memory.

**Important:** Editing the local file does not automatically update the microcontroller. You must upload it.

### 1. Connect the ESP8266

Connect the ESP8266 to the Raspberry Pi using a USB data cable.

A power-only USB cable will not work for uploading code.

### 2. Open a terminal

Navigate to the project directory:

```bash
cd ~/Documents/projects/python/temp
```

### 3. Activate the virtual environment

```bash
source .venv/bin/activate
```

Check that the correct Python environment is active:

```bash
which python
which mpremote
```

Both should point inside:

`.venv/bin/`

### 4. Identify the USB connection

Run:

```bash
ls /dev/ttyUSB*
```

The ESP8266 should normally appear as:

`/dev/ttyUSB0`

If it appears under a different device name, use that name in the following commands.

### 5. Upload main.py and logger.py

Run this command from the project root:

```bash
mpremote connect /dev/ttyUSB0 fs cp esp8266/main.py :main.py
mpremote connect /dev/ttyUSB0 fs cp esp8266/logger.py :logger.py

```

This copies the local `esp8266/main.py` and `esp8266/logger.py` files into the root directory of the ESP8266 filesystem.

It replaces the previous files on the device.

### 6. Restart the ESP8266

Run:

```bash
mpremote connect /dev/ttyUSB0 reset
```

The ESP8266 will restart and automatically execute its new `main.py`.

### 7. Verify the upload

You can inspect the file stored on the ESP8266:

```bash
mpremote connect /dev/ttyUSB0 fs ls
```

You should see `main.py` in the device filesystem.

You can also open the MicroPython REPL:

```bash
mpremote connect /dev/ttyUSB0
```

Use `Ctrl+]` to exit the REPL.

---

## Starting the Raspberry Pi Flask Server

Navigate to the project directory:

```bash
cd ~/Documents/projects/python/temp
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Start Flask:

```bash
python -m flask --app server.server run --host=0.0.0.0 --port=5000
```

The server should be accessible at:

`http://10.0.0.120:5000`

Keep the terminal open while running the development server.

---

## Verifying Temperature Readings

The ESP8266 should send a temperature reading every 10 seconds.

Successful requests should produce an HTTP 201 response in the Flask terminal.

The API accepts JSON in this format:

```json
{
    "temp_c": 23.5
}
```

The Raspberry Pi stores readings in:

`data/temps.db`

**Important:** Never delete or recreate this database when updating the ESP8266 code.

---

## Important Notes

- Always edit the local `esp8266/main.py` file.
- Upload changes using `mpremote`.
- Restart the ESP8266 after uploading.
- The ESP8266 can operate independently using a USB power supply after programming.
- USB data connectivity is required for USB-based updates.
- The Raspberry Pi and ESP8266 must be connected to the same network.
- Keep the SQLite database intact when making project changes.

## Quick Update Reference

For future updates, these are the only commands normally required:

```bash
cd ~/Documents/projects/python/temp

source .venv/bin/activate

mpremote connect /dev/ttyUSB0 fs cp esp8266/main.py :main.py

mpremote connect /dev/ttyUSB0 reset
```

That's it. The ESP8266 will restart and run the updated program.