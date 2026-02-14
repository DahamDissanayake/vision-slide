# VisionSlide v2.0 🖐️📽️

**Control your presentations with simple hand gestures using just your webcam.**

VisionSlide is a lightweight, Python-based tool that turns your hand movements into keyboard commands (`Up` and `Down` arrow keys). It's perfect for presenters who want to move freely without holding a physical clicker.

## ✨ Use Case

- **Presentations**: Navigate through PowerPoint, Google Slides, or PDF slides.
- **Reading**: Scroll through documents or web pages hands-free.
- **Accessibility**: Alternative control method for basic scrolling.

## 🚀 Quick Start

### 1. Installation (Windows)

Run this single command in your terminal (Command Prompt or PowerShell) to create a virtual environment and install the required libraries:

```cmd
python -m venv visionslide_pure_env && visionslide_pure_env\Scripts\activate && pip install opencv-python pyautogui
```

### 2. How to Run

Once installed, activate the environment and run the script:

```cmd
visionslide_pure_env\Scripts\activate
python VisionSlide.py
```

## 🎮 How to Use

1. **Launch the Application**: A window will open showing your webcam feed.
2. **Position Your Hand**: Ensure your hand is visible and well-lit. The system tracks skin-colored moving objects.
3. **Perform Gestures**:
   - **Scroll UP (Previous Slide)**: Move your hand quickly **UPWARDS**.
   - **Scroll DOWN (Next Slide)**: Move your hand quickly **DOWNWARDS**.
4. **Visual Feedback**:
   - A green dot tracks your hand movement.
   - Text "SCROLL UP" or "SCROLL DOWN" appears on screen when a gesture is detected.
5. **Quit**: Press the **`q`** key on your keyboard to exit.

## ⚙️ Configuration

The script includes a hardcoded configuration at the top of `VisionSlide.py` that you can adjust if needed:

- `THRESHOLD`: Sensitivity of movement (Lower = more sensitive).
- `COOLDOWN`: Time to wait between gestures (prevents double-scrolling).
- `MIN_AREA`: Minimum size of the object to track (ignores small background noise).

## 🛠️ Requirements

- Python 3.x
- Webcam
- Windows (Recommended for `pyautogui` compatibility, though cross-platform with minor tweaks)

---

_Powered by OpenCV and PyAutoGUI._
