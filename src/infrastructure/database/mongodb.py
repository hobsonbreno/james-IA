import os
from typing import List, Optional
from pymongo import MongoClient
from bson import ObjectId
from src.domain.entities.models import User, Message
from src.interfaces.repositories.interfaces import UserRepository, ChatRepository

class MongoUserRepository(UserRepository):
    def __init__(self, uri: str, db_name: str):
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        self.collection = self.db['users']

    def save(self, user: User) -> str:
        user_dict = {
            "name": user.name,
            "vocal_signature": user.vocal_signature,
            "role": user.role,
            "created_at": user.created_at
        }
        if user.id:
            self.collection.update_one({"_id": ObjectId(user.id)}, {"$set": user_dict})
            return user.id
        result = self.collection.insert_one(user_dict)
        return str(result.inserted_id)

    def find_all(self) -> List[User]:
        users = []
        for doc in self.collection.find():
            users.append(User(
                id=str(doc["_id"]),
                name=doc["name"],
                vocal_signature=doc.get("vocal_signature", []),
                role=doc.get("role"),
                created_at=doc["created_at"]
            ))
        return users

    def find_by_name(self, name: str) -> Optional[User]:
        doc = self.collection.find_one({"name": name})
        if doc:
            return User(
                id=str(doc["_id"]),
                name=doc["name"],
                vocal_signature=doc.get("vocal_signature", []),
                role=doc.get("role"),
                created_at=doc["created_at"]
            )
        return None

class MongoChatRepository(ChatRepository):
    def __init__(self, uri: str, db_name: str):
        self.client = MongoClient(uri)
        self.db = self.client[db_name]
        self.collection = self.db['messages']

    def save_message(self, message: Message) -> None:
        message_dict = {
            "text": message.text,
            "role": message.role,
            "user_id": message.user_id,
            "timestamp": message.timestamp
        }
        self.collection.insert_one(message_dict)

    def get_history(self, user_id: str, limit: int = 20) -> List[Message]:
        messages = []
        cursor = self.collection.find({"user_id": user_id}).sort("timestamp", -1).limit(limit)
        for doc in cursor:
            messages.append(Message(
                text=doc["text"],
                role=doc["role"],
                user_id=doc["user_id"],
                timestamp=doc["timestamp"]
            ))
        return list(reversed(messages))
