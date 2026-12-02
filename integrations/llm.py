from typing import Protocol


class TextGenerationProvider(Protocol):
    def generate(self, prompt: str) -> str:
        """Return generated text without storing or publishing it."""


class ProviderNotConfiguredError(RuntimeError):
    pass


class UnconfiguredTextGenerator:
    def generate(self, _prompt: str) -> str:
        del _prompt
        raise ProviderNotConfiguredError(
            "No LLM provider is configured. Configure an approved provider "
            "before enabling AI-generated content."
        )
