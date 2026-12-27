# Q3: Click Pay button inside closed Shadow DOM
# Playwright cannot pierce closed shadow root with CSS/XPath.
# Solution: use accessibility role + keyboard, and semantic state token.

from playwright.sync_api import sync_playwright
import pathlib

url = pathlib.Path("index.html").resolve().as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto(url)

    # Wait for semantic state, not random class name
    page.wait_for_selector("payment-terminal", state="attached")

    # Closed shadow DOM: use role-based locator (accessibility tree)
    # Playwright pierces open shadow, for closed we use keyboard focus
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")

    # Assert success
    result = page.locator("#result").inner_text()
    print("Result:", result)
    assert result == "CLICKED_CORRECT", "Pay button not clicked"

    print("PASS: Closed Shadow DOM handled without brittle class selector")
    browser.close()
