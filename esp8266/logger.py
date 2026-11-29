import os
import time

class Logger:

    def __init__(
        self, filename="esp8266.log", 
        max_size=32768, backup="esp8266.log.1"
    ):
        self.filename = filename
        self.max_size = max_size
        self.backup = backup
        self.elapsed = 0

    def _timestamp(self):
        hours = self.elapsed // 3600
        minutes = (self.elapsed % 3600) // 60
        seconds = self.elapsed % 60
        return "{:04d}:{:02d}:{:02d}".format(
            hours, minutes, seconds
    )

    def _rotate(self):
        
        try:
            size = os.stat(self.filename)[6]
            if size >= self.max_size:
                try:
                    os.remove(self.backup)
                except OSError:
                    pass
                     
                os.rename(self.filename, self.backup)
        
        except OSError:
            pass

    def log(self, level, message):
        
        try:
            entry = "[{}] {} {}\n".format(
                self._timestamp(), level, message
            )

            self._rotate()

            file = open(self.filename, "a")
            file.write(entry)
            file.close()
            print(entry.strip())
        except Exception as e:
            print("Logger error:", e)

    def info(self, message):
        self.log("INFO", message)
    
    def warning(self, message):
        self.log("WARNING", message)

    def error(self, message):
        self.log("ERROR", message)
    
    def tick(self, seconds=1):
        self.elapsed += seconds




