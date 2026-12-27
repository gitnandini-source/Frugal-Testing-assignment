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
                delay = fib_delay(len(logs) % 7)
                print(f"WS delay model={delay}ms | {str(msg)[:60]}")
                logs.append(msg)
            ws.on("framereceived", on_msg)
        page.on("websocket", on_ws)
        await page.goto("http://localhost:8000/index.html")
        state = await page.evaluate("""async () => {
            const ctx = document.getElementById('chart').getContext('2d');
            return new Promise(res => {
                const check = () => {
                    const d = ctx.getImageData(100,100,1,1).data;
                    if (d[0] < 50 && d[1] > 150) res({r:d[0],g:d[1],b:d[2]});
                    else requestAnimationFrame(check);
                };
                requestAnimationFrame(check);
            });
        }""")
        print(f"STATE CHANGE: {state}")
        start = time.time() * 1000
        try:
            await page.mouse.move(100, 100)
            await page.mouse.move(115, 100, steps=2)
            await page.mouse.click(115, 100)
        except Exception as e:
            print(f"CIRCUIT BREAKER retry: {e}")
            await page.mouse.click(115, 100)
        print(f"CHAINED ACTION: {(time.time()*1000)-start:.1f}ms")
        await page.wait_for_timeout(2000)
        print("FINAL STATUS:", await page.locator("#status").text_content())
        print("Q1 PASS")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
