
import streamlit as st
import pandas as pd

from f1_data import (
    get_race_sessions,
    get_drivers,
    get_positions,
    get_stints,
    get_pit_stops,
    get_laps,
    get_telemetry,
    get_location
)


def render_race_control():

    st.markdown("""
    <style>
    .rc-hero{position:relative;overflow:hidden;border:1px solid #343b45;border-radius:12px;padding:23px 25px;margin:8px 0 18px;background:radial-gradient(ellipse at 88% 45%,rgba(237,51,69,.14),transparent 34%),linear-gradient(110deg,#191e25,#101419 70%,#1a1115)}
    .rc-hero:before{content:"";position:absolute;top:0;left:0;width:100%;height:3px;background:linear-gradient(90deg,#ed3345 0 27%,transparent 75%)}
    .rc-eyebrow{font:10px 'DM Mono',monospace;letter-spacing:2px;color:#aab4bf;text-transform:uppercase}
    .rc-hero h1{font:700 clamp(29px,3.2vw,43px) 'Space Grotesk',sans-serif;letter-spacing:-1.6px;color:#f1f3f5;margin:10px 0 5px}
    .rc-hero p{font-size:12px;color:#9da8b4;margin:0;line-height:1.65}
    .rc-code{position:absolute;right:22px;bottom:17px;font:10px 'DM Mono',monospace;letter-spacing:1.5px;color:#727e8b}
    .rc-section{border-top:1px solid #303943;padding-top:15px;margin-top:12px}
    .rc-kicker{font:10px 'DM Mono',monospace;letter-spacing:1.7px;color:#e18b95;text-transform:uppercase;margin-bottom:5px}
    .rc-sub{font-size:11px;color:#87919d;margin-bottom:10px}
    [data-testid="stDataFrame"]{border:1px solid #303943;border-radius:9px;overflow:hidden}
    </style>
    <section class="rc-hero">
      <div class="rc-eyebrow">01 / Race Operations · Historical Session Data</div>
      <h1>Race Control<span style="color:#ed3345">.</span></h1>
      <p>Timing tower, driver operations, tyre stints, pit-lane records and lap-by-lap engineering telemetry.</p>
      <div class="rc-code">OPENF1 / SESSION ANALYSIS</div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="rc-sub">Select a historical session to inspect recorded race data.</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="rc-kicker">SESSION SELECTOR</div>', unsafe_allow_html=True)
    # SEASON SELECTION
    season = st.selectbox(
        "SELECT SEASON",
        [2025, 2024, 2023]
    )

    sessions = get_race_sessions(season)

    if sessions.empty:
        st.warning("No race sessions were returned for this season.")
        return

    # GRAND PRIX SELECTION
    sessions = sessions.copy()

    sessions["race_label"] = (
        sessions["location"].fillna("Unknown") +
        " — " +
        sessions["country_name"].fillna("Unknown") +
        " (" +
        sessions["date_start"].str[:10] +
        ")"
    )

    sessions = sessions.sort_values("date_start")

    selected_label = st.selectbox(
        "SELECT GRAND PRIX",
        sessions["race_label"].tolist()
    )

    selected_session = sessions[
        sessions["race_label"] == selected_label
    ].iloc[0]

    session_key = int(selected_session["session_key"])

    st.markdown("---")

    # SESSION INFORMATION
    a, b, c = st.columns(3)

    a.metric("SEASON", season)
    b.metric("CIRCUIT", selected_session["circuit_short_name"])
    c.metric("COUNTRY", selected_session["country_name"])

    st.caption(
        "Selected session: "
        + str(selected_session["location"])
        + " Grand Prix | Historical race data"
    )

    st.markdown("---")

    # FETCH SESSION DATA
    with st.spinner("Retrieving Formula 1 race data..."):

        drivers = get_drivers(session_key)
        positions = get_positions(session_key)
        stints = get_stints(session_key)
        pit_stops = get_pit_stops(session_key)

    if drivers.empty:
        st.warning("Driver information is unavailable.")
        return

    # DRIVER LEADERBOARD
    st.markdown('<div class="rc-section"><div class="rc-kicker">01</div><div class="section-heading">Driver Timing Tower</div></div>', unsafe_allow_html=True)

    if not positions.empty:

        latest_positions = positions.copy()

        latest_positions["date"] = pd.to_datetime(
            latest_positions["date"],
            errors="coerce"
        )

        latest_positions = latest_positions.sort_values("date")

        latest_positions = latest_positions.drop_duplicates(
            subset="driver_number",
            keep="last"
        )

        leaderboard = latest_positions.merge(
            drivers,
            on="driver_number",
            how="left"
        )

        leaderboard = leaderboard.sort_values("position")

        display_columns = [
            "position",
            "driver_number",
            "full_name",
            "name_acronym",
            "team_name"
        ]

        available = [
            col for col in display_columns
            if col in leaderboard.columns
        ]

        leaderboard = leaderboard[available].rename(
            columns={
                "position": "Position",
                "driver_number": "Car No.",
                "full_name": "Driver",
                "name_acronym": "Code",
                "team_name": "Team"
            }
        )

        st.dataframe(
            leaderboard,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Positions show the latest recorded position for each "
            "driver in this session, not necessarily the final classification."
        )

    else:
        st.info("Position data is unavailable for this session.")

    st.markdown("---")

    # DRIVER INFORMATION
    st.markdown('<div class="rc-section"><div class="rc-kicker">02</div><div class="section-heading">Driver Information</div></div>', unsafe_allow_html=True)

    driver_options = {}

    for _, driver in drivers.iterrows():

        name = driver.get("full_name", "Unknown driver")
        number = int(driver["driver_number"])

        label = f"{name} — #{number}"

        driver_options[label] = number

    selected_driver = st.selectbox(
        "SELECT DRIVER",
        list(driver_options.keys())
    )

    driver_number = driver_options[selected_driver]

    driver_info = drivers[
        pd.to_numeric(drivers["driver_number"], errors="coerce")
        == driver_number
    ].iloc[0]

    d1, d2, d3 = st.columns(3)

    d1.metric(
        "DRIVER",
        driver_info.get("name_acronym", "N/A")
    )

    d2.metric(
        "TEAM",
        driver_info.get("team_name", "N/A")
    )

    d3.metric(
        "CAR NUMBER",
        driver_number
    )

    if driver_info.get("headshot_url"):
        st.image(
            driver_info["headshot_url"],
            width=160
        )

    st.markdown("---")

    # TYRE STINT ANALYSIS
    st.markdown('<div class="rc-section"><div class="rc-kicker">03</div><div class="section-heading">Tyre Stint Analysis</div></div>', unsafe_allow_html=True)

    if not stints.empty:

        driver_stints = stints[
            pd.to_numeric(stints["driver_number"], errors="coerce")
            == driver_number
        ].copy()

        if not driver_stints.empty:

            tyre_columns = [
                "stint_number",
                "compound",
                "tyre_age_at_start",
                "lap_start",
                "lap_end"
            ]

            available = [
                col for col in tyre_columns
                if col in driver_stints.columns
            ]

            st.dataframe(
                driver_stints[available],
                hide_index=True,
                width="stretch"
            )

            st.caption(
                "Tyre information is retrieved from recorded stint data."
            )

        else:
            st.info("No tyre stint records found for this driver.")

    else:
        st.info("Tyre stint data is unavailable.")

    st.markdown("---")

    # PIT STOP ANALYSIS
    st.markdown('<div class="rc-section"><div class="rc-kicker">04</div><div class="section-heading">Pit Stop Analysis</div></div>', unsafe_allow_html=True)

    if not pit_stops.empty:

        driver_pits = pit_stops[
            pd.to_numeric(pit_stops["driver_number"], errors="coerce")
            == driver_number
        ].copy()

        if not driver_pits.empty:

            st.caption(
                f"Selected driver: "
                f"{driver_info.get('full_name', 'Unknown')} "
                f"| Car #{driver_number}"
            )

            # Select actual fields returned by OpenF1
            pit_columns = [
                "lap_number",
                "pit_duration",
                "date"
            ]

            available = [
                col for col in pit_columns
                if col in driver_pits.columns
            ]

            pit_display = driver_pits[available].copy()

            pit_display = pit_display.rename(
                columns={
                    "lap_number": "Pit Lap",
                    "pit_duration": "Pit Duration (s)",
                    "date": "Pit Stop Date"
                }
            )

            if "Pit Lap" in pit_display.columns:
                pit_display = pit_display.sort_values("Pit Lap")

            st.dataframe(
                pit_display,
                hide_index=True,
                width="stretch"
            )

            st.metric(
                "RECORDED PIT STOP VISITS",
                len(driver_pits)
            )

            if "pit_duration" in driver_pits.columns:

                durations = pd.to_numeric(
                    driver_pits["pit_duration"],
                    errors="coerce"
                ).dropna()

                if not durations.empty:

                    m1, m2 = st.columns(2)

                    m1.metric(
                        "AVERAGE PIT DURATION",
                        f"{durations.mean():.2f} s"
                    )

                    m2.metric(
                        "FASTEST PIT STOP",
                        f"{durations.min():.2f} s"
                    )

            st.caption(
                "Pit-stop records show the selected driver's recorded "
                "pit-lane visits and pit duration from OpenF1 data."
            )

        else:
            st.info(
                "No pit-stop records found for this driver."
            )

    else:
        st.info(
            "Pit-stop records are unavailable for this session."
        )

    # DRIVER PERFORMANCE ANALYTICS
    st.markdown("---")
    st.markdown('<div class="rc-section"><div class="rc-kicker">05</div><div class="section-heading">Driver Performance Analytics</div></div>', unsafe_allow_html=True)

    st.caption(
        f"Lap-time analysis for {driver_info.get('full_name', 'Selected Driver')}"
    )

    with st.spinner("Analysing driver performance..."):
        laps = get_laps(session_key, driver_number)

    if not laps.empty and "lap_duration" in laps.columns:

        performance = laps.copy()

        performance["lap_duration"] = pd.to_numeric(
            performance["lap_duration"],
            errors="coerce"
        )

        performance["lap_number"] = pd.to_numeric(
            performance["lap_number"],
            errors="coerce"
        )

        performance = performance.dropna(
            subset=["lap_duration", "lap_number"]
        )

        # Exclude pit-out laps where identified
        if "is_pit_out_lap" in performance.columns:
            performance = performance[
                performance["is_pit_out_lap"] != True
            ]

        # Exclude invalid lap durations
        performance = performance[
            (performance["lap_duration"] > 0) &
            (performance["lap_duration"] < 300)
        ]

        performance = performance.sort_values("lap_number")

        if not performance.empty:

            fastest = performance["lap_duration"].min()
            slowest = performance["lap_duration"].max()
            average = performance["lap_duration"].mean()
            consistency = performance["lap_duration"].std()

            # PERFORMANCE METRICS
            p1, p2, p3, p4 = st.columns(4)

            p1.metric("FASTEST LAP", f"{fastest:.3f} s")
            p2.metric("AVERAGE LAP", f"{average:.3f} s")
            p3.metric("SLOWEST LAP", f"{slowest:.3f} s")

            p4.metric(
                "LAP VARIATION",
                f"{consistency:.3f} s" if pd.notna(consistency)
                else "N/A"
            )

            # LAP TIME CHART
            import plotly.graph_objects as go

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=performance["lap_number"],
                    y=performance["lap_duration"],
                    mode="lines+markers",
                    name="Lap Time",
                    line=dict(color="#ed3345", width=2),
                    marker=dict(size=6)
                )
            )

            fig.add_hline(
                y=average,
                line_dash="dash",
                line_color="#e8c547",
                annotation_text="Average Lap",
                annotation_position="top right"
            )

            fig.update_layout(
                template="plotly_dark",
                height=400,
                paper_bgcolor="#0b0d10",
                plot_bgcolor="#12161b",
                font=dict(color="#f0f2f4"),
                xaxis_title="Lap Number",
                yaxis_title="Lap Duration (seconds)",
                hovermode="x unified",
                margin=dict(l=20, r=20, t=40, b=20)
            )

            st.plotly_chart(
                fig,
                width="stretch"
            )

            st.caption(
                f"Analysis based on {len(performance)} valid recorded laps. "
                "Lap variation is the standard deviation of lap times; "
                "it is not a direct measure of driver skill."
            )

        else:
            st.info("No valid lap records available for analysis.")

    else:
        st.info("Lap-time data is unavailable for this driver.")

    
   
    # TELEMETRY ANALYSIS
    import numpy as np
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    st.markdown("---")
    st.markdown('<div class="rc-section"><div class="rc-kicker">06</div><div class="section-heading">Lap Telemetry Analysis</div></div>', unsafe_allow_html=True)

    st.caption(
        f"Lap-by-lap car analysis · "
        f"{driver_info.get('full_name', 'Selected Driver')}"
    )

    # LOAD LAP RECORDS
    driver_laps = get_laps(session_key, driver_number)

    if (
        driver_laps.empty
        or not {"lap_number", "date_start", "lap_duration"}.issubset(
            driver_laps.columns
        )
    ):
        st.info("Lap timing data is unavailable for this driver.")
    else:
        lap_options = driver_laps.copy()

        lap_options["lap_number"] = pd.to_numeric(
            lap_options["lap_number"], errors="coerce"
        )
        lap_options["lap_duration"] = pd.to_numeric(
            lap_options["lap_duration"], errors="coerce"
        )
        lap_options["date_start"] = pd.to_datetime(
            lap_options["date_start"], errors="coerce", utc=True
        )

        lap_options = lap_options.dropna(
            subset=["lap_number", "lap_duration", "date_start"]
        )

        lap_options = lap_options[
            (lap_options["lap_duration"] > 0)
            & (lap_options["lap_duration"] < 300)
        ]

        if "is_pit_out_lap" in lap_options.columns:
            lap_options = lap_options[
                lap_options["is_pit_out_lap"] != True
            ]

        lap_options = lap_options.sort_values("lap_number")

        if lap_options.empty:
            st.info("No valid laps are available for telemetry analysis.")
        else:
            lap_numbers = sorted(
                lap_options["lap_number"].astype(int).unique().tolist()
            )

            selected_lap = st.selectbox(
                "SELECT LAP",
                lap_numbers,
                format_func=lambda x: f"Lap {x}",
                key="pitwall_telemetry_lap"
            )

            lap_record = lap_options[
                lap_options["lap_number"] == selected_lap
            ].iloc[0]

            lap_start = lap_record["date_start"]
            lap_duration = float(lap_record["lap_duration"])
            lap_end = lap_start + pd.Timedelta(seconds=lap_duration)

            start_text = lap_start.strftime("%Y-%m-%dT%H:%M:%S.%f")
            end_text = lap_end.strftime("%Y-%m-%dT%H:%M:%S.%f")

            st.caption(
                f"Lap {selected_lap} · "
                f"Recorded lap time: {lap_duration:.3f} seconds"
            )

            # FETCH ONLY THE SELECTED LAP
            with st.spinner("Loading selected lap telemetry..."):
                telemetry = get_telemetry(
                    session_key,
                    driver_number,
                    start_text,
                    end_text
                )

                location = get_location(
                    session_key,
                    driver_number,
                    start_text,
                    end_text
                )

            if telemetry.empty:
                st.warning(
                    "No car telemetry was found for this lap."
                )
            elif not {"date", "speed", "throttle", "brake"}.issubset(
                telemetry.columns
            ):
                st.warning(
                    "The telemetry response is missing required fields."
                )
            else:
                data = telemetry.copy()

                data["date"] = pd.to_datetime(
                    data["date"], errors="coerce", utc=True
                )

                for col in ["speed", "throttle", "brake"]:
                    data[col] = pd.to_numeric(
                        data[col], errors="coerce"
                    )

                data = data.dropna(
                    subset=["date", "speed", "throttle", "brake"]
                ).sort_values("date")

                data = data.drop_duplicates(subset=["date"])

                data = data[
                    (data["date"] >= lap_start)
                    & (data["date"] <= lap_end)
                ].copy()

                data["throttle"] = data["throttle"].clip(0, 100)
                data["brake"] = data["brake"].clip(0, 100)

                if data.empty:
                    st.warning(
                        "No valid telemetry samples were found "
                        "inside the selected lap."
                    )
                else:
                    data["elapsed"] = (
                        data["date"] - lap_start
                    ).dt.total_seconds()

                    # PROCESS GPS DISTANCE
                    gps_available = (
                        not location.empty
                        and {"date", "x", "y"}.issubset(location.columns)
                    )

                    if gps_available:
                        gps = location.copy()

                        gps["date"] = pd.to_datetime(
                            gps["date"], errors="coerce", utc=True
                        )

                        gps["x"] = pd.to_numeric(
                            gps["x"], errors="coerce"
                        )
                        gps["y"] = pd.to_numeric(
                            gps["y"], errors="coerce"
                        )

                        gps = gps.dropna(
                            subset=["date", "x", "y"]
                        ).sort_values("date")

                        gps = gps[
                            (gps["date"] >= lap_start)
                            & (gps["date"] <= lap_end)
                        ].drop_duplicates(subset=["date"]).copy()

                        if len(gps) >= 3:
                            gps["gps_elapsed"] = (
                                gps["date"] - lap_start
                            ).dt.total_seconds()

                            gps["segment_distance"] = np.hypot(
                                gps["x"].diff(),
                                gps["y"].diff()
                            )

                            gps["distance"] = (
                                gps["segment_distance"]
                                .fillna(0)
                                .cumsum()
                            )

                            gps = gps[
                                np.isfinite(gps["distance"])
                            ].copy()

                            if (
                                len(gps) >= 3
                                and gps["distance"].iloc[-1] > 0
                            ):
                                data["distance"] = np.interp(
                                    data["elapsed"],
                                    gps["gps_elapsed"],
                                    gps["distance"]
                                )

                                x_axis = data["distance"]
                                x_title = "Distance (metres)"
                            else:
                                gps_available = False
                        else:
                            gps_available = False

                    if not gps_available:
                        data["distance"] = data["elapsed"]
                        x_axis = data["elapsed"]
                        x_title = "Elapsed Time (seconds)"

                        st.info(
                            "GPS distance is unavailable for this lap. "
                            "The telemetry is displayed against elapsed time."
                        )

                    # PERFORMANCE SNAPSHOT
                    st.markdown("#### Performance Snapshot")

                    m1, m2, m3, m4 = st.columns(4)

                    m1.metric(
                        "TOP SPEED",
                        f"{data['speed'].max():.0f} km/h"
                    )
                    m2.metric(
                        "AVERAGE SPEED",
                        f"{data['speed'].mean():.0f} km/h"
                    )
                    m3.metric(
                        "MAX THROTTLE",
                        f"{data['throttle'].max():.0f}%"
                    )
                    m4.metric(
                        "MAX BRAKE",
                        f"{data['brake'].max():.0f}%"
                    )

                    # TELEMETRY CHARTS
                    st.markdown("#### Lap Telemetry Trace")

                    fig = make_subplots(
                        rows=3,
                        cols=1,
                        shared_xaxes=True,
                        vertical_spacing=0.07,
                        subplot_titles=[
                            "SPEED · KM/H",
                            "THROTTLE · %",
                            "BRAKE · %"
                        ]
                    )

                    fig.add_trace(
                        go.Scatter(
                            x=x_axis,
                            y=data["speed"],
                            mode="lines",
                            name="Speed",
                            line=dict(color="#ed3345", width=2),
                            hovertemplate="%{y:.0f} km/h<extra></extra>"
                        ),
                        row=1, col=1
                    )

                    fig.add_trace(
                        go.Scatter(
                            x=x_axis,
                            y=data["throttle"],
                            mode="lines",
                            name="Throttle",
                            line=dict(color="#45aaf2", width=1.8),
                            hovertemplate="%{y:.0f}%<extra></extra>"
                        ),
                        row=2, col=1
                    )

                    fig.add_trace(
                        go.Scatter(
                            x=x_axis,
                            y=data["brake"],
                            mode="lines",
                            name="Brake",
                            line=dict(color="#e8c547", width=1.8),
                            hovertemplate="%{y:.0f}%<extra></extra>"
                        ),
                        row=3, col=1
                    )

                    fig.update_yaxes(
                        title_text="km/h",
                        rangemode="tozero",
                        row=1, col=1
                    )

                    fig.update_yaxes(
                        title_text="%",
                        range=[0, 100],
                        row=2, col=1
                    )

                    fig.update_yaxes(
                        title_text="%",
                        range=[0, 100],
                        row=3, col=1
                    )

                    fig.update_xaxes(
                        title_text=x_title,
                        row=3, col=1
                    )

                    fig.update_layout(
                        template="plotly_dark",
                        height=620,
                        paper_bgcolor="#0b0d10",
                        plot_bgcolor="#12161b",
                        font=dict(color="#d8dce2"),
                        showlegend=False,
                        hovermode="x unified",
                        margin=dict(l=35, r=25, t=55, b=40)
                    )

                    fig.update_annotations(
                        font=dict(size=11, color="#aab2bd")
                    )

                    st.plotly_chart(
                        fig,
                        width="stretch",
                        config={"displayModeBar": False}
                    )

                    # GPS CIRCUIT PATH
                    if gps_available:
                        st.markdown("#### Circuit Position")

                        track_fig = go.Figure()

                        track_fig.add_trace(
                            go.Scatter(
                                x=gps["x"],
                                y=gps["y"],
                                mode="lines",
                                line=dict(
                                    color="#ed3345",
                                    width=3
                                ),
                                name="Lap path",
                                hoverinfo="skip"
                            )
                        )

                        track_fig.add_trace(
                            go.Scatter(
                                x=[gps["x"].iloc[0]],
                                y=[gps["y"].iloc[0]],
                                mode="markers",
                                marker=dict(
                                    color="#45aaf2",
                                    size=11
                                ),
                                name="Start"
                            )
                        )

                        track_fig.update_layout(
                            template="plotly_dark",
                            height=430,
                            paper_bgcolor="#0b0d10",
                            plot_bgcolor="#12161b",
                            font=dict(color="#d8dce2"),
                            xaxis=dict(
                                visible=False,
                                scaleanchor="y",
                                scaleratio=1
                            ),
                            yaxis=dict(visible=False),
                            margin=dict(l=20, r=20, t=20, b=20),
                            showlegend=True
                        )

                        st.plotly_chart(
                            track_fig,
                            width="stretch",
                            config={"displayModeBar": False}
                        )

                    with st.expander("View selected lap sensor records"):
                        st.dataframe(
                            data[
                                ["elapsed", "speed", "throttle", "brake"]
                            ],
                            width="stretch",
                            hide_index=True
                        )

                    st.caption(
                        f"Selected lap: {selected_lap} · "
                        f"{len(data):,} car telemetry samples · "
                        "Historical recorded data, not live telemetry."
                    )

