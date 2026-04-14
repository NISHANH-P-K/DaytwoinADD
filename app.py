import easyocr
from flask import Flask, render_template, request, jsonify
import pickle
import pytesseract
from PIL import Image
import datetime
import json
import numpy as np

app = Flask(__name__)

model = pickle.load(open("spam_model.pkl", "rb"))

# -----------------------
# SAVE HISTORY
# -----------------------
def save_history(message, result):
    with open("history.json", "r") as f:
        data = json.load(f)

    entry = {
        "message": message,
        "result": result,
        "time": str(datetime.datetime.now())
    }

    data.append(entry)

    with open("history.json", "w") as f:
        json.dump(data, f, indent=4)

# -----------------------
# HOME PAGE
# -----------------------
@app.route('/')
def home():
    return render_template("index.html")

# -----------------------
# TEXT DETECTION
# -----------------------
@app.route('/predict_text', methods=['POST'])
def predict_text():
    message = request.json['message']
    result = model.predict([message])[0]

    result_text = "Spam ❌" if result == 1 else "Not Spam ✅"
    save_history(message, result_text)

    return jsonify({
        "message": message,
        "result": result_text,
        "time": str(datetime.datetime.now())
    })

# -----------------------
# IMAGE DETECTION
# -----------------------
@app.route('/predict_image', methods=['POST'])
def predict_image():
    file = request.files['image']

    image = Image.open(file)
    text = extract_text(np.array(image))

    if text.strip() == "":
        return jsonify({"error": "No text found in image"})

    result = model.predict([text])[0]
    result_text = "Spam ❌" if result == 1 else "Not Spam ✅"

    save_history(text, result_text)

    return jsonify({
        "message": text,
        "result": result_text,
        "time": str(datetime.datetime.now())
    })

# -----------------------
# GET HISTORY
# -----------------------
@app.route('/history')
def history():
    with open("history.json", "r") as f:
        data = json.load(f)
    return jsonify(data)

# -----------------------
# DELETE HISTORY
# -----------------------
@app.route('/delete', methods=['POST'])
def delete():
    indices = request.json['indices']

    with open("history.json", "r") as f:
        data = json.load(f)

    data = [item for i, item in enumerate(data) if i not in indices]

    with open("history.json", "w") as f:
        json.dump(data, f, indent=4)

    return jsonify({"status": "deleted"})

# -----------------------
if __name__ == '__main__':
    app.run(debug=True)