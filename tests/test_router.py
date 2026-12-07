from wsgi import Response, Router
from wsgi.status_codes import HTTPStatus

router = Router()

fake_response = Response("", HTTPStatus.OK, "")


@router.get("/")
def first_route(data: str) -> Response:
    return fake_response


def test_route_parse_scalar_argument() -> None:
    router.parse_kwargs(first_route, data="trash")


def test_route_parse_missing_argument() -> None:
    router.parse_kwargs(first_route)
