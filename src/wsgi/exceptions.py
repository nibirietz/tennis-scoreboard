class HTTPError(Exception):
    def __init__(self, message: str, status_code: str, template: str = "error.html"):
        self.message = message
        self.status_code = status_code
        self.template = template
        super().__init__(message)


class ParsingError(Exception):
    pass
