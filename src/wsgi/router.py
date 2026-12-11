import inspect
from collections.abc import Callable
from inspect import signature
from typing import ParamSpec, get_origin, get_type_hints

from wsgi.exceptions import InvalidArgumentType, RouterException
from wsgi.response import Response

F_Spec = ParamSpec("F_Spec")


class APIRoute:
    def __init__(self, path: str, method: str, func: Callable[F_Spec, Response]):
        self.path: str = path
        self.method: str = method
        self.func: Callable[..., Response] = func
        self.signature = signature(func)
        self.type_hints = get_type_hints(func)


class Router:
    def __init__(self):
        self.routes: list[APIRoute] = []

    def add_route(
        self, func: Callable[F_Spec, Response], method: str, route: str
    ) -> None:
        self.routes.append(APIRoute(route, method, func))

    def get(
        self, route: str
    ) -> Callable[[Callable[F_Spec, Response]], Callable[F_Spec, Response]]:
        def wrapper(func: Callable[F_Spec, Response]) -> Callable[F_Spec, Response]:
            self.add_route(func, "GET", route)
            return func

        return wrapper

    def post(
        self, route: str
    ) -> Callable[[Callable[F_Spec, Response]], Callable[F_Spec, Response]]:
        def wrapper(func: Callable[F_Spec, Response]) -> Callable[F_Spec, Response]:
            self.add_route(func, "POST", route)
            return func

        return wrapper

    def patch(
        self, route: str
    ) -> Callable[[Callable[F_Spec, Response]], Callable[F_Spec, Response]]:
        def wrapper(func: Callable[F_Spec, Response]) -> Callable[F_Spec, Response]:
            self.add_route(func, "PATCH", route)
            return func

        return wrapper

    def is_valid_arguments(
        self,
        route: APIRoute,
        **kwargs: list[str],
    ) -> bool:
        for parameter in route.signature.parameters.values():
            if (
                parameter.name not in kwargs
                and parameter.default is inspect.Parameter.empty
            ):
                return False

        return True

    def parse_kwargs(self, route: APIRoute, **kwargs: list[str]) -> dict[str, object]:
        parsed_kwargs: dict[str, object] = {}
        if not self.is_valid_arguments(route, **kwargs):
            raise RouterException("Missing argument")
        for key, value in kwargs.items():
            if key not in route.type_hints:
                continue
            key_type = route.type_hints.get(key, None)
            try:
                if not get_origin(key_type) is list:
                    if len(value) != 1:
                        raise InvalidArgumentType("Too many arguments")
                    if key_type is int:
                        parsed_kwargs[key] = int(value[0])
                    else:
                        parsed_kwargs[key] = value[0]
                else:
                    if key_type is list[int]:
                        parsed_kwargs[key] = [int(number) for number in value]
                    else:
                        parsed_kwargs[key] = value
            except ValueError:
                raise InvalidArgumentType("Invalid argument type")
        return parsed_kwargs

    def handle(self, path: str, method: str, **kwargs: list[str]) -> Response | None:
        for route in self.routes:
            if route.path == path and route.method == method:
                params = self.parse_kwargs(route, **kwargs)
                try:
                    return route.func(**params)
                except (TypeError, IndexError) as e:
                    print(e)
                    raise RouterException("Parse argument.")
