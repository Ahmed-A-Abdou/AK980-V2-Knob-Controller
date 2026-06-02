# 🎛️ Universal Knob Re-mapper

Why should your keyboard knob only control volume? 🤔

**Universal Knob Re-mapper** lets you turn your keyboard's knob into whatever you want using Python. Rotate it, press it, and map it to custom actions, shortcuts, macros, scripts, or system controls.

✨ Control media  
🌞 Adjust brightness  
🖥️ Switch desktops  
🚀 Launch apps  
⚡ Automate workflows

Simple, flexible, and fun to customize.

> No vendor software. No firmware flashing. Just Python and endless possibilities.

# Installation

## 1. Install Python

Download and install the latest version of Python:

👉 https://www.python.org/downloads/

> **Important:** During installation, make sure to enable the **"Add python.exe to PATH"** option before clicking **Install Now**.

---

## 2. Install Required Dependencies

Open **Command Prompt** as **Administrator** and run:

```bash
pip install pyautogui pystray pillow
```

This will install all required packages:

- **PyAutoGUI** – Mouse and keyboard automation
- **PyStray** – System tray integration
- **Pillow** – Image processing support

---

## 3. Launch the Application

Download the Project:

1. Click the **Code** button on the GitHub repository page.
2. Select **Download ZIP**.
3. Extract the ZIP file to your preferred location.
4. Open a terminal in the extracted project folder.

Start the application:

```bash
pythonw knob_app.pyw
```

> `pythonw` runs the application without opening a console window.

---

## Running the App

After launching:

1. The application will start in the background.
2. A tray icon will appear in the **Windows System Tray** (bottom-right corner near the clock).
3. Click the tray icon to access the application's menu and controls.

---

## Troubleshooting

### Python is not recognized

If you see:

```text
'python' is not recognized as an internal or external command
```

Python was not added to your PATH.

**Fix:**
- Reinstall Python
- Check **"Add python.exe to PATH"** during installation
- Restart Command Prompt

### Missing Dependencies

If required packages are missing, reinstall them:

```bash
pip install --upgrade pyautogui pystray pillow
```

### Tray Icon Doesn't Appear

- Check the hidden icons menu (`^`) in the Windows taskbar.
- Verify the script is running in Task Manager.
- Run the application again from Command Prompt to check for errors.

---

## Requirements

- Windows 10 / Windows 11
- Python 3.9+
- Administrator privileges (recommended for installation)
