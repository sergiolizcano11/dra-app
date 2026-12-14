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
                self.assertEqual(len(unit["questions"]), 15)

    def test_questions_valid_and_unique(self):
        bank = all_questions()
        self.assertEqual(len(bank), 180)
        for q in bank.values():
            self.assertEqual(len(q["options"]), 4)
            self.assertIn(q["correct"], range(4))
            self.assertIn(q["area"], AREAS)
            self.assertTrue(q["explanation"])
            self.assertNotIn("olymp", (q["question"] + q["title"]).lower())

    def test_unit_questions_carry_course_and_unit(self):
        questions = unit_questions("3ESO", "no-existe")
        self.assertEqual(len(questions), 15)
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


class TestSegundaRonda(unittest.TestCase):
    def test_time_of_day_and_mood(self):
        from core.logic import dragon_mood, time_of_day
        self.assertEqual(time_of_day(8), "matin")
        self.assertEqual(time_of_day(13), "jour")
        self.assertEqual(time_of_day(20), "crepuscule")
        self.assertEqual(time_of_day(2), "nuit")
        mood, msg = dragon_mood("2026-12-01T09:00:00+00:00",
                                today=date(2026, 12, 13))
        self.assertEqual(mood, "faim")
        self.assertIn("sans pression", msg)  # hambre sin castigar

    def test_spaced_review_1_3_7(self):
        from core.logic import review_schedule
        answers = [{"MisionId": "q1", "Correcta": "False",
                    "FechaISO": "2026-12-12T09:00:00+00:00"}]
        due, upcoming = review_schedule(answers, today=date(2026, 12, 12))
        self.assertEqual((due, upcoming), ([], ["q1"]))  # vuelve mañana
        due, _ = review_schedule(answers, today=date(2026, 12, 13))
        self.assertEqual(due, ["q1"])
        answers.append({"MisionId": "q1", "Correcta": "False",
                        "FechaISO": "2026-12-13T09:00:00+00:00"})
        due, upcoming = review_schedule(answers, today=date(2026, 12, 15))
        self.assertEqual((due, upcoming), ([], ["q1"]))  # 3 días
        due, _ = review_schedule(answers, today=date(2026, 12, 16))
        self.assertEqual(due, ["q1"])
        answers.append({"MisionId": "q1", "Correcta": "True",
                        "FechaISO": "2026-12-16T09:00:00+00:00"})
        self.assertEqual(review_schedule(answers, today=date(2026, 12, 20)),
                         ([], []))

    def test_shuffled_options_stable_and_correct(self):
        from core.logic import shuffled_options
        question = {"id": "q1", "options": ["a", "b", "c", "d"], "correct": 2}
        options, index = shuffled_options(question, "A07|3E-2026")
        self.assertEqual(sorted(options), ["a", "b", "c", "d"])
        self.assertEqual(options[index], "c")
        self.assertEqual(shuffled_options(question, "A07|3E-2026"),
                         (options, index))  # estable al recargar

    def test_journey_and_sets(self):
        from core.logic import buy_set, journey_nodes, set_price
        units = [{"id": "u1", "title": "U1",
                  "questions": [{"id": "q1"}, {"id": "q2"}]},
                 {"id": "u2", "title": "U2", "questions": [{"id": "q3"}]}]
        answers = [{"MisionId": "q1", "Correcta": "True"},
                   {"MisionId": "q2", "Correcta": "True"}]
        nodes = journey_nodes(answers, units, "u2")
        self.assertEqual([n["state"] for n in nodes], ["done", "current"])
        self.assertEqual(set_price("sorcier", []), 60 + 70 - 20)
        ok, scales, owned, equipped, _ = buy_set(200, [], {}, "sorcier")
        self.assertTrue(ok)
        self.assertEqual(scales, 90)
        self.assertEqual(equipped, {"tete": "chapeau", "yeux": "lunettes"})

    def test_weekly_accuracy_and_diploma(self):
        from core.diploma import diploma_pdf
        from core.logic import weekly_accuracy
        answers = [
            {"FechaISO": "2026-12-07T09:00:00+00:00", "Correcta": "True"},
            {"FechaISO": "2026-12-08T09:00:00+00:00", "Correcta": "False"},
        ]
        weekly = weekly_accuracy(answers)
        self.assertEqual(weekly[0]["pct"], 50)
        pdf = diploma_pdf("A07", "Ignis", "Bébé de Feu", 2, 210, "13/12/2026")
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertIn(b"Ignis", pdf)

    def test_custom_questions_roundtrip(self):
        import pandas as pd
        from data.storage import custom_questions
        df = pd.DataFrame([[
            "prof-1", "1ESO", "1eso-u1", "grammaire", "Être",
            "Je ___ content.", "suis", "es", "est", "sont", 0,
            "Je suis.", "20", "True", "2026-12-13",
        ]], columns=["Id", "Curso", "Unidad", "Area", "Titulo", "Pregunta",
                     "Opcion1", "Opcion2", "Opcion3", "Opcion4", "Correcta",
                     "Explicacion", "XP", "Activa", "FechaAlta"])
        questions = custom_questions(df, "1ESO", "1eso-u1")
        self.assertEqual(len(questions), 1)
        self.assertEqual(questions[0]["options"][0], "suis")
        self.assertEqual(custom_questions(df, "2ESO", "1eso-u1"), [])


class NeedsTest(unittest.TestCase):
    def test_needs_fed_by_area_and_decay(self):
        from datetime import date
        from core.logic import dragon_needs, neediest
        today = date(2026, 12, 14)
        answers = [
            {"Area": "vocabulaire", "Correcta": "True", "FechaISO": "2026-12-14T10:00:00"},
            {"Area": "vocabulaire", "Correcta": "True", "FechaISO": "2026-12-13T10:00:00"},
        ]
        needs = dragon_needs(answers, today)
        self.assertGreater(needs["faim"], needs["energie"])
        self.assertEqual(needs["energie"], 55)
        key, ask = neediest(needs)
        self.assertIn(key, ("energie", "humeur"))
        old = [{"Area": "grammaire", "Correcta": "True", "FechaISO": "2026-12-01T10:00:00"}]
        self.assertLess(dragon_needs(old, today)["energie"], 55)


class DailyRequestTest(unittest.TestCase):
    def test_review_first_then_neediest_area(self):
        from datetime import date
        from core.logic import daily_request
        qs = [
            {"id": "q1", "area": "vocabulaire", "title": "Salutations"},
            {"id": "q2", "area": "grammaire", "title": "Être"},
        ]
        today = date(2026, 12, 14)
        failed = [{"MisionId": "q2", "Correcta": "False", "Area": "grammaire",
                   "FechaISO": "2026-12-12T10:00:00"}]
        req = daily_request(failed, qs, today)
        self.assertEqual(req["question"]["id"], "q2")
        self.assertEqual(req["reason"], "review")
        fed = [{"MisionId": "q1", "Correcta": "True", "Area": "vocabulaire",
                "FechaISO": "2026-12-14T10:00:00"}]
        req = daily_request(fed, qs, today)
        self.assertEqual(req["question"]["id"], "q2")


class EvolutionPathTest(unittest.TestCase):
    def test_choice_due_once(self):
        from core.logic import evolution_choice_due
        self.assertFalse(evolution_choice_due(40, ""))
        self.assertTrue(evolution_choice_due(60, ""))
        self.assertFalse(evolution_choice_due(200, "ailes"))


class StorageRowTest(unittest.TestCase):
    def test_answer_row_keeps_correcta_text(self):
        from data.storage import FILE_ANSWERS, _row_data
        row = {"FechaISO": "2026-12-14T10:00:00", "Alias": "A07",
               "Clase": "3E", "MisionId": "q1", "Correcta": "True", "XPConcedido": "20"}
        data = _row_data(FILE_ANSWERS, row)
        self.assertEqual(data["Correcta"], "True")


class EvolutionNanTest(unittest.TestCase):
    def test_nan_camino_still_due(self):
        from core.logic import evolution_choice_due
        self.assertTrue(evolution_choice_due(100, "nan"))
        self.assertTrue(evolution_choice_due(100, float("nan")))


class CarnetTest(unittest.TestCase):
    def test_carnet_pdf(self):
        from core.diploma import carnet_pdf
        pdf = carnet_pdf("ALIAS", "Ignis", "Feu", "Bebe", 80, "Ailes du vent",
                         1, 2, [("Vocabulaire", 3, 100)], ["les salutations"],
                         "14/12/2026")
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertIn(b"Carnet de mon dragon", pdf)


class SealTest(unittest.TestCase):
    def test_seals_differ(self):
        from core.logic import seal_for_unit
        self.assertNotEqual(seal_for_unit(0)["emoji"], seal_for_unit(1)["emoji"])
        self.assertTrue(seal_for_unit(0)["name"])


class SoundTest(unittest.TestCase):
    def test_tone_wav(self):
        import sys, types
        sys.modules.setdefault("streamlit", types.ModuleType("streamlit"))
        sys.modules.setdefault("gtts", types.SimpleNamespace(gTTS=object))
        from core.audio import tone_wav
        self.assertTrue(tone_wav("correct").startswith(b"RIFF"))
        self.assertGreater(len(tone_wav("evolve")), len(tone_wav("correct")))


class SelectMissionsTest(unittest.TestCase):
    def test_avoids_passed_and_rotates(self):
        from core.logic import select_missions
        qs = [{"id": f"q{i}"} for i in range(15)]
        answers = [{"MisionId": "q0", "Correcta": "True"}]
        picked = select_missions(qs, answers, seed="A07|2026-12-14")
        self.assertEqual(len(picked), 5)
        self.assertNotIn("q0", [q["id"] for q in picked])
        other = select_missions(qs, answers, seed="B12|2026-12-14")
        self.assertNotEqual([q["id"] for q in picked],
                            [q["id"] for q in other])


class BalancedMissionsTest(unittest.TestCase):
    def test_each_need_present(self):
        from core.logic import select_missions
        areas = ["vocabulaire", "grammaire", "comprehension", "culture"]
        qs = [{"id": f"q{i}", "area": areas[i % 4]} for i in range(16)]
        picked = select_missions(qs, [], seed="A07")
        got = {q["area"] for q in picked}
        self.assertIn("vocabulaire", got)
        self.assertIn("grammaire", got)
        self.assertTrue(got & {"comprehension", "culture"})
