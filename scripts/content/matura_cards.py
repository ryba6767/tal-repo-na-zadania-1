"""Uproszczone karty maturalne: polecenia CKE i puste komórki na kod."""
import copy
import re


MATURA_2025_SLUG = "matura_2025_zadania_2_i_3"


def merge_matura_2025_lessons(lessons):
    """Karta 10 pozostaje źródłem części symbolicznej, ale nie osobną kartą kursu."""
    parts = {lesson["number"]: lesson for lesson in lessons if lesson["number"] in {10, 12}}
    if set(parts) != {10, 12}:
        raise ValueError("Do połączenia matury 2025 potrzebne są zadania z kart 10 i 12.")
    combined = copy.deepcopy(parts[12])
    combined.update(
        slug=MATURA_2025_SLUG,
        title="Matura 2025: Zapis symboliczny i Dron",
        destination="Samodzielne rozwiązanie zadań 2 i 3 matury 2025; razem 17 punktów.",
        tasks=copy.deepcopy(parts[10]["tasks"] + parts[12]["tasks"]),
        merged_from=copy.deepcopy([parts[10], parts[12]]),
    )
    return [combined if lesson["number"] == 12 else lesson
            for lesson in lessons if lesson["number"] != 10]


def combine_matura_2025_cards(symbols, drone):
    """Łączy treści i dane obu zadań, zachowując polecenia CKE i komórki ucznia."""
    result = copy.deepcopy(drone)
    variant = drone["metadata"]["course"]["variant"]
    if symbols["metadata"]["course"]["variant"] != variant:
        raise ValueError("Nie można łączyć wersji ucznia z wersją prowadzącego.")
    inputs = list(dict.fromkeys(symbols["metadata"]["course"]["inputs"]
                               + drone["metadata"]["course"]["inputs"]))
    intro = """# Karta pracy 12. Matura 2025 — Zapis symboliczny i Dron

**Kurs:** Python — programowanie do matury rozszerzonej z informatyki

**Prowadzący:** por. Jakub GRĄTKIEWICZ · jakub.gratkiewicz@wat.edu.pl

**Zadania maturalne:** CKE, egzamin maturalny z informatyki, poziom rozszerzony, Formuła 2023, 14 maja 2025 r., arkusz `MINP-R0-100-2505`:

- **Zadanie 2 „Zapis symboliczny” — 11 punktów:** podpunkty 2.1–2.4.
- **Zadanie 3 „Dron” — 6 punktów:** podpunkty 3.1–3.2; zadanie 3.2 obejmuje części a) i b).

**Łącznie: 17 punktów.**

**Oryginalny arkusz:** [arkusz-2025.pdf](arkusz-2025.pdf)

Samodzielnie rozwiąż oba zadania w języku Python. Wpisz własny kod w pustych komórkach bezpośrednio pod poleceniami. Samodzielnie napisz również odczyt danych i zapis odpowiedzi. Zachowano oryginalną numerację podpunktów CKE.

Wszystkie pliki wejściowe znajdują się obok notatnika:

- dla zadania 2: `symbole_przyklad.txt` i `symbole.txt`;
- dla zadania 3: `dron_przyklad.txt` i `dron.txt`.

Przykłady służą do sprawdzenia działania kodu. Odpowiedzi do oceny oblicz dla pełnych plików `symbole.txt` i `dron.txt`. Nie zmieniaj danych wejściowych.

Do oceny oddaj uzupełniony `karta_pracy.ipynb` z własnym kodem oraz dwa pliki:

- **`wyniki2.txt`** — odpowiedzi do zadań 2.1–2.4;
- **`wyniki3.txt`** — odpowiedzi do zadań 3.1–3.2, w tym obu części a) i b).

Każdą odpowiedź poprzedź numerem podpunktu. Przed oddaniem zrestartuj jądro, uruchom własny kod od początku i zapisz notatnik oraz pliki odpowiedzi.
"""
    first = copy.deepcopy(drone["cells"][0])
    first["id"] = "12-intro"
    first["source"] = intro.splitlines(keepends=True)
    first["metadata"]["presentation"].update(section="intro", title="Matura 2025 — dwa zadania", kind="intro")
    cells = [first]
    for label, notebook in [("z2", symbols), ("z3", drone)]:
        for original in notebook["cells"][1:]:
            cell = copy.deepcopy(original)
            cell["id"] = "12-" + label + "-" + cell["id"]
            meta = cell["metadata"]["presentation"]
            meta["section"] = label + "-" + meta["section"]
            cells.append(cell)
    result["cells"] = cells
    result["metadata"]["course"].update(
        number=12, title="Matura 2025: Zapis symboliczny i Dron", inputs=inputs,
        class_tasks=sum(nb["metadata"]["course"]["class_tasks"] for nb in (symbols, drone)),
        homework_tasks=sum(nb["metadata"]["course"]["homework_tasks"] for nb in (symbols, drone)),
        total_points=17, exam_tasks=["2", "3"],
    )
    return result


def simplify_matura_card(notebook):
    number = notebook["metadata"]["course"]["number"]
    if number not in {8, 10, 12}:
        return notebook
    result = copy.deepcopy(notebook)
    official = [cell for cell in result["cells"]
                if cell["cell_type"] == "markdown"
                and cell.get("metadata", {}).get("presentation", {}).get("kind") == "matura"]
    if not official:
        raise ValueError(f"Karta {number}: brak treści zadania maturalnego.")
    source_block = "".join(official[0]["source"])
    source_line = next(line for line in source_block.splitlines() if line.startswith("**Źródło:**"))
    source_line = source_line.replace("**Źródło:**", "**Zadanie maturalne:**", 1).rstrip()
    pdf_link = re.search(r"\[arkusz-\d+\.pdf\]\([^)]+\)", source_block).group(0)
    cells = []
    task_numbers = []
    result_files = []
    for cell in official[1:]:
        raw = "".join(cell["source"]).strip()
        parts = raw.split("\n\n", 1)
        if len(parts) == 2 and parts[1].startswith("### "):
            raw = parts[1]
        raw = re.sub(r"^### ", "## ", raw)
        raw = raw.split("\n\nDo oceny oddajesz:", 1)[0].rstrip() + "\n"
        result_files.extend(re.findall(r"\bwyniki\d+(?:_\d+)?\.txt\b", raw))
        title = raw.splitlines()[0].removeprefix("## ")
        task = re.match(r"Zadanie (\d+\.\d+)\.\s", title)
        cell["source"] = raw.splitlines(keepends=True)
        cell["metadata"]["presentation"]["title"] = title
        cell["metadata"]["presentation"]["kind"] = "exercise" if task else "matura"
        cells.append(cell)
        if task:
            task_numbers.append(task[1])
            cells.append({
                "id": cell["id"].removesuffix("-md") + "-py",
                "cell_type": "code",
                "metadata": {"tags": ["exercise"],
                             "presentation": copy.deepcopy(cell["metadata"]["presentation"])},
                "source": [], "execution_count": None, "outputs": []
            })
    expected = {8: 4, 10: 4, 12: 2}[number]
    if len(task_numbers) != expected:
        raise ValueError(f"Karta {number}: oczekiwano {expected} podpunktów, odczytano {len(task_numbers)}.")
    names = result["metadata"]["course"]["inputs"]
    results = ", ".join(f"`{name}`" for name in dict.fromkeys(result_files))
    title = {8: "Liczby", 10: "Zapis symboliczny", 12: "Dron"}[number]
    intro = f"""# Karta pracy {number:02d}. {title} — sprawdzenie wiadomości

**Kurs:** Python — programowanie do matury rozszerzonej z informatyki  
**Prowadzący:** por. Jakub GRĄTKIEWICZ · jakub.gratkiewicz@wat.edu.pl

{source_line}  
**Oryginalny arkusz:** {pdf_link}

Samodzielnie rozwiąż zadania {task_numbers[0]}–{task_numbers[-1]} w języku Python. Wpisz rozwiązania w pustych komórkach bezpośrednio pod poleceniami. Samodzielnie napisz również kod wczytujący dane i zapisujący odpowiedzi.

Pliki wejściowe znajdują się obok notatnika: {", ".join(f"`{name}`" for name in names)}.

Do oceny oddaj uzupełniony `karta_pracy.ipynb` z własnym kodem oraz plik {results} z odpowiedziami dla pełnych danych, poprzedzonymi numerami zadań. Przed oddaniem uruchom własny kod od początku i zapisz notatnik.
"""
    first = result["cells"][0]
    first["source"] = intro.splitlines(keepends=True)
    first["metadata"]["presentation"].update(title="Sprawdzenie wiadomości", kind="intro")
    result["cells"] = [first] + cells
    result["metadata"]["course"].update(class_tasks=expected, homework_tasks=0)
    return result
