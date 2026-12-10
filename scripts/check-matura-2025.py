"""Sprawdza połączoną kartę 12 bez regenerowania innych kart i bez bibliotek Jupyter."""
import importlib.util
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "12_matura_2025_zadania_2_i_3"


def main():
    spec = importlib.util.spec_from_file_location("build_course", ROOT / "scripts/build-course.py")
    generator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(generator)
    assert [lesson["number"] for lesson in generator.LESSONS] == [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12]
    assert not list(ROOT.glob("10_*")), "Osobna karta 10 została przeniesiona do 12."
    assert not (ROOT / "12_matura_2025_zadanie_3_dron").exists()
    lesson = next(lesson for lesson in generator.LESSONS if lesson["number"] == 12)
    notebook = json.loads((FOLDER / "karta_pracy.ipynb").read_text(encoding="utf-8"))
    generated = generator.make_notebook(lesson)
    expected_tasks = ["2.1", "2.2", "2.3", "2.4", "3.1", "3.2"]
    for candidate in (notebook, generated):
        meta = candidate["metadata"]["course"]
        assert (meta["number"], meta["class_tasks"], meta["homework_tasks"], meta["total_points"]) == (12, 6, 0, 17)
        assert len({cell["id"] for cell in candidate["cells"]}) == len(candidate["cells"])
        tasks = []
        for i, cell in enumerate(candidate["cells"]):
            text = "".join(cell["source"])
            match = re.match(r"## Zadanie (\d+\.\d+)\.", text)
            if cell["cell_type"] == "markdown" and match:
                tasks.append(match[1])
                following = candidate["cells"][i + 1]
                assert following["cell_type"] == "code" and not "".join(following["source"]).strip()
            if cell["cell_type"] == "code":
                assert not text.strip() and cell["execution_count"] is None and cell["outputs"] == []
        assert tasks == expected_tasks
        assert sum(cell["cell_type"] == "code" for cell in candidate["cells"]) == 6
    assert ["".join(c["source"]).strip() for c in notebook["cells"]] == [
        "".join(c["source"]).strip() for c in generated["cells"]]
    for name in notebook["metadata"]["course"]["inputs"]:
        assert (FOLDER / name).read_bytes() == (ROOT / "dane/2025" / name).read_bytes(), name
    assert len(notebook["metadata"]["course"]["inputs"]) == 4
    assert (FOLDER / "arkusz-2025.pdf").read_bytes().startswith(b"%PDF-")
    symbols = (FOLDER / "symbole.txt").read_text().splitlines()
    assert len(symbols) == 2000 and all(len(line) == 12 and set(line) <= set("o+*") for line in symbols)
    assert len((FOLDER / "dron.txt").read_text().splitlines()) == 100
    for document in (ROOT / "README.md", FOLDER / "README.md"):
        for target in re.findall(r"\]\(([^)]+)\)", document.read_text()):
            if ":" not in target and not target.startswith("#"):
                assert (document.parent / target.split("#", 1)[0]).exists(), (document, target)
    print("OK: wspólna karta 12, zadania 2.1–2.4 i 3.1–3.2, 17 pkt, 6 pustych komórek.")
    print("OK: zgodność generatora, pełne dane, PDF i odnośniki; brak osobnej karty 10.")


if __name__ == "__main__":
    main()
