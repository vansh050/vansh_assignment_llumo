import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_DETAILS = os.getenv("MONGO_DETAILS")
DB_NAME = os.getenv("DB_NAME", "assessment_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "employees")

client = MongoClient(MONGO_DETAILS)
db = client[DB_NAME]
employee_collection = db[COLLECTION_NAME]

# Bonus challenge: Add a unique index on employee_id to ensure uniqueness
employee_collection.create_index("employee_id", unique=True)