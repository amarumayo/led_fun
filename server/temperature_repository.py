from pathlib import Path
import sqlite3
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass


@dataclass
class SensorMinMax24h:
    sensor_id: str
    min_temp_c: float | None
    max_temp_c: float | None
    sample_count: int

@dataclass
class TemperatureModel:
    sensor_id: str
    timestamp: datetime 
    temp_c: float

    def __post_init__(self):

        if not isinstance(self.sensor_id, str) or not self.sensor_id.strip():
            raise ValueError("sensor_id must be a non-empty string")
        self.sensor_id = self.sensor_id.strip()
        
        if not isinstance(self.timestamp, datetime):
            raise TypeError("timestamp must be a datetime")

        if isinstance(self.temp_c, bool) or not isinstance(self.temp_c, (int, float)):
            raise TypeError("temp_c must be a number")

        if not -273.15 <= self.temp_c <= 1000:
            raise ValueError("temp_c is outside the valid range")

        self.temp_c = float(self.temp_c)


class TemperatureRepository:
    def __init__(self, db_name='data/temps.db'):
        db_path = Path(db_name)
        if db_path.parent and str(db_path.parent) != '.':
            db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row
        self._create_table()

    def _create_table(self):
        with self.conn:
            self.conn.execute(
                '''
                    CREATE TABLE IF NOT EXISTS temperature(
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        sensor_id TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        temp_c REAL NOT NULL
                    )
                '''
            )

            self.conn.execute(
                '''
                    CREATE INDEX IF NOT EXISTS idx_temperature_sensor_id
                    ON temperature (sensor_id, id DESC)
                '''
            )

    def _row_to_model(self, row: sqlite3.Row) -> TemperatureModel:
        return TemperatureModel(
            sensor_id=row["sensor_id"], 
            timestamp=datetime.fromisoformat(row["timestamp"]),
            temp_c=row["temp_c"],
        )       


    def post(self, temp: TemperatureModel) -> int:
        with self.conn:
            cursor = self.conn.execute(
                '''
                    INSERT into temperature (sensor_id, timestamp, temp_c) 
                    VALUES (?, ?, ?)
                ''', 
                (temp.sensor_id, temp.timestamp.isoformat(), temp.temp_c)
            )
        return cursor.lastrowid

    def get_latest(self) -> TemperatureModel | None:
        with self.conn:
            cursor = self.conn.execute(
                '''
                    SELECT sensor_id, timestamp, temp_c
                    FROM temperature
                    ORDER BY id DESC
                    LIMIT 1
                '''
            )
        record = cursor.fetchone()
        return self._row_to_model(record) if record else None

    def get_latest_by_sensor(self, sensor_id:str) -> TemperatureModel | None:
        with self.conn:
            cursor = self.conn.execute(
                '''
                    SELECT sensor_id, timestamp, temp_c
                    FROM temperature
                    WHERE sensor_id = ?
                    ORDER BY id DESC
                    LIMIT 1
                ''', 
                (sensor_id.strip(),),
            )
        record = cursor.fetchone()
        return self._row_to_model(record) if record else None

    def get_latest_all(self) -> list[TemperatureModel]:
        with self.conn:
            cursor = self.conn.execute("""
                            SELECT t.sensor_id, t.timestamp, t.temp_c
                            FROM temperature t
                            INNER JOIN (
                                SELECT sensor_id, MAX(id) AS max_id
                                FROM temperature
                                GROUP BY sensor_id
                            ) latest ON t.id = latest.max_id
                            ORDER BY t.sensor_id ASC
                        """)
            rows = cursor.fetchall()
            return [self._row_to_model(row) for row in rows]

    def get_by_id(self, record_id: int) -> TemperatureModel | None:
        with self.conn:
            cursor = self.conn.execute(
                '''
                    SELECT sensor_id, timestamp, temp_c 
                    FROM temperature 
                    WHERE id = ?
                ''', (record_id, )
            )
        record = cursor.fetchone()
        return self._row_to_model(record) if record else None

    def delete_all(self) -> int:
        with self.conn:
            cursor = self.conn.execute(
                '''
                    DELETE FROM temperature
                '''
            )
        return cursor.rowcount

    def delete_by_id(self, record_id: int) -> int:
        with self.conn:
            cursor = self.conn.execute(
                '''
                    DELETE FROM temperature
                    WHERE id = ?
                ''', 
                (record_id,)
            )
        return cursor.rowcount

    def get_min_max_24_hour_readings_by_sensor(self) -> dict[str, SensorMinMax24h]:
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()        
        
        with self.conn:
            cursor = self.conn.execute(
                '''
                    SELECT sensor_id, 
                    MIN(temp_c) AS min_temp_c, 
                    MAX(temp_c) AS max_temp_c,
                    COUNT(*) AS sample_count
                    FROM temperature
                    WHERE sensor_id IN ('inside', 'outside')
                        AND timestamp >= ?
                    GROUP BY sensor_id
                                        
                ''', (cutoff,),
            )
            rows = cursor.fetchall()
        results: dict[str, SensorMinMax24h] = {}
        for row in rows:
            results[row["sensor_id"]] = SensorMinMax24h(
                sensor_id=row["sensor_id"],
                min_temp_c=row["min_temp_c"],
                max_temp_c=row["max_temp_c"],
                sample_count=row["sample_count"],
            )
        return results
