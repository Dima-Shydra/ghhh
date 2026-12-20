import time
import tracemalloc
from pathlib import Path

from coursehub.domain.parsing import to_vacancy
from coursehub.services.pipeline import PipelineStats, collect, deduplicate, parse_all
from coursehub.sources.json_file import read_rows_jsonl

path = Path("data/large.jsonl")


def lazy() -> int:
    stats = PipelineStats()
    collect(deduplicate(parse_all(read_rows_jsonl(path), stats), stats), stats)
    return stats.kept


def greedy() -> int:
    rows = list(read_rows_jsonl(path))
    parsed = [to_vacancy(r) for r in rows]
    valid = [v for v in parsed if v is not None]
    seen: set[tuple[str, str]] = set()
    unique = []
    for v in valid:
        if v.key not in seen:
            seen.add(v.key)
            unique.append(v)
    return len(unique)


for name, fn in (("генераторний конвеєр", lazy), ("проміжні списки", greedy)):
    tracemalloc.start()
    t0 = time.perf_counter()
    n = fn()
    elapsed = time.perf_counter() - t0
    peak = tracemalloc.get_traced_memory()[1] / 1024 / 1024
    tracemalloc.stop()
    print(f"{name:22} {n} записів {elapsed:.2f} c пік {peak:.1f} MB")
