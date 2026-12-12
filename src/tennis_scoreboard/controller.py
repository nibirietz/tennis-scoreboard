from uuid import UUID, uuid4

from jinja2 import Environment

from tennis_scoreboard.domain.match_service import MatchService
from tennis_scoreboard.domain.models import Side
from tennis_scoreboard.dto import AddPointDTO, GetMatchesDTO, NewMatchDTO
from tennis_scoreboard.exceptions import (
    IdenticalPlayers,
    InvalidPage,
    MatchAlreadyExists,
    MatchInvalidUUID,
    MatchNotActive,
    MatchNotFound,
    MatchUnknownPlayer,
    StringLengthExceeded,
)
from wsgi import HTMLResponse, RedirectResponse, Router
from wsgi.exceptions import HTTPError
from wsgi.status_codes import HTTPStatus


def register_routers(
    router: Router, service: MatchService, templates: Environment
) -> None:
    def render_template(template_name: str, **kwargs: object) -> str:
        template = templates.get_template(template_name)
        return template.render(**kwargs)

    @router.get("/")
    def main_page() -> HTMLResponse:
        html = render_template("index.html")
        response = HTMLResponse(html, HTTPStatus.OK)
        return response

    @router.get("/new-match")
    def match() -> HTMLResponse:
        html = render_template("new-match.html")
        response = HTMLResponse(html, HTTPStatus.OK)
        return response

    @router.post("/new-match")
    def new_match(
        player1_name: str, player2_name: str
    ) -> HTMLResponse | RedirectResponse:
        uuid = uuid4()
        try:
            new_match_data = NewMatchDTO.new(uuid, player1_name, player2_name)
            service.new_match(new_match_data)
        except MatchAlreadyExists as e:
            raise HTTPError(str(e), HTTPStatus.CONFLICT, "new-match.html")
        except IdenticalPlayers as e:
            raise HTTPError(str(e), HTTPStatus.CONFLICT, "new-match.html")
        except StringLengthExceeded as e:
            raise HTTPError(str(e), HTTPStatus.BAD_REQUEST, "new-match.html")

        return RedirectResponse(f"/match-score?uuid={uuid}")

    @router.get("/match-score")
    def match_score(uuid: str) -> HTMLResponse:
        try:
            match = service.get_match(UUID(uuid))
        except (MatchNotFound, MatchNotActive) as e:
            raise HTTPError(str(e), HTTPStatus.NOT_FOUND)
        except ValueError:
            raise HTTPError("UUID is not valid", HTTPStatus.NOT_FOUND)
        is_active = service.match_is_active(UUID(uuid))
        html = render_template(
            "match-score.html", match=match, uuid=uuid, is_active=is_active
        )
        response = HTMLResponse(html, HTTPStatus.OK)
        return response

    @router.post("/match-score")
    def add_point(uuid: str, player_number: int) -> HTMLResponse | RedirectResponse:
        try:
            match = service.add_point(AddPointDTO.new(uuid, player_number))
        except (MatchNotFound, MatchNotActive) as e:
            raise HTTPError(str(e), HTTPStatus.NOT_FOUND)
        except (MatchInvalidUUID, MatchUnknownPlayer) as e:
            raise HTTPError(str(e), HTTPStatus.BAD_REQUEST)
        is_active = service.match_is_active(UUID(uuid))
        html = render_template(
            "partial-match-score.html", match=match, uuid=uuid, is_active=is_active
        )
        response = HTMLResponse(html, HTTPStatus.OK)
        return response

    @router.get("/matches")
    def get_matches_page(
        page: int = 1, filter_by_player_name: str = ""
    ) -> HTMLResponse:
        try:
            page_response = service.get_matches(
                GetMatchesDTO(page, filter_by_player_name)
            )
        except InvalidPage as e:
            raise HTTPError(str(e), HTTPStatus.NOT_FOUND)
        html = render_template(
            "matches.html",
            matches=page_response.matches,
            page=page,
            prev_page=page_response.prev_page,
            next_page=page_response.next_page,
            filter_by_player_name=filter_by_player_name,
        )
        response = HTMLResponse(html, HTTPStatus.OK)
        return response
