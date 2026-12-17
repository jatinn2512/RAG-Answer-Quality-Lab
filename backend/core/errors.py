class LabError(Exception):
    """A public, actionable service error suitable for API and CLI output."""

    def __init__(self, message: str, status: int = 503):
        super().__init__(message)
        self.status = status
