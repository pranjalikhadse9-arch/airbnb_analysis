
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re
import io

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Airbnb Analytics | Dashboard",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# MODERN UI STYLING
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0b1020 0%, #121a2d 50%, #111827 100%);
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #0b1020);
    border-right: 1px solid #273449;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
    max-width: 1600px;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

.hero {
    background: linear-gradient(120deg, #6d28d9, #2563eb, #0891b2);
    padding: 28px 30px;
    border-radius: 22px;
    margin-bottom: 22px;
    box-shadow: 0 10px 35px rgba(37, 99, 235, 0.20);
}

.hero-title {
    font-size: 32px;
    font-weight: 800;
    color: white;
    margin-bottom: 5px;
}

.hero-sub {
    color: #e0e7ff;
    font-size: 14px;
}

.kpi {
    background: linear-gradient(145deg, #182338, #111827);
    border: 1px solid #29364d;
    border-radius: 18px;
    padding: 20px 22px;
    box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    min-height: 125px;
}

.kpi-label {
    color: #9fb1c9;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 10px;
}

.kpi-value {
    color: #f8fafc;
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 3px;
}

.kpi-note {
    color: #7dd3fc;
    font-size: 12px;
}

.section-title {
    font-size: 20px;
    font-weight: 700;
    margin: 18px 0 12px 0;
    color: #f8fafc;
}

div[data-testid="stMetric"] {
    background: #172235;
    border: 1px solid #29364d;
    padding: 15px;
    border-radius: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #94a3b8;
}

div[data-testid="stMetricValue"] {
    color: #f8fafc;
}

div[data-testid="stPlotlyChart"] {
    background: #141f31;
    border: 1px solid #26364d;
    padding: 8px;
    border-radius: 18px;
}

.stSelectbox, .stMultiSelect {
    border-radius: 12px;
}

div[data-testid="stFileUploader"] {
    background: #151f32;
    border: 1px dashed #526680;
    padding: 12px;
    border-radius: 14px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #29364d;
    border-radius: 12px;
}

hr {
    border-color: #29364d;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# HEADER
# =========================================================
st.markdown("""
<div class="hero">
    <div class="hero-title">🏙️ Airbnb Intelligence Dashboard</div>
    <div class="hero-sub">
        Explore listings, pricing, neighbourhoods, guest reviews,
        hosts and availability — all in one interactive workspace.
    </div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================
def normalize_column_name(col):
    """Standardize column names for easier matching."""
    col = str(col).strip().lower()
    col = re.sub(r"[^a-z0-9]+", "_", col)
    return col.strip("_")


def clean_numeric(series):
    """Convert price/fee/number strings to numeric."""
    return pd.to_numeric(
        series.astype(str).str.replace(r"[$,]", "", regex=True)
              .str.replace(r"[^\d.\-]", "", regex=True),
        errors="coerce"
    )


def format_number(value):
    if pd.isna(value):
        return "—"
    if abs(value) >= 1_000_000:
        return f"{value/1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"{value/1_000:.1f}K"
    return f"{value:,.0f}"


def format_money(value):
    if pd.isna(value):
        return "—"
    return f"${value:,.0f}"


def make_chart(fig, height=400):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="#141f31",
        plot_bgcolor="#141f31",
        font=dict(
            family="Inter",
            color="#e5edf8",
            size=12
        ),
        title=dict(
            font=dict(size=17, color="#f8fafc"),
            x=0.03,
            xanchor="left"
        ),
        margin=dict(l=30, r=25, t=65, b=45),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0
        ),
        xaxis=dict(
            gridcolor="#26364d",
            zerolinecolor="#26364d"
        ),
        yaxis=dict(
            gridcolor="#26364d",
            zerolinecolor="#26364d"
        )
    )
    return fig


def chart_placeholder(message):
    st.info(message)


# =========================================================
# FILE UPLOADER
# =========================================================
st.sidebar.markdown("## 📂 Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload Airbnb CSV file",
    type=["csv"],
    help="Upload your Airbnb dataset directly. It does not need to be stored on GitHub."
)

st.sidebar.caption("Your CSV is loaded into this app session.")


# =========================================================
# LOAD CSV WITH CACHING
# =========================================================
@st.cache_data(show_spinner="Reading and preparing your Airbnb dataset...")
def load_data(file_bytes):
    df = pd.read_csv(io.BytesIO(file_bytes), low_memory=False)

    # Standardize column names
    df.columns = [normalize_column_name(c) for c in df.columns]

    # Common column aliases
    aliases = {
        "host_id": ["host_id"],
        "host_name": ["host_name"],
        "neighbourhood_group": ["neighbourhood_group", "neighborhood_group"],
        "neighbourhood": ["neighbourhood", "neighborhood"],
        "room_type": ["room_type"],
        "price": ["price"],
        "service_fee": ["service_fee"],
        "number_of_reviews": ["number_of_reviews"],
        "reviews_per_month": ["reviews_per_month"],
        "review_rate_number": ["review_rate_number", "review_rating"],
        "availability_365": ["availability_365"],
        "minimum_nights": ["minimum_nights"],
        "calculated_host_listings_count": ["calculated_host_listings_count"],
        "host_identity_verified": ["host_identity_verified"],
        "instant_bookable": ["instant_bookable"],
        "cancellation_policy": ["cancellation_policy"],
        "name": ["name"],
        "last_review": ["last_review"],
        "construction_year": ["construction_year"],
        "country": ["country"],
        "property_type": ["property_type"]
    }

    # Map alternate columns into standard names
    for standard_name, options in aliases.items():
        if standard_name not in df.columns:
            for option in options:
                if option in df.columns:
                    df[standard_name] = df[option]
                    break

    # Clean numeric columns
    numeric_columns = [
        "price", "service_fee", "number_of_reviews",
        "reviews_per_month", "review_rate_number",
        "availability_365", "minimum_nights",
        "calculated_host_listings_count", "construction_year"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = clean_numeric(df[col])

    # Clean date column
    if "last_review" in df.columns:
        df["last_review"] = pd.to_datetime(
            df["last_review"], errors="coerce"
        )

    # Fill text missing values for filter columns
    text_columns = [
        "neighbourhood_group", "neighbourhood", "room_type",
        "host_name", "host_identity_verified", "instant_bookable",
        "cancellation_policy", "property_type", "country"
    ]

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    # Fix common neighbourhood spelling variations
    if "neighbourhood_group" in df.columns:
        df["neighbourhood_group"] = df["neighbourhood_group"].replace({
            "brookln": "Brooklyn",
            "manhatan": "Manhattan"
        })

    # Remove impossible or missing price values
    if "price" in df.columns:
        df.loc[df["price"] <= 0, "price"] = np.nan

    # Create date-related columns
    if "last_review" in df.columns:
        df["review_year"] = df["last_review"].dt.year
        df["review_month"] = df["last_review"].dt.month

    return df


# =========================================================
# NO FILE UPLOADED YET
# =========================================================
if uploaded_file is None:
    st.markdown("""
    <div style="
        background:#141f31;
        padding:30px;
        border-radius:20px;
        border:1px solid #29364d;
        text-align:center;
    ">
        <h2>✨ Welcome to Airbnb Analytics</h2>
        <p style="color:#94a3b8">
            Upload your CSV file using the uploader in the left sidebar
            to unlock your interactive dashboard.
        </p>
        <p style="font-size:45px">📊 🏠 💰</p>
    </div>
    """, unsafe_allow_html=True)

    st.stop()


# =========================================================
# LOAD DATA
# =========================================================
df = load_data(uploaded_file.getvalue())

if df.empty:
    st.error("The uploaded CSV file is empty.")
    st.stop()


# =========================================================
# SIDEBAR FILTERS
# =========================================================
st.sidebar.markdown("---")
st.sidebar.markdown("## 🎛️ Dashboard Filters")

filtered_df = df.copy()


def add_dropdown_filter(data, column, label):
    """Create a dropdown filter if the column exists."""
    global filtered_df

    if column in data.columns:
        options = ["All"] + sorted(
            data[column].dropna().astype(str).unique().tolist()
        )

        selected = st.sidebar.selectbox(
            label,
            options,
            key=f"filter_{column}"
        )

        if selected != "All":
            filtered_df = filtered_df[
                filtered_df[column].astype(str) == selected
            ]


add_dropdown_filter(df, "neighbourhood_group", "📍 Neighbourhood Group")
add_dropdown_filter(df, "neighbourhood", "🏘️ Neighbourhood")
add_dropdown_filter(df, "room_type", "🛏️ Room Type")
add_dropdown_filter(df, "property_type", "🏠 Property Type")
add_dropdown_filter(df, "host_identity_verified", "🛡️ Host Verified")
add_dropdown_filter(df, "instant_bookable", "⚡ Instant Bookable")
add_dropdown_filter(df, "cancellation_policy", "📄 Cancellation Policy")

# Price range filter
if "price" in filtered_df.columns:
    valid_prices = filtered_df["price"].dropna()

    if not valid_prices.empty:
        min_price = float(valid_prices.min())
        max_price = float(valid_prices.max())

        if min_price < max_price:
            price_range = st.sidebar.slider(
                "💰 Price Range",
                min_value=min_price,
                max_value=max_price,
                value=(min_price, max_price)
            )

            filtered_df = filtered_df[
                filtered_df["price"].between(price_range[0], price_range[1])
            ]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing {len(filtered_df):,} of {len(df):,} listings")

if st.sidebar.button("🔄 Reset all filters", use_container_width=True):
    st.rerun()


# =========================================================
# KPI METRICS
# =========================================================
total_listings = len(filtered_df)

avg_price = (
    filtered_df["price"].mean()
    if "price" in filtered_df.columns else np.nan
)

avg_availability = (
    filtered_df["availability_365"].mean()
    if "availability_365" in filtered_df.columns else np.nan
)

total_hosts = (
    filtered_df["host_id"].nunique()
    if "host_id" in filtered_df.columns
    else (
        filtered_df["host_name"].nunique()
        if "host_name" in filtered_df.columns else np.nan
    )
)

total_reviews = (
    filtered_df["number_of_reviews"].sum()
    if "number_of_reviews" in filtered_df.columns else np.nan
)

avg_rating = (
    filtered_df["review_rate_number"].mean()
    if "review_rate_number" in filtered_df.columns else np.nan
)

# =========================================================
# KPI CARDS
# =========================================================
st.markdown("### 📌 Dashboard Overview")

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">🏘️ Total Listings</div>
        <div class="kpi-value">{format_number(total_listings)}</div>
        <div class="kpi-note">Filtered properties</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">💰 Average Price</div>
        <div class="kpi-value">{format_money(avg_price)}</div>
        <div class="kpi-note">Per listing</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">⭐ Average Rating</div>
        <div class="kpi-value">{f"{avg_rating:.2f}" if pd.notna(avg_rating) else "N/A"}</div>
        <div class="kpi-note">Review rating</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">📅 Avg Availability</div>
        <div class="kpi-value">{f"{avg_availability:.0f}" if pd.notna(avg_availability) else "N/A"}</div>
        <div class="kpi-note">Days per year</div>
    </div>
    """, unsafe_allow_html=True)

with k5:
    st.markdown(f"""
    <div class="kpi">
        <div class="kpi-label">👥 Total Hosts</div>
        <div class="kpi-value">{format_number(total_hosts)}</div>
        <div class="kpi-note">Unique hosts</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("")


# =========================================================
# DASHBOARD NAVIGATION DROPDOWN
# =========================================================
dashboard_section = st.selectbox(
    "🧭 Select Dashboard Section",
    [
        "🌐 Overview",
        "📍 Location Analysis",
        "💰 Pricing Analysis",
        "🛏️ Room Analysis",
        "📅 Availability Analysis",
        "👤 Host Analysis",
        "⭐ Reviews Analysis",
        "🚨 Outlier Analysis",
        "📋 Raw Data"
    ]
)

# =========================================================
# CHART COLORS
# =========================================================
PALETTE = [
    "#8b5cf6", "#06b6d4", "#ec4899", "#22c55e",
    "#f59e0b", "#3b82f6", "#f97316", "#a3e635",
    "#e879f9", "#14b8a6"
]


# =========================================================
# OVERVIEW
# =========================================================
if dashboard_section == "🌐 Overview":

    st.markdown("## 🌐 Airbnb Overview")

    col1, col2 = st.columns(2)

    # Listings by neighbourhood group
    with col1:
        if "neighbourhood_group" in filtered_df.columns:
            group_data = filtered_df["neighbourhood_group"].value_counts().reset_index()
            group_data.columns = ["Neighbourhood Group", "Listings"]

            fig = px.bar(
                group_data,
                x="Neighbourhood Group",
                y="Listings",
                color="Neighbourhood Group",
                color_discrete_sequence=PALETTE,
                text="Listings",
                title="Listings by Neighbourhood Group"
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(showlegend=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)
        else:
            chart_placeholder("Neighbourhood group column not available.")

    # Price distribution
    with col2:
        if "price" in filtered_df.columns:
            price_data = filtered_df.dropna(subset=["price"])
            fig = px.histogram(
                price_data,
                x="price",
                nbins=40,
                color_discrete_sequence=["#8b5cf6"],
                title="Price Distribution"
            )
            st.plotly_chart(make_chart(fig), use_container_width=True)

    col3, col4 = st.columns(2)

    # Room types
    with col3:
        if "room_type" in filtered_df.columns:
            room_data = filtered_df["room_type"].value_counts().reset_index()
            room_data.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_data,
                names="Room Type",
                values="Listings",
                hole=0.55,
                color_discrete_sequence=PALETTE,
                title="Room Type Share"
            )
            fig.update_traces(textinfo="label+percent")
            st.plotly_chart(make_chart(fig), use_container_width=True)

    # Top neighbourhoods by listing count
    with col4:
        if "neighbourhood" in filtered_df.columns:
            top_neighbourhoods = (
                filtered_df["neighbourhood"]
                .value_counts()
                .head(10)
                .sort_values()
                .reset_index()
            )
            top_neighbourhoods.columns = ["Neighbourhood", "Listings"]

            fig = px.bar(
                top_neighbourhoods,
                x="Listings",
                y="Neighbourhood",
                orientation="h",
                color="Listings",
                color_continuous_scale="Viridis",
                title="Top 10 Neighbourhoods"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)


# =========================================================
# LOCATION ANALYSIS
# =========================================================
elif dashboard_section == "📍 Location Analysis":

    st.markdown("## 📍 Location Insights")

    col1, col2 = st.columns(2)

    with col1:
        if "neighbourhood_group" in filtered_df.columns:
            group_count = filtered_df["neighbourhood_group"].value_counts().reset_index()
            group_count.columns = ["Area", "Listings"]

            fig = px.bar(
                group_count,
                x="Area",
                y="Listings",
                color="Listings",
                color_continuous_scale="Teal",
                title="Listings by Area"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)

    with col2:
        if "neighbourhood" in filtered_df.columns:
            top10 = filtered_df["neighbourhood"].value_counts().head(10).sort_values().reset_index()
            top10.columns = ["Neighbourhood", "Listings"]

            fig = px.bar(
                top10,
                x="Listings",
                y="Neighbourhood",
                orientation="h",
                color="Listings",
                color_continuous_scale="Plasma",
                title="Top 10 Neighbourhoods"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)

    if {"neighbourhood_group", "room_type"}.issubset(filtered_df.columns):
        cross_data = filtered_df.groupby(
            ["neighbourhood_group", "room_type"]
        ).size().reset_index(name="Listings")

        fig = px.bar(
            cross_data,
            x="neighbourhood_group",
            y="Listings",
            color="room_type",
            barmode="stack",
            color_discrete_sequence=PALETTE,
            title="Room Types Across Neighbourhood Groups"
        )
        st.plotly_chart(make_chart(fig), use_container_width=True)


# =========================================================
# PRICING ANALYSIS
# =========================================================
elif dashboard_section == "💰 Pricing Analysis":

    st.markdown("## 💰 Pricing Insights")

    col1, col2 = st.columns(2)

    with col1:
        if {"neighbourhood_group", "price"}.issubset(filtered_df.columns):
            price_area = (
                filtered_df.groupby("neighbourhood_group")["price"]
                .mean().sort_values(ascending=False).reset_index()
            )

            fig = px.bar(
                price_area,
                x="neighbourhood_group",
                y="price",
                color="price",
                color_continuous_scale="Sunset",
                title="Average Price by Neighbourhood"
            )
            fig.update_layout(coloraxis_showscale=False)
            fig.update_yaxes(tickprefix="$")
            st.plotly_chart(make_chart(fig), use_container_width=True)

    with col2:
        if {"room_type", "price"}.issubset(filtered_df.columns):
            room_price = filtered_df.groupby("room_type")["price"].mean().sort_values().reset_index()

            fig = px.bar(
                room_price,
                x="room_type",
                y="price",
                color="room_type",
                color_discrete_sequence=PALETTE,
                title="Average Price by Room Type"
            )
            fig.update_yaxes(tickprefix="$")
            fig.update_layout(showlegend=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)

    if "price" in filtered_df.columns:
        fig = px.box(
            filtered_df.dropna(subset=["price"]),
            y="price",
            points=False,
            color_discrete_sequence=["#06b6d4"],
            title="Price Spread & Outliers"
        )
        fig.update_yaxes(tickprefix="$")
        st.plotly_chart(make_chart(fig), use_container_width=True)

    # Price by neighbourhood
    if {"neighbourhood", "price"}.issubset(filtered_df.columns):
        neighbourhood_price = (
            filtered_df.groupby("neighbourhood")["price"]
            .mean().nlargest(15).sort_values().reset_index()
        )

        fig = px.bar(
            neighbourhood_price,
            x="price",
            y="neighbourhood",
            orientation="h",
            color="price",
            color_continuous_scale="Magma",
            title="Top 15 Neighbourhoods by Average Price"
        )
        fig.update_layout(coloraxis_showscale=False)
        fig.update_xaxes(tickprefix="$")
        st.plotly_chart(make_chart(fig), use_container_width=True)


# =========================================================
# ROOM ANALYSIS
# =========================================================
elif dashboard_section == "🛏️ Room Analysis":

    st.markdown("## 🛏️ Room Type Insights")

    col1, col2 = st.columns(2)

    with col1:
        if "room_type" in filtered_df.columns:
            room_counts = filtered_df["room_type"].value_counts().reset_index()
            room_counts.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_counts,
                names="Room Type",
                values="Listings",
                hole=0.5,
                color_discrete_sequence=PALETTE,
                title="Room Type Distribution"
            )
            st.plotly_chart(make_chart(fig), use_container_width=True)

    with col2:
        if {"room_type", "price"}.issubset(filtered_df.columns):
            room_price = filtered_df.groupby("room_type")["price"].mean().reset_index()

            fig = px.bar(
                room_price,
                x="room_type",
                y="price",
                color="room_type",
                color_discrete_sequence=PALETTE,
                title="Average Price by Room Type"
            )
            fig.update_yaxes(tickprefix="$")
            st.plotly_chart(make_chart(fig), use_container_width=True)

    if {"room_type", "number_of_reviews"}.issubset(filtered_df.columns):
        room_reviews = filtered_df.groupby("room_type")["number_of_reviews"].mean().reset_index()

        fig = px.bar(
            room_reviews,
            x="room_type",
            y="number_of_reviews",
            color="room_type",
            color_discrete_sequence=PALETTE,
            title="Average Reviews by Room Type"
        )
        st.plotly_chart(make_chart(fig), use_container_width=True)


# =========================================================
# AVAILABILITY ANALYSIS
# =========================================================
elif dashboard_section == "📅 Availability Analysis":

    st.markdown("## 📅 Availability Insights")

    col1, col2 = st.columns(2)

    with col1:
        if "availability_365" in filtered_df.columns:
            fig = px.histogram(
                filtered_df.dropna(subset=["availability_365"]),
                x="availability_365",
                nbins=30,
                color_discrete_sequence=["#06b6d4"],
                title="Availability Distribution (Days)"
            )
            st.plotly_chart(make_chart(fig), use_container_width=True)

    with col2:
        if {"neighbourhood_group", "availability_365"}.issubset(filtered_df.columns):
            area_avail = filtered_df.groupby("neighbourhood_group")["availability_365"].mean().reset_index()

            fig = px.bar(
                area_avail,
                x="neighbourhood_group",
                y="availability_365",
                color="availability_365",
                color_continuous_scale="Viridis",
                title="Average Availability by Neighbourhood"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)

    if {"room_type", "availability_365"}.issubset(filtered_df.columns):
        room_avail = filtered_df.groupby("room_type")["availability_365"].mean().reset_index()

        fig = px.bar(
            room_avail,
            x="room_type",
            y="availability_365",
            color="room_type",
            color_discrete_sequence=PALETTE,
            title="Availability by Room Type"
        )
        st.plotly_chart(make_chart(fig), use_container_width=True)

    # Seasonal availability by month (based on last review month)
    if {"review_month", "availability_365"}.issubset(filtered_df.columns):
        month_avail = filtered_df.groupby("review_month")["availability_365"].mean().reset_index()
        month_names = {
            1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
            7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"
        }
        month_avail["Month"] = month_avail["review_month"].map(month_names)

        fig = px.line(
            month_avail,
            x="Month",
            y="availability_365",
            markers=True,
            color_discrete_sequence=["#a78bfa"],
            title="Availability by Last Review Month"
        )
        st.plotly_chart(make_chart(fig), use_container_width=True)


# =========================================================
# HOST ANALYSIS
# =========================================================
elif dashboard_section == "👤 Host Analysis":

    st.markdown("## 👤 Host Insights")

    col1, col2 = st.columns(2)

    with col1:
        if "host_name" in filtered_df.columns:
            top_hosts = filtered_df["host_name"].value_counts().head(10).sort_values().reset_index()
            top_hosts.columns = ["Host", "Listings"]

            fig = px.bar(
                top_hosts,
                x="Listings",
                y="Host",
                orientation="h",
                color="Listings",
                color_continuous_scale="Viridis",
                title="Top 10 Hosts by Listings"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)

    with col2:
        if {"host_identity_verified", "price"}.issubset(filtered_df.columns):
            verified_price = filtered_df.groupby("host_identity_verified")["price"].mean().reset_index()

            fig = px.bar(
                verified_price,
                x="host_identity_verified",
                y="price",
                color="host_identity_verified",
                color_discrete_sequence=PALETTE,
                title="Average Price by Host Verification"
            )
            fig.update_yaxes(tickprefix="$")
            st.plotly_chart(make_chart(fig), use_container_width=True)

    if {"host_name", "number_of_reviews"}.issubset(filtered_df.columns):
        top_review_hosts = (
            filtered_df.groupby("host_name")["number_of_reviews"]
            .mean().nlargest(10).sort_values().reset_index()
        )
        top_review_hosts.columns = ["Host", "Average Reviews"]

        fig = px.bar(
            top_review_hosts,
            x="Average Reviews",
            y="Host",
            orientation="h",
            color="Average Reviews",
            color_continuous_scale="Plasma",
            title="Top Hosts by Average Reviews"
        )
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(make_chart(fig), use_container_width=True)


# =========================================================
# REVIEWS ANALYSIS
# =========================================================
elif dashboard_section == "⭐ Reviews Analysis":

    st.markdown("## ⭐ Review Insights")

    col1, col2 = st.columns(2)

    with col1:
        if {"neighbourhood", "number_of_reviews"}.issubset(filtered_df.columns):
            top_reviews = (
                filtered_df.groupby("neighbourhood")["number_of_reviews"]
                .sum().nlargest(10).sort_values().reset_index()
            )

            fig = px.bar(
                top_reviews,
                x="number_of_reviews",
                y="neighbourhood",
                orientation="h",
                color="number_of_reviews",
                color_continuous_scale="Viridis",
                title="Top 10 Neighbourhoods by Total Reviews"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)

    with col2:
        if {"neighbourhood", "review_rate_number"}.issubset(filtered_df.columns):
            top_rating = (
                filtered_df.groupby("neighbourhood")["review_rate_number"]
                .mean().nlargest(10).sort_values().reset_index()
            )

            fig = px.bar(
                top_rating,
                x="review_rate_number",
                y="neighbourhood",
                orientation="h",
                color="review_rate_number",
                color_continuous_scale="Sunset",
                title="Top 10 Neighbourhoods by Rating"
            )
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(make_chart(fig), use_container_width=True)

    # Price vs reviews
    if {"price", "number_of_reviews"}.issubset(filtered_df.columns):
        scatter_data = filtered_df.dropna(subset=["price", "number_of_reviews"])

        # Sample large datasets to keep chart responsive
        if len(scatter_data) > 10000:
            scatter_data = scatter_data.sample(10000, random_state=42)

        fig = px.scatter(
            scatter_data,
            x="price",
            y="number_of_reviews",
            color="room_type" if "room_type" in scatter_data.columns else None,
            opacity=0.55,
            color_discrete_sequence=PALETTE,
            title="Price vs Number of Reviews"
        )
        fig.update_xaxes(tickprefix="$")
        st.plotly_chart(make_chart(fig), use_container_width=True)


# =========================================================
# OUTLIER ANALYSIS
# =========================================================
elif dashboard_section == "🚨 Outlier Analysis":

    st.markdown("## 🚨 Outlier & Anomaly Insights")

    if "price" in filtered_df.columns:
        price_data = filtered_df.dropna(subset=["price"])

        col1, col2 = st.columns(2)

        with col1:
            fig = px.box(
                price_data,
                y="price",
                points="outliers",
                color_discrete_sequence=["#f97316"],
                title="Price Outliers"
            )
            fig.update_yaxes(tickprefix="$")
            st.plotly_chart(make_chart(fig), use_container_width=True)

        with col2:
            q1 = price_data["price"].quantile(0.25)
            q3 = price_data["price"].quantile(0.75)
            iqr = q3 - q1
            upper_limit = q3 + 1.5 * iqr
            lower_limit = max(0, q1 - 1.5 * iqr)

            outliers = price_data[
                (price_data["price"] < lower_limit) |
                (price_data["price"] > upper_limit)
            ]

            st.metric("Possible Price Outliers", f"{len(outliers):,}")
            st.metric("Upper Outlier Threshold", format_money(upper_limit))
            st.metric("Lower Outlier Threshold", format_money(lower_limit))

        st.markdown("### 🔝 Highest Price Listings")
        st.dataframe(
            price_data.sort_values("price", ascending=False).head(20),
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### 🔻 Lowest Price Listings")
        st.dataframe(
            price_data.sort_values("price", ascending=True).head(20),
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# RAW DATA
# =========================================================
elif dashboard_section == "📋 Raw Data":

    st.markdown("## 📋 Explore Filtered Dataset")

    st.write(f"Rows: **{len(filtered_df):,}** | Columns: **{filtered_df.shape[1]}**")

    st.dataframe(
        filtered_df.head(1000),
        use_container_width=True,
        height=550
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Filtered Dataset",
        data=csv,
        file_name="filtered_airbnb_data.csv",
        mime="text/csv"
    )


# =========================================================
# FOOTER
# =========================================================
st.markdown("---")
st.markdown("""
<div style="text-align:center;color:#64748b;padding:10px">
    🏙️ Airbnb Analytics Dashboard &nbsp;•&nbsp;
    Built with Streamlit & Plotly &nbsp;•&nbsp; Interactive Data Exploration
</div>
""", unsafe_allow_html=True)
