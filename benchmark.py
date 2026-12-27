"""Measures latency of NORMAL requests in each mode at three data sizes."""
import csv, os, random, statistics, time
import config, setup_db
from app import create_app

SIZES = [1000, 10000, 50000]
ROUNDS, REQUESTS, WARMUP = 5, 200, 20

OPERATIONS = {
    "login":  ("/login", {"username": "alice", "password": "AlicePass123"}),
    "search": ("/search", {"category": "books"}),
    "update": ("/profile/alice", {"email": "alice.new@lab.test"}),
}

def timed(client, url, body):
    start = time.perf_counter()
    response = client.post(url, json=body)
    elapsed = (time.perf_counter() - start) * 1000      # milliseconds
    assert response.status_code == 200, f"{url} failed"
    return elapsed

def main():
    os.makedirs("results", exist_ok=True)
    rng = random.Random(config.SEED)
    samples = {}                              # (size, mode, operation) -> times
    for size in SIZES:
        for round_no in range(ROUNDS):
            modes = list(config.MODES)
            rng.shuffle(modes)                # avoids always favouring one mode
            for mode in modes:
                use_db, use_app = config.MODES[mode]
                setup_db.reset(use_db, size)
                client = create_app(use_app).test_client()
                for op, (url, body) in OPERATIONS.items():
                    for _ in range(WARMUP):   # warm caches; not recorded
                        timed(client, url, body)
                    times = [timed(client, url, body) for _ in range(REQUESTS)]
                    samples.setdefault((size, mode, op), []).extend(times)
            print(f"size {size}: round {round_no + 1}/{ROUNDS} done")

    with open("results/latency.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["users", "mode", "operation", "mean_ms", "median_ms", "p95_ms"])
        for (size, mode, op), t in sorted(samples.items()):
            p95 = statistics.quantiles(t, n=100)[94]
            writer.writerow([size, mode, op, round(statistics.mean(t), 3),
                             round(statistics.median(t), 3), round(p95, 3)])
    print("Saved results/latency.csv")

if __name__ == "__main__":
    main()
