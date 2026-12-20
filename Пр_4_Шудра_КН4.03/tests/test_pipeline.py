from itertools import islice
from pathlib import Path

from coursehub.services.pipeline import PipelineStats, batched, deduplicate, parse_all
from coursehub.sources.json_file import read_rows_jsonl


def test_invalid_rows_are_counted():
    rows = [
        {"title": "Dev", "company": "A", "salary": "100", "city": "Київ"},
        {"title": "", "company": "B", "salary": "200", "city": "Львів"},
    ]
    stats = PipelineStats()
    result = list(parse_all(rows, stats))
    assert len(result) == 1
    assert stats.read == 2
    assert stats.invalid == 1


def test_batched_splits_tail():
    assert [len(b) for b in batched(range(7), 3)] == [3, 3, 1]  # type: ignore[arg-type]


def test_preview_is_lazy_on_large_file():
    large = Path("data/large.jsonl")
    if not large.exists():
        return
    stats = PipelineStats()
    stream = deduplicate(parse_all(read_rows_jsonl(large), stats), stats)
    preview = list(islice(stream, 5))
    assert len(preview) == 5
    assert stats.read < 20
