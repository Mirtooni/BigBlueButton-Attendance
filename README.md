# BigBlueButton Attendance Recorder

A Python script that automatically records student attendance in **BigBlueButton (BBB)** online classes. It polls the participant list every 60 seconds and saves a CSV file with each student's name, time of first/last appearance, and attendance percentage.

---

## Features

- Opens a Chrome browser so you can log in to your LMS manually — no credentials stored in the script
- Polls the participant list automatically every 60 seconds
- Saves the CSV after every poll — no data is lost if the script crashes
- Supports Persian (and any other language) names out of the box
- CSV includes a session summary header (date, start/end time, duration, total students)
- Shows attendance percentage per student

---

## Output CSV Example

```
Session Date,       2026-05-31
Session Start,      09:00:00
Session End,        10:30:00
Duration (minutes), 90
Total Students,     3

Name,         First Seen, Last Seen, Times Recorded, Attendance %
Ali Rezaei,   09:00,      10:28,     85,             94.4%
Sara Ahmadi,  09:00,      10:30,     90,             100.0%
Reza Karimi,  09:15,      10:00,     60,             66.7%
```

---

## Requirements

- Python 3.8 or higher
- Google Chrome browser installed
- Selenium 4.6 or higher (handles ChromeDriver automatically)

---

## Installation & Usage

### Step 1 — Install Python

If you don't have Python installed, download it from [python.org](https://www.python.org/downloads/).

Make sure to check **"Add Python to PATH"** during installation on Windows.

Verify installation:
```bash
python --version
```

---

### Step 2 — Download the script

**Option A — Clone with Git:**
```bash
git clone https://github.com/YOUR_USERNAME/bbb-attendance.git
cd bbb-attendance
```

**Option B — Download ZIP:**

Click the green **Code** button on this page → **Download ZIP** → extract it → open the folder.

---

### Step 3 — Install Selenium

```bash
pip install selenium
```

> **Note:** Selenium 4.6+ automatically downloads the correct ChromeDriver for your Chrome version. You do not need to download ChromeDriver manually.

---

### Step 4 — Run the script

```bash
python bbb_attendance.py
```

---

### Step 5 — Log in to your LMS

A Chrome window will open. In that window:

1. Go to your university LMS (Moodle, etc.)
2. Log in with your own credentials
3. Join your BigBlueButton class
4. Make sure the **Participants panel is open** on the left side of the BBB screen

---

### Step 6 — Start recording

Once you are inside the BBB class and can see the participant list, go back to the terminal and press **Enter**.

The script will start recording immediately and print a live update every 60 seconds:

```
[Poll #1 @ 09:00] 24 participant(s):
    - Ali Rezaei
    - Sara Ahmadi
    - ...
```

---

### Step 7 — Stop recording

When the class is over, type **`Q`** in the terminal and press **Enter**.

The script will:
1. Finish the current poll
2. Save the final CSV
3. Ask you to press Enter to close the browser

---

### Step 8 — Open the CSV

The file `attendance.csv` is saved in the **same folder as the script**.

Open it with **Microsoft Excel** or **Google Sheets**. Persian names and all Unicode characters display correctly.

---

## Configuration

You can change these two settings at the top of `bbb_attendance.py`:

```python
POLL_INTERVAL_SECONDS = 60      # How often to check the participant list
OUTPUT_CSV = "attendance.csv"   # Output file name
```

---

## Troubleshooting

**Chrome does not open:**
- Make sure Google Chrome is installed
- Upgrade Selenium: `pip install --upgrade selenium`
- If it still fails, the script will ask you to provide the path to `chromedriver.exe` manually. Download it from [googlechromelabs.github.io/chrome-for-testing](https://googlechromelabs.github.io/chrome-for-testing/) and match the version to your Chrome (check `chrome://version`).

**No names are detected:**
- Make sure the Participants panel on the left side of BBB is open and visible
- Do not minimize or hide the browser window

**Persian/Arabic names show as garbage in Excel:**
- The CSV is saved with `UTF-8 BOM` encoding which Excel reads correctly
- If you still see issues, open Excel → Data → From Text/CSV → select the file → choose UTF-8 encoding

---

## Privacy

This script does **not** store, transmit, or share any data. Everything stays on your own computer. Your LMS login credentials are entered by you manually in the browser and are never touched by the script.

---

## License

MIT License — free to use, modify, and share.
