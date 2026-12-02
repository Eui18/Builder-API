class BuilderError(Exception):
    """Error base de la Builder API. Cada subclase define su código HTTP."""

    status_code = 400

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class UnauthorizedError(BuilderError):
    status_code = 401


class SiteNotFoundError(BuilderError):
    status_code = 404


class InvalidTemplateError(BuilderError):
    status_code = 422


class GenerationError(BuilderError):
    status_code = 500