# F1 PitWall AI 🏎️

**An AI-powered Formula 1 race intelligence and analytics platform.**

F1 PitWall AI is a multi-page web application designed to explore historical Formula 1 race data, compare driver performance, visualize telemetry, and generate AI-assisted race strategy insights.

## Features

### 1. Race Control
- Historical race and driver information.
- Driver performance and telemetry analysis.
- Pit-stop and tyre-stint information.

### 2. Driver Comparison
- Compare two drivers from the same Grand Prix.
- Lap-time comparison and time deltas.
- GPS-based circuit visualizations with animated car markers.
- Speed, throttle and brake telemetry comparisons.

### 3. Strategy Lab
- Explore race strategy scenarios.
- Generate AI-assisted strategy analysis using Google Gemini.

### 4. AI Race Engineer
- AI-assisted Formula 1 questions and race analysis.

## Technology Stack

- **Language:** Python
- **Frontend / Application:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Visualizations:** Plotly
- **Historical Race Data:** OpenF1 API
- **AI Integration:** Google Gemini API

## Run Locally

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd F1-PitWall-AI
```

### 2. Create and activate a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and add your Gemini API key using the variable name expected by the application.

Never commit `.env` or publish API credentials.

### 5. Launch the application

```bash
streamlit run app.py
```

## Data Disclaimer

This application uses historical Formula 1 data retrieved through the OpenF1 API. It should not be interpreted as an official live timing or team strategy system.

AI-generated strategy outputs are exploratory estimates and should not be treated as actual team instructions.

## Project Structure

```text
F1-PitWall-AI/
├── app.py
├── race_control.py
├── driver_comparison.py
├── f1_data.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Author

Developed as an independent Formula 1 data analytics and AI project.