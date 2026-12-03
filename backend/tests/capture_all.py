import os
import sys
import time
from playwright.sync_api import sync_playwright

chrome_exe = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
out_dir = r"D:\EVVERSE\screenshots"

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=chrome_exe, headless=True)
    page = browser.new_page(viewport={"width": 1600, "height": 1100})
    page.goto("http://localhost:5173", wait_until="networkidle")
    time.sleep(2)

    # 1. Main Dashboard
    page.screenshot(path=os.path.join(out_dir, "01_main_dashboard_3d_vehicle.png"))
    print("Saved 01")

    # 2. AI Intelligence Panel
    page.evaluate("() => { const el = document.querySelector('.ai-intelligence-section') || document.querySelector('.bottom-grid') || document.querySelector('.controls-panel'); if (el) el.scrollIntoView(); }")
    time.sleep(1)
    page.screenshot(path=os.path.join(out_dir, "02_ai_prediction_diagnostics.png"))
    print("Saved 02")

    # 3. Intelligent Performance Optimizer
    page.evaluate("() => { const el = document.querySelector('.optimizer-panel-wrapper') || document.querySelector('.optimizer-status-card') || document.querySelector('.history-inspector-panel'); if (el) el.scrollIntoView(); }")
    time.sleep(1)
    page.screenshot(path=os.path.join(out_dir, "03_intelligent_optimizer.png"))
    print("Saved 03")

    # 4. Simulation History Inspector
    page.evaluate("() => { const el = document.querySelector('.history-section') || document.querySelector('.history-panel'); if (el) el.scrollIntoView(); }")
    time.sleep(1)
    page.screenshot(path=os.path.join(out_dir, "04_simulation_history.png"))
    print("Saved 04")

    # 5. Advanced Analytics Studio
    page.evaluate("() => { const el = document.querySelector('.analytics-section'); if (el) el.scrollIntoView(); }")
    time.sleep(1.5)
    page.screenshot(path=os.path.join(out_dir, "05_analytics_dashboard.png"))
    print("Saved 05")

    # 6. Session Comparison
    page.evaluate("() => { const el = document.querySelector('.comparison-studio-pane'); if (el) el.scrollIntoView(); }")
    time.sleep(1.5)
    page.screenshot(path=os.path.join(out_dir, "06_session_comparison.png"))
    print("Saved 06")

    browser.close()
    print("All captures completed successfully!")
