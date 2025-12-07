#!/usr/bin/env python3
"""
Unified CMA Runner
Supports both OpenAI and Google Gemini backends for real estate valuation
"""

import argparse
import json
import os
import sys
from datetime import datetime
from typing import Optional, Literal

from backends.openai_backend import OpenAICMABackend
from backends.gemini_backend import GeminiCMABackend


class CMARunner:
    """
    Unified CMA Runner that supports both OpenAI and Gemini backends.
    """

    def __init__(
        self,
        backend: Literal["openai", "gemini"] = "openai",
        openai_api_key: Optional[str] = None,
        google_api_key: Optional[str] = None,
    ):
        """
        Initialize the CMA Runner.

        Args:
            backend: Which backend to use ("openai" or "gemini")
            openai_api_key: OpenAI API key (optional, uses env var if not provided)
            google_api_key: Google API key (optional, uses env var if not provided)
        """
        self.backend_name = backend
        self.openai_api_key = openai_api_key
        self.google_api_key = google_api_key
        self._backend = None
        self._init_backend()

    def _init_backend(self):
        """Initialize the selected backend."""
        if self.backend_name == "openai":
            self._backend = OpenAICMABackend(api_key=self.openai_api_key)
        elif self.backend_name == "gemini":
            self._backend = GeminiCMABackend(api_key=self.google_api_key)
        else:
            raise ValueError(f"Unknown backend: {self.backend_name}. Use 'openai' or 'gemini'.")

    def switch_backend(self, backend: Literal["openai", "gemini"]) -> None:
        """Switch to a different backend."""
        self.backend_name = backend
        self._init_backend()
        print(f"Switched to {backend} backend")

    def run_cma(
        self,
        property_address: str,
        city_state_zip: str,
        county: str,
        mls_number: str = "N/A",
        custom_instructions: Optional[str] = None,
        enable_web_search: bool = True,
        save_to_file: Optional[str] = None,
    ) -> dict:
        """
        Run a CMA valuation.

        Args:
            property_address: Street address of the property
            city_state_zip: City, State, and ZIP code
            county: County name
            mls_number: MLS listing number (optional)
            custom_instructions: Additional instructions
            enable_web_search: Enable web search for real-time data
            save_to_file: Optional filepath to save the report

        Returns:
            dict with CMA results
        """
        print(f"\n{'='*60}")
        print(f"Running CMA with {self.backend_name.upper()} backend")
        print(f"Property: {property_address}")
        print(f"Location: {city_state_zip}")
        print(f"County: {county}")
        print(f"{'='*60}\n")

        result = self._backend.run_cma(
            property_address=property_address,
            city_state_zip=city_state_zip,
            county=county,
            mls_number=mls_number,
            custom_instructions=custom_instructions,
            enable_web_search=enable_web_search,
        )

        # Add metadata
        result["metadata"] = {
            "backend": self.backend_name,
            "timestamp": datetime.now().isoformat(),
            "property_address": property_address,
            "city_state_zip": city_state_zip,
            "county": county,
            "mls_number": mls_number,
        }

        # Save to file if requested
        if save_to_file:
            self._save_report(result, save_to_file)

        return result

    def run_cma_both_backends(
        self,
        property_address: str,
        city_state_zip: str,
        county: str,
        mls_number: str = "N/A",
        custom_instructions: Optional[str] = None,
        enable_web_search: bool = True,
    ) -> dict:
        """
        Run CMA on both OpenAI and Gemini backends for comparison.

        Returns dict with results from both backends.
        """
        results = {}

        # Run on OpenAI
        try:
            self.switch_backend("openai")
            results["openai"] = self.run_cma(
                property_address=property_address,
                city_state_zip=city_state_zip,
                county=county,
                mls_number=mls_number,
                custom_instructions=custom_instructions,
                enable_web_search=enable_web_search,
            )
        except Exception as e:
            results["openai"] = {"error": str(e)}

        # Run on Gemini
        try:
            self.switch_backend("gemini")
            results["gemini"] = self.run_cma(
                property_address=property_address,
                city_state_zip=city_state_zip,
                county=county,
                mls_number=mls_number,
                custom_instructions=custom_instructions,
                enable_web_search=enable_web_search,
            )
        except Exception as e:
            results["gemini"] = {"error": str(e)}

        return results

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
        Run CMA with streaming output.

        Yields chunks of the response as they arrive.
        """
        print(f"\n{'='*60}")
        print(f"Running CMA (streaming) with {self.backend_name.upper()} backend")
        print(f"Property: {property_address}")
        print(f"{'='*60}\n")

        for chunk in self._backend.run_cma_streaming(
            property_address=property_address,
            city_state_zip=city_state_zip,
            county=county,
            mls_number=mls_number,
            custom_instructions=custom_instructions,
            enable_web_search=enable_web_search,
        ):
            yield chunk

    def _save_report(self, result: dict, filepath: str) -> None:
        """Save CMA report to file."""
        # Determine format from extension
        if filepath.endswith(".json"):
            # Save as JSON (without raw_response which isn't serializable)
            save_data = {k: v for k, v in result.items() if k != "raw_response"}
            with open(filepath, "w") as f:
                json.dump(save_data, f, indent=2)
        else:
            # Save as markdown/text
            with open(filepath, "w") as f:
                f.write(f"# CMA Report\n\n")
                f.write(f"**Generated:** {result['metadata']['timestamp']}\n")
                f.write(f"**Backend:** {result['metadata']['backend']}\n")
                f.write(f"**Model:** {result['model']}\n\n")
                f.write(f"---\n\n")
                f.write(f"**Property:** {result['metadata']['property_address']}\n")
                f.write(f"**Location:** {result['metadata']['city_state_zip']}\n")
                f.write(f"**County:** {result['metadata']['county']}\n")
                f.write(f"**MLS:** {result['metadata']['mls_number']}\n\n")
                f.write(f"---\n\n")
                f.write(result["content"])

        print(f"\nReport saved to: {filepath}")


def main():
    """Command-line interface for CMA Runner."""
    parser = argparse.ArgumentParser(
        description="Run CMA valuations using OpenAI or Google Gemini",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cma_runner.py --address "123 Main St" --city "Austin, TX 78701" --county "Travis"
  python cma_runner.py --address "456 Oak Ave" --city "Houston, TX 77001" --county "Harris" --backend gemini
  python cma_runner.py --address "789 Pine Rd" --city "Dallas, TX 75001" --county "Dallas" --both
        """,
    )

    parser.add_argument(
        "--address", "-a",
        required=True,
        help="Property street address",
    )
    parser.add_argument(
        "--city", "-c",
        required=True,
        help="City, State, ZIP",
    )
    parser.add_argument(
        "--county", "-C",
        required=True,
        help="County name",
    )
    parser.add_argument(
        "--mls", "-m",
        default="N/A",
        help="MLS listing number (optional)",
    )
    parser.add_argument(
        "--backend", "-b",
        choices=["openai", "gemini"],
        default="openai",
        help="API backend to use (default: openai)",
    )
    parser.add_argument(
        "--both",
        action="store_true",
        help="Run on both backends for comparison",
    )
    parser.add_argument(
        "--no-search",
        action="store_true",
        help="Disable web search",
    )
    parser.add_argument(
        "--output", "-o",
        help="Save report to file (.md or .json)",
    )
    parser.add_argument(
        "--streaming", "-s",
        action="store_true",
        help="Stream output in real-time",
    )
    parser.add_argument(
        "--instructions", "-i",
        help="Additional custom instructions",
    )

    args = parser.parse_args()

    # Initialize runner
    runner = CMARunner(backend=args.backend)

    if args.both:
        # Run on both backends
        results = runner.run_cma_both_backends(
            property_address=args.address,
            city_state_zip=args.city,
            county=args.county,
            mls_number=args.mls,
            custom_instructions=args.instructions,
            enable_web_search=not args.no_search,
        )

        print("\n" + "=" * 60)
        print("OPENAI RESULT:")
        print("=" * 60)
        if "error" in results["openai"]:
            print(f"Error: {results['openai']['error']}")
        else:
            print(results["openai"]["content"])

        print("\n" + "=" * 60)
        print("GEMINI RESULT:")
        print("=" * 60)
        if "error" in results["gemini"]:
            print(f"Error: {results['gemini']['error']}")
        else:
            print(results["gemini"]["content"])

    elif args.streaming:
        # Streaming mode
        full_response = ""
        for chunk in runner.run_cma_streaming(
            property_address=args.address,
            city_state_zip=args.city,
            county=args.county,
            mls_number=args.mls,
            custom_instructions=args.instructions,
            enable_web_search=not args.no_search,
        ):
            print(chunk, end="", flush=True)
            full_response += chunk
        print()  # Final newline

    else:
        # Standard mode
        result = runner.run_cma(
            property_address=args.address,
            city_state_zip=args.city,
            county=args.county,
            mls_number=args.mls,
            custom_instructions=args.instructions,
            enable_web_search=not args.no_search,
            save_to_file=args.output,
        )

        print(result["content"])

        if result.get("usage"):
            print(f"\n--- Token Usage ---")
            print(f"Prompt: {result['usage'].get('prompt_tokens', 'N/A')}")
            print(f"Completion: {result['usage'].get('completion_tokens', 'N/A')}")
            print(f"Total: {result['usage'].get('total_tokens', 'N/A')}")


if __name__ == "__main__":
    main()
