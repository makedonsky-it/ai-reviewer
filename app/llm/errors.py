class LLMConfigurationError(RuntimeError):
    """Raised when the configured LLM provider cannot be initialized."""


class LLMRequestError(RuntimeError):
    """Raised when the upstream LLM request fails."""


class LLMResponseError(RuntimeError):
    """Raised when the upstream LLM returns an unusable response."""
