import os
from pymongo import MongoClient
from dotenv import load_dotenv, find_dotenv
from datetime import datetime
from bson.objectid import ObjectId

load_dotenv(find_dotenv())

class Database:
    def __init__(self):
        self.uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.db_name = os.getenv("DATABASE_NAME_TASK2", "ir_coursework_task2")
        self.client = MongoClient(self.uri)
        self.db = self.client[self.db_name]
        
        # Task 2 Collections
        self.predictions = self.db['predictions']
        
        self._create_indexes()

    def _create_indexes(self):
        pass
    def save_prediction(self, prediction_data):
        self.predictions.insert_one(prediction_data)
        
    def get_predictions(self, limit=50):
        preds = list(self.predictions.find().sort("timestamp", -1).limit(limit))
        for p in preds:
            p["_id"] = str(p["_id"])
        return preds

    def delete_prediction(self, prediction_id):
        self.predictions.delete_one({"_id": ObjectId(prediction_id)})
        
    def delete_all_predictions(self):
        self.predictions.delete_many({})

db = Database()
