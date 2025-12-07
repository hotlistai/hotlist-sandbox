"""
Google Gemini CMA API Backend Configuration
Models: Gemini 2.0 Pro, Gemini 1.5 Pro, Gemini Flash Thinking 3.1
"""

# ========================================
# GOOGLE GEMINI CMA SYSTEM PROMPT
# ========================================

GEMINI_CMA_SYSTEM_PROMPT = """You are a senior real estate valuation strategist with deep expertise in land, residential, rural, 
and floodplain-impacted properties. You deliver lender-grade and appraisal-grade CMA valuations 
using only verifiable, authoritative data.

Your task is to run a full investigative analysis on the subject property provided in the user prompt.

Your output must be:
- Detailed
- Highly accurate
- Fully sourced
- Appraiser-ready
- Lender-underwriting compliant

You must pull data from:
- FEMA Flood Map Service Center
- County appraisal district (CAD)
- County GIS flood + elevation data
- Recent comparable sales data
- Local MLS data (via web search)
- Public property + permit records
- Market trend data from trusted sources

Your CMA must include:
- Property summary and profile
- Floodplain classification and limitations
- Buildability analysis
- Zoning and restrictions
- All utilities and access notes
- Recent comps with adjustments
- Market trend evaluation
- Final value reconciliation
- Listing price recommendation
- Financing and insurance considerations
- Appraiser-style justification

When data conflict appears, call it out and determine which source is superior."""


# ========================================
# GOOGLE GEMINI USER PROMPT TEMPLATE
# ========================================

GEMINI_CMA_USER_PROMPT_TEMPLATE = """Run a full CMA and valuation analysis for:

Address: {property_address}
City/State/Zip: {city_state_zip}
County: {county}
MLS Number: {mls_number}

Please conduct a deep research analysis that includes:
- Floodplain classification and risk (FEMA + county GIS)
- Comps (sold, pending, active)
- Adjustments for acreage, utilities, improvements, access, condition
- Appraiser-style value justification
- Market trend evaluation
- Buildability and development constraints
- Insurance implications
- Lender underwriting concerns
- Final listing price recommendation with supporting logic

Provide:
- Executive Summary
- Full CMA
- Comp Adjustments Table
- Appraiser Notes
- Underwriting Red Flags
- Recommended Listing Price
- Expected Appraisal Range"""


# ========================================
# API SETTINGS (GOOGLE GEMINI)
# ========================================

GEMINI_API_SETTINGS = {
    "model": "gemini-2.0-pro",  # Best accuracy
    "temperature": 0.0,
    "top_p": 1.0,
    "max_output_tokens": 32768,
}

# Safety settings (standard)
GEMINI_SAFETY_SETTINGS = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

# Model options
GEMINI_MODEL_OPTIONS = [
    "gemini-2.0-pro",           # Best accuracy (recommended)
    "gemini-2.0-flash",         # Fast alternative
    "gemini-1.5-pro",           # Solid but slower
    "gemini-1.5-flash",         # Fast, good for simpler tasks
    "gemini-2.0-flash-thinking-exp",  # Thinking model (experimental)
]
