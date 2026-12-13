from mcp.server import MCPServer
from statistics import Statistics
from player_reader import PlayerReader
from query_parser import parse

URL = "https://studies.cs.helsinki.fi/nhlstats/2024-25/players.txt"
stats = Statistics(PlayerReader(URL))

mcp = MCPServer("NHL-tilastot")


@mcp.tool()
def top_scorers(how_many: int) -> list[str]:
    """Return the players with the most points in the NHL 2024-25 season."""
    return [str(player) for player in stats.top_scorers(how_many)]

@mcp.tool()
def team_players(team_name: str) -> list[str]:
    """Return the players of the certain team in the NHL 2024-25 season."""
    return [str(player) for player in stats.team(team_name)]

@mcp.tool()
def query_players(query: str) -> str:
    """Return players matching a query for the NHL 2024-25 season.

    Query syntax:
    - team = TEAM: match a team exactly, for example team = NYR
    - goals >= N: match at least N goals
    - assists < N: match fewer than N assists
    - points >= N: match at least N points
    - Combine conditions with and or or
    - Use parentheses to group conditions

    Examples:
    team = NYR and goals >= 10
    team = PHI or team = EDM and points >= 50
    (team = NYR or team = PHI) and goals >= 20

    Numeric attributes are goals, assists, and points. Only >= and < are
    supported for numeric attributes. and binds more tightly than or.
    """
    matcher = parse(query)
    return "\n".join(str(player) for player in stats.matches(matcher))

if __name__ == "__main__":
    mcp.run()