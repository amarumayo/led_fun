import argparse
from flask import Flask, Response, request, jsonify
from datetime import datetime, timezone

from server.server_logger import ServerLogger
from server.temperature_repository import (
    TemperatureRepository, TemperatureModel
)

class TemperatureServer:

    def __init__(self, db_name='data/temps.db'):
        self.app = Flask(__name__)
        self.repo = TemperatureRepository(db_name=db_name)
        self.logger = ServerLogger()
        self.register_routes()

    def register_routes(self):
        self.app.add_url_rule(
            '/temperature',
            view_func=self.receive_temperature,
            methods=['POST']
        )

        self.app.add_url_rule(
            '/temperature',
            view_func=self.get_latest_temperature,
            methods=['GET']
        )

        self.app.add_url_rule(
            "/temperature/stats/24h", 
            view_func=self.get_min_max_24_hour_readings, 
            methods=['GET']
        )    

    def receive_temperature(self):
        data = request.get_json(silent=True)

        if not data: 
            return jsonify({'error': 'Invalid or missing JSON payload'}), 400

        if 'sensor_id' not in data:
            return jsonify({'error': 'Missing sensor_id'}), 400

        if 'temp_c' not in data:
            return jsonify({'error': 'Missing temp_c'}), 400

        try:
            temp = TemperatureModel(
                sensor_id=data['sensor_id'],
                timestamp=datetime.now(timezone.utc),
                temp_c=float(data['temp_c'])    
            )
            record_id = self.repo.post(temp)
            
            self.logger.info(
                f"[{temp.sensor_id}] Temperature received: {temp.temp_c:.2f} °C | ID: {record_id}"
            )
            
            return jsonify({
                'status': 'saved', 
                'id': record_id, 
                'sensor_id': temp.sensor_id,
                'temp_c': temp.temp_c, 
            }), 201

        except (TypeError, ValueError) as error:
            return jsonify({'error': str(error)}), 400

    def get_latest_temperature(self):
        sensor_id = request.args.get('sensor_id')
        if sensor_id is not None:
            if not sensor_id.strip():
                return jsonify({'error': 'sensor_id cannot be empty'}), 400        
        
            latest=self.repo.get_latest_by_sensor(sensor_id)

            if latest is None:
                return jsonify({'error': f'No readings found for {sensor_id}'}), 404
            
            return (
                jsonify({
                    'sensor_id': latest.sensor_id,
                    'timestamp': latest.timestamp.isoformat(),
                    'temp_c': latest.temp_c
                }), 200
            )

        all_latest = self.repo.get_latest_all()
        if not all_latest:
            return jsonify({'sensors': []}), 200

        return (
            jsonify({
                'sensors': [
                    {
                        'sensor_id': item.sensor_id,
                        'timestamp': item.timestamp.isoformat(),
                        'temp_c': item.temp_c,
                    }
                    for item in all_latest
                ]
            }),
            200,
        )

    def get_min_max_24_hour_readings(self)-> tuple[Response, int]: 
        stats_by_sensor = self.repo.get_min_max_24_hour_readings_by_sensor()
        sensor_id = request.args.get('sensor_id')

        if sensor_id is not None:
            if not sensor_id.strip():
                return jsonify({'error': 'sensor_id cannot be empty'}), 400

            stats = stats_by_sensor.get(sensor_id)
            if stats is None:
                return jsonify({'error': f'No 24h readings found for sensor named "{sensor_id}"'}), 404

            return (
                jsonify({
                    "sensor_id": stats.sensor_id, 
                    "min_temp_c": stats.min_temp_c, 
                    "max_temp_c": stats.max_temp_c, 
                    "sample_count": stats.sample_count,
                }), 200,
            )
        
        return (
            jsonify({
                'sensors': [
                    {
                        "sensor_id": stats.sensor_id, 
                        "min_temp_c": stats.min_temp_c, 
                        "max_temp_c": stats.max_temp_c, 
                        "sample_count": stats.sample_count,
                    }
                    for stats in stats_by_sensor.values()
                ]
            }), 200,
        )
        
    def clear_db(self):
        self.repo.delete_all()

    def run(self, host='0.0.0.0', port=5000):
        
        self.app.run(
            host=host,
            port=port,
            threaded=False
        )


def main():
    parser = argparse.ArgumentParser(
        description='Temperature monitoring server'
    )
    parser.add_argument(
        '--clear-db', 
        action='store_true', 
        help='Clear the temperature database before starting'
    )
    parser.add_argument(
        '--db',
        default='data/temps.db',
        help='Path to SQLite database file (default: data/temps.db)',
    ) 
    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='Port to listen on (default: 5000)',
    )
    args = parser.parse_args()
    server = TemperatureServer(db_name=args.db)

    if args.clear_db:
        server.clear_db()

    server.run(port=args.port)

if __name__ == '__main__':
    main()        
