from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from tennis_scoreboard.domain.match_service import MatchService
from tennis_scoreboard.domain.models import Match, Score, Side
from tennis_scoreboard.dto import MatchResponse
from tennis_scoreboard.exceptions import (
    MatchAlreadyExists,
    MatchIsNotActive,
    StringLengthExceeded,
)
from tennis_scoreboard.repository.repository import SQLAlchemyRepository


@pytest.fixture
def default_match_id(match_service: MatchService) -> UUID:
    uuid = uuid4()
    player1_name = "Alex"
    player2_name = "Michael"
    match_service.new_match(uuid, player1_name, player2_name)
    return uuid


def set_win_score(match_service: MatchService, uuid: UUID) -> None:
    with match_service.session_factory() as session:
        match_repository = SQLAlchemyRepository(session)
        match = match_repository.get_match_by_uuid(uuid)
        if match is not None:
            match.score = Score([0, 0], [0, 0], [2, 1])
            match_repository.update_match_score(match)
            match_service.active_matches.pop(uuid)


def test_get_unknown_match(match_service: MatchService) -> None:
    uuid = uuid4()
    with pytest.raises(MatchIsNotActive):
        match = match_service.get_match(uuid)


def test_get_finished_match(
    match_service: MatchService, default_match_id: UUID
) -> None:
    set_win_score(match_service, default_match_id)
    assert default_match_id not in match_service.active_matches
    match = match_service.get_match(default_match_id)
    assert match.player1_name == "Alex"
    assert match.player2_name == "Michael"
    assert match.winner_name == "Alex"


def test_create_match_with_exists_players(match_service: MatchService) -> None:
    player1_name = "Alex"
    player2_name = "Michael"
    with match_service.session_factory() as session:
        repository = SQLAlchemyRepository(session)
        repository.create_player(player1_name)
        repository.create_player(player2_name)
    uuid = uuid4()
    match_service.new_match(uuid, player1_name, player2_name)
    match = match_service.get_match(uuid)
    assert match is not None
    assert match.player1_name == player1_name
    assert match.player2_name == player2_name


def test_create_new_match_with_non_exists_player(match_service: MatchService) -> None:
    uuid = uuid4()
    player1_name = "Alex"
    player2_name = "Michael"
    match_service.new_match(uuid, player1_name, player2_name)
    match = match_service.get_match(uuid)
    assert match is not None
    assert match.player1_name == player1_name
    assert match.player2_name == player2_name


def test_create_new_match_with_invalid_player_name_length(
    match_service: MatchService,
) -> None:
    uuid = uuid4()
    player1_name = "A" * 31
    player2_name = "Michael"
    with pytest.raises(StringLengthExceeded):
        match_service.new_match(uuid, player1_name, player2_name)


def test_create_exists_match(
    match_service: MatchService, default_match_id: UUID
) -> None:
    player1_name = "Leha"
    player2_name = "Miha"
    with pytest.raises(MatchAlreadyExists):
        match_service.new_match(default_match_id, player1_name, player2_name)
    match = match_service.get_match(default_match_id)
    assert match is not None
    assert match.player1_name == "Alex"
    assert match.player2_name == "Michael"


def test_add_point_first_player(
    match_service: MatchService, default_match_id: UUID
) -> None:
    match_service.add_point(default_match_id, Side.FIRST)
    match = match_service.get_match(default_match_id)
    assert match is not None
    assert match.score.player1_points == "15"
    assert match.score.player2_points == "0"


def test_add_point_second_player(
    match_service: MatchService, default_match_id: UUID
) -> None:
    match_service.add_point(default_match_id, Side.SECOND)
    match = match_service.get_match(default_match_id)
    assert match is not None
    assert match.score.player1_points == "0"
    assert match.score.player2_points == "15"


def test_add_point_finished_match(
    match_service: MatchService,
    default_match_id: UUID,
) -> None:
    set_win_score(match_service, default_match_id)
    with pytest.raises(MatchIsNotActive):
        match_response = match_service.add_point(default_match_id, Side.FIRST)


def test_get_active_matches_without_filter_return_empty_list(
    match_service: MatchService, default_match_id: UUID
) -> None:
    player1_name = "Michael"
    player2_name = "Anton"
    uuid = uuid4()
    match_service.new_match(uuid, player1_name, player2_name)
    match1_response = match_service.get_match(default_match_id)
    match2_response = match_service.get_match(uuid)
    page = match_service.get_matches(1, None)
    assert len(page.matches) == 0
    assert match1_response not in page.matches
    assert match2_response not in page.matches


def test_get_finished_matches_without_filter_return_list(
    match_service: MatchService, default_match_id: UUID
) -> None:
    player1_name = "Michael"
    player2_name = "Anton"
    uuid = uuid4()
    match_service.new_match(uuid, player1_name, player2_name)
    set_win_score(match_service, default_match_id)
    set_win_score(match_service, uuid)
    match1_response = match_service.get_match(default_match_id)
    match2_response = match_service.get_match(uuid)

    page = match_service.get_matches(1, None)

    assert len(page.matches) == 2
    assert match1_response in page.matches
    assert match2_response in page.matches


def test_get_finished_matches_with_filter_return_list(
    match_service: MatchService, default_match_id: UUID
) -> None:
    player1_name = "Michael"
    player2_name = "Anton"
    uuid = uuid4()
    match_service.new_match(uuid, player1_name, player2_name)
    set_win_score(match_service, default_match_id)
    set_win_score(match_service, uuid)
    match1_response = match_service.get_match(default_match_id)
    match2_response = match_service.get_match(uuid)

    page = match_service.get_matches(1, "Anton")

    assert len(page.matches) == 1
    assert match1_response not in page.matches
    assert match2_response in page.matches
