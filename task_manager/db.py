"""MongoDB client wrapper for persisting tasks."""
from typing import Optional, List
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv
import os

load_dotenv()


class MongoDBClient:
    """Thin wrapper around pymongo to isolate DB access.

    Exposes simple methods used by `TaskManager`.
    """

    def __init__(self, uri: Optional[str] = None, db_name: Optional[str] = None):
        uri = uri or os.getenv("MONGO_URI")
        db_name = db_name or os.getenv("MONGO_DB", "taskdb")
        if not uri:
            raise ValueError("MONGO_URI must be provided via env or parameter")
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.client[db_name]
        self.collection = self.db["tasks"]

    def insert_task(self, task_doc: dict) -> None:
        try:
            self.collection.insert_one(task_doc)
        except PyMongoError as e:
            raise RuntimeError(f"Failed to insert task: {e}")

    def update_task(self, task_id: str, update_doc: dict) -> None:
        try:
            res = self.collection.update_one({"_id": task_id}, {"$set": update_doc})
            return res.modified_count
        except PyMongoError as e:
            raise RuntimeError(f"Failed to update task: {e}")

    def delete_task(self, task_id: str) -> None:
        try:
            res = self.collection.delete_one({"_id": task_id})
            return res.deleted_count
        except PyMongoError as e:
            raise RuntimeError(f"Failed to delete task: {e}")

    def find_all(self) -> List[dict]:
        try:
            return list(self.collection.find({}))
        except PyMongoError as e:
            raise RuntimeError(f"Failed to fetch tasks: {e}")
