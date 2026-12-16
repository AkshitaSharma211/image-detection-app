"""Custom exceptions. Each carries a message that is safe to show to the user."""


class AppError(Exception):
    """Base class for all expected application errors."""


class UnsupportedFormatError(AppError):
    """File extension is not in the allowed list."""


class InvalidImageError(AppError):
    """File is empty, too large, corrupted, or not a real image."""


class ModelError(AppError):
    """Detection model failed to load or run."""


class HistoryError(AppError):
    """Database read/write problem."""