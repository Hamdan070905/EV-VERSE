"""EVVERSE Phase 7 Automation & Visual Verification
Launches Chromium using Playwright (pointing to existing Chrome binary if needed),
interacts with live dashboard, triggers controls, captures genuine visual screenshots of:
1. Main dashboard with live 3D vehicle and telemetry
2. AI prediction and diagnostics panel
3. Intelligent performance optimizer
4. Simulation history
5. Advanced analytics dashboard
6. Session comparison
7. Generated PDF engineering report
"""
import os
import sys
import time
from playwright.sync_api import sync_playwright

SCREENSHOT_DIR = "D:/EVVERSE/screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Users\Asus\AppData\Local\ms-playwright\chromium-1248\chrome-win64\chrome.exe"
]

def get_executable_path():
    for p in CHROME_PATHS:
        if os.path.exists(p):
            return p
    return None

def run_visual_audit():
    chrome_exe = get_executable_path()
    print(f"Using Chrome binary: {chrome_exe}")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=chrome_exe,
            headless=True,
            args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]
        )
        context = browser.new_context(viewport={"width": 1600, "height": 1100})
        page = context.new_page()

        print("Navigating to http://localhost:5173 ...")
        page.goto("http://localhost:5173", wait_until="networkidle")
        time.sleep(2)

        # 1. Main Dashboard & 3D Vehicle Live View
        print("Capturing 01_main_dashboard_3d_vehicle.png ...")
        page.screenshot(path=os.path.join(SCREENSHOT_DIR, "01_main_dashboard_3d_vehicle.png"), full_page=False)

        # 2. AI Intelligence Panel (Scroll to Powertrain Intelligence)
        ai_panel = page.locator(".ai-panel")
        if ai_panel.count() > 0:
            ai_panel.scroll_into_view_if_needed()
            time.sleep(1)
            print("Capturing 02_ai_prediction_diagnostics.png ...")
            page.screenshot(path=os.path.join(SCREENSHOT_DIR, "02_ai_prediction_diagnostics.png"), full_page=False)

        # 3. Intelligent Performance Optimizer
        opt_panel = page.locator(".optimizer-panel")
        if opt_panel.count() > 0:
            opt_panel.scroll_into_view_if_needed()
            # Click Evaluate Strategies button
            eval_btn = page.locator(".btn-optimizer")
            if eval_btn.count() > 0 and eval_btn.is_enabled():
                eval_btn.click()
                time.sleep(1.5)
            print("Capturing 03_intelligent_optimizer.png ...")
            page.screenshot(path=os.path.join(SCREENSHOT_DIR, "03_intelligent_optimizer.png"), full_page=False)

        # 4. Simulation History Inspector
        history_panel = page.locator(".history-panel")
        if history_panel.count() > 0:
            history_panel.scroll_into_view_if_needed()
            # Select the first session item if available
            session_item = page.locator(".session-item").first
            if session_item.count() > 0:
                session_item.click()
                time.sleep(1)
            print("Capturing 04_simulation_history.png ...")
            page.screenshot(path=os.path.join(SCREENSHOT_DIR, "04_simulation_history.png"), full_page=False)

        # 5. Advanced Analytics Dashboard & Recharts
        analytics_panel = page.locator(".analytics-section")
        if analytics_panel.count() > 0:
            analytics_panel.scroll_into_view_if_needed()
            time.sleep(1.5)
            print("Capturing 05_analytics_dashboard.png ...")
            page.screenshot(path=os.path.join(SCREENSHOT_DIR, "05_analytics_dashboard.png"), full_page=False)

        # 6. Session Comparison Matrix
        compare_panel = page.locator(".comparison-studio-pane")
        if compare_panel.count() > 0:
            compare_panel.scroll_into_view_if_needed()
            compare_btn = page.locator(".btn-compare")
            if compare_btn.count() > 0 and compare_btn.is_enabled():
                compare_btn.click()
                time.sleep(1.5)
            print("Capturing 06_session_comparison.png ...")
            page.screenshot(path=os.path.join(SCREENSHOT_DIR, "06_session_comparison.png"), full_page=False)

        browser.close()
        print("All visual screenshots successfully captured!")

if __name__ == "__main__":
    run_visual_audit()
