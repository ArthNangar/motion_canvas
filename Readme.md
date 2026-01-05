# MotionCanvas – Gesture-Controlled Drawing Using Computer Vision

Motion Canvas is a real-time computer vision application that allows users to draw in the air using hand gestures captured through a webcam. Built using **Python**, **OpenCV**, and **MediaPipe**, this project transforms hand movements into digital drawings with smooth strokes, gesture-based color selection, erasing, and multiple background modes.

---

## 🚀 Features

- **Gesture-Based Drawing**
  - Draw using your **index finger**
  - Smooth stroke rendering using motion smoothing to reduce jitter
- **Color Selection via Gestures**
  - Raise **index + middle finger** to select colors from the palette
-  **Eraser Mode**
   - Select the eraser from the palette to erase drawings naturally
-  **Background Modes**
    - Camera Mode
    - Whiteboard Mode
   - Darkboard Mode
-  **Hand Tracking**
   - Real-time hand landmark detection using MediaPipe Hands
-  **Clean User Interface**
   - On-screen indicators for drawing mode and background state

---

## 🕹️ Controls

- **Draw** — Index finger up  
- **Select Color** — Index + Middle finger up  
- **Clear Canvas** — Press `C`  
- **Change Background Mode** — Press `B`  
- **Toggle Fullscreen** — Press `F`  
- **Quit Application** — Press `Q`

---

## 🧑‍💻 Tech Stack

- **Python**
- **OpenCV** – webcam capture, drawing utilities, UI overlays
- **MediaPipe Hands** – real-time hand landmark detection
- **NumPy** – canvas and image manipulation
- **Collections (deque)** – stroke smoothing for stable drawing

---

## 🏗️ How It Works (High-Level)

1. The webcam captures live video frames.
2. MediaPipe detects hand landmarks in real time.
3. Finger positions determine the active mode:
   - Drawing mode
   - Color selection mode
4. Index fingertip coordinates are smoothed to reduce hand jitter.
5. Drawings are rendered onto a separate canvas layer.
6. The canvas is merged with the selected background mode.
7. The final output is displayed in a fullscreen OpenCV window.


---

## 📦 Installation & Setup

```bash

1️⃣ Clone the Repository
git clone https://github.com/ArthNangar/motion_canvas.git
cd motioncanvas

2️⃣ Create a Virtual Environment
python -m venv venv

Activate it:
Windows -- venv\Scripts\activate
Mac / Linux -- source venv/bin/activate

3️⃣ Install Dependencies
pip install -r requirements.txt

▶️ Run the Application
python  motioncanvas.py

```

## 📽️ Demo
- Demo video link here : https://drive.google.com/file/d/12UiJu6vCIlgDTqx8l0ccrJx0KF3AT0NP/view?usp=sharing




## 📜 License

This project is open-source and available for educational and portfolio use.

## Acknowledgements

MediaPipe Hands

OpenCV community