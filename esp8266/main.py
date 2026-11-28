
import network
import machine
import onewire
import ds18x20
import urequests
import time

# Wi-Fi settings
WIFI_SSID = "CEPMurray_2.4"
WIFI_PASSWORD = "12345678"

# Raspberry Pi server
SERVER_URL = "http://10.0.0.120:5000/temperature"

# Sensor setup
ds = ds18x20.DS18X20(
    onewire.OneWire(machine.Pin(4))
)

wlan = network.WLAN(network.STA_IF)
wlan.active(True)


def connect_wifi():
    if wlan.isconnected():
        return True

    print("Connecting to Wi-Fi...")

    try:
        wlan.active(True)
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        for attempt in range(15):
            if wlan.isconnected():
                print("Wi-Fi connected:", wlan.ifconfig())
                return True

            time.sleep(1)

    except Exception as e:
        print("Wi-Fi error:", e)

    print("Wi-Fi unavailable. Will retry.")
    return False


# Main loop
while True:

    try:
        # Ensure Wi-Fi connection
        if not connect_wifi():
            time.sleep(5)
            continue

        # Find sensor if necessary
        sensors = ds.scan()

        if not sensors:
            print("Temperature sensor not found.")
            time.sleep(5)
            continue

        sensor = sensors[0]

        # Read temperature
        ds.convert_temp()
        time.sleep_ms(750)

        temp = ds.read_temp(sensor)

        print("Temperature:", temp, "C")

        # Send to server
        response = None

        try:
            response = urequests.post(
                SERVER_URL,
                json={"temp_c": temp}
            )

            print("Server response:", response.status_code)

        finally:
            if response is not None:
                response.close()

    except Exception as e:
        print("Error:", e)

    # Wait before next reading
    time.sleep(10)
