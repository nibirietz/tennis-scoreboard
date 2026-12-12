from dataclasses import dataclass
from uuid import UUID

from tennis_scoreboard.domain.models import Side
from tennis_scoreboard.exceptions import (
    InvalidPage,
    MatchInvalidUUID,
    MatchUnknownPlayer,
    StringLengthExceeded,
)


@dataclass(frozen=True)
class ScoreDTO:
    player1_points: str
    player2_points: str
    player1_games: str
    player2_games: str
    player1_sets: str
    player2_sets: str


@dataclass(frozen=True)
class MatchResponse:
    player1_name: str
    player2_name: str
    score: ScoreDTO
    winner_name: str | None


@dataclass(frozen=True)
class MatchesPageResponse:
    matches: list[MatchResponse]
    prev_page: int | None
    next_page: int | None


@dataclass(frozen=True)
class NewMatchDTO:
    uuid: UUID
    player1_name: str
    player2_name: str

    def __post_init__(self):
        for name in (self.player1_name, self.player2_name):
            if name == "" or len(name) > 30 or len(name) < 2:
                raise StringLengthExceeded(
                    "Player name must be contains from 2 to 30 symbols"
                )

    @classmethod
    def new(cls, uuid: UUID, player1_name: str, player2_name: str) -> NewMatchDTO:
        return cls(
            uuid=uuid,
            player1_name=player1_name.strip(),
            player2_name=player2_name.strip(),
        )


@dataclass(frozen=True)
class AddPointDTO:
    uuid: UUID
    side: Side

    @classmethod
    def new(cls, raw_uuid: str, raw_side: int) -> AddPointDTO:
        if raw_side == 1:
            side = Side.FIRST
        elif raw_side == 2:
            side = Side.SECOND
        else:
            raise MatchUnknownPlayer("Unknown player side")
        try:
            uuid = UUID(raw_uuid)
        except ValueError:
            raise MatchInvalidUUID("Invalid UUID")
        return cls(
            uuid=uuid,
            side=side,
        )


@dataclass(frozen=True)
class GetMatchesDTO:
    page: int
    filter_by_name: str | None

    def __post_init__(self):
        if self.page <= 0:
            raise InvalidPage("Invalid page")

    @classmethod
    def new(cls, page: int, filter_by_name: str) -> GetMatchesDTO:
        filter_by_name = filter_by_name.strip()
        return cls(
            page=page,
            filter_by_name=None if filter_by_name == "" else filter_by_name,
        )
