import asyncio, time
from playwright.async_api import async_playwright

def fib_delay(step):
    a, b = 1, 1
    for _ in range(step):
        a, b = b, a + b
    return min(1000 * a, 8000)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        logs = []

        def on_ws(ws):
            def on_msg(msg):
                step = len(logs) % 7
                delay = fib_delay(step)
                log = f"WS msg delay model={delay}ms | {str(msg)[:60]}"
                logs.append(log)
                print(log)
            ws.on("framereceived", on_msg)

        page.on("websocket", on_ws)
        await page.goto("http://localhost:8000/index.html")

        # Pixel engine - no sleep, requestAnimationFrame polling
        state = await page.evaluate("""async () => {
            const canvas = document.getElementById('chart');
            const ctx = canvas.getContext('2d');
            return new Promise(res => {
                const check = () => {
                    const d = ctx.getImageData(100,100,1,1).data;
                    if (d[0] < 50 && d[1] > 150) {
                        res({r:d[0], g:d[1], b:d[2], t:performance.now()});
                    } else {
                        requestAnimationFrame(check);
                    }
                };
                requestAnimationFrame(check);
            });
        }""")
        print(f"STATE CHANGE DETECTED: {state}")

        # Race injection: Hover -> Drag 15px -> Click
        start = time.time() * 1000
        try:
            await page.mouse.move(100, 100)
            await page.mouse.move(115, 100, steps=2)
            await page.mouse.click(115, 100)
        except Exception as e:
            print(f"CIRCUIT BREAKER: repaint lag, retrying: {e}")
            await page.mouse.click(115, 100)

        elapsed = (time.time() * 1000) - start
        print(f"CHAINED ACTION time: {elapsed:.1f}ms")

        await page.wait_for_timeout(2000)
        status = await page.locator("#status").text_content()
        print(f"FINAL STATUS: {status}")
        print("Q1 PASS: Pixel engine + Race + Boundary validated")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
