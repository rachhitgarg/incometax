# India Income Tax Calculator (Streamlit)

This is an illustrative Income Tax Calculator for India implemented in Streamlit.
It allows the user to input monthly salary and Section 80C savings and compares tax under Old vs New regimes.

## Files
- `app.py` - main Streamlit application
- `requirements.txt` - dependencies

## How to run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Important notes & sources
- Section 80C limit (₹1,50,000) — typical limit; see articles like ClearTax and official guides.
- New and Old regime slab examples and standard deduction updates — see official Income Tax Department pages and Budget documents.
- Health & Education Cess = 4% on tax (applied in this calculator).

This tool is illustrative; cross-check with your tax advisor or the official Income Tax Department for filing and definitive calculations.