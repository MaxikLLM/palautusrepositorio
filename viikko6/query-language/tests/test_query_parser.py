import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import index
from player import Player
from query_parser import parse
from statistics import Statistics


class QueryParserTests(unittest.TestCase):
    def setUp(self):
        self.player = Player("Player", "NYR", 10, 20)

    def test_supported_conditions_and_thresholds(self):
        cases = [
            ("team = NYR", True),
            ("team = PHI", False),
            ("goals >= 10", True),
            ("goals >= 11", False),
            ("assists < 20", False),
            ("assists < 21", True),
            ("points >= 30", True),
            ("goals >= -1", True),
        ]
        for expression, expected in cases:
            with self.subTest(expression=expression):
                self.assertEqual(parse(expression).test(self.player), expected)

    def test_and_binds_more_tightly_than_or(self):
        matcher = parse("team = NYR or team = PHI and goals >= 20")
        self.assertTrue(matcher.test(Player("A", "NYR", 0, 0)))
        self.assertFalse(matcher.test(Player("B", "PHI", 19, 0)))
        self.assertTrue(matcher.test(Player("C", "PHI", 20, 0)))
        self.assertFalse(matcher.test(Player("D", "EDM", 20, 0)))

    def test_parentheses_override_precedence_and_can_nest(self):
        matcher = parse("(team = NYR or team = PHI) and (goals >= 10 or (assists >= 20))")
        self.assertFalse(matcher.test(Player("A", "NYR", 0, 0)))
        self.assertTrue(matcher.test(Player("B", "PHI", 10, 0)))
        self.assertTrue(matcher.test(Player("C", "NYR", 0, 20)))
        self.assertFalse(matcher.test(Player("D", "EDM", 20, 20)))

    def test_nyr_example_filters_players(self):
        players = [
            Player("Alexis Lafrenière", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("Other", "NYR", 20, 0),
            Player("Other team", "PHI", 15, 0),
        ]

        class Reader:
            def get_players(self):
                return players

        result = Statistics(Reader()).matches(
            parse("team = NYR and goals >= 10 and goals < 20")
        )
        self.assertEqual([player.name for player in result], [
            "Alexis Lafrenière", "Jonny Brodzinski", "Adam Fox"
        ])

    def test_index_example_prints_matching_players(self):
        players = [
            Player("PHI match", "PHI", 9, 10),
            Player("EDM match", "EDM", 30, 20),
            Player("Too many goals", "PHI", 10, 10),
            Player("Too few points", "EDM", 30, 19),
            Player("Wrong team", "NYR", 30, 20),
        ]
        output = io.StringIO()
        with patch.object(index, "PlayerReader") as reader, redirect_stdout(output):
            reader.return_value.get_players.return_value = players
            index.main()
        self.assertEqual(output.getvalue(), f"{players[0]}\n{players[1]}\n")

    def test_invalid_queries_raise_value_error(self):
        expressions = [
            "", "  ", "team = ", "team = and", "team >= NYR",
            "unknown >= 10", "goals = 10", "goals < ten",
            "goals >= 10 and", "or goals >= 10", "goals >= 10 goals < 20",
            "(goals >= 10", "goals >= 10)", "()", "goals > 10",
            "goals >= 10 # comment", "goals >= 10.5",
        ]
        for expression in expressions:
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError):
                    parse(expression)

    def test_whitespace_is_optional_around_operators_and_parentheses(self):
        matcher = parse(" ( team=NYR )\n and goals>=10 ")
        self.assertTrue(matcher.test(self.player))


if __name__ == "__main__":
    unittest.main()
