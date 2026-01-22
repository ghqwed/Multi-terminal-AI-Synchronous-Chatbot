# 多端 AI 同步对话器

一个用于**同时向多个 AI 聊天站点发送同一条消息**并集中查看回复的桌面工具。基于 Tkinter + Playwright，支持中英文界面与自动保存。

## 功能特点
- 多 AI 同时发送：ChatGPT、Claude、Gemini、Kimi、Grok、豆包、通义千问、DeepSeek
- 自动分屏布局：按屏幕尺寸自动排列浏览器窗口
- 统一查看回复：集中显示所有 AI 的最新回复
- 自动保存：可选 45 秒延迟自动保存对话
- 中英文切换

## 运行环境
- Python 3.9+（建议 3.10/3.11）
- Playwright

## 安装与运行
```bash
pip install -r requirements.txt
playwright install
python main.py
```

## WSL/WSLg（可选）
如果在 WSLg 下中文输入法异常，可使用脚本：
```bash
bash run_wsl.sh
```

## 目录说明
- `main.py` 入口与启动流程
- `gui.py` Tkinter 界面
- `browser_manager.py` Playwright 管理与抓取逻辑
- `browser_data/` 浏览器持久化数据（含登录态）
- `conversations.txt` 保存的对话

## 免责声明
本工具通过自动化浏览器与第三方网站交互，请遵守各平台的使用条款与风控限制。
