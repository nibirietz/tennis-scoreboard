import pytest

from wsgi import Response, Router
from wsgi.exceptions import InvalidArgumentType, RouterException
from wsgi.router import APIRoute
from wsgi.status_codes import HTTPStatus


def test_route_parse_scalar_argument() -> None:
    router = Router()

    @router.get("/")
    def handler(data: str) -> Response:
        return Response("Ok", HTTPStatus.OK, None)

    kwargs = {"data": ["trash"]}
    route = router.find_route("/", "GET")
    result = router.handle(route, **kwargs)
    assert result is not None
    assert result.body == b"Ok"


def test_route_with_optional_argument() -> None:
    router = Router()

    @router.get("/")
    def handler(data: str = "") -> Response:
        if data == "":
            return Response("Ok", HTTPStatus.OK, None)
        return Response(data, HTTPStatus.OK, None)

    kwargs = {"data": ["trash"]}
    route = router.find_route("/", "GET")
    result = router.handle(route, **kwargs)
    assert result is not None
    assert result.body == b"trash"

    result = router.handle(route)
    assert result is not None
    assert result.body == b"Ok"


def test_route_parse_list_int() -> None:
    router = Router()

    @router.get("/")
    def handler(data: list[int]) -> Response:
        return Response(str(2 * data[0]), HTTPStatus.OK, None)

    kwargs = {"data": ["100", "200", "300"]}
    route = router.find_route("/", "GET")
    result = router.handle(route, **kwargs)
    assert result is not None
    assert result.body == b"200"


def test_unknown_function() -> None:
    router = Router()

    @router.get("/")
    def handler() -> Response:
        return Response(b"Ok", HTTPStatus.OK, None)

    with pytest.raises(RouterException):
        router.find_route("/unknown", "GET")


def test_list_instead_int() -> None:
    router = Router()

    @router.get("/")
    def handler(data: int) -> Response:
        return Response(str(2 * data), HTTPStatus.OK, None)

    kwargs = {"data": ["100", "200", "300"]}
    route = router.find_route("/", "GET")
    with pytest.raises(InvalidArgumentType):
        router.handle(route, **kwargs)


def test_post_method_without_arguments() -> None:
    router = Router()

    @router.post("/")
    def handler() -> Response:
        return Response(b"Ok", HTTPStatus.OK, None)

    route = router.find_route("/", "POST")
    result = router.handle(route)
    assert result is not None
    assert result.body == b"Ok"
