from flask import Flask, jsonify
import random

app = Flask(__name__)

@app.route("/fake_temp")
def fake_sensor():
    return jsonify({
        "temperature": random.randint(60, 80)
    })
app.run(host="0.0.0.0", port=5000)