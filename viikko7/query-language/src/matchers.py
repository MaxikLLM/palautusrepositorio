from player import Player

class And:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return False

        return True


class PlaysIn:
    def __init__(self, team):
        self._team = team

    def test(self, player):
        return player.team == self._team


class HasAtLeast:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value >= self._value

class All:
    def __init__(self):
        pass

    def test(self, player):
        return True

class Not:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        for matcher in self._matchers:
            if not matcher.test(player):
                return True

        return False

class HasFewerThan:
    def __init__(self, value, attr):
        self._value = value
        self._attr = attr

    def test(self, player):
        player_value = getattr(player, self._attr)

        return player_value < self._value   

class Or:
    def __init__(self, *matchers):
        self._matchers = matchers

    def test(self, player):
        return any(matcher.test(player) for matcher in self._matchers)



class QueryBuilder:
    def __init__(self, build_query=All):
        self._build_query= build_query

    def matches(self):
        query = self._build_query()
        return query

    def plays_in(self, team):
        return QueryBuilder(lambda: And(self._build_query(), PlaysIn(team)))

    def has_at_least(self, value, attr):
        return QueryBuilder(lambda: And(self._build_query(), HasAtLeast(value, attr)))

    def has_fewer_than(self, value, attr):
        return QueryBuilder(lambda: And(self._build_query(), HasFewerThan(value, attr)))

    def all_of(self, *queries):
        def create_query():
            query_matchers = [query.build() for query in queries]
            return And(self._build_query(), *query_matchers)

        return QueryBuilder(create_query)

    def one_of(self, *queries):
        def create_query():
            query_matchers = [query.build() for query in queries]
            return And(self._build_query(), Or(*query_matchers))

        return QueryBuilder(create_query)
    
    def build(self):
        return self._build_query()


