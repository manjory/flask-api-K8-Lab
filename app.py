import random
import time

from flask import Flask, jsonify

# app = Flask(__name__)
# VERSION = os.getenv("VERSION", "v1")
#
# @app.route("/")
# def home():
#     return f"Hello from {VERSION}\n"
#
# @app.route("/health")
# def health():
#     if VERSION == "v2" and random.random() < 0.3:
#         return "error", 500
#     return "ok", 200

import os
os._exit(1)

app= Flask(__name__)

@app.route("/health", methods=["GET"])
def health():
    if random.random() < 0.3:
        return "error", 500
    return jsonify(status="ok"), 200

@app.route("/process", methods=["GET"])
def process():
    time.sleep(0.1)
    return jsonify(status="Success"), 200

# if __name__ == "__main__":
#     app.run(host="0.0.0.0", port=8080)
