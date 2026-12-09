
import network
import machine
import onewire
import ds18x20
import urequests
import time

from logger import Logger

try:
    from device_id import SENSOR_ID
except ImportError:
    SENSOR_ID = 'outside'


# set duration of readings in seconds
READING_DURATION = 60

# Wi-Fi settings
WIFI_SSID = "CEPMurray_2.4"
WIFI_PASSWORD = "12345678"

# Raspberry Pi server
SERVER_URL = "http://10.0.0.120:5000/temperature"

# Initialize logger
logger = Logger()

# Sensor setup
ds = ds18x20.DS18X20(
    onewire.OneWire(machine.Pin(4))
)

wlan = network.WLAN(network.STA_IF)
wlan.active(True)


def connect_wifi():
    if wlan.isconnected():
        return True

    logger.info("Connecting to Wi-Fi...")


    try:
        wlan.active(True)
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        for attempt in range(15):
            if wlan.isconnected():
                logger.info(
                    "Wi-Fi connected: {}".format(wlan.ifconfig())
                )
                return True

            time.sleep(1)
            logger.tick(1)

    except Exception as e:
        logger.error(
            "Wi-Fi error: {}".format(e)
        )

    logger.warning("Wi-Fi unavailable. Will retry.")
    return False

# Startup
logger.info("ESP8266 temperature monitor started")

# Main loop
while True:

    try:
        # Ensure Wi-Fi connection
        if not connect_wifi():
            time.sleep(5)
            logger.tick(5)
            continue

        # Find sensor if necessary
        sensors = ds.scan()

        if not sensors:
            logger.error("Temperature sensor not found.")
            time.sleep(5)
            logger.tick(5)
            continue

        sensor = sensors[0]

        # Read temperature
        ds.convert_temp()
        time.sleep_ms(750)
        
        temp = ds.read_temp(sensor)

        logger.info(
            "[{}] Temperature: {:.2f} C".format(SENSOR_ID, temp)
        )

        # Send to server
        response = None

        try:
            response = urequests.post(
                SERVER_URL,
                json={
                    "sensor_id": SENSOR_ID,
                    "temp_c": temp,
                }
            )
            status = response.status_code

            if 200 <= status < 300:

                logger.info(
                    "[{}] Reading submitted. HTTP {}".format(SENSOR_ID, status)
                )

            else:

                logger.error(
                    "[{}] Server returned HTTP {}".format(SENSOR_ID, status)
                )

        finally:
            if response is not None:
                response.close()

    except Exception as e:
        logger.error(
            "Monitoring error: {}".format(e)
        )

    # Wait before next reading
    time.sleep(READING_DURATION)
    logger.tick(READING_DURATION)