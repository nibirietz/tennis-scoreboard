from wsgi.status_codes import HTTPStatus


class Response:
    def __init__(
        self,
        body: str | bytes | None,
        status: HTTPStatus,
        content_type: str | None,
        headers: list[tuple[str, str]] | None = None,
    ):
        if isinstance(body, str):
            self.body: bytes = body.encode("utf-8")
        elif isinstance(body, bytes):
            self.body = body
        else:
            self.body = b""
        self.status: HTTPStatus = status
        if headers is not None:
            self.headers: list[tuple[str, str]] = headers
        else:
            self.headers = []
        if content_type is not None:
            self.headers.append(("Content-Type", content_type))
            self.headers.append(("Content-Length", str(len(self.body))))


class HTMLResponse(Response):
    def __init__(self, body: str | bytes | None, status: HTTPStatus):
        super().__init__(body, status, "text/html; charset=utf-8")


class RedirectResponse(Response):
    def __init__(self, path: str):
        super().__init__(None, HTTPStatus.FOUND, None, [("Location", path)])
