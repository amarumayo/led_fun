import argparse
from flask import Flask, request, jsonify
from datetime import datetime, timezone

from server.server_logger import ServerLogger
from server.temperature_repository import (
    TemperatureRepository, TemperatureModel
)

class TemperatureServer:

    def __init__(self):
        self.app = Flask(__name__)
        self.repo = TemperatureRepository()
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

    def receive_temperature(self):
        data = request.get_json(silent=True)

        if not data or 'temp_c' not in data:
            return jsonify({'error': 'Missing temp_c'}), 400

        try:
            temp = TemperatureModel(
                timestamp=datetime.now(timezone.utc),
                temp_c=float(data['temp_c'])    
            )
            record_id = self.repo.post(temp)
            
            self.logger.info(
                f"Temperature received: {temp.temp_c:.2f} °C | ID: {record_id}"
            )
            
            return jsonify({
                'status': 'saved', 
                'id': record_id, 
                'temp_c': temp.temp_c 
            }), 201

        except (TypeError, ValueError) as error:
            return jsonify({'error': str(error)}), 400

    def get_latest_temperature(self):
        latest=self.repo.get_latest()

        if latest is None:
            return None

        return jsonify({
            'id': latest.id, 
            'timestamp': latest.timestamp.isoformat(),
            'temp_c': latest.temp_c
        }), 200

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
    args = parser.parse_args()
    server = TemperatureServer()

    if args.clear_db:
        server.clear_db()

    server.run()

if __name__ == '__main__':
    main()        
