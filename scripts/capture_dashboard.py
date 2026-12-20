from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

URL = "http://localhost:8508"

PAGES = {
    "Executive Overview": "01_overview.png",
    "Client Analytics": "02_clients.png",
    "Experiment Analysis": "03_experiment.png",
    "Financial Impact": "04_finance.png",
    "Risk & Sensitivity": "05_risk.png",
    "Investment Simulator": "06_simulator.png",
    "Methodology": "07_methodology.png",
}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    page = browser.new_page(
        viewport={"width": 1600, "height": 1100},
        device_scale_factor=2,
        locale="en-US",
        color_scheme="light",
    )

    page.goto(URL, wait_until="domcontentloaded")

    for name, filename in PAGES.items():
        sidebar = page.get_by_test_id("stSidebar")
        option = sidebar.get_by_text(name, exact=True)

        if not option.is_visible():
            expand = page.get_by_test_id(
                "stSidebarCollapsedControl"
            )
            if expand.is_visible():
                expand.click()

        option.wait_for(state="visible", timeout=30000)
        option.click()

        page.get_by_role(
            "heading", name=name, exact=True
        ).first.wait_for(timeout=30000)

        page.wait_for_timeout(2000)

        errors = page.get_by_test_id("stException")
        if errors.count():
            raise RuntimeError(f"Dashboard error: {name}")

        # AUTO FULL HEIGHT CAPTURE
        page.set_viewport_size({'width': 1600, 'height': 1100})
        page.wait_for_timeout(1200)
        height = page.evaluate('''() => {
            const block = document.querySelector('[data-testid="stMainBlockContainer"]');
            if (!block) throw new Error('Main container not found');
            return Math.ceil(block.getBoundingClientRect().bottom + 40);
        }''')
        page.set_viewport_size({'width': 1600, 'height': max(900, height)})
        page.wait_for_timeout(1200)
        page.screenshot(full_page=True,
            path=str(OUT / filename),
            animations="disabled",
        )

        print(f"PASS: {name} -> {filename}")

    browser.close()

print("\nALL DASHBOARD SCREENSHOTS: SUCCESS")
