from __future__ import annotations


class ReactorError(Exception):
    def __init__(self, message: str, code: int = 1) -> None:
        super().__init__(message)
        self.code = code


class InterlockError(ReactorError):
    pass
