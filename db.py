import os
import pandas as pd
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    mongo_uri = os.getenv("MONGODB_URI")

    if not mongo_uri:
        raise ValueError(
            "MONGODB_URI is missing. Check .env and docker --env-file"
        )

    print("MongoDB URI loaded successfully")

    client = MongoClient(mongo_uri)

    db_name = os.getenv("MONGODB_DB", "sales_db")
    collection_name = os.getenv("MONGODB_COLLECTION", "sales")

    db = client[db_name]
    collection = db[collection_name]

    return client, collection


def fetch_data(filter_query=None):
    client, collection = get_connection()

    try:
        if filter_query is None:
            filter_query = {}

        data = list(collection.find(filter_query))

        # remove Mongo _id for cleaner display
        for row in data:
            row.pop("_id", None)

        df = pd.DataFrame(data)

        return df

    finally:
        client.close()