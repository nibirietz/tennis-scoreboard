import mimetypes
from collections.abc import Callable, Iterable
from pathlib import Path
from traceback import print_exc
from urllib.parse import parse_qs

from jinja2 import Environment, FileSystemLoader, select_autoescape

from wsgi.exceptions import HTTPError, RouteNotFound, RouterException
from wsgi.response import HTMLResponse, Response
from wsgi.router import Router
from wsgi.status_codes import HTTPStatus


class Application:
    def __init__(self, router: Router, static_dir: Path, templates_dir: Path):
        self.router: Router = router
        self.static_dir: Path = static_dir
        self.templates_dir: Path = templates_dir
        self.templates = Environment(
            loader=FileSystemLoader(templates_dir),
            autoescape=select_autoescape(["html"]),
        )

    def parse_query(self, environ: dict[str, object]) -> dict[str, list[object]]:
        raw_query_params: dict[str, list[object]] = parse_qs(
            environ.get("QUERY_STRING", "")
        )
        return raw_query_params

    def send_response(
        self,
        start_response: Callable[..., Callable[[bytes], None]],
        response: Response,
    ) -> Iterable[bytes]:
        start_response(response.status, response.headers)
        return [response.body]

    def serve_static(
        self, path: str, start_response: Callable[..., Callable[[bytes], None]]
    ) -> Iterable[bytes]:
        relative_path = path.removeprefix("/static/")
        file_path = (self.static_dir / relative_path).resolve()

        if not file_path.is_relative_to(self.static_dir.resolve()):
            start_response(HTTPStatus.FORBIDDEN, [])
            return [b"Forbidden"]

        if not file_path.is_file():
            start_response(HTTPStatus.NOT_FOUND, [])
            return [b"Not Found"]

        content = file_path.read_bytes()

        content_type, _ = mimetypes.guess_type(file_path.name)

        start_response(
            HTTPStatus.OK,
            [
                ("Content-Type", content_type or "application/octet-stream"),
                ("Content-Length", str(len(content))),
            ],
        )

        return [content]

    def create_error_response(
        self, template_path: str, message: str, status_code: HTTPStatus
    ) -> Response:
        template = self.templates.get_template(template_path)
        body = template.render(error=message).encode("utf-8")
        response = HTMLResponse(body, status_code)
        return response

    def get_params(self, environ: dict[str, object]) -> dict[str, list[object]]:
        content_length = int(environ.get("CONTENT_LENGTH", 0))
        post_body = environ.get("wsgi.input", "").read(content_length).decode("utf-8")
        form_data = parse_qs(post_body)
        return form_data

    def __call__(
        self,
        environ: dict[str, object],
        start_response: Callable[..., Callable[[bytes], None]],
    ) -> Iterable[bytes]:
        path = str(environ.get("PATH_INFO", ""))
        method = str(environ.get("REQUEST_METHOD", ""))
        query_params = self.parse_query(environ)
        if path.startswith("/static/") and method == "GET":
            body = self.serve_static(path, start_response)
            return body

        try:
            if method == "GET":
                params = query_params
            elif method == "POST":
                params = query_params | self.get_params(environ)
            else:
                template = self.templates.get_template("error.html")
                body = template.render(error="Method is not allowed.").encode("utf-8")
                response = HTMLResponse(body, HTTPStatus.METHOD_NOT_ALLOWED)
                return self.send_response(start_response, response)
            route = self.router.find_route(path, method)
            response = self.router.handle(route, **params)
            if response is None:
                error_response = self.create_error_response(
                    "error.html", "Page not found", HTTPStatus.NOT_FOUND
                )
                return self.send_response(start_response, error_response)
            return self.send_response(start_response, response)
        except HTTPError as exception:
            print(exception, exception.message)
            response = self.create_error_response(
                exception.template, exception.message, exception.status_code
            )
            return self.send_response(start_response, response)
        except RouteNotFound as exception:
            response = self.create_error_response(
                "error.html", "Not found", HTTPStatus.NOT_FOUND
            )
            return self.send_response(start_response, response)

        except RouterException as exception:
            print(exception, str(exception))
            response = self.create_error_response(
                "error.html", "Bad request", HTTPStatus.BAD_REQUEST
            )
            return self.send_response(start_response, response)
        except Exception:  # noqa: BLE001
            print_exc()
            response = self.create_error_response(
                "error.html",
                "Internal Server Error",
                HTTPStatus.INTERNAL_SERVER_ERROR,
            )
            return self.send_response(start_response, response)
