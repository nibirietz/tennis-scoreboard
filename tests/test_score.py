from tennis_scoreboard.domain.models import Score, Side


def test_add_point_in_new_match() -> None:
    score = Score.new()
    score.add_point(Side.FIRST)
    assert score.get_points(Side.FIRST) == 1
    assert score.get_points(Side.SECOND) == 0


def test_first_player_wins_game() -> None:
    score = Score([3, 2], [0, 0], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_games(Side.FIRST) == 1
    assert score.get_games(Side.SECOND) == 0
    assert score.get_points(Side.FIRST) == 0
    assert score.get_points(Side.SECOND) == 0


def test_first_player_add_point_in_deuce() -> None:
    score = Score([3, 3], [0, 0], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_points(Side.FIRST) == 4
    assert score.get_points(Side.SECOND) == 3
    assert score.get_games(Side.FIRST) == 0
    assert score.get_games(Side.SECOND) == 0


def test_set_deuce_after_mistake() -> None:
    score = Score([4, 3], [0, 0], [0, 0])
    score.add_point(Side.SECOND)
    assert score.get_points(Side.FIRST) == 3
    assert score.get_points(Side.SECOND) == 3
    assert score.get_games(Side.FIRST) == 0
    assert score.get_games(Side.SECOND) == 0


def test_first_player_wins_game_after_deuce() -> None:
    score = Score([4, 3], [0, 0], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_games(Side.FIRST) == 1
    assert score.get_games(Side.SECOND) == 0
    assert score.get_points(Side.FIRST) == 0
    assert score.get_points(Side.SECOND) == 0


def test_first_player_wins_set() -> None:
    score = Score([3, 2], [5, 4], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_sets(Side.FIRST) == 1
    assert score.get_sets(Side.SECOND) == 0
    assert score.get_games(Side.FIRST) == 0
    assert score.get_games(Side.SECOND) == 0


def test_first_player_wins_set_6_5() -> None:
    score = Score([3, 2], [6, 5], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_sets(Side.FIRST) == 1
    assert score.get_sets(Side.SECOND) == 0
    assert score.get_games(Side.FIRST) == 0
    assert score.get_games(Side.SECOND) == 0


def test_add_point_in_tie_break() -> None:
    score = Score([0, 0], [6, 6], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_points(Side.FIRST) == 1
    assert score.get_points(Side.SECOND) == 0
    assert score.get_games(Side.FIRST) == 6
    assert score.get_games(Side.SECOND) == 6


def test_first_player_wins_tie_break() -> None:
    score = Score([6, 5], [6, 6], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_sets(Side.FIRST) == 1
    assert score.get_sets(Side.SECOND) == 0
    assert score.get_games(Side.FIRST) == 0
    assert score.get_games(Side.SECOND) == 0
    assert score.get_points(Side.FIRST) == 0
    assert score.get_points(Side.SECOND) == 0


def test_continue_tie_break() -> None:
    score = Score([6, 6], [6, 6], [0, 0])
    score.add_point(Side.FIRST)
    print(score)
    assert score.get_sets(Side.FIRST) == 0
    assert score.get_sets(Side.SECOND) == 0
    assert score.get_games(Side.FIRST) == 6
    assert score.get_games(Side.SECOND) == 6
    assert score.get_points(Side.FIRST) == 7
    assert score.get_points(Side.SECOND) == 6


def test_first_player_win_tie_break_after_eight() -> None:
    score = Score([7, 6], [6, 6], [0, 0])
    score.add_point(Side.FIRST)
    assert score.get_sets(Side.FIRST) == 1
    assert score.get_sets(Side.SECOND) == 0
    assert score.get_games(Side.FIRST) == 0
    assert score.get_games(Side.SECOND) == 0
    assert score.get_points(Side.FIRST) == 0
    assert score.get_points(Side.SECOND) == 0
