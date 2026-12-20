import json
import pathlib
import random

cities = ["Київ", "Львів", "Одеса", "Харків"]
out_path = pathlib.Path("data/large.jsonl")
with out_path.open("w", encoding="utf-8") as f:
    for i in range(200_000):
        row = {
            "title": f"Dev {i % 500}",
            "company": f"C{i % 300}",
            "salary": str(random.randint(500, 5000)),
            "city": random.choice(cities),
        }
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
