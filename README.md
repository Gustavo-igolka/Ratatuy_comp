# Ratatuy Desktop Pet

A small, silent desktop companion for Windows, built with Python, Tkinter and Pillow.

## Features

- Borderless, always-on-top transparent window
- Drag Ratatuy around the desktop
- Click to pet; right-click for the context menu
- Gentle floating animation
- Resize from the context menu or double-click
- Silent operation: no computer beeps or audio playback
- No microphone access, network requests or telemetry

## Requirements

- Windows 10 or 11
- Python 3.10+
- Pillow (installed by the launcher)

## Setup

1. Download or clone this repository.
3. Run `start.bat`.

Manual setup: `py -3 -m pip install -r requirements.txt`, then `py -3 ratatuy.py`.

## Controls

- Left-click: pet Ratatuy
- Hold left mouse button and drag: move
- Right-click: open menu
- Double-click: small size pulse
- Right-click menu: choose a size preset or adjust size in 10% steps
- Escape: exit

## Files

- `ratatuy.py` — application source
- `lv_0_20261215142343.png` — character image used by the application
- `requirements.txt` — Python dependencies
- `start.bat` — Windows launcher
