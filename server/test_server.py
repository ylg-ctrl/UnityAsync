import unittest
from server import choose_bot_action, settle_round


class TestServerLogic(unittest.TestCase):
    def test_settle_round(self):
        # 验证囚徒困境的 4 种算分结果
        self.assertEqual(settle_round("Cooperate", "Cooperate"), ("Both Cooperated (+3 each)", 3, 3))
        self.assertEqual(settle_round("Defect", "Cooperate"), ("P1 Defected (+5), P2 Cooperated (0)", 5, 0))
        self.assertEqual(settle_round("Cooperate", "Defect"), ("P1 Cooperated (0), P2 Defected (+5)", 0, 5))
        self.assertEqual(settle_round("Defect", "Defect"), ("Both Defected (+1 each)", 1, 1))

    def test_choose_bot_action(self):
        # 验证 Tit-for-Tat 机器人的 3 种决策情况
        self.assertEqual(choose_bot_action(None), "Cooperate")
        self.assertEqual(choose_bot_action("Cooperate"), "Cooperate")
        self.assertEqual(choose_bot_action("Defect"), "Defect")


if __name__ == "__main__":
    unittest.main()
