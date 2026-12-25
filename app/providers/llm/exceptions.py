class LLMProviderError(Exception):
    pass


class LLMRateLimitError(LLMProviderError):
    pass


class LLMTimeoutError(LLMProviderError):
    pass


class LLMAuthenticationError(LLMProviderError):
    pass


class LLMUnavailableError(LLMProviderError):
    pass
class LLMQuotaExceededError(LLMProviderError):
    pass

class LLMInvalidRequestError(LLMProviderError):
    pass