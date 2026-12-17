"""
Launches the HxH Coding Trials GUI.

Run this from anywhere:
    python3 gui/main.py

Requires: pip install pywebview

For development: npm run dev (in gui/), then python3 gui/main.py
For production: npm run build (in gui/), then python3 gui/main.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import webview
from api import Api


def main():
    # Enable remote debugging for Playwright/CDP connection
    webview.settings['REMOTE_DEBUGGING_PORT'] = 9222

    gui_dir = os.path.dirname(os.path.abspath(__file__))

    # Check for built dist directory first (production), fallback to source (dev)
    dist_index = os.path.join(gui_dir, "dist", "index.html")
    src_index = os.path.join(gui_dir, "index.html")

    if os.path.exists(dist_index):
        index_path = dist_index
        print("Loading production build from dist/")
    else:
        index_path = src_index
        print("Loading development source from src/")
        print("Run 'npm run build' in gui/ for production build")

    api = Api()
    webview.create_window(
        "Hunter Exam -- Coding Trials",
        index_path,
        js_api=api,
        width=1100,
        height=720,
        min_size=(800, 560),
        background_color="#0b1220",
    )
    webview.start()


if __name__ == "__main__":
    main()