import tkinter as tk
from tkinter import scrolledtext, messagebox
import asyncio
from browser_manager import BrowserManager

# --- Internationalization ---
TRANSLATIONS = {
    "en": {
        "title": "Multi-AI Sync Tool",
        "send": "Send",
        "auto_save": "Auto-save responses (45s delay)",
        "save_now": "Save Now",
        "save_success": "Responses saved to conversations.txt",
        "saving": "Saving responses...",
        "launch_title": "Launch Configuration",
        "select_ais": "Select AIs to Launch:",
        "launch_btn": "Launch",
        "select_all": "Select All",
        "lang_switch": "切换到中文",
        "you": "You"
    },
    "cn": {
        "title": "多端AI同步工具",
        "send": "发送",
        "auto_save": "自动保存回复 (延迟45秒)",
        "save_now": "立即保存",
        "save_success": "回复已保存至 conversations.txt",
        "saving": "正在保存回复...",
        "launch_title": "启动配置",
        "select_ais": "选择要启动的 AI:",
        "launch_btn": "启动",
        "select_all": "全选",
        "lang_switch": "Switch to English",
        "you": "你"
    }
}

class StartupDialog:
    def __init__(self, root, bot_configs, lang="cn"):
        self.root = root
        self.root.title("Multi-AI Sync - Launch")
        self.root.geometry("400x400")
        self.bot_configs = bot_configs
        self.lang = lang
        
        self.selected_bots = []
        self.vars = []
        self.confirmed = False

        self.setup_ui()

    def t(self, key):
        return TRANSLATIONS[self.lang].get(key, key)

    def toggle_lang(self):
        self.lang = "en" if self.lang == "cn" else "cn"
        # Re-render UI
        for widget in self.root.winfo_children():
            widget.destroy()
        self.setup_ui()

    def setup_ui(self):
        self.root.title(self.t("launch_title"))
        
        tk.Button(self.root, text=self.t("lang_switch"), command=self.toggle_lang).pack(pady=5)
        
        # Remove strict Arial font which might cause CJK issues on some Linux systems
        tk.Label(self.root, text=self.t("select_ais"), font=("size", 12, "bold")).pack(pady=10)
        
        self.vars = []
        for config in self.bot_configs:
            var = tk.BooleanVar(value=True)
            self.vars.append((config["name"], var))
            # Ensure checkbuttons use a font that likely supports CJK
            tk.Checkbutton(self.root, text=config["name"], variable=var, font=("size", 10)).pack(anchor="w", padx=50)

        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text=self.t("launch_btn"), command=self.on_launch, bg="#4CAF50", fg="white", width=15).pack()

    def on_launch(self):
        self.selected_bots = [name for name, var in self.vars if var.get()]
        if not self.selected_bots:
            messagebox.showwarning("Warning", "Please select at least one AI.")
            return
        self.confirmed = True
        self.root.destroy()

class AppGUI:
    def __init__(self, loop, browser_manager: BrowserManager, lang="cn"):
        self.loop = loop
        self.browser_manager = browser_manager
        self.lang = lang
        
        self.root = tk.Tk()
        self.root.geometry("600x450")
        self.update_title()
        
        # Try to use a font that supports Chinese
        # Linux standard: "WenQuanYi Micro Hei", "Droid Sans Fallback", etc.
        # We'll use a generic safe list or just let Tk try its best, but specifying one might help.
        self.default_font = ("WenQuanYi Micro Hei", 10) 
        # Note: If this font doesn't exist, Tk usually falls back. 
        # To be cleaner, we can just not force it unless user complains specifically about square boxes.
        # User said "garbled" (乱码), which usually means encoding (latin-1 vs utf-8) or missing font.
        # Python source is UTF-8. 
        # Let's ensure the listbox in StartupDialog also gets a font.
        
        # Grid layout
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        # Header with Language Switch
        header_frame = tk.Frame(self.root)
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        self.lang_btn = tk.Button(header_frame, text=self.t("lang_switch"), command=self.toggle_lang)
        self.lang_btn.pack(side=tk.RIGHT)

        # Input Area (Shifted down slightly)
        input_frame = tk.Frame(self.root)
        input_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        
        self.input_text = tk.Text(input_frame, height=3)
        self.input_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.input_text.bind("<Return>", self.on_enter)
        
        self.send_btn = tk.Button(input_frame, text=self.t("send"), command=self.on_send)
        self.send_btn.pack(side=tk.RIGHT, padx=5)

        # Control / Options Frame
        ctrl_frame = tk.Frame(self.root)
        ctrl_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=5)
        
        self.auto_save_var = tk.BooleanVar(value=True)
        self.auto_save_chk = tk.Checkbutton(ctrl_frame, text=self.t("auto_save"), variable=self.auto_save_var)
        self.auto_save_chk.pack(side=tk.LEFT)
        
        self.save_btn = tk.Button(ctrl_frame, text=self.t("save_now"), command=self.save_responses_sync)
        self.save_btn.pack(side=tk.RIGHT)

        # Status/Log Area
        self.log_area = scrolledtext.ScrolledText(self.root, state='disabled')
        self.log_area.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def t(self, key):
        return TRANSLATIONS[self.lang].get(key, key)

    def update_title(self):
        self.root.title(self.t("title"))

    def toggle_lang(self):
        self.lang = "en" if self.lang == "cn" else "cn"
        self.refresh_ui()

    def refresh_ui(self):
        self.update_title()
        self.lang_btn.config(text=self.t("lang_switch"))
        self.send_btn.config(text=self.t("send"))
        self.auto_save_chk.config(text=self.t("auto_save"))
        self.save_btn.config(text=self.t("save_now"))
        self.log("Language switched / 语言已切换")

    def log(self, message):
        self.log_area.config(state='normal')
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def on_send(self):
        text = self.input_text.get("1.0", tk.END).strip()
        if not text:
            return
        
        self.input_text.delete("1.0", tk.END)
        
        # Start the monitoring process
        asyncio.run_coroutine_threadsafe(
            self.monitor_responses(text), 
            self.loop
        )
        
        if self.auto_save_var.get():
            # Schedule save after monitoring likely finishes (e.g. 60s) or keep existing 45s
            # For now, let's keep it simple: just trigger the existing save logic after 45s
            self.root.after(45000, self.save_responses_sync)

    async def monitor_responses(self, user_msg: str):
        # 1. Send Message
        await self.browser_manager.broadcast(user_msg)
        
        # 2. Poll for updates
        # Poll every 5 seconds for 60 seconds (12 times)
        for i in range(12):
            responses = await self.browser_manager.get_all_responses()
            self.update_display_safe(user_msg, responses)
            await asyncio.sleep(5)
            
        # Final check
        responses = await self.browser_manager.get_all_responses()
        self.update_display_safe(user_msg, responses)

    def update_display_safe(self, user_msg, responses):
        self.root.after(0, lambda: self._update_display_impl(user_msg, responses))

    def _update_display_impl(self, user_msg, responses):
        self.log_area.config(state='normal')
        self.log_area.delete("1.0", tk.END)
        
        # Header
        self.log_area.insert(tk.END, f"{self.t('you')}: {user_msg}\n")
        self.log_area.insert(tk.END, "="*40 + "\n\n")
        
        # Responses in fixed order
        # We want to display all bots.
        # Assuming browser_manager.bots has the order or we sort by name.
        # browser_manager.bots is a list of AIBot objects.
        # We can simulate the order by iterating over the responses dict keys if we want, 
        # or better, access bots from manager if possible. 
        # But responses is just a dict. Keys are names. 
        # Let's sort alphabetically or just iterate.
        
        for name in sorted(responses.keys()):
            resp_text = responses[name]
            
            # Simple status indicator
            status_icon = "✓" if (resp_text and "Waiting" not in resp_text and "No response" not in resp_text) else "..."
            
            self.log_area.insert(tk.END, f"[{name}] {status_icon}\n")
            if resp_text:
                self.log_area.insert(tk.END, f"{resp_text}\n")
            else:
                 self.log_area.insert(tk.END, "(Waiting...)\n")
            self.log_area.insert(tk.END, "-"*20 + "\n")
            
        self.log_area.see(tk.END)
        self.log_area.config(state='disabled')

    def save_responses_sync(self):
        asyncio.run_coroutine_threadsafe(self.save_responses(), self.loop)

    async def save_responses(self):
        # self.log is not thread safe, but let's assume it's "safe enough" or fix it later if needed 
        # as we are replacing the display logic mainly.
        # Ideally we should use the same update_display_safe mechanism, but save_responses appends to file.
        # For GUI feedback during save:
        self.update_log_safe(self.t("saving"))
        try:
            responses = await self.browser_manager.get_all_responses()
            
            with open("conversations.txt", "a", encoding="utf-8") as f:
                f.write("\n" + "="*50 + "\n")
                from datetime import datetime
                f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                
                for name, response in responses.items():
                    content = f"[{name}]:\n{response}\n" + "-"*20 + "\n"
                    f.write(content)
            
            self.update_log_safe(self.t("save_success"))
        except Exception as e:
            self.update_log_safe(f"Error saving: {e}")

    def update_log_safe(self, message):
         self.root.after(0, lambda: self.log(message))

    def on_enter(self, event):
        if event.keysym == "Return" and not event.state & 0x0001:
            self.on_send()
            return "break"

    def on_close(self):
        asyncio.run_coroutine_threadsafe(
            self.browser_manager.close_all(),
            self.loop
        )
        self.root.destroy()
        self.loop.call_soon_threadsafe(self.loop.stop)

    def start(self):
        self.root.mainloop()
