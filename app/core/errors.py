class LLMServiceUnavailableError(RuntimeError):
    """Raised when the configured LLM service cannot be reached or fails health checks."""
