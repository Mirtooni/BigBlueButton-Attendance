"""
BigBlueButton Attendance Recorder
==================================
How to use:
1. Run:  pip install selenium
2. Run:  python bbb_attendance.py
3. A Chrome window opens — log in to your LMS and join the BBB class manually.
4. Once INSIDE the class, press ENTER in the terminal.
5. Script polls participants every 60 seconds.
6. Press Ctrl+C to stop → attendance.csv is saved.

Requirements:
    pip install selenium
    (Selenium 4.6+ handles ChromeDriver automatically)
"""

import time
import csv
import os
import sys
from datetime import datetime

def check_selenium():
    try:
        import selenium
        parts = selenium.__version__.split(".")
        major, minor = int(parts[0]), int(parts[1])
        if major < 4 or (major == 4 and minor < 6):
            print(f"Your Selenium version is {selenium.__version__}. Please upgrade:")
            print("  pip install --upgrade selenium")
            sys.exit(1)
        print(f"Selenium {selenium.__version__} OK.")
    except ImportError:
        print("Selenium is not installed. Run:  pip install selenium")
        sys.exit(1)

check_selenium()

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ── CONFIG ────────────────────────────────────────
POLL_INTERVAL_SECONDS = 60
OUTPUT_CSV = "attendance.csv"
# ─────────────────────────────────────────────────


def launch_browser():
    options = Options()
    options.add_argument("--start-maximized")
    # Persistent profile so LMS login is remembered between runs
    profile_dir = os.path.join(os.getcwd(), "chrome_session")
    options.add_argument(f"--user-data-dir={profile_dir}")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # Attempt 1: Selenium 4.6+ resolves ChromeDriver automatically (no path needed)
    try:
        print("Locating ChromeDriver via Selenium built-in manager...")
        service = Service()
        driver = webdriver.Chrome(service=service, options=options)
        print("Browser launched successfully.\n")
        return driver
    except Exception as e1:
        print(f"  Built-in manager error: {e1}")

    # Attempt 2: webdriver-manager fallback
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        print("Trying webdriver-manager fallback...")
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        print("Browser launched via webdriver-manager.\n")
        return driver
    except Exception as e2:
        print(f"  webdriver-manager error: {e2}")

    # Attempt 3: Ask user for chromedriver.exe path
    print("\nCould not locate ChromeDriver automatically.")
    print("Download the version matching your Chrome from:")
    print("  https://googlechromelabs.github.io/chrome-for-testing/")
    path = input("Enter the full path to chromedriver.exe: ").strip().strip('"')
    service = Service(executable_path=path)
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def get_participants(driver):
    """Extract participant names from the BBB user list panel."""
    names = set()

    # Primary: JS scan of the BBB user list DOM
    try:
        result = driver.execute_script("""
            const container = document.querySelector('[data-test="userListContent"]');
            if (!container) return [];
            const seen = new Set();
            const names = [];
            const items = container.querySelectorAll('[role="listitem"]');
            items.forEach(item => {
                const candidates = item.querySelectorAll(
                    'span[role="button"], span[id^="tippy"], .sc-lmEHzG span, .sc-dJKxXL'
                );
                for (const el of candidates) {
                    const t = el.innerText.trim().replace(/\\s*\\(شما\\)\\s*/g, '').trim();
                    if (t && t.length > 1 && !seen.has(t)) {
                        seen.add(t);
                        names.push(t);
                        break;
                    }
                }
            });
            if (names.length === 0) {
                // Avatar initials fallback
                const avatars = container.querySelectorAll('[data-test-avatar="userAvatar"]');
                avatars.forEach(a => {
                    const t = a.innerText.trim();
                    if (t && !seen.has(t)) { seen.add(t); names.push('[?] ' + t); }
                });
            }
            return names;
        """)
        if result:
            names.update(result)
    except Exception as e:
        print(f"  [JS error]: {e}")

    # Selenium fallback
    if not names:
        try:
            els = driver.find_elements(By.CSS_SELECTOR,
                '[data-test="userListContent"] [role="listitem"] span[role="button"]')
            for el in els:
                t = el.text.strip().replace("(شما)", "").strip()
                if t and len(t) > 1:
                    names.add(t)
        except Exception:
            pass

    return names


def save_csv(records, filename, session_start, total_polls):
    if not records:
        print("No records collected.")
        return

    session_end    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    session_date   = datetime.now().strftime("%Y-%m-%d")
    duration_mins  = total_polls * POLL_INTERVAL_SECONDS // 60
    total_students = len(records)

    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)

        # Session summary header
        writer.writerow(["Session Date",       session_date])
        writer.writerow(["Session Start",      session_start])
        writer.writerow(["Session End",        session_end])
        writer.writerow(["Duration (minutes)", duration_mins])
        writer.writerow(["Total Students",     total_students])
        writer.writerow([])

        # Attendance table
        writer.writerow(["Name", "First Seen", "Last Seen", "Times Recorded", "Attendance %"])
        for name, data in sorted(records.items()):
            pct = round(data["count"] / total_polls * 100, 1) if total_polls > 0 else 0
            writer.writerow([name, data["first_seen"], data["last_seen"], data["count"], f"{pct}%"])

    print(f"\nAttendance saved to: {os.path.abspath(filename)}")


def main():
    print("=" * 55)
    print("  BigBlueButton Attendance Recorder")
    print("=" * 55)
    print()

    driver = launch_browser()

    print("Log in to your LMS and JOIN the BBB class in the browser.")
    print("Make sure the PARTICIPANTS PANEL is open on the left side.")
    print()
    input("Once inside the class and you can see the participant list, press ENTER > ")
    print()
    print(f"Recording every {POLL_INTERVAL_SECONDS}s. Press Ctrl+C to stop.\n")

    attendance = {}
    poll = 0
    stop_flag = {"stop": False}
    session_start = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Background thread: type Q and Enter to stop
    import threading
    def wait_for_quit():
        print("  [Type  Q  then Enter at any time to stop recording]\n")
        while not stop_flag["stop"]:
            try:
                user_input = input()
                if user_input.strip().lower() == "q":
                    stop_flag["stop"] = True
                    print("\nStop requested — finishing current poll...\n")
                    break
            except Exception:
                break
    quit_thread = threading.Thread(target=wait_for_quit, daemon=True)
    quit_thread.start()

    while not stop_flag["stop"]:
        poll += 1
        now = datetime.now().strftime("%H:%M")
        participants = get_participants(driver)

        if participants:
            print(f"[Poll #{poll} @ {now}] {len(participants)} participant(s):")
            for name in sorted(participants):
                print(f"    - {name}")
                if name not in attendance:
                    attendance[name] = {"first_seen": now, "last_seen": now, "count": 1}
                else:
                    attendance[name]["last_seen"] = now
                    attendance[name]["count"] += 1
        else:
            print(f"[Poll #{poll} @ {now}] No names found. Is the participants panel open?")

        print()

        # Save after every poll so data is never lost on crash
        save_csv(attendance, OUTPUT_CSV, session_start, poll)

        # Wait in 1-second ticks so quit flag is checked frequently
        for _ in range(POLL_INTERVAL_SECONDS):
            if stop_flag["stop"]:
                break
            time.sleep(1)

    save_csv(attendance, OUTPUT_CSV, session_start, poll)
    input("\nPress ENTER to close the browser and exit.")
    driver.quit()


if __name__ == "__main__":
    main()
