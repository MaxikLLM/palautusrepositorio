import unittest

from matchers import QueryBuilder
from player import Player


class QueryBuilderCompositionTests(unittest.TestCase):
    def test_all_of_combines_existing_query_and_alternatives(self):
        query = QueryBuilder()
        matcher = (
            query.plays_in("NYR")
            .all_of(
                query.one_of(
                    query.has_at_least(10, "goals"),
                    query.has_at_least(20, "assists"),
                ),
                query.has_fewer_than(50, "points"),
            )
            .build()
        )

        self.assertTrue(matcher.test(Player("A", "NYR", 10, 0)))
        self.assertTrue(matcher.test(Player("B", "NYR", 0, 20)))
        self.assertFalse(matcher.test(Player("C", "PHI", 10, 0)))
        self.assertFalse(matcher.test(Player("D", "NYR", 5, 5)))
        self.assertFalse(matcher.test(Player("E", "NYR", 50, 0)))

    def test_chains_do_not_change_original_builder(self):
        query = QueryBuilder()
        team_query = query.plays_in("NYR")
        player = Player("A", "PHI", 0, 0)

        self.assertTrue(query.build().test(player))
        self.assertFalse(team_query.build().test(player))


if __name__ == "__main__":
    unittest.main()
