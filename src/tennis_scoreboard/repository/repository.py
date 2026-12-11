from uuid import UUID

from sqlalchemy import Select, func, select, update
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.sql import or_

from tennis_scoreboard.domain.models import Match, Player, Score, Side
from tennis_scoreboard.repository.orm_models import MatchORM, PlayerORM


class SQLAlchemyRepository:
    def __init__(self, session: Session):
        self.session: Session = session

    def player_to_model(self, player: PlayerORM) -> Player:
        return Player(
            id=player.id,
            name=player.name,
        )

    def score_to_model(self, score: dict[str, list[int]]) -> Score:
        return Score(
            score["game_points"],
            score["set_games"],
            score["match_sets"],
        )

    def match_to_model(self, match: MatchORM) -> Match:
        return Match(
            uuid=match.uuid,
            player1=self.player_to_model(match.player1),
            player2=self.player_to_model(match.player2),
            score=self.score_to_model(match.score),
        )

    def score_to_dict(self, score: Score) -> dict[str, list[int]]:
        return {
            "game_points": [
                score.get_points(Side.FIRST),
                score.get_points(Side.SECOND),
            ],
            "set_games": [score.get_games(Side.FIRST), score.get_games(Side.SECOND)],
            "match_sets": [score.get_sets(Side.FIRST), score.get_sets(Side.SECOND)],
        }

    def match_to_orm(self, match: Match) -> MatchORM:
        return MatchORM(
            uuid=match.uuid,
            player1_id=match.player1.id,
            player2_id=match.player2.id,
            winner_id=match.winner.id if match.winner is not None else None,
            score=self.score_to_dict(match.score),
        )

    def get_match_by_uuid(self, uuid: UUID) -> Match | None:
        stmt = (
            select(MatchORM)
            .options(joinedload(MatchORM.player1), joinedload(MatchORM.player2))
            .where(MatchORM.uuid == uuid)
        )
        match = self.session.scalar(stmt)
        if match is not None:
            return self.match_to_model(match)

    def get_player(self, name: str) -> Player | None:
        stmt = select(PlayerORM).where(func.lower(PlayerORM.name) == func.lower(name))
        player = self.session.scalars(stmt).one_or_none()
        if player is not None:
            return self.player_to_model(player)

    def create_player(self, name: str) -> Player:
        player_orm = PlayerORM(name=name)
        self.session.add(player_orm)
        self.session.flush()
        return self.player_to_model(player_orm)

    def create_match(self, match: Match) -> None:
        match_orm = self.match_to_orm(match)
        self.session.add(match_orm)
        self.session.flush()

    def update_match_score(self, match: Match) -> Match:
        stmt = (
            update(MatchORM)
            .where(MatchORM.uuid == match.uuid)
            .values(
                score=self.score_to_dict(match.score),
                winner_id=match.winner.id if match.winner is not None else None,
            )
        )
        self.session.execute(stmt)
        self.session.flush()
        return match

    def _build_matches_query(self, filtered_by: str | None) -> Select[MatchORM]:
        stmt = (
            select(MatchORM)
            .where(MatchORM.winner_id.is_not(None))
            .options(
                joinedload(MatchORM.player1),
                joinedload(MatchORM.player2),
            )
        )
        if filtered_by is not None:
            stmt = stmt.where(
                or_(
                    MatchORM.player1.has(PlayerORM.name.icontains(filtered_by)),
                    MatchORM.player2.has(PlayerORM.name.icontains(filtered_by)),
                )
            )

        return stmt

    def get_matches(
        self, limit: int, offset: int, filtered_by: str | None
    ) -> list[Match]:
        base_stmt = self._build_matches_query(filtered_by).order_by(MatchORM.id.desc())
        stmt = base_stmt.limit(limit).offset(offset)
        matches_orm = self.session.scalars(stmt).all()
        matches = [self.match_to_model(match) for match in matches_orm]
        return matches
