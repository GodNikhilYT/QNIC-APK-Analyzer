<div align="center">

<img src="assets/QNIC.png" alt="QNIC APK Analyzer logo" width="180">

# QNIC APK Analyzer

**Know what an Android app can do before you trust it.**

![Version](https://img.shields.io/badge/version-1.37.1-2f81f7)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11%2064--bit-0b2545)
![Python](https://img.shields.io/badge/python-3.13-3776ab)
![Analysis](https://img.shields.io/badge/analysis-static%20only-2ea043)

[**⬇ Download**](../../releases/latest) · [Features](#-features) · [How it works](#-how-it-works) · [Build](#-run-from-source)

</div>

---

## 📖 Overview

Fraudulent APK files often ask for access their stated purpose does not need. **QNIC APK Analyzer** reads APK files **without running them**, explains selected risky permissions, extracts links and creates a PDF report.


<img width="1366" height="768" alt="home" src="https://github.com/user-attachments/assets/c6d3bfb2-38b8-4c29-8b58-13004bb5dac8" />

## ✨ Features

| | Feature | Details |
|---|---|---|
| 📂 | Batch scan | Several APKs at once; identical files skipped by SHA-256 |
| 🔑 | Permissions | Selected risky permissions in plain words |
| 🌐 | Links | HTTP/HTTPS links and Telegram API detection |
| 📈 | Graphs | Trading-style score chart with a clickable watchlist |
| 📄 | PDF report | Analyst details, organisation logo and three colour themes |
| 🕘 | History | Past scans and saved reports, clearable any time |
| 🎨 | Interface | Themes, fonts, shortcuts, splash screen and live clock |

## ⚙ How it works

```mermaid
flowchart LR
    A[Select APK files] --> B[SHA-256]
    B --> C{Already scanned?}
    C -- Yes --> D[Skip]
    C -- No --> E[Static analysis]
    E --> F[Risk score]
    F --> G[Tables and graphs]
    G --> H[PDF report]
```

## 🎯 Risk scoring

| Indicator | Points |
|---|---|
| Accessibility service, Telegram API link | 4 |
| Read SMS, Receive SMS | 3 |
| Send SMS, Draw over apps, Install packages, Read call log | 2 |
| Read contacts, Call phone, Record audio | 1 |

**0–3** 🟢 LOW  **4–7** 🟡 MEDIUM  **8+** 🔴 HIGH

> These weights are project rules, not an industry standard.

## 🚀 Install

1. Download the setup file from [**Releases**](../../releases/latest).
2. Run it and follow the installer. Python is **not** required.
3. The installer is not code-signed, so Windows may show a warning.

## ⌨ Shortcuts

| Key | Action |
|---|---|
| `Ctrl+O` | Open APK |
| `Ctrl+S` | Download PDF |
| `Ctrl+1` to `Ctrl+6` | Switch tabs |
| `Ctrl+T` / `Ctrl+,` | Next theme / Settings |
| `Ctrl+L` | Clear results |
| `F1` / `Ctrl+Q` | About / Exit |

## 🛠 Run from source

```bat
py -3.13 -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
venv\Scripts\python app.py
```

To build the installer, install [Inno Setup](https://jrsoftware.org/isdl.php) and run `build_setup.bat`.

## 🗂 Project structure

```text
├── app.py            # Tkinter interface
├── analyzer.py       # Static analysis and scoring
├── report.py         # PDF report (ReportLab)
├── assets/           # Logo and icon
├── build_setup.bat   # One-click build
└── setup.iss         # Inno Setup script
```

**Built with:** Python · Tkinter · Androguard · ReportLab · Pillow · PyInstaller · Inno Setup

## ⚠ Limitations and responsible use

- Static analysis only: encrypted or obfuscated code can hide behaviour.
- A score is an **indication, not forensic proof**. LOW does not mean safe.
- Examine only files you are authorised to check.

## 👨‍💻 Developer

**Nikhil Choudhary**, MCA
[GitHub](https://github.com/GodNikhilYT) · [LinkedIn](https://linkedin.com/in/nikhil-choudhary-mca-student-java-developer)
## 📜 License
MIT License © 2026 Nikhil Choudhary
