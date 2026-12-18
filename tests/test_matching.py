import unittest
from matching import calculate_match, text_similarity


REQUIREMENTS = [
    {"skill_id": 1, "name": "Python", "is_required": True, "importance": 3},
    {"skill_id": 2, "name": "SQL", "is_required": False, "importance": 1}
]
JOB = "Python SQL software development internship"


class MatchingTests(unittest.TestCase):
    def test_empty_profile(self):
        result = calculate_match(REQUIREMENTS, {}, "", JOB)
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["level"], "Not Yet")
        self.assertEqual(result["missing_information"], ["Python", "SQL"])

    def test_supported_skill_scores_higher(self):
        self_reported = {1: {"evidence": []}}
        supported = {1: {"evidence": [{"title": "Python project"}]}}
        first = calculate_match(REQUIREMENTS, self_reported, "Python", JOB)
        second = calculate_match(REQUIREMENTS, supported, "Python", JOB)
        self.assertGreater(second["score"], first["score"])
        self.assertEqual(second["evidence_map"][0]["status"], "evidence_supported")

    def test_simulation_does_not_modify_original(self):
        original = {1: {"evidence": []}}
        scenario = dict(original)
        scenario[2] = {"evidence": [], "hypothetical": True}
        before = calculate_match(REQUIREMENTS, original, "Python", JOB)
        after = calculate_match(REQUIREMENTS, scenario, "Python SQL", JOB)
        self.assertGreater(after["score"], before["score"])
        self.assertNotIn(2, original)
        self.assertEqual(after["evidence_map"][1]["status"], "hypothetical")

    def test_required_has_greater_weight(self):
        reqs = [
            {"skill_id": 1, "name": "Python", "is_required": True, "importance": 1},
            {"skill_id": 2, "name": "SQL", "is_required": False, "importance": 1}
        ]
        required = calculate_match(reqs, {1: {"evidence": []}}, "", JOB)
        preferred = calculate_match(reqs, {2: {"evidence": []}}, "", JOB)
        self.assertGreater(required["score"], preferred["score"])

    def test_scores_bounded(self):
        for profile in ["", "Python", JOB, "unrelated"]:
            for candidate in [{}, {1: {"evidence": []}}, {1: {"evidence": [{}]}, 2: {"evidence": [{}]}}]:
                result = calculate_match(REQUIREMENTS, candidate, profile, JOB)
                self.assertGreaterEqual(result["score"], 0)
                self.assertLessEqual(result["score"], 100)

    def test_text_similarity(self):
        self.assertGreater(
            text_similarity("Python SQL", "Python SQL"),
            text_similarity("graphic design", "Python SQL")
        )


if __name__ == "__main__":
    unittest.main()
