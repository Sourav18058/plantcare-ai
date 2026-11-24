
import os
import json
from io import BytesIO

import numpy as np
import tensorflow as tf
from flask import Flask, jsonify, render_template, request
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, template_folder="templates", static_folder="static")

# -----------------------------
# 1. Project configuration
# -----------------------------

IMG_SIZE = 224
MODEL_PATH = os.path.join(BASE_DIR, "model", "plant_disease_model.keras")
CLASS_NAMES_PATH = os.path.join(BASE_DIR, "model", "class_names.json")

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB


# -----------------------------
# 2. Load the trained AI model
# -----------------------------

print("Loading plant disease model...")

model = tf.keras.models.load_model(MODEL_PATH)

with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
    class_names = json.load(file)

print("Model loaded successfully!")
print("Number of classes:", len(class_names))


# --------------------------------
# Disease information and advice
# --------------------------------



def get_disease_advice(disease_name):


    name = disease_name.lower().replace("_", " ").replace("-", " ")

    # Healthy plant
    if "healthy" in name:
        return {
            "status": "Healthy",
            "description": "The model identified this leaf as healthy.",
            "actions": [
                "Continue regular plant care.",
                "Monitor the plant for unusual spots or discoloration.",
                "Keep the plant properly watered."
            ],
            "prevention": [
                "Provide suitable sunlight.",
                "Maintain good soil drainage.",
                "Inspect leaves regularly."
            ]
        }

    # Apple diseases
    if "apple scab" in name:
        return {
            "status": "Disease detected",
            "description": "Apple scab is a fungal disease that causes dark, scabby spots on leaves and fruit.",
            "actions": [
                "Remove heavily infected fallen leaves.",
                "Prune to improve air circulation.",
                "Seek locally recommended fungicide guidance."
            ],
            "prevention": [
                "Avoid wetting leaves during watering.",
                "Keep the area around the tree clean.",
                "Choose resistant varieties when planting."
            ]
        }

    if "cedar apple rust" in name:
        return {
            "status": "Disease detected",
            "description": "A fungal disease that can cause orange or yellow spots on apple leaves.",
            "actions": [
                "Remove severely affected leaves where practical.",
                "Inspect nearby juniper plants.",
                "Ask a local horticulture expert about management."
            ],
            "prevention": [
                "Choose resistant apple varieties.",
                "Monitor leaves during wet weather.",
                "Maintain good airflow."
            ]
        }

    # Powdery mildew
    if "powdery mildew" in name:
        return {
            "status": "Disease detected",
            "description": "Powdery mildew is a fungal disease that produces white powder-like patches on leaves.",
            "actions": [
                "Remove badly infected leaves.",
                "Improve airflow around plants.",
                "Use locally approved treatments if necessary."
            ],
            "prevention": [
                "Avoid overcrowding plants.",
                "Keep plants properly spaced.",
                "Monitor new leaf growth."
            ]
        }

    # Bacterial diseases
    if "bacterial spot" in name:
        return {
            "status": "Disease detected",
            "description": "Bacterial spot can cause dark, water-soaked lesions on leaves and fruit.",
            "actions": [
                "Remove severely infected plant material.",
                "Avoid handling plants when they are wet.",
                "Use clean gardening tools."
            ],
            "prevention": [
                "Use healthy seeds and seedlings.",
                "Avoid overhead watering.",
                "Rotate crops where practical."
            ]
        }

    # Late blight
    if "late blight" in name:
        return {
            "status": "Disease detected",
            "description": "Late blight is a serious disease that can cause rapidly spreading dark lesions on leaves.",
            "actions": [
                "Separate affected plants where practical.",
                "Remove infected plant material safely.",
                "Seek prompt local agricultural advice."
            ],
            "prevention": [
                "Avoid prolonged leaf wetness.",
                "Use healthy planting material.",
                "Monitor plants frequently during humid weather."
            ]
        }

    # Early blight
    if "early blight" in name:
        return {
            "status": "Disease detected",
            "description": "Early blight commonly causes brown spots with ring-like patterns on leaves.",
            "actions": [
                "Remove affected lower leaves.",
                "Clear infected plant debris.",
                "Maintain adequate spacing between plants."
            ],
            "prevention": [
                "Rotate crops.",
                "Avoid overhead watering.",
                "Keep foliage dry where possible."
            ]
        }

    # Viral diseases
    if "virus" in name or "mosaic" in name or "yellow leaf curl" in name:
        return {
            "status": "Disease detected",
            "description": "This may be a viral plant disease that causes discoloration, curling or mosaic patterns.",
            "actions": [
                "Separate affected plants where practical.",
                "Remove severely infected plants according to local guidance.",
                "Check for insects that may spread plant viruses."
            ],
            "prevention": [
                "Use healthy planting material.",
                "Control insect vectors using integrated pest management.",
                "Clean gardening tools."
            ]
        }

    # Fallback for other diseases
    return {
        "status": "Possible disease detected",
        "description": "The model detected a possible plant disease. The exact cause should be confirmed.",
        "actions": [
            "Inspect the leaf carefully.",
            "Remove severely damaged leaves if appropriate.",
            "Consult a local agricultural expert."
        ],
        "prevention": [
            "Maintain good plant hygiene.",
            "Avoid excessive watering.",
            "Monitor plants regularly."
        ]
    }

def format_disease_name(raw_name):
    if "___" in raw_name:
        plant, condition = raw_name.split("___", 1)

        plant = plant.replace("_", " ").replace(",", "").strip()
        condition = condition.replace("_", " ").strip()

        return f"{plant.title()} — {condition.title()}"

    return raw_name.replace("_", " ").replace(",", "").strip().title()
# -----------------------------
# 3. Home page
# -----------------------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


# -----------------------------
# 4. Image prediction
# -----------------------------

@app.route("/predict", methods=["POST"])
def predict():

    if "file" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "Please select an image"}), 400

    try:
        # Read uploaded image
        image = Image.open(BytesIO(file.read())).convert("RGB")

        # Resize image to 224 x 224
        image = image.resize((IMG_SIZE, IMG_SIZE))

        # Convert image into NumPy array
        image_array = np.array(image, dtype=np.float32)

        # Normalize pixel values between 0 and 1
        image_array = image_array / 255.0

        # Add batch dimension
        image_array = np.expand_dims(image_array, axis=0)

        # Predict disease
        print("PREDICTION STARTED", flush=True)

        predictions = model.predict(processed_image)

        print("PREDICTION COMPLETED", flush=True)

        predicted_index = int(np.argmax(predictions[0]))

        disease_name = class_names[predicted_index]

        confidence = float(predictions[0][predicted_index]) * 100

        # Return top 3 predictions
        top_indices = np.argsort(predictions[0])[-3:][::-1]

        top_predictions = []

        for index in top_indices:
            top_predictions.append({
                "disease": class_names[int(index)],
                "confidence": round(
                    float(predictions[0][index]) * 100, 2
                )
            })

        advice = get_disease_advice(disease_name)
        if confidence < 60:
            advice["status"] = "Uncertain prediction"
            advice["description"] = (
            "The model is not sufficiently confident. "
            "Try uploading a clearer image of a single leaf. "
            "The result is not a confirmed diagnosis."
        )
        return jsonify({
            "success": True,
            "disease": format_disease_name(disease_name),
            "confidence": round(confidence, 2),
            "top_predictions": [
                {
                    "disease": format_disease_name(item["disease"]),
                    "confidence": item["confidence"]
                }
                for item in top_predictions
            ],
            "advice": advice
        })
    except Exception as error:
        return jsonify({
            "error": f"Could not process image: {str(error)}"
        }), 400


# -----------------------------
# 5. Run Flask application
# -----------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False
    )