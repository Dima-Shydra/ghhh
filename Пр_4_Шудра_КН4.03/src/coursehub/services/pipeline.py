from collections import Counter
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from itertools import islice

from ..domain.models import Vacancy
from ..domain.parsing import to_vacancy


@dataclass(slots=True)
class PipelineStats:
    read: int = 0
    invalid: int = 0
    duplicates: int = 0
    kept: int = 0
    by_city: Counter[str] = field(default_factory=Counter)
    salary_count: int = 0
    salary_sum: int = 0
    salary_min: int | None = None
    salary_max: int | None = None

    @property
    def salary_avg(self) -> float | None:
        if not self.salary_count:
            return None
        return self.salary_sum / self.salary_count


def parse_all(rows: Iterable[dict[str, object]], stats: PipelineStats) -> Iterator[Vacancy]:
    for row in rows:
        stats.read += 1
        vacancy = to_vacancy(row)
        if vacancy is None:
            stats.invalid += 1
            continue
        yield vacancy


def deduplicate(items: Iterable[Vacancy], stats: PipelineStats) -> Iterator[Vacancy]:
    seen: set[tuple[str, str]] = set()
    for vacancy in items:
        if vacancy.key in seen:
            stats.duplicates += 1
            continue
        seen.add(vacancy.key)
        yield vacancy


def collect(items: Iterable[Vacancy], stats: PipelineStats) -> PipelineStats:
    for vacancy in items:
        stats.kept += 1
        stats.by_city[vacancy.city] += 1
        salary = vacancy.salary
        if salary is None:
            continue
        stats.salary_count += 1
        stats.salary_sum += salary
        if stats.salary_min is None or salary < stats.salary_min:
            stats.salary_min = salary
        if stats.salary_max is None or salary > stats.salary_max:
            stats.salary_max = salary
    return stats


def batched(items: Iterable[Vacancy], size: int) -> Iterator[tuple[Vacancy, ...]]:
    if size <= 0:
        raise ValueError("size must be positive")
    iterator = iter(items)
    while True:
        batch = tuple(islice(iterator, size))
        if not batch:
            break
        yield batch
