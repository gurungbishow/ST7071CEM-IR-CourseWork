import os
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime

# Resolve .env from workspace root (4 levels up from this file:
# database/ -> backend/ -> task1_vertical_search_engine/ -> IR-Coursework/)
_this_dir = os.path.dirname(os.path.abspath(__file__))
_env_path = os.path.join(_this_dir, '..', '..', '..', '.env')
load_dotenv(os.path.abspath(_env_path), override=True)

class Database:
    def __init__(self):
        self.uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.db_name = os.getenv("DATABASE_NAME_TASK1", "ir_coursework_task1")
        self.client = MongoClient(self.uri)
        self.db = self.client[self.db_name]
        
        # Task 1 Collections
        self.research_outputs = self.db['research_outputs']
        self.profiles = self.db['profiles']
        self.crawl_metadata = self.db['crawl_metadata']
       
        self._create_indexes()

    def _create_indexes(self):
        # Create indexes for search performance
        self.research_outputs.create_index("title")
        self.research_outputs.create_index("authors")
        self.research_outputs.create_index("document_url", unique=True)
        self.profiles.create_index("profile_url", unique=True)
        
    def save_research_output(self, data):
        # Update if exists, insert if new
        self.research_outputs.update_one(
            {"document_url": data["document_url"]},
            {"$set": data},
            upsert=True
        )

    def save_profile(self, data):
        self.profiles.update_one(
            {"profile_url": data["profile_url"]},
            {"$set": data},
            upsert=True
        )
        
    def log_crawl_run(self, duration_seconds, outputs_found, profiles_found):
        self.crawl_metadata.insert_one({
            "timestamp": datetime.now(),
            "duration_seconds": duration_seconds,
            "outputs_found": outputs_found,
            "profiles_found": profiles_found,
            "status": "success"
        })

    def get_all_research_outputs(self):
        return list(self.research_outputs.find({}, {"_id": 0}))

db = Database()
