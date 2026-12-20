from .models import Vacancy


def normalize_title(raw: str) -> str:
    return " ".join(raw.split()).lower()


def parse_salary(raw: object) -> int | None:
    if isinstance(raw, bool) or raw is None:
        return None
    try:
        return int(raw)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def to_vacancy(row: dict[str, object]) -> Vacancy | None:
    raw_title = row.get("title")
    if not isinstance(raw_title, str) or not raw_title.strip():
        return None

    company_raw = row.get("company")
    company = company_raw if isinstance(company_raw, str) else ""

    city_raw = row.get("city")
    city = city_raw if isinstance(city_raw, str) else ""

    return Vacancy(
        title=normalize_title(raw_title),
        company=company,
        salary=parse_salary(row.get("salary")),
        city=city,
    )
