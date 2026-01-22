import os
import numpy as np
from keras.models import load_model
from keras.preprocessing import image

# ===============================
# PATH ROOT PROJECT
# ===============================
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "model",
    "body",
    "model_obesity_cnn.h5"
)

# ===============================
# LAZY LOAD MODEL
# ===============================
_model = None

def get_model():
    global _model

    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model not found at: {MODEL_PATH}")
        _model = load_model(MODEL_PATH)

    return _model

# ===============================
# PREDICTION FUNCTION
# ===============================
def predict_body(image_path: str):
    model = get_model()

    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found at: {image_path}")

    img = image.load_img(image_path, target_size=(224, 224))
    img_array = image.img_to_array(img)
    img_array = img_array / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    prediction = model.predict(img_array, verbose=0)

    classes = ["underweight", "normal", "overweight", "obese"]
    idx = int(np.argmax(prediction))

    return {
        "label": classes[idx],
        "confidence": float(prediction[0][idx]),
        "all_probabilities": {
            classes[i]: float(prediction[0][i])
            for i in range(len(classes))
        }
    }
