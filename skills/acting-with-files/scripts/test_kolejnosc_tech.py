#!/usr/bin/env python3
"""Test: kolejnosc.py czyta blok mapa-warstw z planu technicznego (TECH.md), gdy specyfikacja go nie ma (IP50.13 = a, 09.12.2026).

Oczekiwane (zapisane przed uruchomieniem): atrapa z blokiem tylko w TECH.md → 3 rzeczy, nazwy warstw {0, 1, 2};
gdy SPEC w kanon/ też ma blok — wygrywa SPEC (1 rzecz, bez warstwy_nazwy); projekt bez bloku → pole „blad”.
Uruchom: python3 test_kolejnosc_tech.py  (kod 0 = przechodzi)
"""
import json, os, subprocess, sys, tempfile

SK = os.path.dirname(os.path.abspath(__file__))
TECH = """# Atrapa — plan techniczny

## Mapa warstw
<!-- warstwy-nazwy: 0 = szkielet; 1 = dane lokalne; 2 = funkcje -->
<!-- warstwy-gotowe: 0 -->
<!-- mapa-warstw:poczatek -->
| kolejność | rozdział | rzecz | plan | warstwy | bramka | stan |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | K1 | szkielet aplikacji | PLAN-A | 0 | 0 | GOTOWE |
| 2 | K2 | baza lokalna | PLAN-A | 1 | 1 | BRAK |
| 3 | K3 | ekran Dziś | PLAN-A | 2 | 2 | nieaudytowane |
<!-- mapa-warstw:koniec -->
"""
SPEC = """<!-- mapa-warstw:poczatek -->
| 1 | 000 | rzecz ze SPEC | — | 0 | 0 | BRAK |
<!-- mapa-warstw:koniec -->
"""


def uruchom(kat, projekt):
    ust = os.path.join(kat, "ust.json")
    json.dump({"spec_glob": kat + "/{projekt}/kanon/**/SPEC*.md", "tech_glob": kat + "/{projekt}/.planning/*/TECH.md",
               "katalog_planu": kat + "/{projekt}/.planning/{plan}", "kanban_db": None}, open(ust, "w"))
    r = subprocess.run([sys.executable, os.path.join(SK, "kolejnosc.py"), projekt, "--json", "--ustawienia", ust],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def main():
    bledy = 0
    with tempfile.TemporaryDirectory() as kat:
        os.makedirs(kat + "/P/.planning/PLAN-A")
        open(kat + "/P/.planning/PLAN-A/TECH.md", "w", encoding="utf-8").write(TECH)
        open(kat + "/P/.planning/PLAN-A/task_plan.md", "w", encoding="utf-8").write("# Plan\n\n### Phase 1: K1\n- **Status:** complete\n")
        w = uruchom(kat, "P")
        for opis, ok in (("3 rzeczy z TECH.md", w.get("rzeczy") == 3),
                         ("źródło = TECH.md", str(w.get("spec", "")).endswith("TECH.md")),
                         ("nazwy warstw 0–2", w.get("warstwy_nazwy") == {"0": "szkielet", "1": "dane lokalne", "2": "funkcje"}),
                         ("warstwy gotowe [0]", w.get("warstwy_gotowe") == [0]),
                         ("1 gotowa rzecz", w.get("gotowe") == 1)):
            print(("OK  " if ok else "BŁĄD") + " " + opis)
            bledy += not ok
        os.makedirs(kat + "/P/kanon")
        open(kat + "/P/kanon/SPEC-P.md", "w", encoding="utf-8").write(SPEC)
        w = uruchom(kat, "P")
        ok = w.get("rzeczy") == 1 and "warstwy_nazwy" not in w
        print(("OK  " if ok else "BŁĄD") + " SPEC ma pierwszeństwo przed TECH.md")
        bledy += not ok
        w = uruchom(kat, "BRAK")
        ok = "blad" in w
        print(("OK  " if ok else "BŁĄD") + " projekt bez bloku → pole blad")
        bledy += not ok
    # 15.12.2026 (t_57bd84bc): kilka planów z mapą → wiersze wszystkich, nazwa planu przy wierszu, bramka wg gotowości JEGO mapy
    with tempfile.TemporaryDirectory() as kat:
        for nazwa, gotowe in (("PLAN-A", "0"), ("PLAN-B", "—")):
            os.makedirs(kat + "/P/.planning/" + nazwa)
            open(kat + "/P/.planning/%s/TECH.md" % nazwa, "w", encoding="utf-8").write(
                TECH.replace("PLAN-A", nazwa).replace("warstwy-gotowe: 0", "warstwy-gotowe: " + gotowe))
            open(kat + "/P/.planning/%s/task_plan.md" % nazwa, "w", encoding="utf-8").write("# Plan\n\n### Phase 1: K1\n- **Status:** complete\n")
        w = uruchom(kat, "P")
        poz = w.get("do_kodu_teraz", []) + w.get("czeka_na_warstwe", []) + w.get("gotowe_lista", [])
        po_planie = {n: sorted(p["kolejnosc"] for p in poz if p.get("mapa") == n) for n in ("PLAN-A", "PLAN-B")}
        czeka_b = [p for p in w.get("czeka_na_warstwe", []) if p.get("mapa") == "PLAN-B"]
        for opis, ok in (("2 plany → 6 rzeczy", w.get("rzeczy") == 6),
                         ("nazwa planu przy każdym wierszu", po_planie == {"PLAN-A": [1, 2, 3], "PLAN-B": [1, 2, 3]}),
                         ("lista map w wyniku", len(w.get("mapy", [])) == 2),
                         ("bramka wg własnej mapy: PLAN-B czeka na warstwę 0 (2 wiersze)", len(czeka_b) == 2)):
            print(("OK  " if ok else "BŁĄD") + " " + opis)
            bledy += not ok
    print("bledy:", bledy)
    return 1 if bledy else 0


if __name__ == "__main__":
    sys.exit(main())
