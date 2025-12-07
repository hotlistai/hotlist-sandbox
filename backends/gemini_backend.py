"""
Google Gemini CMA API Backend Client
Supports Gemini 2.0 Pro, Gemini 1.5 Pro, and Gemini Flash models
"""

import os
from typing import Optional
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from config.gemini_config import (
    GEMINI_CMA_SYSTEM_PROMPT,
    GEMINI_CMA_USER_PROMPT_TEMPLATE,
    GEMINI_API_SETTINGS,
    GEMINI_MODEL_OPTIONS,
)


class GeminiCMABackend:
    """Google Gemini API Backend for CMA Valuations"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
    ):
        """
        Initialize the Gemini CMA Backend.

        Args:
            api_key: Google AI API key. If not provided, uses GOOGLE_API_KEY env var.
            model: Model to use. Defaults to settings in config.
            temperature: Temperature setting. Defaults to settings in config.
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Google API key required. Set GOOGLE_API_KEY env var or pass api_key parameter."
            )

        genai.configure(api_key=self.api_key)

        self.model_name = model or GEMINI_API_SETTINGS["model"]
        self.temperature = temperature if temperature is not None else GEMINI_API_SETTINGS["temperature"]
        self.settings = GEMINI_API_SETTINGS.copy()

        # Configure safety settings
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
        }

        # Initialize model
        self._init_model()

    def _init_model(self):
        """Initialize or reinitialize the Gemini model."""
        generation_config = genai.GenerationConfig(
            temperature=self.temperature,
            top_p=self.settings["top_p"],
            max_output_tokens=self.settings["max_output_tokens"],
        )

        self.model = genai.GenerativeModel(
            model_name=self.model_name,
            generation_config=generation_config,
            safety_settings=self.safety_settings,
            system_instruction=GEMINI_CMA_SYSTEM_PROMPT,
        )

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
            enable_web_search: Enable Google Search grounding for real-time data

        Returns:
            dict with 'content', 'model', 'usage', and 'raw_response'
        """
        # Build user prompt
        user_prompt = GEMINI_CMA_USER_PROMPT_TEMPLATE.format(
            property_address=property_address,
            city_state_zip=city_state_zip,
            county=county,
            mls_number=mls_number,
        )

        if custom_instructions:
            user_prompt += f"\n\nAdditional Instructions:\n{custom_instructions}"

        # Configure tools (web search grounding)
        tools = None
        if enable_web_search:
            tools = [{"google_search_retrieval": {}}]

        # Reinitialize model with tools if needed
        if tools:
            model_with_tools = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=genai.GenerationConfig(
                    temperature=self.temperature,
                    top_p=self.settings["top_p"],
                    max_output_tokens=self.settings["max_output_tokens"],
                ),
                safety_settings=self.safety_settings,
                system_instruction=GEMINI_CMA_SYSTEM_PROMPT,
                tools=tools,
            )
            response = model_with_tools.generate_content(user_prompt)
        else:
            response = self.model.generate_content(user_prompt)

        # Extract usage metadata
        usage = {}
        if hasattr(response, "usage_metadata"):
            usage = {
                "prompt_tokens": getattr(response.usage_metadata, "prompt_token_count", 0),
                "completion_tokens": getattr(response.usage_metadata, "candidates_token_count", 0),
                "total_tokens": getattr(response.usage_metadata, "total_token_count", 0),
            }

        return {
            "content": response.text,
            "model": self.model_name,
            "usage": usage,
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
        user_prompt = GEMINI_CMA_USER_PROMPT_TEMPLATE.format(
            property_address=property_address,
            city_state_zip=city_state_zip,
            county=county,
            mls_number=mls_number,
        )

        if custom_instructions:
            user_prompt += f"\n\nAdditional Instructions:\n{custom_instructions}"

        # Configure tools (web search grounding)
        tools = None
        if enable_web_search:
            tools = [{"google_search_retrieval": {}}]

        # Use appropriate model
        if tools:
            model_with_tools = genai.GenerativeModel(
                model_name=self.model_name,
                generation_config=genai.GenerationConfig(
                    temperature=self.temperature,
                    top_p=self.settings["top_p"],
                    max_output_tokens=self.settings["max_output_tokens"],
                ),
                safety_settings=self.safety_settings,
                system_instruction=GEMINI_CMA_SYSTEM_PROMPT,
                tools=tools,
            )
            response = model_with_tools.generate_content(user_prompt, stream=True)
        else:
            response = self.model.generate_content(user_prompt, stream=True)

        for chunk in response:
            if chunk.text:
                yield chunk.text

    def run_cma_with_thinking(
        self,
        property_address: str,
        city_state_zip: str,
        county: str,
        mls_number: str = "N/A",
        custom_instructions: Optional[str] = None,
    ) -> dict:
        """
        Run CMA with a thinking model for deeper reasoning.

        Uses Gemini Flash Thinking model for enhanced analysis.
        """
        # Temporarily switch to thinking model
        original_model = self.model_name
        self.model_name = "gemini-2.0-flash-thinking-exp"
        self._init_model()

        try:
            result = self.run_cma(
                property_address=property_address,
                city_state_zip=city_state_zip,
                county=county,
                mls_number=mls_number,
                custom_instructions=custom_instructions,
                enable_web_search=False,  # Thinking models may not support search
            )
        finally:
            # Restore original model
            self.model_name = original_model
            self._init_model()

        return result

    def set_model(self, model: str) -> None:
        """Change the model being used."""
        if model not in GEMINI_MODEL_OPTIONS:
            print(f"Warning: {model} not in recommended models: {GEMINI_MODEL_OPTIONS}")
        self.model_name = model
        self._init_model()

    def set_temperature(self, temperature: float) -> None:
        """Set temperature (0.0 recommended for accuracy)."""
        if temperature > 0.1:
            print(f"Warning: Temperature {temperature} > 0.1 may reduce accuracy")
        self.temperature = temperature
        self._init_model()

    @staticmethod
    def get_available_models() -> list:
        """Return list of recommended models."""
        return GEMINI_MODEL_OPTIONS


# Convenience function for quick usage
def run_gemini_cma(
    property_address: str,
    city_state_zip: str,
    county: str,
    mls_number: str = "N/A",
    api_key: Optional[str] = None,
) -> dict:
    """
    Quick function to run a CMA without instantiating the class.

    Example:
        result = run_gemini_cma(
            property_address="123 Main St",
            city_state_zip="Austin, TX 78701",
            county="Travis",
            mls_number="12345678"
        )
        print(result['content'])
    """
    backend = GeminiCMABackend(api_key=api_key)
    return backend.run_cma(
        property_address=property_address,
        city_state_zip=city_state_zip,
        county=county,
        mls_number=mls_number,
    )
