
from datetime import datetime, timezone
from time import sleep, monotonic

from temp_sensor import TempSensor
from flashing_led import FlashingLED
from temperature_repository import TemperatureRepository, TemperatureModel

if __name__ == '__main__':

    INTERVAL = 10
    
    led = FlashingLED(17)
    repo = TemperatureRepository()
    repo.delete_all()
    sensor = TempSensor()

    next_reading = monotonic()

    while True: 
        next_reading += INTERVAL
        
        temp_c = sensor.read_temp()

        if temp_c is not None:
            timestamp = datetime.now(timezone.utc)
            repo.post(TemperatureModel(timestamp=timestamp, temp_c=temp_c))
            led.on()
            sleep(1)
            led.off()
        else:
            print("Invalid reading skipping")
        
        sleep(max(0, next_reading - monotonic()))