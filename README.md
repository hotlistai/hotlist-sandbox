# CMA API Backends

Real estate **Comparative Market Analysis (CMA)** system with OpenAI and Google Gemini API backends. Produces appraiser-grade, lender-compliant property valuations.

## Features

- **Dual Backend Support**: OpenAI (GPT-4.1) and Google Gemini (2.0 Pro)
- **Appraiser-Grade Output**: 13-section comprehensive CMA reports
- **Web Search Integration**: Real-time data from FEMA, MLS, county records
- **Streaming Support**: Real-time response streaming
- **Flexible Configuration**: Easy model and temperature adjustments

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set API Keys

```bash
# Option A: Environment variables
export OPENAI_API_KEY="sk-your-key-here"
export GOOGLE_API_KEY="your-google-key-here"

# Option B: Create .env file
cp .env.example .env
# Edit .env with your keys
```

### 3. Run a CMA

```bash
# Using OpenAI (default)
python cma_runner.py \
  --address "123 Main St" \
  --city "Austin, TX 78701" \
  --county "Travis"

# Using Gemini
python cma_runner.py \
  --address "123 Main St" \
  --city "Austin, TX 78701" \
  --county "Travis" \
  --backend gemini

# Compare both backends
python cma_runner.py \
  --address "123 Main St" \
  --city "Austin, TX 78701" \
  --county "Travis" \
  --both
```

## Python API Usage

### OpenAI Backend

```python
from backends import OpenAICMABackend

# Initialize
backend = OpenAICMABackend()

# Run CMA
result = backend.run_cma(
    property_address="123 Main St",
    city_state_zip="Austin, TX 78701",
    county="Travis",
    mls_number="12345678"
)

print(result["content"])
```

### Gemini Backend

```python
from backends import GeminiCMABackend

# Initialize
backend = GeminiCMABackend()

# Run CMA
result = backend.run_cma(
    property_address="123 Main St",
    city_state_zip="Austin, TX 78701",
    county="Travis",
    mls_number="12345678"
)

print(result["content"])
```

### Unified Runner

```python
from cma_runner import CMARunner

# Initialize with chosen backend
runner = CMARunner(backend="openai")  # or "gemini"

# Run CMA
result = runner.run_cma(
    property_address="123 Main St",
    city_state_zip="Austin, TX 78701",
    county="Travis",
    save_to_file="report.md"
)

# Switch backend
runner.switch_backend("gemini")

# Run on both backends for comparison
results = runner.run_cma_both_backends(
    property_address="123 Main St",
    city_state_zip="Austin, TX 78701",
    county="Travis"
)
```

### Streaming

```python
from cma_runner import CMARunner

runner = CMARunner(backend="openai")

for chunk in runner.run_cma_streaming(
    property_address="123 Main St",
    city_state_zip="Austin, TX 78701",
    county="Travis"
):
    print(chunk, end="", flush=True)
```

## CMA Report Sections

The system produces comprehensive reports including:

1. **Property Summary** - Basic property profile
2. **Zoning + Land Use** - Restrictions and permitted uses
3. **Floodplain Classification** - FEMA zones, base flood elevation
4. **Improvements & Condition** - Structure details and adjustments
5. **Highest and Best Use** - Optimal property utilization
6. **Recent Comps** - Sold, pending, and active comparables
7. **Comp Adjustments** - Line-by-line adjustment tables
8. **Market Trends** - 6-12 month analysis
9. **Final Valuation** - Reconciled value conclusion
10. **Listing Price** - Recommended price range
11. **Appraisal Outcome** - Expected appraisal result
12. **Red Flags** - Financing/insurance concerns
13. **Source Citations** - Audit-ready references

## Output Format

Reports include:
- Executive Summary
- Full CMA Report
- Value Justification for Sellers
- Appraiser-Style Adjustment Table
- Underwriter Notes
- Final Recommended Price Range

## Configuration

### Model Options

**OpenAI:**
- `gpt-4.1` (recommended)
- `gpt-4.1-preview`
- `gpt-4-turbo`
- `gpt-4o`

**Gemini:**
- `gemini-2.0-pro` (best accuracy)
- `gemini-2.0-flash` (fast)
- `gemini-1.5-pro` (solid)
- `gemini-2.0-flash-thinking-exp` (deep reasoning)

### API Settings

| Setting | OpenAI | Gemini |
|---------|--------|--------|
| Temperature | 0.0 - 0.1 | 0.0 |
| Top P | 1.0 | 1.0 |
| Max Tokens | 32768 | 32768 |
| Web Search | Enabled | Enabled |

### Changing Settings

```python
from backends import OpenAICMABackend

backend = OpenAICMABackend()
backend.set_model("gpt-4.1-preview")
backend.set_temperature(0.05)
```

## CLI Reference

```
usage: cma_runner.py [-h] --address ADDRESS --city CITY --county COUNTY
                     [--mls MLS] [--backend {openai,gemini}] [--both]
                     [--no-search] [--output OUTPUT] [--streaming]
                     [--instructions INSTRUCTIONS]

Options:
  --address, -a     Property street address (required)
  --city, -c        City, State, ZIP (required)
  --county, -C      County name (required)
  --mls, -m         MLS listing number
  --backend, -b     API backend: openai or gemini (default: openai)
  --both            Run on both backends
  --no-search       Disable web search
  --output, -o      Save report to file (.md or .json)
  --streaming, -s   Stream output in real-time
  --instructions    Additional custom instructions
```

## Project Structure

```
├── backends/
│   ├── __init__.py
│   ├── openai_backend.py    # OpenAI GPT-4.1 client
│   └── gemini_backend.py    # Google Gemini client
├── config/
│   ├── __init__.py
│   ├── openai_config.py     # OpenAI prompts & settings
│   └── gemini_config.py     # Gemini prompts & settings
├── cma_runner.py            # Unified CLI & API
├── requirements.txt
├── .env.example
└── README.md
```

## Data Sources

The system queries:
- FEMA Flood Map Service Center
- County Appraisal Districts (CAD)
- County GIS Systems
- MLS Data (via web search)
- Public Property Records
- Permit Records

## License

MIT License
