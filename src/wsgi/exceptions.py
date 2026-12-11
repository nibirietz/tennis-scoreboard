from wsgi.status_codes import HTTPStatus


class HTTPError(Exception):
    def __init__(
        self, message: str, status_code: HTTPStatus, template: str = "error.html"
    ):
        self.message = message
        self.status_code = status_code
        self.template = template
        super().__init__(message)


class RouterException(Exception):
    pass


class RouteNotFound(Exception):
    pass


class InvalidArgumentType(RouterException):
    pass
