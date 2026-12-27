"""Creates the synthetic dataset and switches the DB validator on or off."""
import csv, os, random
from pymongo import MongoClient
import config
from schemas import USER_DB_VALIDATOR

client = MongoClient(config.MONGO_URI, serverSelectionTimeoutMS=3000)
db = client[config.DB_NAME]

def make_users(n):
    rng = random.Random(config.SEED)
    users = [{"username": "admin", "password": "S3cretPass1",
              "email": "admin@lab.test", "role": "admin"},
             {"username": "alice", "password": "AlicePass123",
              "email": "alice@lab.test", "role": "customer"}]
    for i in range(n - len(users)):
        users.append({"username": f"user{i}",
                      "password": f"Pw{rng.randrange(10**10):010d}",
                      "email": f"user{i}@lab.test", "role": "customer"})
    return users

def make_products(n=300):
    rng = random.Random(config.SEED)
    return [{"name": f"item{i}", "category": rng.choice(["books", "games", "music"]),
             "released": i % 10 != 0} for i in range(n)]   # 10% are secret

def reset(use_db_validator, n_users=1000):
    """Drop everything and rebuild, so each test starts from the same state."""
    client.drop_database(config.DB_NAME)
    options = {"validator": USER_DB_VALIDATOR} if use_db_validator else {}
    db.create_collection("users", **options)
    db.users.create_index("username", unique=True)
    db.users.insert_many(make_users(n_users))
    db.products.insert_many(make_products())
    db.products.create_index([("category", 1), ("released", 1)])

def export_dataset(n_users=1000):
    """Save the dataset as CSV files for the GitHub repository."""
    os.makedirs("data", exist_ok=True)
    for name, rows in (("users", make_users(n_users)), ("products", make_products())):
        with open(f"data/{name}.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

if __name__ == "__main__":
    reset(use_db_validator=True)
    export_dataset()
    print("MongoDB version:", client.server_info()["version"])
    print("Users:", db.users.count_documents({}),
          "| Products:", db.products.count_documents({}))
