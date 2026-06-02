"""Custom application exceptions."""


class BackendError(Exception):
    """Base backend exception."""


class RepositoryError(BackendError):
    """Base repository exception."""


class RepositoryRecordNotFoundError(RepositoryError):
    """Raised when a repository record cannot be found."""
