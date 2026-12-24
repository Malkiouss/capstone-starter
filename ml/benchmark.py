"""Mesurer des réponses réelles de /ask avec un prompt constant.

Usage : python ml/benchmark.py [url] [n] > mesures.csv
"""
import csv
import statistics
import sys

import requests

url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080"
trials = int(sys.argv[2]) if len(sys.argv) > 2 else 20
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(["essai", "latency_s", "tokens"])
times, tokens = [], 0
for trial in range(1, trials + 1):
    response = requests.post(f"{url}/ask", params={"prompt": "Bonjour"}, timeout=125)
    if response.status_code == 503:  # délai de 120 s dépassé côté API
        writer.writerow([trial, "timeout", ""])
        continue
    response.raise_for_status()
    record = response.json()
    times.append(record["latency_s"])
    tokens += record["tokens"]
    writer.writerow([trial, round(times[-1], 3), record["tokens"]])
    sys.stdout.flush()
if len(times) == trials:
    # p95 par rang : 19e valeur triée sur 20.
    p95 = sorted(times)[max(0, -(-95 * trials // 100) - 1)]
    print(f"n={trials} médiane={statistics.median(times):.3f}s p95={p95:.3f}s "
          f"débit={tokens / sum(times):.2f} tokens/s", file=sys.stderr)
else:
    print(f"{trials - len(times)} délai(s) dépassé(s) sur {trials} : p95 non calculé", file=sys.stderr)
