import asyncio
from playwright.async_api import async_playwright, BrowserContext, Page
import os

class AIBot:
    def __init__(self, name: str, url: str, user_data_dir: str, selectors: dict = None):
        self.name = name
        self.url = url
        self.user_data_dir = user_data_dir
        self.selectors = selectors or {}
        self.context: BrowserContext = None
        self.page: Page = None
        self.playwright = None

    async def start(self, window_size: dict = None, window_position: dict = None):
        """Launches the browser with persistent context."""
        self.playwright = await async_playwright().start()
        os.makedirs(self.user_data_dir, exist_ok=True)

        args = ["--disable-blink-features=AutomationControlled"]
        if window_position:
            args.append(f"--window-position={window_position['x']},{window_position['y']}")
        if window_size:
            args.append(f"--window-size={window_size['width']},{window_size['height']}")

        # Viewport must be null to allow window resizing to take effect effectively in headful mode
        viewport = None 

        self.context = await self.playwright.chromium.launch_persistent_context(
            user_data_dir=self.user_data_dir,
            headless=False,
            viewport=viewport, 
            args=args
        )
        
        self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()
        try:
            await self.page.goto(self.url, timeout=60000)
        except Exception as e:
            print(f"[{self.name}] Error loading page: {e}")
        print(f"[{self.name}] Started at {self.url}")

    async def send_message(self, text: str):
        try:
            # Use configured selector or fallback to generics
            input_selector = self.selectors.get('input', 'div[contenteditable="true"], textarea, div[role="textbox"]')
            
            # Wait for input
            await self.page.wait_for_selector(input_selector, state="visible", timeout=10000)
            
            # Focus and Fill
            await self.page.click(input_selector)
            # Some editors are complex, sequential keystrokes might be safer than fill for some
            await self.page.fill(input_selector, text)
            
            # Press Enter
            await self.page.keyboard.press("Enter")
            print(f"[{self.name}] Sent message: {text}")

        except Exception as e:
            print(f"[{self.name}] Error sending message: {e}")

    async def get_last_response(self) -> str:
        """
        Scrapes the last response using the configured response selector.
        """
        try:
            response_selector = self.selectors.get('response')
            if not response_selector:
                return "No response selector configured."

            # We want the LAST element that matches the selector
            # Wait for at least one to be present
            # Short timeout to avoid blocking UI if nothing is there
            try:
                await self.page.wait_for_selector(response_selector, timeout=2000)
            except:
                return "No response found (timeout)."

            elements = await self.page.query_selector_all(response_selector)
            if not elements:
                return "No response found."
            
            # Get the text of the last one
            last_element = elements[-1]
            text = await last_element.inner_text()
            return text
        except Exception as e:
            return f"Error scraping: {e}"

    async def close(self):
        if self.context:
            await self.context.close()
        if self.playwright:
            await self.playwright.stop()

class BrowserManager:
    def __init__(self):
        self.bots = []

    def add_bot(self, name: str, url: str, user_data_path: str, selectors: dict = None):
        self.bots.append(AIBot(name, url, user_data_path, selectors))

    async def start_all(self, screen_size: dict = None):
        count = len(self.bots)
        if count == 0:
            return

        # Simple Grid Layout Calculation
        # Assuming a standard screen, we split into columns.
        if screen_size is None:
             # Default fallback if valid screen size not passed
            screen_size = {"width": 1920, "height": 1080}
        
        import math
        cols = math.ceil(math.sqrt(count))
        rows = math.ceil(count / cols)
        
        width = screen_size["width"] // cols
        height = screen_size["height"] // rows
        
        tasks = []
        for i, bot in enumerate(self.bots):
            row = i // cols
            col = i % cols
            
            x = col * width
            y = row * height
            
            # Adjust y to not cover the OS taskbar/topbar roughly (optional)
            
            tasks.append(
                bot.start(
                    window_size={"width": width, "height": height},
                    window_position={"x": x, "y": y}
                )
            )
            
        await asyncio.gather(*tasks)

    async def broadcast(self, message: str):
        await asyncio.gather(*(bot.send_message(message) for bot in self.bots))

    async def get_all_responses(self):
        """Returns a dict of {bot_name: response_text}"""
        results = {}
        # Fetch all concurrently to avoid serial timeouts
        tasks = [bot.get_last_response() for bot in self.bots]
        responses = await asyncio.gather(*tasks)
        
        for bot, response in zip(self.bots, responses):
            results[bot.name] = response
            
        return results

    async def close_all(self):
        await asyncio.gather(*(bot.close() for bot in self.bots))
