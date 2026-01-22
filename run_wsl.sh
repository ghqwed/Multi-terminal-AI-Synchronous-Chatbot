#!/bin/bash

# WSL2 / WSLg Specific Optimizations for Tkinter & Chinese Input

# 1. Force X11 Input Method (often fixes inability to switch language)
# Try 'xim' first, as it often bridges better with WSLg's Xwayland
export GTK_IM_MODULE=xim
export XMODIFIERS=@im=xim

# Alternative: If you installed fcitx inside WSL, uncomment these:
# export GTK_IM_MODULE=fcitx
# export QT_IM_MODULE=fcitx
# export XMODIFIERS=@im=fcitx

# 2. Ensure UTF-8 Encoding
export LANG=zh_CN.UTF-8
export LC_ALL=zh_CN.UTF-8

# 3. Activation and Launch
source /home/ghqwed/miniconda3/bin/activate ai_sync_tool
python main.py
