

# NoSQL Injection Attack Vectors & Schema Validation Defenses

SEG2102 experiment, built around MongoDB. **The API is deliberately vulnerable, only run it on own computer — never on a public server.** All the data used is synthetic.

## Tools used

| Purpose | Tool |
|---|---|
| Database | MongoDB Community Server 8.0 |
| Viewing data | MongoDB Compass |
| Language | Python |
| Editor | Visual Studio Code with the Python extension |
| API / validation | Flask, PyMongo, jsonschema |
| Graphs | matplotlib |
| Diagrams | draw.io |
| Repository | GitHub and GitHub Desktop |
| Video | Uploaded to YouTube as Unlisted |

## Set up and run

**1. Install.** Python (on Windows, I ticked *Add Python to PATH*), VS Code, and MongoDB Community Server with Compass. I could have used Docker instead:

```
docker run -d --name mongo-lab -p 127.0.0.1:27017:27017 mongo:8.0
```

**2. Open the folder in VS Code**, then from Terminal > New Terminal:

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

If PowerShell blocks activation, a Command Prompt terminal works instead.

**3. Create the data:** `python setup_db.py`. This prints the MongoDB version (I noted it down), then generates 1,000 users and 300 products and saves CSV copies in `data/`. In Compass, I connected to `mongodb://127.0.0.1:27017`, opened `nosql_lab > users`, and checked the Validation tab.

**4. Run the attacks:** `python attacks.py` (saves `results/attack_results.csv`)

**5. Measure latency:** `python benchmark.py` (took several minutes, so I closed other programs while it ran)

**6. Draw figures:** `python plot_results.py`

**7. Manual demo (for my video):** `python app.py C0_none`, then in Postman I sent `POST http://127.0.0.1:5000/login` with Body > raw > JSON:

```
{"username": "admin", "password": {"$ne": null}}
```

That logs me in as admin without ever giving the real password. I stopped with Ctrl+C, ran `python app.py C3_both`, and sent the same request again — this time it's rejected.

## What each file does

| File | What it does |
|---|---|
| `config.py` | The database address, my random seed, and the four configurations. |
| `schemas.py` | `USER_DB_VALIDATOR` is what MongoDB checks on writes. The other schemas are what my API checks on requests: exact types, allowed characters, no extra fields. |
| `setup_db.py` | Generates repeatable fake users and products, rebuilds the database, switches the validator on or off, and exports CSV. |
| `app.py` | My four endpoints, each with a deliberate flaw. `read_body` is where the application-level defence gets switched on. |
| `attacks.py` | Resets the database before each attack, decides SUCCESS or BLOCKED from the response or the stored data, and checks that normal requests still go through. |
| `benchmark.py` | For 1k, 10k and 50k users, runs 5 rounds with the mode order shuffled, discards warm-up requests, and records mean, median and 95th percentile. |
| `plot_results.py` | Builds the attack bar chart and the latency line graphs. |

## The attack vectors tested

| ID | Attack | Payload idea | Root cause |
|---|---|---|---|
| A1 | Login bypass | `$ne: null` | Object accepted as password |
| A2 | Login bypass | `$gt: ""` | Same |
| A3 | Password extraction | `$regex` | Yes/no login answer leaks characters |
| A4 | JavaScript injection | quote and `\|\|` in `$where` | String concatenation |
| A5 | Hidden data disclosure | override `released` | Client controls the filter |
| A6 | Privilege escalation | `role: admin` | Mass assignment |
| A7 | Type pollution | object as email | No type check |
| A8 | Field injection | `isVerified: true` | Mass assignment |
| A9 | Invalid direct write | `role: superuser` | Write bypasses the API |

## Four configurations

C0: no defence. C1: database validator only. C2: application schema only. C3: both.

## Methodology flow

![Methodology flow](NoSql.research.drawio.pdf)

## Architecture

![Architecture](System.architecture.drawio.pdf)

## Limitations

- Synthetic data, one local machine, one MongoDB server.
- Latency comes from Flask's in-process test client, so network and web server time aren't included.
- I kept passwords in plain text on purpose, to expose the query flaw clearly — a real system would need salted hashes (Argon2 or bcrypt), compared in application code.
- `$where` should really be avoided, or server-side scripting disabled entirely; a character filter alone isn't a complete fix.
- My profile endpoint has no authentication.
- The nine attacks I wrote by hand don't cover every injection technique that exists.
  is not a complete fix.
* The profile endpoint has no authentication.
* Nine hand-written attacks do not cover every injection technique.

## Demo video
(add link here)
