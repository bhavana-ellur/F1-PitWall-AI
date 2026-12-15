
import requests
import pandas as pd
import streamlit as st

BASE_URL = "https://api.openf1.org/v1"


def fetch_data(endpoint, params=None):
    """Retrieve data from OpenF1."""

    try:
        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            params=params,
            timeout=15
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        st.error(f"OpenF1 connection error: {error}")
        return []


# RACE SESSIONS
@st.cache_data(ttl=3600, show_spinner=False)
def get_race_sessions(year=2025):

    data = fetch_data(
        "sessions",
        {
            "year": year,
            "session_name": "Race"
        }
    )

    return pd.DataFrame(data)


# DRIVER INFORMATION
@st.cache_data(ttl=3600, show_spinner=False)
def get_drivers(session_key):

    data = fetch_data(
        "drivers",
        {"session_key": session_key}
    )

    return pd.DataFrame(data)


# LAP DATA
@st.cache_data(ttl=900, show_spinner=False)
def get_laps(session_key, driver_number=None):

    params = {"session_key": session_key}

    if driver_number is not None:
        params["driver_number"] = driver_number

    data = fetch_data("laps", params)

    return pd.DataFrame(data)


# DRIVER POSITIONS
@st.cache_data(ttl=900, show_spinner=False)
def get_positions(session_key):

    data = fetch_data(
        "position",
        {"session_key": session_key}
    )

    return pd.DataFrame(data)


# TYRE STINT DATA
@st.cache_data(ttl=900, show_spinner=False)
def get_stints(session_key, driver_number=None):

    params = {"session_key": session_key}

    if driver_number is not None:
        params["driver_number"] = driver_number

    data = fetch_data("stints", params)

    return pd.DataFrame(data)


# PIT STOP DATA
@st.cache_data(ttl=900, show_spinner=False)
def get_pit_stops(session_key):

    data = fetch_data(
        "pit",
        {"session_key": session_key}
    )

    return pd.DataFrame(data)




# TELEMETRY DATA
@st.cache_data(ttl=900, show_spinner=False)
def get_telemetry(session_key, driver_number, date_start=None, date_end=None):

    params = {
        "session_key": session_key,
        "driver_number": driver_number
    }

    if date_start:
        params["date>"] = date_start

    if date_end:
        params["date<"] = date_end

    data = fetch_data("car_data", params)

    return pd.DataFrame(data)

# GPS LOCATION DATA
@st.cache_data(ttl=900, show_spinner=False)
def get_location(session_key, driver_number, date_start=None, date_end=None):
    params = {
        "session_key": session_key,
        "driver_number": driver_number
    }

    if date_start:
        params["date>"] = date_start

    if date_end:
        params["date<"] = date_end

    data = fetch_data("location", params)
    return pd.DataFrame(data)
