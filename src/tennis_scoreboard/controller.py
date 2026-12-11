from uuid import UUID, uuid4

from jinja2 import Environment

from tennis_scoreboard.domain.match_service import MatchService
from tennis_scoreboard.domain.models import Side
from tennis_scoreboard.exceptions import (
    IdenticalPlayers,
    MatchAlreadyExists,
    MatchNotActive,
    MatchNotFound,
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
        parsed_player1_name = player1_name.strip()
        parsed_player2_name = player2_name.strip()
        for name in (parsed_player1_name, parsed_player2_name):
            if name == "" or len(name) > 30 or len(name) < 2:
                html = render_template(
                    "new-match.html",
                    error="Unavailable name: name must contain 2 to 30 symbols.",
                )
                response = HTMLResponse(html, HTTPStatus.BAD_REQUEST)
                return response
        try:
            service.new_match(uuid, parsed_player1_name, parsed_player2_name)
        except MatchAlreadyExists as e:
            raise HTTPError(str(e), HTTPStatus.CONFLICT, "new-match.html")
        except IdenticalPlayers as e:
            raise HTTPError(str(e), HTTPStatus.CONFLICT, "new-match.html")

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
        if player_number == 1:
            player_side = Side.FIRST
        elif player_number == 2:
            player_side = Side.SECOND
        else:
            return RedirectResponse(f"/match-score?uuid={uuid}")
        try:
            match = service.add_point(UUID(uuid), player_side)
        except (MatchNotFound, MatchNotActive) as e:
            raise HTTPError(str(e), HTTPStatus.NOT_FOUND)
        except ValueError:
            raise HTTPError("UUID is not valid", HTTPStatus.NOT_FOUND)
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
        parsed_filter_by_player_name = (
            None if filter_by_player_name == "" else filter_by_player_name.strip()
        )
        if page <= 0:
            raise HTTPError(
                "Page number must be positive integer",
                HTTPStatus.BAD_REQUEST,
                "matches.html",
            )
        page_response = service.get_matches(page, parsed_filter_by_player_name)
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

    @router.post("/matches")
    def post_filter_matches(
        page: int = 1, filter_by_player_name: str = ""
    ) -> RedirectResponse:
        response = RedirectResponse(
            f"/matches?page={page}&filter_by_player_name={filter_by_player_name}"
        )
        return response
