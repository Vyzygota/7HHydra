#!/usr/bin/env python3
"""Testy fazy_planu.py (jeden parser faz; stemplowanie dat: test_daty_faz.py). Uruchomienie: python3 test_fazy_planu.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fazy_planu as F

T0 = datetime(2026, 10, 29, 14, 7)
PLAN = ("# Plan: X\n\n### Phase 1: A\n**Status:** pending\n**Gotowe, gdy:** x\n\n"
        "### Phase 2 \u2014 B\n- **Status:** In Progress \u2014 uwaga\n\n## Blokady\n(brak)\n")


class Podstawa(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.kat = self._t.name
        self.plan = os.path.join(self.kat, "task_plan.md")

    def tearDown(self):
        self._t.cleanup()

    def zapisz(self, tekst):
        with open(self.plan, "w", encoding="utf-8", newline="") as f:
            f.write(tekst)

    def czytaj(self):
        with open(self.plan, encoding="utf-8", newline="") as f:
            return f.read()


class TestParser(Podstawa):
    def test_liczba_faz_jak_grep(self):
        self.zapisz(PLAN)
        grep = int(subprocess.run(["grep", "-c", "^### Phase", self.plan], capture_output=True, text=True).stdout)
        self.assertEqual(len(F.wczytaj_plan(self.plan)), grep)
        self.assertEqual(grep, 2)

    def test_status_znormalizowany(self):
        self.zapisz(PLAN)
        f = F.wczytaj_plan(self.plan)
        self.assertEqual([x["status_norm"] for x in f], ["pending", "in_progress"])
        self.assertEqual([x["status"] for x in f], ["pending", "in_progress"])
        self.assertEqual(f[1]["tytul"], "B")

    def test_status_nieznany_i_brak(self):
        f = F.parsuj_plan(["### Phase 1: A", "**Status:** partial", "### Phase 2: B"])
        self.assertEqual([(x["status"], x["status_norm"]) for x in f], [("nieznany", "partial"), ("nieznany", "")])

    def test_nieznormalizowane_naglowki(self):
        linie = ["## Phase 1: a", "### Faza 2: b", "### Phase 3: c", "#### Phase 4: d", "tekst Phase 5"]
        self.assertEqual([n for n, _ in F.nieznormalizowane_naglowki(linie)], [1, 2, 4])
        self.assertEqual(len(F.parsuj_plan(linie)), 1)
        self.assertEqual(len(F.ostrzezenia_formatu(linie, F.parsuj_plan(linie))), 1)
        self.assertEqual(F.ostrzezenia_formatu(["### Phase 1: a"], F.parsuj_plan(["### Phase 1: a"])), [])

    def test_klucze_powtorzonych_numerow(self):
        f = F.parsuj_plan(["### Phase 1: a", "### Phase 1: b", "### Phase 2: c", "### Phase 1: d"])
        self.assertEqual(F.klucze_faz(f), ["1", "1#2", "2", "1#3"])

    def test_daty_pola(self):
        self.assertEqual(F.parsuj_date_godz("2026-10-29 14:07"), (date(2026, 10, 29), datetime(2026, 10, 29, 14, 7)))
        self.assertEqual(F.parsuj_date_godz("2026-10-29"), (date(2026, 10, 29), None))
        self.assertEqual(F.parsuj_date_godz("2026-13-45"), (None, None))
        self.assertEqual(F.parsuj_date_godz("jutro"), (None, None))
        self.assertEqual(F.parsuj_date_godz(None), (None, None))

    def test_pola_po_naglowku_h2_ignorowane(self):
        f = F.parsuj_plan(["### Phase 1: a", "**Status:** pending", "## Korekta", "**Status:** complete", "**Start:** 2026-10-29 10:00"])
        self.assertEqual((f[0]["status"], f[0]["start_stempel"]), ("pending", None))

    def test_wyciagnij_karty_z_symbolami(self):
        tekst = "t_11111111, t_22222222 [U1, U2], t_33333333 [K5b] (po t_99999999); po t_88888888, t_77777777; t_22222222 [U2; U3]"
        self.assertEqual(
            F.wyciagnij_karty_z_symbolami(tekst),
            [("t_11111111", []), ("t_22222222", ["U1", "U2", "U3"]), ("t_33333333", ["K5b"])],
        )
        # zgodność wsteczna: wyciagnij_karty nadal zwraca czyste identyfikatory w tej samej kolejności
        self.assertEqual(F.wyciagnij_karty(tekst), ["t_11111111", "t_22222222", "t_33333333"])
        self.assertEqual(F.wyciagnij_karty_z_symbolami(""), [])
        self.assertEqual(F.wyciagnij_karty_z_symbolami("—"), [])

    def test_opis_slowny_w_nawiasie_nie_jest_lista_symboli(self):
        tekst = "t_11111111 [zapis przełącznika w profilu, IP52.47; przed K5], t_22222222 [U1 U2], t_33333333 [K0R, S, 050#35]"
        self.assertEqual(
            F.wyciagnij_karty_z_symbolami(tekst),
            [("t_11111111", []), ("t_22222222", ["U1", "U2"]), ("t_33333333", ["K0R", "S", "050#35"])],
        )

    def test_parsuj_plan_karty_symbole(self):
        f = F.parsuj_plan(["### Phase 4: Budowa", "- **Status:** in_progress", "- **Kanban:** t_a1b2c3d4 [U1, U2], t_00112233"])
        self.assertEqual(f[0]["karty"], ["t_a1b2c3d4", "t_00112233"])
        self.assertEqual(f[0]["karty_symbole"], [("t_a1b2c3d4", ["U1", "U2"]), ("t_00112233", [])])

    def test_numer_z_kropka(self):
        f = F.parsuj_plan(["### Phase 3: a", "**Status:** complete", "### Phase 3.5: wstawka", "**Status:** pending", "### Phase 3.10: b", "### Phase 4: c"])
        self.assertEqual([x["nr"] for x in f], ["3", "3.5", "3.10", "4"])
        self.assertEqual(F.klucze_faz(f), ["3", "3.5", "3.10", "4"])
        # sortowanie krotką liczb: 3 < 3.5 < 3.9 < 3.10 < 4 (float dałby 3.10 < 3.5)
        self.assertEqual(sorted(["4", "3.10", "3.5", "3.9", "3"], key=F.nr_klucz), ["3", "3.5", "3.9", "3.10", "4"])
        self.assertEqual((F.nr_norm("3"), F.nr_norm("3.5")), (3, "3.5"))


class KomentarzHtmlTest(unittest.TestCase):
    def status(self, *srodek):
        return F.parsuj_plan(["### Phase 1: A", *srodek, "**Status:** pending"])[0]["status"]

    def test_status_i_faza_w_komentarzu_sie_nie_licza(self):
        self.assertEqual(self.status("<!--", "**Status:** complete", "-->"), "pending")
        self.assertEqual(self.status("tekst ` samotny", "<!-- ", "**Status:** complete", "-->"), "pending")
        self.assertEqual(len(F.parsuj_plan(["<!--", "### Phase 9: przykład", "-->", "### Phase 1: A"])), 1)

    def test_znacznik_w_kodzie_i_niedomkniety_nie_chowa_planu(self):
        for przed in (["opis `<!--` w grawisach"], ["<!-- niedomknięty"], ["```", "<!--", "```"]):
            fazy = F.parsuj_plan(przed + ["### Phase 1: A", "**Status:** complete", "-->" if "`<" in przed[0] else ""])
            self.assertEqual([f["status"] for f in fazy], ["complete"], przed)


if __name__ == "__main__":
    unittest.main(verbosity=1)
