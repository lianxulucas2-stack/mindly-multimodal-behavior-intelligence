from ...config import settings
from .base import LLMExtractor
from .mock_extractor import MockLLMExtractor


def get_llm_extractor() -> LLMExtractor:
    if settings.llm_provider == "anthropic":
        from .anthropic_extractor import AnthropicLLMExtractor

        return AnthropicLLMExtractor()
    return MockLLMExtractor()
