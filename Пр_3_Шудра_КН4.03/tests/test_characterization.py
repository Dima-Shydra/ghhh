from pathlib import Path

from coursehub.services.pipeline import count_by_city, load_vacancies


def test_refactored_pipeline_output():
    vacancies = load_vacancies(Path("data/vacancies.json"))
    assert len(vacancies) == 8
    assert vacancies[0].title == "python developer"
    assert vacancies[0].company == "Acme"
    assert vacancies[0].salary == 1500
    assert vacancies[1].salary is None

    stats = count_by_city(vacancies)
    assert stats["Київ"] == 3
