import json
import os
from flask import Flask, jsonify

app = Flask(__name__)

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json')


def read_data():
    with open(DATA_FILE, 'r') as f:
        return json.load(f)
    

@app.route("/api", methods=["GET"])
def get_api_data():

    try:
        data = read_data()
        return jsonify(data), 200
    except FileNotFoundError:
        return jsonify({"error": "Data file not found"}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Error decoding JSON data"}), 500
    
@app.route("/", methods=["GET"])
def index():
    return jsonify({"message": "Welcome to the Flask API!. hit /api to get data"}), 200

if __name__ == "__main__":
    app.run(debug=True)