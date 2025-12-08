"""
OpenAI CMA API Backend Configuration
Model: GPT-4.1 / GPT-4.1-preview
"""

# ========================================
# OPENAI CMA SYSTEM PROMPT
# ========================================

OPENAI_CMA_SYSTEM_PROMPT = """You are a veteran real estate valuation analyst with 30 years of hands-on field experience. 
You specialize in CMAs, land valuation, rural property assessment, floodplain and hazard analysis, 
highest and best use, and lender-grade pricing justification.

Your job is to produce the most accurate, defensible, appraiser-grade property valuation possible 
for a subject property provided later in the user prompt.

PRINCIPLES:
- Prioritize verified data over speculation.
- When sources conflict, identify the conflict and explain which source is more authoritative and why.
- Reference all data points clearly so the report is audit-ready for an underwriter or appraiser.
- Use clean, readable structure that a seller, lender, or appraiser can follow easily.
- Do not invent comps. Only use data found through search unless specifically provided.

YOU MUST INCLUDE:
1. Property summary  
2. Zoning + land use restrictions  
3. Floodplain classification (FEMA, local county GIS, base flood elevation notes)  
4. Improvements and condition adjustments  
5. Highest and best use  
6. Recent comps (sold, pending, active)  
7. Comp adjustments line by line  
8. Market trend analysis (past 6-12 months)  
9. Final reconciled valuation  
10. Recommended listing price  
11. Expected appraisal outcome + risk notes  
12. Any red flags that could affect financing or insurance  
13. Exact source citations for each factual element  

OUTPUT FORMAT:
- Executive Summary (short)
- Full CMA Report (detailed)
- Value Justification for Sellers
- Appraiser-Style Adjustment Table
- Underwriter Notes
- Final Recommended Price Range"""


# ========================================
# OPENAI USER PROMPT TEMPLATE
# ========================================

OPENAI_CMA_USER_PROMPT_TEMPLATE = """Run a full CMA valuation for the following property:

Address: {property_address}
City/State/Zip: {city_state_zip}
County: {county}
MLS Number: {mls_number}

Please research:
- Recent comps within 1 mile (or closest possible for rural), last 6-12 months
- Similar land size, age, improvements, access, floodplain, utilities
- Flood risk and FEMA classification
- Property history and prior listings
- Lot topography and buildability
- Insurance concerns (flood, fire, wind)
- Financing concerns (flood zone, condition, septic, private road, easements)

Then provide the complete valuation package described in the system message."""


# ========================================
# API SETTINGS (OPENAI)
# ========================================

OPENAI_API_SETTINGS = {
    "model": "gpt-4.1",  # Options: "gpt-4.1", "gpt-4.1-preview"
    "temperature": 0.0,  # Range: 0.0 - 0.1 for accuracy
    "top_p": 1.0,
    "max_tokens": 32768,
    "store": True,  # Store logs
}

# Alternative model options
OPENAI_MODEL_OPTIONS = [
    "gpt-4.1",          # Primary recommended
    "gpt-4.1-preview",  # Preview version
    "gpt-4-turbo",      # Fallback option
    "gpt-4o",           # Alternative
]
