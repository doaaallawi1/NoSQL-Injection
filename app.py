"""A deliberately vulnerable web API. Run on your own computer only."""
import sys
from flask import Flask, jsonify, request
from jsonschema import Draft202012Validator
from pymongo.errors import OperationFailure
import config, schemas, setup_db
from setup_db import db

def create_app(use_app_schema):
    app = Flask(__name__)

    def read_body(schema):
        """Return (body, None) if acceptable, else (None, error response)."""
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return None, (jsonify(error="JSON object required"), 400)
        if use_app_schema and not Draft202012Validator(schema).is_valid(body):
            return None, (jsonify(error="request rejected by schema"), 400)
        return body, None

    @app.post("/login")
    def login():
        body, error = read_body(schemas.LOGIN_SCHEMA)
        if error:
            return error
        # VULNERABLE: client values go straight into the filter, so
        # {"$ne": null} is treated as an operator instead of a password.
        user = db.users.find_one({"username": body.get("username"),
                                  "password": body.get("password")})
        if not user:
            return jsonify(ok=False), 401
        return jsonify(ok=True, username=user["username"], role=user["role"])

    @app.post("/login-where")
    def login_where():
        body, error = read_body(schemas.LOGIN_SCHEMA)
        if error:
            return error
        # VULNERABLE: string concatenation into server-side JavaScript.
        js = ("this.username === '" + str(body.get("username")) +
              "' && this.password === '" + str(body.get("password")) + "'")
        try:
            user = db.users.find_one({"$where": js})
        except OperationFailure:
            return jsonify(error="query failed"), 400
        if not user:
            return jsonify(ok=False), 401
        return jsonify(ok=True, username=user["username"], role=user["role"])

    @app.post("/search")
    def search():
        body, error = read_body(schemas.SEARCH_SCHEMA)
        if error:
            return error
        # VULNERABLE: the client's keys can overwrite 'released': True.
        query = {"released": True, **body}
        items = list(db.products.find(query, {"_id": 0}).limit(300))
        return jsonify(items=items)

    @app.post("/profile/<username>")
    def profile(username):
        # Lab simplification: assumes this user is already logged in.
        body, error = read_body(schemas.PROFILE_SCHEMA)
        if error:
            return error
        # VULNERABLE: every submitted field is written (mass assignment).
        try:
            db.users.update_one({"username": username}, {"$set": body})
        except OperationFailure:          # includes validator rejection (121)
            return jsonify(error="write rejected by database"), 400
        return jsonify(ok=True)

    return app

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "C0_none"
    use_db, use_app = config.MODES[mode]
    setup_db.reset(use_db)
    print("Running in mode", mode)
    create_app(use_app).run(host="127.0.0.1", port=5000)
