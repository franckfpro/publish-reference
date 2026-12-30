import os
import socket

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def index():
    return jsonify(
        {
            "routes": ["/hostname", "/env"],
        }
    )


@app.route("/hostname")
def hostname():
    return jsonify({"hostname": socket.gethostname()})


@app.route("/env")
def env():
    return jsonify({"ENV": os.environ.get("ENV", "non definie")})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
