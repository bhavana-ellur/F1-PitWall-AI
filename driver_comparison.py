import requests
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from f1_data import (
    get_laps,
    get_telemetry,
    get_location,
    get_race_sessions,
    get_drivers,
)


@st.cache_data(ttl=3600, show_spinner=False)
def _get_driver_race_status(session_key, driver_number):
    """
    Look for an explicit DNS/retirement message for this driver.

    Missing lap data alone is NOT enough to classify a driver as DNS or DNF.
    """
    try:
        response = requests.get(
            "https://api.openf1.org/v1/race_control",
            params={
                "session_key": int(session_key),
                "driver_number": int(driver_number),
            },
            timeout=15,
        )
        response.raise_for_status()
        messages = response.json()

        for item in messages:
            message = str(item.get("message", "")).upper()

            if any(term in message for term in (
                "DID NOT START",
                "NOT STARTED",
                "DNS",
            )):
                return (
                    "DNS",
                    "A race-control message indicates that the driver did not start.",
                )

            if any(term in message for term in (
                "RETIRED",
                "OUT OF THE RACE",
                "WILL NOT RESTART",
                "WITHDRAWN",
            )):
                return (
                    "DNF",
                    "A race-control message indicates that the driver retired or withdrew.",
                )

        return (
            "UNKNOWN",
            "The available race-control messages do not confirm whether the driver started or finished.",
        )

    except (requests.RequestException, ValueError, TypeError):
        return (
            "UNKNOWN",
            "The driver's race status could not be verified from the available race-control records.",
        )


def _valid_laps(session_key, driver_number):
    laps = get_laps(session_key, driver_number)

    required = {"lap_number", "date_start", "lap_duration"}
    if laps.empty or not required.issubset(laps.columns):
        return pd.DataFrame()

    laps = laps.copy()
    laps["lap_number"] = pd.to_numeric(laps["lap_number"], errors="coerce")
    laps["lap_duration"] = pd.to_numeric(
        laps["lap_duration"], errors="coerce"
    )
    laps["date_start"] = pd.to_datetime(
        laps["date_start"], errors="coerce", utc=True
    )
    laps = laps.dropna(
        subset=["lap_number", "lap_duration", "date_start"]
    )
    laps = laps[
        (laps["lap_duration"] > 0)
        & (laps["lap_duration"] < 300)
    ]

    if "is_pit_out_lap" in laps.columns:
        laps = laps[laps["is_pit_out_lap"] != True]

    return laps.sort_values("lap_number").reset_index(drop=True)


def _lap_data(session_key, driver_number, lap_row):
    start = lap_row["date_start"]
    end = start + pd.Timedelta(
        seconds=float(lap_row["lap_duration"])
    )

    start_text = start.strftime("%Y-%m-%dT%H:%M:%S.%f")
    end_text = end.strftime("%Y-%m-%dT%H:%M:%S.%f")

    telemetry = get_telemetry(
        session_key, driver_number, start_text, end_text
    )
    location = get_location(
        session_key, driver_number, start_text, end_text
    )

    required_telemetry = {"date", "speed", "throttle", "brake"}
    if (
        telemetry.empty
        or not required_telemetry.issubset(telemetry.columns)
    ):
        return pd.DataFrame(), pd.DataFrame()

    data = telemetry.copy()
    data["date"] = pd.to_datetime(
        data["date"], errors="coerce", utc=True
    )

    for column in ("speed", "throttle", "brake"):
        data[column] = pd.to_numeric(
            data[column], errors="coerce"
        )

    data = data.dropna(
        subset=["date", "speed", "throttle", "brake"]
    ).sort_values("date")

    data = data[
        (data["date"] >= start)
        & (data["date"] <= end)
    ].drop_duplicates("date")

    if data.empty:
        return pd.DataFrame(), pd.DataFrame()

    data["elapsed"] = (
        data["date"] - start
    ).dt.total_seconds()
    data["throttle"] = data["throttle"].clip(0, 100)
    data["brake"] = data["brake"].clip(0, 100)

    gps = pd.DataFrame()
    required_gps = {"date", "x", "y"}

    if (
        not location.empty
        and required_gps.issubset(location.columns)
    ):
        gps = location.copy()
        gps["date"] = pd.to_datetime(
            gps["date"], errors="coerce", utc=True
        )
        gps["x"] = pd.to_numeric(gps["x"], errors="coerce")
        gps["y"] = pd.to_numeric(gps["y"], errors="coerce")
        gps = gps.dropna(
            subset=["date", "x", "y"]
        ).sort_values("date")
        gps = gps[
            (gps["date"] >= start)
            & (gps["date"] <= end)
        ].drop_duplicates("date")

        if len(gps) < 3:
            gps = pd.DataFrame()
        else:
            gps["elapsed"] = (
                gps["date"] - start
            ).dt.total_seconds()
            gps = gps.reset_index(drop=True)

    return data, gps


def _driver_card(driver, accent):
    with st.container(border=True):
        photo = driver.get("headshot_url")

        if isinstance(photo, str) and photo.startswith("http"):
            st.image(photo, width=150)
        else:
            st.caption("Driver portrait unavailable")

        st.markdown(
            f"### {driver.get('full_name', 'Unknown driver')}"
        )
        st.caption(
            f"{driver.get('team_name', 'Team unavailable')} "
            f"· #{int(driver['driver_number'])}"
        )
        st.markdown(
            f"<div style='height:3px;background:{accent};"
            "border-radius:4px'></div>",
            unsafe_allow_html=True,
        )


def _track_figure(gps, driver_name, accent):
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=gps["x"],
            y=gps["y"],
            mode="lines",
            line=dict(color=accent, width=3),
            name="GPS lap path",
            hoverinfo="skip",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=[gps["x"].iloc[0]],
            y=[gps["y"].iloc[0]],
            mode="text",
            text=["🏎️"],
            textfont=dict(size=18),
            name="Car position",
            hovertemplate=f"{driver_name}<extra></extra>",
        )
    )

    frames = []
    indexes = np.unique(
        np.linspace(
            0,
            len(gps) - 1,
            min(45, len(gps)),
        ).astype(int)
    )

    for frame_index, point_index in enumerate(indexes):
        frames.append(
            go.Frame(
                name=str(frame_index),
                data=[
                    go.Scatter(
                        x=[gps["x"].iloc[point_index]],
                        y=[gps["y"].iloc[point_index]],
                        mode="text",
                        text=["🏎️"],
                        textfont=dict(size=18),
                    )
                ],
                traces=[1],
            )
        )

    fig.frames = frames
    fig.update_layout(
        template="plotly_dark",
        height=330,
        paper_bgcolor="#11151b",
        plot_bgcolor="#11151b",
        margin=dict(l=8, r=8, t=28, b=8),
        showlegend=False,
        xaxis=dict(
            visible=False,
            scaleanchor="y",
            scaleratio=1,
        ),
        yaxis=dict(visible=False),
        updatemenus=[
            dict(
                type="buttons",
                showactive=False,
                x=0.02,
                y=1.08,
                buttons=[
                    dict(
                        label="▶ Play car",
                        method="animate",
                        args=[
                            None,
                            {
                                "frame": {
                                    "duration": 75,
                                    "redraw": True,
                                },
                                "fromcurrent": True,
                                "transition": {"duration": 0},
                            },
                        ],
                    ),
                    dict(
                        label="Ⅱ Pause",
                        method="animate",
                        args=[
                            [None],
                            {
                                "mode": "immediate",
                                "frame": {
                                    "duration": 0,
                                    "redraw": False,
                                },
                            },
                        ],
                    ),
                ],
            )
        ],
        sliders=[
            dict(
                active=0,
                y=-0.02,
                currentvalue=dict(prefix="Lap progress "),
                steps=[
                    dict(
                        method="animate",
                        args=[
                            [frame.name],
                            {
                                "mode": "immediate",
                                "frame": {
                                    "duration": 0,
                                    "redraw": True,
                                },
                                "transition": {"duration": 0},
                            },
                        ],
                        label="",
                    )
                    for frame in frames
                ],
            )
        ],
    )

    return fig


def _show_missing_lap_status(driver, driver_number, session_key):
    name = driver.get("full_name", "Selected driver")
    status, explanation = _get_driver_race_status(
        session_key, driver_number
    )

    if status == "DNS":
        st.warning(f"**{name} — DID NOT START (DNS)**\n\n{explanation}")
    elif status == "DNF":
        st.warning(f"**{name} — DID NOT FINISH (DNF)**\n\n{explanation}")
    else:
        st.info(
            f"**{name} — RACE STATUS UNCONFIRMED**\n\n"
            f"{explanation}\n\n"
            "No lap comparison will be shown for this driver because "
            "a valid lap record was not found."
        )


def render_driver_comparison(session_key, drivers, selected_session):
    st.markdown("---")
    st.markdown("## Driver comparison")
    st.caption(
        "Compare two drivers from the selected historical Grand Prix. "
        "Choose a lap for each driver; telemetry and GPS are retrieved "
        "for those lap windows."
    )

    if drivers.empty:
        st.warning("Driver information is unavailable for this session.")
        return

    ordered = drivers.sort_values(
        "full_name"
        if "full_name" in drivers.columns
        else "driver_number"
    )

    options = {
        (
            f"{row.get('full_name', 'Unknown')} · "
            f"{row.get('team_name', 'Unknown team')} · "
            f"#{int(row['driver_number'])}"
        ): int(row["driver_number"])
        for _, row in ordered.iterrows()
    }

    labels = list(options.keys())
    if len(labels) < 2:
        st.warning("At least two drivers are required for comparison.")
        return

    col_a, col_b = st.columns(2)

    with col_a:
        label_a = st.selectbox(
            "DRIVER A",
            labels,
            index=0,
            key=f"compare_driver_a_{session_key}",
        )

    with col_b:
        label_b = st.selectbox(
            "DRIVER B",
            labels,
            index=1,
            key=f"compare_driver_b_{session_key}",
        )

    if label_a == label_b:
        st.warning(
            "Select two different drivers to compare their performance."
        )
        return

    number_a = options[label_a]
    number_b = options[label_b]

    driver_a = drivers[
        pd.to_numeric(
            drivers["driver_number"], errors="coerce"
        ) == number_a
    ].iloc[0]

    driver_b = drivers[
        pd.to_numeric(
            drivers["driver_number"], errors="coerce"
        ) == number_b
    ].iloc[0]

    card_a, card_b = st.columns(2)
    with card_a:
        _driver_card(driver_a, "#ed3345")
    with card_b:
        _driver_card(driver_b, "#45aaf2")

    with st.spinner("Loading each driver's lap records..."):
        laps_a = _valid_laps(session_key, number_a)
        laps_b = _valid_laps(session_key, number_b)

    # Handle missing lap records only AFTER the drivers and lap data exist.
    if laps_a.empty or laps_b.empty:
        st.markdown("### Race participation")

        if laps_a.empty:
            _show_missing_lap_status(
                driver_a, number_a, session_key
            )

        if laps_b.empty:
            _show_missing_lap_status(
                driver_b, number_b, session_key
            )

        if not laps_a.empty:
            st.success(
                f"{driver_a.get('full_name', 'Driver A')}: "
                "lap records are available."
            )

        if not laps_b.empty:
            st.success(
                f"{driver_b.get('full_name', 'Driver B')}: "
                "lap records are available."
            )

        return

    lap_col_a, lap_col_b = st.columns(2)

    with lap_col_a:
        lap_a_num = st.selectbox(
            "DRIVER A LAP",
            laps_a["lap_number"].astype(int).tolist(),
            key=f"compare_lap_a_{session_key}_{number_a}",
        )

    with lap_col_b:
        lap_b_num = st.selectbox(
            "DRIVER B LAP",
            laps_b["lap_number"].astype(int).tolist(),
            key=f"compare_lap_b_{session_key}_{number_b}",
        )

    row_a = laps_a[
        laps_a["lap_number"].astype(int) == lap_a_num
    ].iloc[0]

    row_b = laps_b[
        laps_b["lap_number"].astype(int) == lap_b_num
    ].iloc[0]

    with st.spinner(
        "Retrieving matched lap telemetry and GPS traces..."
    ):
        data_a, gps_a = _lap_data(
            session_key, number_a, row_a
        )
        data_b, gps_b = _lap_data(
            session_key, number_b, row_b
        )

    st.markdown("### Circuit traces")
    map_a, map_b = st.columns(2)

    with map_a:
        st.markdown(
            f"**{driver_a.get('name_acronym', 'Driver A')} "
            f"· Lap {lap_a_num}**"
        )
        if not gps_a.empty:
            st.plotly_chart(
                _track_figure(
                    gps_a,
                    str(driver_a.get("full_name", "Driver A")),
                    "#ed3345",
                ),
                width="stretch",
                config={"displayModeBar": False},
                key=f"compare_track_a_{session_key}_{number_a}_{lap_a_num}",
            )
        else:
            st.info(
                "GPS circuit trace is unavailable for this selected lap."
            )

    with map_b:
        st.markdown(
            f"**{driver_b.get('name_acronym', 'Driver B')} "
            f"· Lap {lap_b_num}**"
        )
        if not gps_b.empty:
            st.plotly_chart(
                _track_figure(
                    gps_b,
                    str(driver_b.get("full_name", "Driver B")),
                    "#45aaf2",
                ),
                width="stretch",
                config={"displayModeBar": False},
                key=f"compare_track_b_{session_key}_{number_b}_{lap_b_num}",
            )
        else:
            st.info(
                "GPS circuit trace is unavailable for this selected lap."
            )

    st.markdown("### Lap performance")

    time_a = float(row_a["lap_duration"])
    time_b = float(row_b["lap_duration"])
    delta = time_a - time_b

    metric_a, metric_b, metric_delta = st.columns(3)
    metric_a.metric(
        f"{driver_a.get('name_acronym', 'A')} LAP TIME",
        f"{time_a:.3f} s",
    )
    metric_b.metric(
        f"{driver_b.get('name_acronym', 'B')} LAP TIME",
        f"{time_b:.3f} s",
    )
    metric_delta.metric(
        "LAP TIME DELTA (A − B)",
        f"{delta:+.3f} s",
        help=(
            "Positive means Driver B recorded the quicker selected lap."
        ),
    )

    if data_a.empty or data_b.empty:
        st.warning(
            "Telemetry could not be retrieved for one or both selected "
            "laps. The lap-time comparison above is still available."
        )
        return

    def normalized_trace(data):
        out = data[
            ["elapsed", "speed", "throttle", "brake"]
        ].copy()

        duration = max(
            float(out["elapsed"].max()), 0.001
        )
        out["lap_progress"] = (
            out["elapsed"] / duration * 100
        )
        out = (
            out.groupby(
                out["lap_progress"].round(1),
                as_index=False,
            )
            .mean(numeric_only=True)
        )
        return out

    norm_a = normalized_trace(data_a)
    norm_b = normalized_trace(data_b)

    colors = {
        "A": "#ed3345",
        "B": "#45aaf2",
    }

    for metric, title, unit in (
        ("speed", "Speed comparison", "km/h"),
        ("throttle", "Throttle comparison", "%"),
        ("brake", "Brake comparison", "%"),
    ):
        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=norm_a["lap_progress"],
                y=norm_a[metric],
                mode="lines",
                name=str(driver_a.get("name_acronym", "A")),
                line=dict(color=colors["A"], width=2.4),
            )
        )

        fig.add_trace(
            go.Scatter(
                x=norm_b["lap_progress"],
                y=norm_b[metric],
                mode="lines",
                name=str(driver_b.get("name_acronym", "B")),
                line=dict(color=colors["B"], width=2.4),
            )
        )

        fig.update_layout(
            template="plotly_dark",
            height=270,
            paper_bgcolor="#0b0d10",
            plot_bgcolor="#12161b",
            margin=dict(l=18, r=18, t=38, b=25),
            title=title,
            xaxis_title="Lap progress (%)",
            yaxis_title=unit,
            hovermode="x unified",
            legend=dict(
                orientation="h",
                y=1.15,
            ),
        )

        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False},
            key=f"compare_{metric}_{session_key}_{number_a}_{number_b}",
        )

    st.markdown("### Engineering summary")

    acronym_a = str(driver_a.get("name_acronym", "A"))
    acronym_b = str(driver_b.get("name_acronym", "B"))

    summary = pd.DataFrame(
        [
            {
                "Metric": "Top speed",
                acronym_a: f"{data_a['speed'].max():.1f} km/h",
                acronym_b: f"{data_b['speed'].max():.1f} km/h",
            },
            {
                "Metric": "Average speed",
                acronym_a: f"{data_a['speed'].mean():.1f} km/h",
                acronym_b: f"{data_b['speed'].mean():.1f} km/h",
            },
            {
                "Metric": "Average throttle",
                acronym_a: f"{data_a['throttle'].mean():.1f}%",
                acronym_b: f"{data_b['throttle'].mean():.1f}%",
            },
            {
                "Metric": "Average brake",
                acronym_a: f"{data_a['brake'].mean():.1f}%",
                acronym_b: f"{data_b['brake'].mean():.1f}%",
            },
        ]
    )

    st.dataframe(
        summary,
        hide_index=True,
        width="stretch",
    )

    st.caption(
        "Historical OpenF1 telemetry. Selected laps may differ in track "
        "conditions, traffic, tyre state and race context; these "
        "comparisons are descriptive, not controlled tests."
    )


def render_driver_comparison_workspace():
    """Standalone comparison station with session and driver selectors."""
    st.markdown(
        """
        <section class="workspace-hero">
          <div class="eyebrow">04 / Driver Performance</div>
          <h1>Driver Comparison<span style="color:#ed3345">.</span></h1>
          <p>Compare two drivers from the same historical Grand Prix using lap timing, GPS circuit traces, speed, throttle and brake telemetry.</p>
          <div class="hero-code">DRIVER A / DRIVER B · TELEMETRY</div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-kicker">Comparison session</div>'
        '<div class="section-heading">Choose the Grand Prix</div>'
        '<div class="section-note">Only the comparison tools are shown here. '
        'Individual driver telemetry remains inside Race Control.</div>',
        unsafe_allow_html=True,
    )

    season = st.selectbox(
        "SELECT SEASON",
        [2025, 2024, 2023],
        key="comparison_season",
    )

    sessions = get_race_sessions(season)

    if sessions.empty:
        st.warning(
            "No historical race sessions were returned for this season."
        )
        return

    required = {
        "session_key",
        "location",
        "country_name",
        "date_start",
    }

    if not required.issubset(sessions.columns):
        st.error(
            "The session response is missing fields required for comparison."
        )
        return

    sessions = sessions.copy()
    sessions["date_start"] = (
        sessions["date_start"].fillna("").astype(str)
    )
    sessions["location"] = (
        sessions["location"].fillna("Unknown").astype(str)
    )
    sessions["country_name"] = (
        sessions["country_name"].fillna("Unknown").astype(str)
    )

    sessions["race_label"] = (
        sessions["location"]
        + " — "
        + sessions["country_name"]
        + " ("
        + sessions["date_start"].str[:10]
        + ")"
    )

    sessions = sessions.sort_values("date_start")

    selected_label = st.selectbox(
        "SELECT GRAND PRIX",
        sessions["race_label"].tolist(),
        key=f"comparison_grand_prix_{season}",
    )

    selected_session = sessions[
        sessions["race_label"] == selected_label
    ].iloc[0]

    session_key = int(selected_session["session_key"])

    st.markdown(
        f"""
        <div class="engineer-banner">
          <div class="small-label">SELECTED SESSION</div>
          <strong>{selected_session["location"]} Grand Prix</strong>
          <span>{selected_session["country_name"]} · {selected_session["date_start"][:10]} · Historical OpenF1 data</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.spinner(
        "Loading the selected Grand Prix driver lineup..."
    ):
        drivers = get_drivers(session_key)

    if drivers.empty:
        st.warning(
            "Driver information is unavailable for this session."
        )
        return

    render_driver_comparison(
        session_key,
        drivers,
        selected_session,
    )
