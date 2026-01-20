# 🔍 Pixel-Sherlock

**AI-Powered Image Forensic Analyzer** — Detect image tampering and AI-generated content using advanced signal processing techniques.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![React](https://img.shields.io/badge/React-18+-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-5C3EE8?logo=opencv)

---

## 📸 Screenshot

![Pixel-Sherlock Home](screenshots/home.png)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| **Error Level Analysis (ELA)** | Detects JPEG compression inconsistencies to find tampered regions |
| **AI Detection** | Identifies AI-generated images using FFT spectrum and noise analysis |
| **Heatmap Visualization** | Visual overlay showing suspicious areas |
| **Modern UI** | iOS-style glassmorphism dark theme |
| **Real-time Analysis** | Fast processing with instant results |

---

## 🛠️ Tech Stack

- **Backend:** Python, FastAPI, OpenCV, NumPy, SciPy
- **Frontend:** React, Vite, Axios
- **Analysis:** FFT, ELA, Noise Pattern Analysis

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- pip

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Vinoth-46/pixel-sherlock.git
cd pixel-sherlock
```

2. **Setup Backend**
```bash
cd backend
pip install -r requirements.txt
python main.py
```

3. **Setup Frontend** (new terminal)
```bash
cd frontend
npm install
npm run dev
```

4. **Open Browser**
```
http://localhost:5173
```

---

## 📁 Project Structure

```
pixel-sherlock/
├── backend/
│   ├── forensics/
│   │   ├── __init__.py
│   │   ├── analyzer.py      # Main analysis orchestrator
│   │   ├── ela.py           # Error Level Analysis
│   │   └── ai_detection.py  # AI detection (FFT, noise)
│   ├── main.py              # FastAPI server
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   └── index.css        # iOS glassmorphism styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

---

## 🔬 How It Works

### Tampering Detection (ELA)
1. Recompresses image at 90% JPEG quality
2. Calculates pixel difference between original and recompressed
3. Tampered regions show higher error levels (brighter in heatmap)

### AI Detection
1. **FFT Analysis** — Transforms image to frequency domain
2. **Spectral Entropy** — AI images have lower entropy
3. **Noise Patterns** — Synthetic images have uniform noise
4. **Color Saturation** — AI art tends to be oversaturated
5. **Gradient Analysis** — AI creates unnaturally smooth gradients

---

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/analyze` | POST | Full analysis with images |
| `/quick-scan` | POST | Scores only (faster) |
| `/health` | GET | Server status |

---

## 🎯 Use Cases

- Detect Photoshop edits
- Identify AI-generated art (Midjourney, DALL-E, Stable Diffusion)
- Verify image authenticity
- Digital forensics & fact-checking

---

## ⚠️ Limitations

- Heuristic-based detection (not 100% accurate)
- Works best on JPEG images
- Solid color images may trigger false positives
- Very small images have reduced accuracy

---

## 📄 License

MIT License — Feel free to use for educational and personal projects.

---

## 👨‍💻 Author

**Vinoth** — [GitHub](https://github.com/Vinoth-46)

---

*Made with ❤️ for digital forensics*
