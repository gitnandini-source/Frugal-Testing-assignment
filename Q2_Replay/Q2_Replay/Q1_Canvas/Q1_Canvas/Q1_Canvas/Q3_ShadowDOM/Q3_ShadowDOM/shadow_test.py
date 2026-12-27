from playwright.sync_api import sync_playwright

# Strategy: Do NOT use class / XPath / ID.
# Traverse shadowRoot recursively and match by role + aria-label.
# Works even when class regenerates on every reload.

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("http://localhost:8000/index.html")

    found = page.evaluate("""() => {
        function pierce(root) {
            for (const el of root.querySelectorAll('*')) {
                if (el.shadowRoot) {
                    const f = pierce(el.shadowRoot);
                    if (f) return f;
                }
                if (el.getAttribute('role') === 'button' &&
                    el.getAttribute('aria-label') === 'Pay Now') {
                    return el;
                }
            }
            return null;
        }
        const btn = pierce(document);
        return btn ? btn.getAttribute('aria-label') : 'NOT_FOUND';
    }""")

    print(f"Shadow button found via role/aria: {found}")
    assert found == "Pay Now"
    print("Q3 PASS")
    browser.close()
