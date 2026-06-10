# Smart Gesture Interaction Engine 🖐️💻

A real-time, low-latency Human-Computer Interaction (HCI) application built with Python. The system leverages Edge AI and computer vision to transform standard webcam streams into touchless software control layers. By processing real-time hand kinematics, the application introduces custom digital lens zoom functionalities to static camera feeds and simultaneously updates dual-layer system audio configurations.

---

## 🚀 The Motivation
Standard laptop webcams are fundamentally restricted by static hardware profiles, capturing fixed fields of view with no native digital zoom capabilities. To change framing, users are forced to physically shift their devices. 

Furthermore, standard virtual environments create software routing conflicts where master audio changes do not scale dynamically across independent media session pipelines (such as screen recorders). This project acts as a software-driven bridge layer, overcoming these physical hardware limitations directly on the edge.

---

## 🛠️ Features & Gesture Mechanics

The interface horizontally bisects the live webcam feed into two functional zones mapped by the user's hand midpoint vector:

* **LEFT HALF: Volume Control Zone** Tracks your hand coordinates on the left side of the screen. Pinching or widening your thumb and index finger scales the system volume seamlessly between $0\%$ and $100\%$.
* **RIGHT HALF: Lens Zoom Engine** Tracks your hand on the right side of the screen. Pinching your fingers adjusts a dynamic cropping factor ($1.0\text{x}$ to $4.5\text{x}$). It isolates a target Region of Interest (ROI) around your hand and upscales it cleanly, providing real-time software digital zoom.

---

## 📐 Mathematical Foundation: Euclid's Distance
The core tracking engine relies directly on coordinate geometry to translate human movement into digital input values. Using the 2D pixel coordinate inputs for the Thumb Tip $(x_1, y_1)$ and Index Finger Tip $(x_2, y_2)$ extracted by the AI model, the system continuously evaluates spatial distance using **Euclid's Distance Formula**:

$$d = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$$

This calculation is processed locally on each frame via Python's `math.hypot()` utility, establishing the primary data stream for volume levels and camera magnification.

---

## 💻 Tech Stack
* **Language:** Python
* **Edge AI Inference:** MediaPipe (TensorFlow Lite CPU Delegates)
* **Computer Vision Engine:** OpenCV (`cv2`)
* **Mathematical Compute Engine:** NumPy & Math
* **OS Core Audio Bridges:** PyCaw & Comtypes

---

## 🏁 Step-by-Step Installation & Setup Guide

Follow these sequential terminal commands to initialize and run the system within a clean virtual environment sandbox.

### 1. Clone or Open the Project Folder
Open your terminal or PowerShell window and navigate into the project root directory:
```powershell
cd C:\Users\Asus\OneDrive\Documents\GestureControlSystem

###2. Create an Isolated Virtual Environment
Generate a clean, local .venv environment block to isolate dependencies:

python -m venv .venv


###3. Activate the Environment Sandbox
Wake up the isolated virtual environment runner:

.venv\Scripts\Activate.ps1

(Your terminal line will now display a (.venv) prefix, confirming activation is complete.)


###4. Install Project Requirements
Upgrade your package installer and run the dependency installation:

pip install pip --upgrade
pip install opencv-python mediapipe numpy pycaw comtypes


###🎮 Execution Sequence
To launch the system from a fresh, clean terminal, execute the following launch script:

python app.py




