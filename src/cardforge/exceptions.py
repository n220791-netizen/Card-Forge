class CardForgeError(Exception):
    """Base exception for user-facing CardForge failures."""


class ConfigError(CardForgeError):
    """Raised when configuration cannot be loaded or validated."""


class TemplateError(CardForgeError):
    """Raised when a bundled template cannot be rendered."""


class WriteConflictError(CardForgeError):
    """Raised when a file would be overwritten without permission."""
