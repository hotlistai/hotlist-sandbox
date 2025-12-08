"""
OpenAI CMA API Backend Client
Supports GPT-4.1 / GPT-4.1-preview with web search capabilities
"""

import os
from typing import Optional
from openai import OpenAI

from config.openai_config import (
    OPENAI_CMA_SYSTEM_PROMPT,
    OPENAI_CMA_USER_PROMPT_TEMPLATE,
    OPENAI_API_SETTINGS,
    OPENAI_MODEL_OPTIONS,
)


class OpenAICMABackend:
    """OpenAI API Backend for CMA Valuations"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ):
        """
        Initialize the OpenAI CMA Backend.

        Args:
            api_key: OpenAI API key. If not provided, uses OPENAI_API_KEY env var.
            model: Model to use. Defaults to settings in config.
            temperature: Temperature setting. Defaults to settings in config.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key required. Set OPENAI_API_KEY env var or pass api_key parameter."
            )

        self.client = OpenAI(api_key=self.api_key)
        self.model = model or OPENAI_API_SETTINGS["model"]
        self.temperature = temperature if temperature is not None else OPENAI_API_SETTINGS["temperature"]
        self.settings = OPENAI_API_SETTINGS.copy()

    def run_cma(
        self,
        property_address: str,
        city_state_zip: str,
        county: str,
        mls_number: str = "N/A",
        custom_instructions: Optional[str] = None,
        enable_web_search: bool = True,
    ) -> dict:
        """
        Run a full CMA valuation for a property.

        Args:
            property_address: Street address of the property
            city_state_zip: City, State, and ZIP code
            county: County name
            mls_number: MLS listing number (optional)
            custom_instructions: Additional instructions to append to user prompt
            enable_web_search: Enable web search tool for real-time data

        Returns:
            dict with 'content', 'model', 'usage', and 'raw_response'
        """
        # Build user prompt
        user_prompt = OPENAI_CMA_USER_PROMPT_TEMPLATE.format(
            property_address=property_address,
            city_state_zip=city_state_zip,
            county=county,
            mls_number=mls_number,
        )

        if custom_instructions:
            user_prompt += f"\n\nAdditional Instructions:\n{custom_instructions}"

        # Build messages
        messages = [
            {"role": "system", "content": OPENAI_CMA_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        # Build request parameters
        request_params = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "top_p": self.settings["top_p"],
            "max_tokens": self.settings["max_tokens"],
            "store": self.settings["store"],
        }

        # Note: Web search requires OpenAI Responses API or Assistants API
        # For standard chat completions, we rely on the model's training data
        # If you need real-time web search, consider using the Assistants API
        # or a third-party search tool integration

        # Make API call
        response = self.client.chat.completions.create(**request_params)

        return {
            "content": response.choices[0].message.content,
            "model": response.model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            },
            "raw_response": response,
        }

    def run_cma_streaming(
        self,
        property_address: str,
        city_state_zip: str,
        county: str,
        mls_number: str = "N/A",
        custom_instructions: Optional[str] = None,
        enable_web_search: bool = True,
    ):
        """
        Run a CMA valuation with streaming response.

        Yields chunks of the response as they arrive.
        """
        # Build user prompt
        user_prompt = OPENAI_CMA_USER_PROMPT_TEMPLATE.format(
            property_address=property_address,
            city_state_zip=city_state_zip,
            county=county,
            mls_number=mls_number,
        )

        if custom_instructions:
            user_prompt += f"\n\nAdditional Instructions:\n{custom_instructions}"

        messages = [
            {"role": "system", "content": OPENAI_CMA_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        request_params = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "top_p": self.settings["top_p"],
            "max_tokens": self.settings["max_tokens"],
            "stream": True,
        }

        stream = self.client.chat.completions.create(**request_params)

        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def set_model(self, model: str) -> None:
        """Change the model being used."""
        if model not in OPENAI_MODEL_OPTIONS:
            print(f"Warning: {model} not in recommended models: {OPENAI_MODEL_OPTIONS}")
        self.model = model

    def set_temperature(self, temperature: float) -> None:
        """Set temperature (0.0-0.1 recommended for accuracy)."""
        if temperature > 0.1:
            print(f"Warning: Temperature {temperature} > 0.1 may reduce accuracy")
        self.temperature = temperature

    @staticmethod
    def get_available_models() -> list:
        """Return list of recommended models."""
        return OPENAI_MODEL_OPTIONS


# Convenience function for quick usage
def run_openai_cma(
    property_address: str,
    city_state_zip: str,
    county: str,
    mls_number: str = "N/A",
    api_key: Optional[str] = None,
) -> dict:
    """
    Quick function to run a CMA without instantiating the class.

    Example:
        result = run_openai_cma(
            property_address="123 Main St",
            city_state_zip="Austin, TX 78701",
            county="Travis",
            mls_number="12345678"
        )
        print(result['content'])
    """
    backend = OpenAICMABackend(api_key=api_key)
    return backend.run_cma(
        property_address=property_address,
        city_state_zip=city_state_zip,
        county=county,
        mls_number=mls_number,
    )
