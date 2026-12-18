from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def index():
	return "<h1>Docker Infrastructure Lab</h1>"

@app.route("/health")
def health():
	return jsonify({"status": "healthy"}), 200


if __name__ == "__main__":
	app.run(host="0.0.0.0", port=8000)
