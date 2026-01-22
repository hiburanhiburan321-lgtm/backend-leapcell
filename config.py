import os

class Config:
    SECRET_KEY = "smart-health-sense-secret"

    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://smarthea_izath:Izath.123@195.88.211.170/smarthea_smart_health_sense"
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = "jwt-smart-health-sense"
    UPLOAD_FOLDER = "static/uploads"

    HF_CHATBOT_API = "https://api-inference.huggingface.co/models/izath/chatbot"