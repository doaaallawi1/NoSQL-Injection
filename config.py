"""Settings shared by every script, so all runs use the same values."""
MONGO_URI = "mongodb://127.0.0.1:27017"   # local only, never expose this lab
DB_NAME = "nosql_lab"                     # this database is DROPPED on every reset
SEED = 2102                               # fixed seed = same data every run

# name: (use database $jsonSchema validator, use application request schema)
MODES = {
    "C0_none":     (False, False),
    "C1_db_only":  (True,  False),
    "C2_app_only": (False, True),
    "C3_both":     (True,  True),
}
