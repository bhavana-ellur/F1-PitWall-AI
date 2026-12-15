#  F1 PitWall AI — Race Intelligence Platform

**Read the Race. Make the Call.**

F1 PitWall AI is an interactive Formula 1 race intelligence platform built with Python and Streamlit. It transforms historical race data into an engineering workspace for exploring driver performance, telemetry, tyre strategy and AI-assisted race analysis.

Live Demo: https://f1-pitwall-ai-udywdrxfqd78jo5az2syy.streamlit.app/

<img width="1875" height="887" alt="image" src="https://github.com/user-attachments/assets/fa9cfdf0-4cb5-4a5c-849b-414d417dfdb0" />



## Overview

The platform brings together historical Formula 1 data, interactive visualizations and AI-assisted analysis to help users explore race performance and understand strategic decisions.

## Features

### 1. Race Control
- Explore historical race sessions and driver positions.
- View driver timing information and performance.
- Analyze tyre stints and pit-stop data.
- Explore individual driver telemetry.

### 2. Driver Comparison
- Compare two drivers from the same race session.
- Visualize their circuit GPS traces.
- Compare speed, throttle and braking data.
- Explore lap-level performance differences.

### 3. Strategy Lab
- Configure race strategy scenarios.
- Explore tyre and pit-stop strategy decisions.
- Generate AI-assisted strategy analysis using Gemini.

### 4. AI Race Engineer
- Interact with an AI-powered race analysis assistant.
- Ask questions about racing scenarios and strategy.
- Get AI-generated explanations and insights.

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Frontend | Streamlit |
| Data Source | OpenF1 API |
| Visualization | Plotly |
| AI Integration | Google Gemini API |
| Data Processing | Pandas, NumPy |
| Development | VS Code, Git, GitHub |

## Project Structure

```text
F1-PitWall-AI/
│
├── app.py
├── f1_data.py
├── race_control.py
├── driver_comparison.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

**1. Clone the repository**

```bash
git clone https://github.com/bhavana-ellur/F1-PitWall-AI.git
cd F1-PitWall-AI
```

**2. Create a virtual environment**

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Configure the Gemini API key**

Create a `.env` file in the project directory if your local configuration uses environment variables:

```env
GEMINI_API_KEY=your_api_key_here
```

**5. Run the application**

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Data Source

This project uses the **OpenF1 API** to retrieve Formula 1 session, driver, lap, position and telemetry data.

Data availability depends on the selected session and API endpoints. The application focuses on historical race analysis and is not a live race-control feed.

## Future Enhancements

- More advanced race strategy simulations.
- Additional driver performance metrics.
- Expanded historical race analysis.
- Improved predictive analytics.

## Author

**Bhavana Ellur**

B.Tech Computer Science Engineering

GitHub: https://github.com/bhavana-ellur

