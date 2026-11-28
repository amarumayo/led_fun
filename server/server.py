from flask import Flask, request, jsonify
from datetime import datetime, timezone

from server.temperature_repository import TemperatureRepository, TemperatureModel

app = Flask(__name__)
repo = TemperatureRepository()


@app.route('/temperature', methods=['POST'])
def receive_temperature():
    data = request.get_json(silent = True)

    if not data or 'temp_c' not in data:
        return jsonify({'error': 'Missing temp_c'}), 400

    try:
        temp = TemperatureModel(
            timestamp=datetime.now(timezone.utc),
            temp_c=float(data['temp_c'])    
        )
        record_id = repo.post(temp)
        return jsonify({
            'status': 'saved', 
            'id': record_id, 
            'temp_c': temp.temp_c 
        }), 201

    except (TypeError, ValueError) as error:
        return jsonify({'error': str(error)}), 400

if __name__ == '__main__':
    # repo.delete_all()
    # print("Database cleared!")
    app.run(host='0.0.0.0', port=5000, threaded=False)
    
