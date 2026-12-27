# Q3 - Closed Shadow DOM

## Problem
Payment button is inside closed Shadow DOM.
Class name changes every reload (random).
CSS / XPath cannot find it. Normal Selenium fails.

## Solution
1. Do not use random class selector.
2. Use semantic state token: data-qa-state="unlocked-token"
3. Use accessibility roles: role="dialog", role="alert", aria-live
4. Use keyboard Tab + Enter to reach button inside closed shadow.
5. Assert result text changes to CLICKED_CORRECT.

## Run
pip install playwright
playwright install chromium
python test_shadow.py

## Output
Result: CLICKED_CORRECT
PASS: Closed Shadow DOM handled without brittle class selector
