import streamlit as st
import pandas as pd
import plotly.express as px


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="Air Quality Story",
    page_icon="🌍",
    layout="wide"
)


# -----------------------------
# LOAD DATA
# -----------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("air_quality_dashboard.csv")
    df["Date Local"] = pd.to_datetime(df["Date Local"])
    df["Year"] = df["Date Local"].dt.year
    df["Month"] = df["Date Local"].dt.month
    df["Month Name"] = df["Date Local"].dt.month_name()

    return df

df = load_data()


# -----------------------------
# TITLE
# -----------------------------

st.title("🌍 Air Quality in the United States")

st.markdown(
    """
    ### How pollution changes across time, place, and pollutant type

    This dashboard explores long-term air-quality patterns using
    more than 1.7 million real-world air-quality observations.
    """
)


# -----------------------------
# SIDEBAR
# -----------------------------

st.sidebar.header("Dashboard Filters")

selected_states = st.sidebar.multiselect(
    "Select states",
    options=sorted(df["State"].dropna().unique()),
    default=[]
)

start_year, end_year = st.sidebar.slider(
    "Select year range",
    int(df["Year"].min()),
    int(df["Year"].max()),
    (int(df["Year"].min()), int(df["Year"].max()))
)


# -----------------------------
# FILTER DATA
# -----------------------------

filtered_df = df[
    (df["Year"] >= start_year) &
    (df["Year"] <= end_year)
]

if selected_states:
    filtered_df = filtered_df[
        filtered_df["State"].isin(selected_states)
    ]


# -----------------------------
# KEY METRICS
# -----------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Observations",
    f"{len(filtered_df):,}"
)

col2.metric(
    "Average NO₂",
    f"{filtered_df['NO2 Mean'].mean():.2f}"
)

col3.metric(
    "Average O₃",
    f"{filtered_df['O3 Mean'].mean():.2f}"
)

col4.metric(
    "Average SO₂",
    f"{filtered_df['SO2 Mean'].mean():.2f}"
)


st.divider()


# -----------------------------
# TABS
# -----------------------------

tab1, tab2, tab3 = st.tabs(
    [
        "📉 Pollution Trends",
        "📍 Geographic Patterns",
        "🔬 Pollutant Relationships"
    ]
)


# =========================================================
# TAB 1 — TRENDS
# =========================================================

with tab1:

    st.header("How has air pollution changed over time?")

    yearly_no2 = (
        filtered_df
        .groupby("Year")["NO2 Mean"]
        .mean()
        .reset_index()
    )

    fig = px.line(
        yearly_no2,
        x="Year",
        y="NO2 Mean",
        title="NO₂ pollution declined substantially over time",
        labels={
            "NO2 Mean": "Average NO₂ concentration"
        }
    )

    fig.update_layout(
        template="plotly_white",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.info(
        "The long-term trend shows a substantial decline in average NO₂ pollution."
    )


# =========================================================
# TAB 2 — GEOGRAPHIC PATTERNS
# =========================================================

with tab2:

    st.header("Where is NO₂ pollution highest?")

    state_no2 = (
        filtered_df
        .groupby("State")["NO2 Mean"]
        .mean()
        .sort_values(ascending=False)
        .head(15)
        .reset_index()
    )

    fig = px.bar(
        state_no2,
        x="NO2 Mean",
        y="State",
        orientation="h",
        title="The highest average NO₂ levels are concentrated in selected states",
        labels={
            "NO2 Mean": "Average NO₂ concentration"
        }
    )

    fig.update_layout(
        template="plotly_white",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =========================================================
# TAB 3 — POLLUTANT RELATIONSHIPS
# =========================================================

with tab3:

    st.header("How are pollutants related?")

    relationship_df = (
        filtered_df[
            ["NO2 Mean", "CO Mean"]
        ]
        .dropna()
        .sample(
            min(10000, len(filtered_df)),
            random_state=42
        )
    )

    fig = px.scatter(
        relationship_df,
        x="NO2 Mean",
        y="CO Mean",
        title="Higher NO₂ levels tend to occur with higher CO levels",
        labels={
            "NO2 Mean": "NO₂ concentration",
            "CO Mean": "CO concentration"
        }
    )

    fig.update_layout(
        template="plotly_white",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.info(
        "NO₂ and CO show a moderately strong positive relationship."
    )


# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.caption(
    "Data source: U.S. Environmental Protection Agency Air Quality System dataset"
)
