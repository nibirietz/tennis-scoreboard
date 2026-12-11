import pytest

from wsgi import Response, Router
from wsgi.exceptions import InvalidArgumentType, RouterException
from wsgi.router import APIRoute
from wsgi.status_codes import HTTPStatus

router = Router()

fake_response = Response("", HTTPStatus.OK, "")


@router.get("/")
def first_route(data: str) -> Response:
    return fake_response


def get_first_route() -> APIRoute:
    return router.routes[0]


def test_route_parse_scalar_argument() -> None:
    kwargs = {"data": ["trash"]}
    result = router.parse_kwargs(get_first_route(), **kwargs)
    assert len(result) == 1
    assert result["data"] == "trash"


def test_route_parse_missing_argument() -> None:
    with pytest.raises(RouterException):
        router.parse_kwargs(get_first_route())


def test_route_argument() -> None:
    kwargs = {"data": ["trash", "trash2"]}
    with pytest.raises(InvalidArgumentType):
        router.parse_kwargs(get_first_route(), **kwargs)
