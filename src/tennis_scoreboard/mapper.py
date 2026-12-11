from tennis_scoreboard.database.orm_models import MatchORM, PlayerORM
from tennis_scoreboard.domain.models import Match, Player, Score, Side
from tennis_scoreboard.dto import MatchResponse, ScoreDTO


def game_points_to_view(point: int) -> str:
    match point:
        case 0:
            return "0"
        case 1:
            return "15"
        case 2:
            return "30"
        case 3:
            return "40"
        case 4:
            return "AD"
        case _:
            return "Undefined"


def match_to_response(match: Match) -> MatchResponse:
    if match.is_tie_break:
        player1_points = str(match.score.get_points(Side.FIRST))
        player2_points = str(match.score.get_points(Side.SECOND))
    else:
        player1_points = game_points_to_view(match.score.get_points(Side.FIRST))
        player2_points = game_points_to_view(match.score.get_points(Side.SECOND))
    score = ScoreDTO(
        player1_points,
        player2_points,
        str(match.score.get_games(Side.FIRST)),
        str(match.score.get_games(Side.SECOND)),
        str(match.score.get_sets(Side.FIRST)),
        str(match.score.get_sets(Side.SECOND)),
    )
    return MatchResponse(
        match.player1.name,
        match.player2.name,
        score,
        match.winner.name if match.winner is not None else None,
    )


def player_to_model(player: PlayerORM) -> Player:
    return Player(
        id=player.id,
        name=player.name,
    )


def score_to_model(score: dict[str, list[int]]) -> Score:
    return Score(
        score["game_points"],
        score["set_games"],
        score["match_sets"],
    )


def match_to_model(match: MatchORM) -> Match:
    return Match(
        uuid=match.uuid,
        player1=player_to_model(match.player1),
        player2=player_to_model(match.player2),
        score=score_to_model(match.score),
    )


def score_to_dict(score: Score) -> dict[str, list[int]]:
    return {
        "game_points": [
            score.get_points(Side.FIRST),
            score.get_points(Side.SECOND),
        ],
        "set_games": [score.get_games(Side.FIRST), score.get_games(Side.SECOND)],
        "match_sets": [score.get_sets(Side.FIRST), score.get_sets(Side.SECOND)],
    }


def match_to_orm(match: Match) -> MatchORM:
    return MatchORM(
        uuid=match.uuid,
        player1_id=match.player1.id,
        player2_id=match.player2.id,
        winner_id=match.winner.id if match.winner is not None else None,
        score=score_to_dict(match.score),
    )
