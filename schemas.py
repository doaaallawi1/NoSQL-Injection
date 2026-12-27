"""Both defence layers live here."""

# LAYER 1: enforced by MongoDB itself on INSERT and UPDATE (not on queries).
USER_DB_VALIDATOR = {"$jsonSchema": {
    "bsonType": "object",
    "required": ["username", "password", "email", "role"],
    "additionalProperties": False,
    "properties": {
        "_id":      {"bsonType": "objectId"},
        "username": {"bsonType": "string", "pattern": "^[A-Za-z0-9_]{3,30}$"},
        "password": {"bsonType": "string", "minLength": 8, "maxLength": 64},
        "email":    {"bsonType": "string", "pattern": "^[^@ ]+@[^@ ]+$"},
        "role":     {"enum": ["customer", "admin"]},
    },
}}

# LAYER 2: enforced by the application BEFORE a query is built.
USERNAME = {"type": "string", "pattern": r"^[A-Za-z0-9_]{3,30}\Z"}
PASSWORD = {"type": "string", "pattern": r"^[A-Za-z0-9!@#%^&*_\-]{8,64}\Z"}
EMAIL    = {"type": "string", "pattern": r"^[^@ ]+@[^@ ]+\Z", "maxLength": 100}

def strict(properties, required):
    """An object that rejects any field not listed."""
    return {"type": "object", "properties": properties,
            "required": required, "additionalProperties": False}

LOGIN_SCHEMA   = strict({"username": USERNAME, "password": PASSWORD},
                        ["username", "password"])
SEARCH_SCHEMA  = strict({"category": {"enum": ["books", "games", "music"]}},
                        ["category"])
# 'role' is deliberately absent: users must not be able to change it.
PROFILE_SCHEMA = strict({"email": EMAIL}, ["email"])
