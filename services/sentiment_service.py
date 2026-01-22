import onnxruntime as ort
import pandas as pd
import nltk
import re
import os
import numpy as np
from nltk.corpus import stopwords

nltk.download('stopwords', quiet=True)
nltk.download('punkt', quiet=True)

class SentimentAnalyzer:
    def __init__(self):
        base_path = os.path.join(os.getcwd(), 'model', 'feedback')
        model_path = os.path.join(base_path, 'model_klasifikasi.onnx')
        csv_path = os.path.join(base_path, 'kamus_normalisasi.csv')

        df_kamus = pd.read_csv(csv_path)
        self.norm_map = dict(zip(df_kamus.iloc[:, 0], df_kamus.iloc[:, 1]))
        self.stop_words = set(stopwords.words('indonesian'))
        self.session = ort.InferenceSession(model_path)
        self.input_name = self.session.get_inputs()[0].name

    def preprocess(self, text):
        if not isinstance(text, str): return ""
        text = text.lower()
        text = re.sub(r'https?://\S+|www\.\S+', '', text)
        text = re.sub(r'[^a-z\s]', '', text)
        tokens = nltk.word_tokenize(text)
        tokens = [self.norm_map.get(t, t) for t in tokens]
        tokens = [t for t in tokens if t not in self.stop_words]
        return " ".join(tokens)

    def predict(self, text):
        cleaned_text = self.preprocess(text)
        
        if not cleaned_text.strip():
            return "Netral"

        inputs = {self.input_name: np.array([[cleaned_text]], dtype=object)}
        
        outputs = self.session.run(None, inputs)
        label_id = outputs[0]
        
        result = label_id.flatten()[0] # type: ignore
        
        return "Positif" if result == 1 else "Negatif"

analyzer = SentimentAnalyzer()