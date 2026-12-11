import pytest

from wsgi import Response, Router
from wsgi.exceptions import InvalidArgumentType, RouterException
from wsgi.router import APIRoute
from wsgi.status_codes import HTTPStatus

router = Router()

fake_response = Response("ok", HTTPStatus.OK, None)


@router.get("/")
def handler(data: str) -> Response:
    return fake_response


def get_handler() -> APIRoute:
    return router.find_route("/", "GET")


def test_route_parse_scalar_argument() -> None:
    kwargs = {"data": ["trash"]}
    route = get_handler()
    result = router.handle(route, **kwargs)
    assert result is not None
    assert result.body == b"Ok"
