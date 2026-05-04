import os
from pymongo import MongoClient
from datetime import datetime

class MongoKnowledgeRepository:
    def __init__(self, uri: str, db_name: str):
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        self.collection = self.db["knowledge"]

    def save_lesson(self, subject: str, topic: str, content: str):
        self.collection.update_one(
            {"subject": subject, "topic": topic},
            {
                "$set": {
                    "content": content,
                    "last_updated": datetime.now(),
                    "version": "2026.1"
                }
            },
            upsert=True
        )

    def get_lesson(self, subject: str, topic: str):
        return self.collection.find_one({"subject": subject, "topic": topic})

    def get_all_topics(self):
        return self.collection.find({}, {"subject": 1, "topic": 1})
