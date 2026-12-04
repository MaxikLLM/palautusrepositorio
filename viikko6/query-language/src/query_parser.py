import re

from matchers import QueryBuilder


_TOKEN = re.compile(r"\s*(>=|[=<()]|[A-Za-z_][A-Za-z_0-9]*|[+-]?[0-9]+)")
_NUMBER = re.compile(r"[+-]?[0-9]+\Z")
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z_0-9]*\Z")
_NUMERIC_ATTRIBUTES = {"goals", "assists", "points"}


def _tokenize(query):
    tokens = []
    position = 0
    while position < len(query):
        if query[position:].isspace():
            break
        match = _TOKEN.match(query, position)
        if match is None:
            raise ValueError(f"Invalid query at position {position}")
        tokens.append(match.group(1))
        position = match.end()
    return tokens


class _Parser:
    def __init__(self, query):
        self._tokens = _tokenize(query)
        self._position = 0

    def _peek(self):
        if self._position < len(self._tokens):
            return self._tokens[self._position]
        return None

    def _take(self):
        token = self._peek()
        if token is None:
            raise ValueError("Unexpected end of query")
        self._position += 1
        return token

    def parse(self):
        query = self._parse_or()
        if self._peek() is not None:
            raise ValueError(f"Unexpected token: {self._peek()}")
        return query.build()

    def _parse_or(self):
        queries = [self._parse_and()]
        while self._peek() == "or":
            self._take()
            queries.append(self._parse_and())
        if len(queries) == 1:
            return queries[0]
        return QueryBuilder().one_of(*queries)

    def _parse_and(self):
        queries = [self._parse_term()]
        while self._peek() == "and":
            self._take()
            queries.append(self._parse_term())
        if len(queries) == 1:
            return queries[0]
        return QueryBuilder().all_of(*queries)

    def _parse_term(self):
        if self._peek() == "(":
            self._take()
            query = self._parse_or()
            if self._take() != ")":
                raise ValueError("Expected closing parenthesis")
            return query

        attribute = self._take()
        operator = self._take()
        value = self._take()
        if attribute == "team" and operator == "=":
            if not _IDENTIFIER.fullmatch(value) or value in {"and", "or"}:
                raise ValueError("Expected a team name")
            return QueryBuilder().plays_in(value)
        if attribute not in _NUMERIC_ATTRIBUTES:
            raise ValueError(f"Unknown numeric attribute: {attribute}")
        if operator not in {">=", "<"}:
            raise ValueError(f"Invalid operator for {attribute}: {operator}")
        if not _NUMBER.fullmatch(value):
            raise ValueError(f"Expected an integer for {attribute}")
        if operator == ">=":
            return QueryBuilder().has_at_least(int(value), attribute)
        return QueryBuilder().has_fewer_than(int(value), attribute)


def parse(query):
    return _Parser(query).parse()
