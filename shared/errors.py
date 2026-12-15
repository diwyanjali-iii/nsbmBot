"""Standardized error envelope and exception types."""

from fastapi import HTTPException


class AppError(HTTPException):
    """HTTPException carrying a machine-readable error code."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        super().__init__(status_code=status_code, detail=message, headers=headers)
