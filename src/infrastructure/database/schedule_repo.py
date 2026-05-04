import os
from pymongo import MongoClient
from datetime import datetime, timedelta

class MongoScheduleRepository:
    def __init__(self, uri: str, db_name: str):
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        self.collection = self.db["schedules"]

    def save_plan(self, user_name: str, plan: list):
        """Salva o cronograma completo para um usuário."""
        self.collection.update_one(
            {"user_name": user_name},
            {"$set": {"plan": plan, "created_at": datetime.now()}},
            upsert=True
        )

    def get_todays_topic(self, user_name: str):
        """Retorna o tópico agendado para o dia atual."""
        plan_doc = self.collection.find_one({"user_name": user_name})
        if not plan_doc: return None
        
        today_str = datetime.now().strftime("%Y-%m-%d")
        for entry in plan_doc.get("plan", []):
            if entry["date"] == today_str:
                return entry
        return None

    def mark_completed(self, user_name: str, topic_id: str):
        """Marca um tópico como concluído."""
        self.collection.update_one(
            {"user_name": user_name, "plan.topic": topic_id},
            {"$set": {"plan.$.completed": True, "plan.$.completed_at": datetime.now()}}
        )

    def get_last_completed(self, user_name: str):
        """Retorna o último tópico estudado para o resumo matinal."""
        plan_doc = self.collection.find_one({"user_name": user_name})
        if not plan_doc: return None
        
        completed = [t for t in plan_doc.get("plan", []) if t.get("completed")]
        return completed[-1] if completed else None
