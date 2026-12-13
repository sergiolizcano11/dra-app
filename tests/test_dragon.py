"""Tests de la lógica del dragón: python -m unittest discover tests"""

import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.logic import (
    AREAS, area_strengths, buy_color, buy_item, equip,
    failed_question_ids, next_stage_xp, stage_for_xp, unit_medals,
    update_streak, weekly_xp,
)
from data.questions import COURSES, all_questions, unit_questions
from data.storage import class_config, hash_personal_code


class TestQuestions(unittest.TestCase):
    def test_courses_and_units(self):
        self.assertEqual(list(COURSES), ["1ESO", "2ESO", "3ESO", "4ESO",
                                         "1BACH", "2BACH"])
        for course in COURSES.values():
            self.assertEqual(len(course["units"]), 2)
            for unit in course["units"]:
                self.assertEqual(len(unit["questions"]), 5)

    def test_questions_valid_and_unique(self):
        bank = all_questions()
        self.assertEqual(len(bank), 60)
        for q in bank.values():
            self.assertEqual(len(q["options"]), 4)
            self.assertIn(q["correct"], range(4))
            self.assertIn(q["area"], AREAS)
            self.assertTrue(q["explanation"])
            self.assertNotIn("olymp", (q["question"] + q["title"]).lower())

    def test_unit_questions_carry_course_and_unit(self):
        questions = unit_questions("3ESO", "no-existe")
        self.assertEqual(len(questions), 5)
        self.assertEqual(questions[0]["course"], "3ESO")


class TestTamagotchi(unittest.TestCase):
    def test_stages_recalibrated(self):
        self.assertEqual(stage_for_xp(0), "egg")
        self.assertEqual(stage_for_xp(60), "baby")
        self.assertEqual(stage_for_xp(180), "young")
        self.assertEqual(stage_for_xp(420), "adult")
        self.assertEqual(stage_for_xp(800), "legendary")
        self.assertEqual(next_stage_xp(20), 60)
        self.assertIsNone(next_stage_xp(900))

    def test_areas_and_review(self):
        answers = [
            {"MisionId": "q1", "Area": "grammaire", "Correcta": "False"},
            {"MisionId": "q2", "Area": "grammaire", "Correcta": "True"},
            {"MisionId": "q3", "Area": "vocabulaire", "Correcta": "True"},
        ]
        strengths = area_strengths(answers)
        self.assertEqual(strengths["grammaire"]["pct"], 50)
        self.assertEqual(failed_question_ids(answers), ["q1"])
        answers.append({"MisionId": "q1", "Area": "grammaire",
                        "Correcta": "True"})
        self.assertEqual(failed_question_ids(answers), [])

    def test_medals_streak_weekly(self):
        unit = {"id": "u1", "questions": [{"id": "q1"}, {"id": "q2"}]}
        answers = [{"MisionId": "q1", "Correcta": "True"},
                   {"MisionId": "q2", "Correcta": "True"}]
        self.assertEqual(unit_medals(answers, [unit]), ["u1"])
        streak, _ = update_streak("2026-12-12", 3, today=date(2026, 12, 13))
        self.assertEqual(streak, 4)
        streak, _ = update_streak("2026-12-01", 9, today=date(2026, 12, 13))
        self.assertEqual(streak, 1)
        weekly = [{"FechaISO": "2026-12-13T09:00:00+00:00",
                   "XPConcedido": "20"}]
        self.assertEqual(weekly_xp(weekly, today=date(2026, 12, 13)), 20)


class TestBoutique(unittest.TestCase):
    def test_buy_and_equip(self):
        ok, scales, owned, _ = buy_item(100, [], "lunettes")
        self.assertTrue(ok)
        self.assertEqual(scales, 30)
        ok, scales, owned, _ = buy_item(scales, owned, "couronne")
        self.assertFalse(ok)  # sin escamas suficientes
        equipped = equip({}, "lunettes")
        self.assertEqual(equipped, {"yeux": "lunettes"})
        self.assertEqual(equip(equipped, "lunettes"), {})  # quitar

    def test_colors(self):
        ok, scales, owned, _ = buy_color(100, [], "violet")
        self.assertTrue(ok)
        self.assertEqual(scales, 20)
        ok, scales, owned, _ = buy_color(scales, owned, "violet")
        self.assertTrue(ok)
        self.assertEqual(scales, 20)  # ya comprado, no cobra otra vez


class TestStorageHelpers(unittest.TestCase):
    def test_hash_and_default_config(self):
        self.assertNotEqual(
            hash_personal_code("A07", "3E-2026", "DR-AAAA-BBBB"),
            hash_personal_code("A07", "3E-2026", "DR-CCCC-DDDD"),
        )
        cfg = class_config(None, "3e-2026", "1ESO", "1eso-u1")
        self.assertEqual(cfg["Curso"], "1ESO")
        self.assertFalse(cfg["Archivada"])


if __name__ == "__main__":
    unittest.main()
