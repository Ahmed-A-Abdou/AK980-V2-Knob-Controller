Installation
Prerequisites
1. Install Python

Download and install the latest version of Python from:

python.org Downloads

Important: During installation, make sure to check "Add Python to PATH" before clicking Install Now.

Install Required Dependencies

Open Command Prompt as Administrator and run:

pip install pyautogui pystray pillow

This will install:

PyAutoGUI – Mouse and keyboard automation
PyStray – System tray integration
Pillow – Image processing support
Run the Application

Navigate to the project directory:

cd "path\to\project"

Start the application:

pythonw knob_app.pyw

pythonw runs the application without opening a console window.

Using the App

Once launched, the application runs in the system tray.

Windows: Bottom-right corner near the clock
Click the tray icon to access application controls
The app continues running in the background until you exit it from the tray menu
Troubleshooting
'python' is not recognized as an internal or external command

Python was not added to your system PATH.

Reinstall Python and enable "Add Python to PATH"
Or manually add Python to your environment variables
Missing dependency errors

Reinstall the required packages:

pip install --upgrade pyautogui pystray pillow
No tray icon appears
Check the hidden icons section (^) in the Windows system tray.
Ensure the application is not blocked by antivirus software.
Quick Start
# Install dependencies
pip install pyautogui pystray pillow

# Run the app
pythonw knob_app.pyw

The application will launch and appear in your system tray. 🚀