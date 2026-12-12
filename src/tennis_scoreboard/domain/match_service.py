from collections.abc import Callable
from contextlib import AbstractContextManager
from uuid import UUID

from sqlalchemy.exc import DataError, IntegrityError
from sqlalchemy.orm import Session

from tennis_scoreboard import mapper
from tennis_scoreboard.database.match_repository import SQLAlchemyRepository
from tennis_scoreboard.domain.models import Match, Side
from tennis_scoreboard.dto import (
    AddPointDTO,
    GetMatchesDTO,
    MatchesPageResponse,
    MatchResponse,
    NewMatchDTO,
)
from tennis_scoreboard.exceptions import (
    MatchAlreadyExists,
    MatchNotActive,
    MatchNotFound,
    StringLengthExceeded,
)

SessionFactory = Callable[[], AbstractContextManager[Session]]


class MatchService:
    def __init__(self, session_factory: SessionFactory):
        self.session_factory: SessionFactory = session_factory
        self.active_matches: dict[UUID, Match] = {}

    def new_match(self, new_match_data: NewMatchDTO) -> None:
        try:
            with self.session_factory() as session:
                repository = SQLAlchemyRepository(session)
                player1 = repository.get_player(new_match_data.player1_name)
                if player1 is None:
                    player1 = repository.create_player(new_match_data.player1_name)
                player2 = repository.get_player(new_match_data.player2_name)
                if player2 is None:
                    player2 = repository.create_player(new_match_data.player2_name)
                match = Match.new(new_match_data.uuid, player1, player2)
                repository.create_match(match)
                session.commit()
                self.active_matches[new_match_data.uuid] = match
        except IntegrityError:
            raise MatchAlreadyExists("Match already exists.")
        except DataError:
            raise StringLengthExceeded("String length exceeded.")

    def get_match(self, uuid: UUID) -> MatchResponse:
        match = self.active_matches.get(uuid, None)
        if match is None:
            with self.session_factory() as session:
                repository = SQLAlchemyRepository(session)
                match = repository.get_match_by_uuid(uuid)
                if match is None:
                    raise MatchNotFound("Match doesn't exist")
                if match.winner is None:
                    raise MatchNotActive("Match does not active")
                return mapper.match_to_response(match)
        return mapper.match_to_response(match)

    def add_point(self, add_point_data: AddPointDTO) -> MatchResponse:
        match = self.active_matches.get(add_point_data.uuid, None)
        if match is None:
            with self.session_factory() as session:
                repository = SQLAlchemyRepository(session)
                if repository.get_match_by_uuid(add_point_data.uuid) is None:
                    raise MatchNotFound("Match is not found.")
            raise MatchNotActive("Match does not active")
        if add_point_data.side == Side.FIRST:
            player = match.player1
        elif add_point_data.side == Side.SECOND:
            player = match.player2
        match.add_point(player)
        self.active_matches[add_point_data.uuid] = match
        if match.winner is not None:
            with self.session_factory() as session:
                repository = SQLAlchemyRepository(session)
                repository.update_match_score(match)
                session.commit()
                match = self.active_matches.pop(add_point_data.uuid)
        return mapper.match_to_response(match)

    def get_matches(self, get_matches_data: GetMatchesDTO) -> MatchesPageResponse:
        page = get_matches_data.page
        filtered_by = get_matches_data.filter_by_name
        with self.session_factory() as session:
            repository = SQLAlchemyRepository(session)
            limit = 5
            offset = (page - 1) * limit
            matches = repository.get_matches(limit + 1, offset, filtered_by)

            next_page = page + 1 if len(matches) > limit else None
            prev_page = page - 1 if page > 1 else None

            matches = matches[:limit]

            matches_response = [mapper.match_to_response(match) for match in matches]

            return MatchesPageResponse(matches_response, prev_page, next_page)

    def match_is_active(self, uuid: UUID) -> bool:
        match = self.active_matches.get(uuid, None)
        if match is None:
            return False
        return match.winner is None
