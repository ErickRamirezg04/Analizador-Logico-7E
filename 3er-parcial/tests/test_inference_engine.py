import unittest

from inference_engine import backward_chain, backward_chain_from_text, forward_chain, forward_chain_from_text
from logic_engine import parse_formula


def build_premises(*statements):
    premises = []
    for index, statement in enumerate(statements, start=1):
        node, _, _ = parse_formula(statement)
        premises.append({"id": index, "original_text": statement, "node": node})
    return premises


class ForwardChainingTests(unittest.TestCase):
    def test_forward_chain_records_rule_firing_order(self):
        result = forward_chain_from_text(
            "Si p entonces q.\nSi q entonces r.\nSi r entonces s.\np"
        )
        self.assertEqual(result["conclusions"], ["q", "r", "s"])
        self.assertEqual([row["Regla"] for row in result["derivations"]], ["R1", "R2", "R3"])
        self.assertEqual([row["Paso"] for row in result["derivations"]], [1, 2, 3])
        self.assertEqual([row["Regla"] for row in result["rule_firings"]], ["R1", "R2", "R3"])
        self.assertEqual([row["Orden"] for row in result["rule_firings"]], [1, 2, 3])


    def test_forward_chain_records_rule_that_fires_even_if_consequent_is_known(self):
        result = forward_chain_from_text("Si p entonces q.\np\nq")
        self.assertEqual(result["conclusions"], [])
        self.assertEqual(len(result["rule_firings"]), 1)
        self.assertIn("Sin hechos nuevos", result["rule_firings"][0]["Nuevos hechos"])

    def test_forward_chain_conjunctive_antecedent(self):
        result = forward_chain_from_text("Si p y q entonces r.\np\nq")
        self.assertIn("r", result["conclusions"])
        self.assertEqual(result["derivations"][0]["Hechos utilizados"], "p, q")


class BackwardChainingTests(unittest.TestCase):
    def test_backward_chain_three_rule_sequence(self):
        premises = build_premises(
            "Si p entonces q",
            "Si q entonces r",
            "Si r entonces s",
            "p",
        )
        goal, _, _ = parse_formula("s")
        result = backward_chain(premises, goal)
        self.assertTrue(result["proved"])
        self.assertEqual([row["Regla"] for row in result["trace"]], ["R1", "R2", "R3"])

    def test_backward_chain_clinical_style_conjunctive_rule(self):
        text = (
            "Si tengo dolor de garganta y tengo tos seca entonces tengo faringitis\n"
            "Tengo dolor de garganta\n"
            "Tengo tos seca"
        )
        result = backward_chain_from_text(text, "¿tengo faringitis?")
        self.assertTrue(result["proved"])
        self.assertEqual(result["trace"][0]["Regla"], "R1")
        self.assertIn("tengo faringitis", result["goal"])

    def test_backward_chain_reports_unproved_subgoal(self):
        premises = build_premises("Si p entonces q")
        goal, _, _ = parse_formula("q")
        result = backward_chain(premises, goal)
        self.assertFalse(result["proved"])
        self.assertTrue(any("p" in row for row in result["unproved_subgoals"]))

    def test_backward_chain_can_use_an_alternative_in_disjunctive_antecedent(self):
        premises = build_premises("Si p o q entonces r", "q")
        goal, _, _ = parse_formula("r")
        result = backward_chain(premises, goal)
        self.assertTrue(result["proved"])
        self.assertEqual(len(result["trace"]), 1)

    def test_backward_chain_supports_negative_facts_and_goals(self):
        premises = build_premises("Si no p entonces q", "no p")
        goal, _, _ = parse_formula("q")
        self.assertTrue(backward_chain(premises, goal)["proved"])
        negative_goal, _, _ = parse_formula("no p")
        self.assertTrue(backward_chain(premises, negative_goal)["proved"])

    def test_backward_chain_detects_cycles(self):
        premises = build_premises("Si p entonces q", "Si q entonces p")
        goal, _, _ = parse_formula("q")
        result = backward_chain(premises, goal)
        self.assertFalse(result["proved"])
        self.assertTrue(any("ciclo" in item.lower() for item in result["unproved_subgoals"]))

    def test_backward_chain_requires_both_conjunctive_subgoals(self):
        premises = build_premises("p", "q")
        goal, _, _ = parse_formula("p y q")
        self.assertTrue(backward_chain(premises, goal)["proved"])
        incomplete = build_premises("p")
        self.assertFalse(backward_chain(incomplete, goal)["proved"])

    def test_backward_chain_from_text_rejects_empty_goal(self):
        with self.assertRaises(ValueError):
            backward_chain_from_text("p", "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
