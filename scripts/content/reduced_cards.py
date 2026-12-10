"""Skrócone karty 07, 09 i 11: polecenia ucznia i odpowiadające im wzorce."""
from copy import deepcopy
import json
from pathlib import Path


def shorten_lessons(lessons):
    plans = json.loads(Path(__file__).with_name("reduced_tasks.json").read_text(encoding="utf-8"))
    result = []
    for source in lessons:
        plan = plans.get(str(source["number"]))
        if plan is None:
            result.append(source)
            continue
        lesson = deepcopy(source)
        original = source["tasks"]
        tasks = [deepcopy(original[i - 1]) for i in plan["selection"]]
        for task, wording in zip(tasks, plan["tasks"]):
            task.update(title=wording["title"], prompt=wording["prompt"])
        number = lesson["number"]
        if number == 7:
            # Wzorzec najlepszego fragmentu używa pomocniczego porównania średnich.
            tasks[4]["solution"] = original[5]["solution"] + "\n\n" + tasks[4]["solution"]
        elif number == 9:
            tasks[0]["solution"] = original[0]["solution"] + "\n\n" + tasks[0]["solution"]
            tasks[2]["solution"] = original[5]["solution"] + "\n\n" + tasks[2]["solution"]
            tasks[3]["solution"] = '''with open("symbole-trening.txt", "r", encoding="utf-8") as plik:
    napisy = [wiersz.rstrip("\\r\\n") for wiersz in plik]
najwiekszy_napis = max(napisy, key=dekoduj)
suma = sum(dekoduj(s) for s in napisy)
raport = {"palindromy": [s for s in napisy if s == s[::-1]],
          "kwadraty": kwadraty(napisy),
          "maksimum": (dekoduj(najwiekszy_napis), najwiekszy_napis),
          "suma": (suma, koduj(suma))}
with open("wyniki-trening.txt", "w", encoding="utf-8") as plik:
    print("palindromy:", raport["palindromy"], file=plik)
    print("kwadraty:", raport["kwadraty"], file=plik)
    print("maksimum:", *raport["maksimum"], file=plik)
    print("suma:", *raport["suma"], file=plik)'''
        elif number == 11:
            tasks[0]["solution"] = original[0]["solution"] + "\n\n" + tasks[0]["solution"]
            tasks[4]["solution"] = original[4]["solution"] + "\n\n" + tasks[4]["solution"]
        assert len(tasks) == len(plan["tasks"])
        assert len(lesson["theories"]) == len(plan["theory_before"])
        for theory, before in zip(lesson["theories"], plan["theory_before"]):
            theory["before"] = before
        lesson.update(tasks=tasks, class_tasks=plan["class_tasks"], plain_exercises=True)
        result.append(lesson)
    return result
