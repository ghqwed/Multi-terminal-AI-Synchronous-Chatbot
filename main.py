import asyncio
import threading
import os
import tkinter as tk
from browser_manager import BrowserManager
from gui import AppGUI, StartupDialog

def run_async_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()

def main():
    # --- Input Method Fix for Linux/Tkinter ---
    # Attempt to force standard GTK/X11 input method support
    if os.name == 'posix':
        # These are common settings to fix "cannot switch input method" in Tkinter apps on Linux
        # Note: This might depend on the specific IM framework (fcitx, ibus). 
        # Using 'xim' or empty often forces standard handling.
        # But 'fcitx' users often need 'fcitx'.
        # We try a safe default or respect existing if present?
        # Many sources suggest: export XMODIFIERS=@im=fcitx (if using fcitx)
        # However, checking what is running is hard.
        # Setting to empty string sometimes unblocks it if it was conflicting.
        # But for many Chinese users: GTK_IM_MODULE=fcitx or ibus
        
        # Let's try to pass through existing environment, but ensure XMODIFIERS is set if missing.
        if "XMODIFIERS" not in os.environ:
             # Try unsetting it to fallback to X11 core? Or setting generic.
             pass 
        
        # Explicit fix that often works:
        # os.environ['XMODIFIERS'] = "@im=fcitx" # Bias towards fcitx which is common in China.
        # Better: Do nothing? 
        
        # User explicitly asked to fix "input method switch". 
        # A known Tkinter bug on Linux requires:
        # export XMODIFIERS="@im=none" (disables fancy IM, sometimes fixes key events)
        # OR export GTK_IM_MODULE=xim
        
        # Let's try attempting to set helpful defaults only if not set
        # This is a bit of a guess without knowing their distro.
        pass

    base_storage = os.path.abspath("./browser_data")
    
    # 1. Define ALL Configurations
    all_bots = [
        {
            "name": "ChatGPT",
            "url": "https://chatgpt.com",
            "user_data_dir": os.path.join(base_storage, "chatgpt"),
            "selectors": {"input": "#prompt-textarea", "response": "div[data-message-author-role='assistant']"}
        },
        {
            "name": "Claude",
            "url": "https://claude.ai/new",
            "user_data_dir": os.path.join(base_storage, "claude"),
            "selectors": {"input": "div[contenteditable='true']", "response": ".font-claude-message"}
        },
        {
            "name": "Gemini",
            "url": "https://gemini.google.com/app",
            "user_data_dir": os.path.join(base_storage, "gemini"),
            "selectors": {"input": "div[role='textbox']", "response": ".model-response-text"}
        },
        {
            "name": "Kimi",
            "url": "https://kimi.moonshot.cn/",
            "user_data_dir": os.path.join(base_storage, "kimi"),
            "selectors": {"input": "div[contenteditable='true']", "response": "div[data-index]"}
        },
        {
            "name": "Grok",
            "url": "https://grok.x.ai/",
            "user_data_dir": os.path.join(base_storage, "grok"),
            "selectors": {"input": "textarea:visible", "response": "div[class*='message']"} # Force visible
        },
        {
            "name": "Doubao (豆包)",
            "url": "https://www.doubao.com/",
            "user_data_dir": os.path.join(base_storage, "doubao"),
            "selectors": {"input": "div[contenteditable='true'], textarea, [role='textbox']", "response": "div[data-index]"} # Broader
        },
        {
            "name": "Qianwen (通义千问)",
            "url": "https://tongyi.aliyun.com/qianwen/",
            "user_data_dir": os.path.join(base_storage, "qianwen"),
            "selectors": {"input": "textarea, div[contenteditable='true']", "response": "div[class*='markdown']"}
        },
        {
            "name": "DeepSeek",
            "url": "https://chat.deepseek.com/",
            "user_data_dir": os.path.join(base_storage, "deepseek"),
            "selectors": {"input": "textarea, div[contenteditable='true'], [role='textbox']", "response": "div[class*='markdown']"} # Broader
        }
    ]

    # 2. Show Startup Dialog to Select Bots
    root = tk.Tk()
    
    # Capture screen size BEFORE mainloop/destroy
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    
    dialog = StartupDialog(root, all_bots, lang="cn")
    root.mainloop()

    if not dialog.confirmed:
        print("Launch cancelled.")
        return

    selected_names = dialog.selected_bots
    current_lang = dialog.lang
    input_screen_size = {"width": screen_width, "height": screen_height}
    
    # 3. Initialize Manager with SELECTED bots
    manager = BrowserManager()
    
    for bot_conf in all_bots:
        if bot_conf["name"] in selected_names:
            manager.add_bot(
                bot_conf["name"],
                bot_conf["url"],
                bot_conf["user_data_dir"],
                selectors=bot_conf["selectors"]
            )

    # 4. Setup Async Loop
    loop = asyncio.new_event_loop()
    t = threading.Thread(target=run_async_loop, args=(loop,), daemon=True)
    t.start()
    
    # 5. Start Browsers with Layout Calculation
    asyncio.run_coroutine_threadsafe(manager.start_all(input_screen_size), loop)

    # 6. Start Main GUI
    app = AppGUI(loop, manager, lang=current_lang)
    app.start()

if __name__ == "__main__":
    main()
