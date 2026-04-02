from faker import Faker
import random
import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

fake = Faker()

products = [
    {"name": "Wireless Mouse", "category": "Electronics", "price": 599},
    {"name": "Running Shoes", "category": "Footwear", "price": 2499},
    {"name": "T-shirt", "category": "Apparel", "price": 799},
    {"name": "Smartphone", "category": "Electronics", "price": 19999},
    {"name": "Backpack", "category": "Accessories", "price": 1299},
]


# -------------------------
# MongoDB Connection
# -------------------------
def get_collection():
    mongo_uri = os.getenv("MONGODB_URI")
    db_name = os.getenv("MONGODB_DB", "sales_db")
    collection_name = os.getenv("MONGODB_COLLECTION", "sales")

    if not mongo_uri:
        raise ValueError("MONGODB_URI missing in .env")

    client = MongoClient(mongo_uri)

    db = client[db_name]
    collection = db[collection_name]

    return client, collection


# -------------------------
# Generate Fake Sale Record
# -------------------------
def generate_sale():
    product = random.choice(products)
    quantity = random.randint(1, 5)

    return {
        "order_id": fake.uuid4(),
        "customer_name": fake.name(),
        "email": fake.email(),
        "product": product["name"],
        "category": product["category"],
        "price": product["price"],
        "quantity": quantity,
        "total_amount": product["price"] * quantity,
        "date": fake.date_time_between(
            start_date="-30d",
            end_date="now"
        ).isoformat()
    }


# -------------------------
# Insert Sales into MongoDB
# -------------------------
def insert_sales(n=50):
    client, collection = get_collection()

    try:
        data = [generate_sale() for _ in range(n)]

        result = collection.insert_many(data)

        print(f"✅ Inserted {len(result.inserted_ids)} records into MongoDB")

    finally:
        client.close()


if __name__ == "__main__":
    insert_sales(100)   