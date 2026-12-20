import argparse
import time
import tracemalloc
from collections.abc import Iterator
from itertools import islice
from pathlib import Path

from .services.pipeline import PipelineStats, batched, collect, deduplicate, parse_all
from .sources.json_file import read_rows, read_rows_jsonl


def _iter_source_rows(path: Path) -> Iterator[dict[str, object]]:
    if path.suffix.lower() == ".jsonl":
        return read_rows_jsonl(path)
    return read_rows(path)


def _count_total_lines(path: Path) -> int:
    with path.open(encoding="utf-8") as f:
        return sum(1 for _ in f)


def main() -> None:
    parser = argparse.ArgumentParser(prog="coursehub")
    parser.add_argument("path", type=Path, help="файл із даними (.json або .jsonl)")
    parser.add_argument("--stats", action="store_true", help="вивести детальну статистику")
    parser.add_argument("--preview", type=int, default=0, help="показати перші N записів")
    parser.add_argument("--batch-size", type=int, default=0, help="розмір пакета обробки")
    args = parser.parse_args()

    stats = PipelineStats()
    pipeline = deduplicate(parse_all(_iter_source_rows(args.path), stats), stats)

    if args.preview > 0:
        for vacancy in islice(pipeline, args.preview):
            print(vacancy)
        total_lines = _count_total_lines(args.path)
        print(f"прочитано рядків: {stats.read} із {total_lines}")
        return

    tracemalloc.start()
    t0 = time.perf_counter()

    if args.batch_size > 0:
        batch_count = 0
        for batch in batched(pipeline, args.batch_size):
            batch_count += 1
            collect(batch, stats)
        elapsed = time.perf_counter() - t0
        peak = tracemalloc.get_traced_memory()[1] / 1024 / 1024
        tracemalloc.stop()
        print(f"Пакетів по {args.batch_size}: {batch_count}")
    else:
        collect(pipeline, stats)
        elapsed = time.perf_counter() - t0
        peak = tracemalloc.get_traced_memory()[1] / 1024 / 1024
        tracemalloc.stop()

    print(f"Прочитано записів: {stats.read}")
    print(f"Відхилено: {stats.invalid}")
    print(f"Дублікатів: {stats.duplicates}")
    print(f"Залишилось: {stats.kept}")

    if stats.salary_avg is not None:
        print(f"Зарплата: min={stats.salary_min} max={stats.salary_max} avg={stats.salary_avg:.0f}")

    if args.stats:
        for city, count in stats.by_city.most_common():
            print(f"  {city}: {count}")

    print(f"Час: {elapsed:.2f} с, пік пам'яті: {peak:.1f} МБ")


if __name__ == "__main__":
    main()
