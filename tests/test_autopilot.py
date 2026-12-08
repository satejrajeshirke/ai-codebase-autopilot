import unittest
from autopilot import CodebaseAutopilot


class TestCodebaseAutopilot(unittest.TestCase):
    def test_index_review_and_hitl_patch(self):
        bot = CodebaseAutopilot()
        bot.index_file("auth.py", "def verify_jwt(): pass")
        self.assertEqual(bot.search("verify_jwt")[0]["path"], "auth.py")

        findings = bot.review_diff("+eval(user_input)")
        self.assertEqual(findings[0]["rule"], "unsafe_eval")

        prop = bot.propose_patch("p1", "auth.py", "Fix eval", "-eval(x)\n+ast.literal_eval(x)")
        self.assertFalse(prop.approved)
        self.assertTrue(bot.approve_patch("p1").approved)


if __name__ == "__main__":
    unittest.main()
