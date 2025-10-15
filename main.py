from flask import Flask, render_template, request, jsonify
from pymongo import MongoClient
import subprocess, os, signal

app = Flask(__name__)


client = MongoClient("mongodb://localhost:27017/")
db = client["overlay_db"]
collection = db["overlays"]

STATIC_FOLDER = "static"
STREAM_PATH = os.path.join(STATIC_FOLDER, "livestream.m3u8")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start-stream', methods=['POST'])
def start_stream():
    data = request.json
    rtsp_url = data.get('rtsp_url')

    
    subprocess.call("taskkill /IM ffmpeg.exe /F", shell=True)

   
    os.makedirs(STATIC_FOLDER, exist_ok=True)

    
    command = [
        'ffmpeg', '-i', rtsp_url,
        '-f', 'hls', '-hls_time', '2', '-hls_list_size', '5',
        '-hls_flags', 'delete_segments', STREAM_PATH
    ]
    subprocess.Popen(command)
    return jsonify({"message": "Streaming started", "url": "/static/livestream.m3u8"})



@app.route('/api/overlays', methods=['GET'])
def get_overlays():
    overlays = list(collection.find({}, {"_id": 0}))
    return jsonify(overlays)

@app.route('/api/overlays', methods=['POST'])
def add_overlay():
    data = request.json
    collection.insert_one(data)
    return jsonify({"message": "Overlay added"})

@app.route('/api/overlays/<name>', methods=['PUT'])
def update_overlay(name):
    data = request.json
    collection.update_one({"name": name}, {"$set": data})
    return jsonify({"message": "Overlay updated"})

@app.route('/api/overlays/<name>', methods=['DELETE'])
def delete_overlay(name):
    collection.delete_one({"name": name})
    return jsonify({"message": "Overlay deleted"})

if __name__ == '__main__':
    app.run(debug=True)
