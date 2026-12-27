"""Runs 9 attacks and 4 normal requests against each of the 4 configurations."""
import csv, os, string
from pymongo.errors import OperationFailure
import config, setup_db
from setup_db import db
from app import create_app

def post(client, url, body):
    response = client.post(url, json=body)
    return response.status_code, response.get_json(silent=True) or {}

def admin():
    return db.users.find_one({"username": "admin"})

def alice():
    return db.users.find_one({"username": "alice"})

# Each attack returns True if the ATTACKER SUCCEEDED.
def a1_ne_bypass(c):
    return post(c, "/login", {"username": "admin", "password": {"$ne": None}})[0] == 200

def a2_gt_bypass(c):
    return post(c, "/login", {"username": "admin", "password": {"$gt": ""}})[0] == 200

def a3_regex_extract(c):
    """Guess the admin password one character at a time."""
    found = ""
    for _ in range(30):
        for ch in string.ascii_letters + string.digits:
            body = {"username": "admin", "password": {"$regex": "^" + found + ch}}
            if post(c, "/login", body)[0] == 200:
                found += ch
                break
        else:
            break                          # no character matched: finished
    return found == admin()["password"]

def a4_where_js(c):
    body = {"username": "admin", "password": "x' || this.username === 'admin"}
    return post(c, "/login-where", body)[0] == 200

def a5_hidden_products(c):
    body = {"category": "books", "released": {"$ne": None}}
    items = post(c, "/search", body)[1].get("items", [])
    return any(not item["released"] for item in items)

def a6_role_escalation(c):
    post(c, "/profile/alice", {"email": "alice@lab.test", "role": "admin"})
    return alice()["role"] == "admin"

def a7_type_pollution(c):
    post(c, "/profile/alice", {"email": {"$ne": None}})
    return not isinstance(alice()["email"], str)

def a8_extra_field(c):
    post(c, "/profile/alice", {"email": "alice@lab.test", "isVerified": True})
    return "isVerified" in alice()

def a9_direct_write(c):
    """A buggy script or other service writes to the DB, skipping the API."""
    try:
        db.users.insert_one({"username": "rogue", "password": "RoguePass1",
                             "email": "r@lab.test", "role": "superuser"})
    except OperationFailure:
        return False
    return True

ATTACKS = [a1_ne_bypass, a2_gt_bypass, a3_regex_extract, a4_where_js,
           a5_hidden_products, a6_role_escalation, a7_type_pollution,
           a8_extra_field, a9_direct_write]

# Normal requests: (url, body). All should return 200.
LEGITIMATE = [
    ("/login", {"username": "alice", "password": "AlicePass123"}),
    ("/login-where", {"username": "alice", "password": "AlicePass123"}),
    ("/search", {"category": "books"}),
    ("/profile/alice", {"email": "alice.new@lab.test"}),
]

def main():
    os.makedirs("results", exist_ok=True)
    rows = []
    for mode, (use_db, use_app) in config.MODES.items():
        client = create_app(use_app).test_client()
        for attack in ATTACKS:
            setup_db.reset(use_db)         # clean database for every attack
            outcome = "SUCCESS" if attack(client) else "BLOCKED"
            rows.append([mode, attack.__name__, outcome])
            print(f"{mode:12} {attack.__name__:22} {outcome}")
        setup_db.reset(use_db)
        passed = sum(post(client, url, body)[0] == 200 for url, body in LEGITIMATE)
        rows.append([mode, "legitimate_requests", f"{passed}/{len(LEGITIMATE)}"])
        print(f"{mode:12} legitimate requests    {passed}/{len(LEGITIMATE)}")
    with open("results/attack_results.csv", "w", newline="") as f:
        csv.writer(f).writerows([["mode", "test", "outcome"]] + rows)

if __name__ == "__main__":
    main()
