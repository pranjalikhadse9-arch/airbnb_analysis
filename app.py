
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM CSS
# =========================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0b1120, #111827, #17142b);
    color: #F8FAFC;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #1e1b3a);
    border-right: 1px solid #343454;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #E9D5FF !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1e293b, #292449);
    border: 1px solid #47436c;
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.20);
}

div[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

div[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

div[data-testid="stMetricDelta"] {
    color: #A7F3D0 !important;
}

.stSelectbox, .stMultiSelect {
    border-radius: 12px;
}

div[data-testid="stTabs"] button {
    font-weight: bold;
}

div[data-testid="stFileUploader"] {
    background: #1E293B;
    border: 1px dashed #8B5CF6;
    border-radius: 14px;
    padding: 10px;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# HEADER
# =========================================================
st.markdown("""
# 🏡 Airbnb Analytics Studio
### ✨ Interactive data exploration • Pricing • Locations • Reviews
""")

st.markdown(
    "Upload your Airbnb CSV file to explore listings, prices, availability, "
    "hosts and customer reviews through interactive charts."
)

# =========================================================
# FILE UPLOAD
# =========================================================
uploaded_file = st.file_uploader(
    "📂 Upload your Airbnb dataset (CSV)",
    type=["csv"],
    help="Your large CSV file is uploaded directly to this app. It does not need to be stored in GitHub."
)

if uploaded_file is None:
    st.info("👆 Upload your Airbnb CSV file to start exploring.")

    st.markdown("""
    ### 🌟 Dashboard includes
    - 📊 Overview & KPIs
    - 📍 Neighbourhood analysis
    - 💰 Pricing analysis
    - 🏠 Room type analysis
    - 📅 Availability trends
    - 👤 Host analysis
    - ⭐ Reviews & ratings
    - 🚨 Outlier detection
    """)
    st.stop()

# =========================================================
# DATA LOADING
# =========================================================
@st.cache_data(show_spinner="⏳ Loading and cleaning your dataset...")
def load_data(file_bytes):

    df = pd.read_csv(file_bytes, low_memory=False)

    # Normalize column names
    df.columns = df.columns.str.strip()

    # Remove unwanted columns if present
    remove_columns = [
        "id", "lat", "long", "country code", "house_rules"
    ]

    df.drop(
        columns=[c for c in remove_columns if c in df.columns],
        inplace=True,
        errors="ignore"
    )

    # Rename columns
    rename_dict = {
        "host id": "host_id",
        "host name": "host_name",
        "neighbourhood group": "neighbourhood_group",
        "room type": "room_type",
        "Construction year": "Construction_year",
        "service fee": "service_fee",
        "minimum nights": "minimum_nights",
        "number of reviews": "number_of_reviews",
        "last review": "last_review",
        "reviews per month": "reviews_per_month",
        "review rate number": "review_rate_number",
        "calculated host listings count": "calculated_host_listings_count",
        "availability 365": "availability_365"
    }

    df.rename(columns=rename_dict, inplace=True)

    # Clean text columns
    text_columns = [
        "NAME", "host_name", "neighbourhood_group",
        "neighbourhood", "country", "room_type",
        "host_identity_verified", "instant_bookable",
        "cancellation_policy", "license"
    ]

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str).str.strip()

    # Convert numeric columns
    numeric_columns = [
        "price", "service_fee", "minimum_nights",
        "number_of_reviews", "reviews_per_month",
        "review_rate_number", "calculated_host_listings_count",
        "availability_365", "Construction_year"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.replace(r"[$,]", "", regex=True)
                .str.replace(r"\s+", "", regex=True)
            )
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Convert dates
    if "last_review" in df.columns:
        df["last_review"] = pd.to_datetime(
            df["last_review"], errors="coerce"
        )

        df["Year"] = df["last_review"].dt.year
        df["Month"] = df["last_review"].dt.month

        df["Month_Name"] = df["last_review"].dt.month_name()

    # Remove invalid prices
    if "price" in df.columns:
        df.loc[df["price"] < 0, "price"] = np.nan

    # Keep original cleaned dataset
    return df


try:
    df = load_data(uploaded_file.getvalue())
except Exception as e:
    st.error(f"❌ Unable to read the CSV file: {e}")
    st.stop()

# =========================================================
# CHECK DATA
# =========================================================
if df.empty:
    st.error("Your CSV file is empty.")
    st.stop()

st.success(f"✅ Dataset loaded successfully: {df.shape[0]:,} rows × {df.shape[1]:,} columns")

# =========================================================
# HELPERS
# =========================================================
def has_col(column):
    return column in df.columns

def safe_num(column):
    if column in df.columns:
        return pd.to_numeric(df[column], errors="coerce")
    return pd.Series(dtype=float)

def money(value):
    if pd.isna(value):
        return "N/A"
    return f"${value:,.2f}"

def chart_theme(fig, height=420):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="#E5E7EB",
            family="Arial",
            size=12
        ),
        title_font=dict(
            color="#C4B5FD",
            size=18
        ),
        margin=dict(l=25, r=25, t=65, b=45),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E5E7EB")
        )
    )

    fig.update_xaxes(
        gridcolor="rgba(148,163,184,0.15)",
        zerolinecolor="rgba(148,163,184,0.2)"
    )

    fig.update_yaxes(
        gridcolor="rgba(148,163,184,0.15)",
        zerolinecolor="rgba(148,163,184,0.2)"
    )

    return fig

def show_chart(fig, key=None):
    chart_theme(fig)
    st.plotly_chart(
        fig,
        use_container_width=True,
        key=key,
        config={
            "displayModeBar": True,
            "displaylogo": False,
            "scrollZoom": True
        }
    )

def dropdown_filter(data, column, label):
    if column not in data.columns:
        return data

    options = sorted(
        data[column].dropna().astype(str).unique().tolist()
    )

    selected = st.sidebar.selectbox(
        label,
        ["All"] + options,
        key=f"filter_{column}"
    )

    if selected != "All":
        data = data[data[column].astype(str) == selected]

    return data

# =========================================================
# SIDEBAR
# =========================================================
st.sidebar.markdown("# 🎛️ Dashboard Controls")
st.sidebar.markdown("### 🔎 Filters")

filtered_df = df.copy()

# Categorical dropdown filters
filter_columns = [
    ("neighbourhood_group", "📍 Neighbourhood Group"),
    ("neighbourhood", "🏙️ Neighbourhood"),
    ("room_type", "🏠 Room Type"),
    ("host_identity_verified", "🪪 Host Verified"),
    ("instant_bookable", "⚡ Instant Bookable"),
    ("cancellation_policy", "📋 Cancellation Policy")
]

for column, label in filter_columns:
    filtered_df = dropdown_filter(filtered_df, column, label)

# Price filter
if "price" in filtered_df.columns:

    valid_prices = filtered_df["price"].dropna()

    if len(valid_prices) > 0:

        min_price = int(max(0, valid_prices.min()))
        max_price = int(valid_prices.max())

        if min_price < max_price:

            price_range = st.sidebar.slider(
                "💰 Price Range",
                min_value=min_price,
                max_value=max_price,
                value=(min_price, max_price)
            )

            filtered_df = filtered_df[
                filtered_df["price"].between(
                    price_range[0], price_range[1]
                )
            ]

st.sidebar.markdown("---")

st.sidebar.markdown("### 📊 Chart Controls")

top_n = st.sidebar.selectbox(
    "🏆 Number of top categories",
    [5, 10, 15, 20],
    index=1
)

# Reset filters hint
st.sidebar.caption("💡 Choose All to remove a filter.")

# =========================================================
# DATA SUMMARY
# =========================================================
total_listings = len(filtered_df)

avg_price = (
    filtered_df["price"].mean()
    if has_col("price") else 0
)

avg_availability = (
    filtered_df["availability_365"].mean()
    if has_col("availability_365") else 0
)

total_hosts = (
    filtered_df["host_id"].nunique()
    if has_col("host_id") else
    filtered_df["host_name"].nunique()
    if has_col("host_name") else 0
)

total_reviews = (
    filtered_df["number_of_reviews"].sum()
    if has_col("number_of_reviews") else 0
)

avg_rating = (
    filtered_df["review_rate_number"].mean()
    if has_col("review_rate_number") else 0
)

# =========================================================
# KPI CARDS
# =========================================================
st.markdown("## 📌 Airbnb Snapshot")

k1, k2, k3, k4, k5, k6 = st.columns(6)

k1.metric("🏡 Listings", f"{total_listings:,}")
k2.metric("💰 Average Price", money(avg_price))
k3.metric("📅 Avg Availability", f"{avg_availability:,.1f} days")
k4.metric("👤 Total Hosts", f"{total_hosts:,}")
k5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")
k6.metric("🌟 Avg Rating", f"{avg_rating:.2f}/5")

st.markdown("---")

if filtered_df.empty:
    st.warning("⚠️ No data available for the selected filters.")
    st.stop()

# =========================================================
# TABS
# =========================================================
tabs = st.tabs([
    "🌟 Overview",
    "📍 Location",
    "💰 Pricing",
    "📅 Availability",
    "👥 Hosts & Reviews",
    "🚨 Outliers",
    "📋 Data Explorer"
])

# =========================================================
# OVERVIEW TAB
# =========================================================
with tabs[0]:

    st.markdown("## 🌟 Overall Airbnb Insights")

    c1, c2 = st.columns(2)

    # Listings by neighbourhood group
    with c1:
        if has_col("neighbourhood_group"):

            group_counts = (
                filtered_df["neighbourhood_group"]
                .value_counts()
                .head(top_n)
                .reset_index()
            )

            group_counts.columns = ["Neighbourhood Group", "Listings"]

            fig = px.bar(
                group_counts,
                x="Neighbourhood Group",
                y="Listings",
                color="Neighbourhood Group",
                text="Listings",
                color_discrete_sequence=px.colors.qualitative.Bold,
                title="🏙️ Listings by Neighbourhood Group"
            )

            fig.update_traces(textposition="outside")
            show_chart(fig, "overview_groups")

    # Room type distribution
    with c2:
        if has_col("room_type"):

            room_counts = filtered_df["room_type"].value_counts().reset_index()
            room_counts.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_counts,
                names="Room Type",
                values="Listings",
                hole=0.55,
                color_discrete_sequence=px.colors.qualitative.Pastel,
                title="🏠 Room Type Distribution"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="label+percent"
            )

            show_chart(fig, "overview_room_types")

    c3, c4 = st.columns(2)

    # Price distribution
    with c3:
        if has_col("price"):

            price_data = filtered_df["price"].dropna()

            fig = px.histogram(
                price_data,
                nbins=40,
                title="💸 Price Distribution",
                labels={"value": "Price ($)", "count": "Listings"},
                color_discrete_sequence=["#A78BFA"]
            )

            show_chart(fig, "overview_price")

    # Reviews by room type
    with c4:
        if has_col("room_type") and has_col("number_of_reviews"):

            reviews_room = (
                filtered_df.groupby("room_type")["number_of_reviews"]
                .mean()
                .reset_index()
                .sort_values("number_of_reviews", ascending=False)
            )

            fig = px.bar(
                reviews_room,
                x="room_type",
                y="number_of_reviews",
                color="room_type",
                text_auto=".2f",
                title="⭐ Average Reviews by Room Type",
                color_discrete_sequence=px.colors.qualitative.Vivid
            )

            show_chart(fig, "overview_reviews")

# =========================================================
# LOCATION TAB
# =========================================================
with tabs[1]:

    st.markdown("## 📍 Location Intelligence")

    c1, c2 = st.columns(2)

    with c1:
        if has_col("neighbourhood_group"):

            listing_groups = (
                filtered_df["neighbourhood_group"]
                .value_counts()
                .head(top_n)
                .reset_index()
            )

            listing_groups.columns = ["Area", "Listings"]

            fig = px.bar(
                listing_groups.sort_values("Listings"),
                x="Listings",
                y="Area",
                orientation="h",
                color="Listings",
                color_continuous_scale="Purples",
                text="Listings",
                title="🏆 Most Listings by Area"
            )

            show_chart(fig, "location_listings")

    with c2:
        if has_col("neighbourhood") and has_col("price"):

            avg_area_price = (
                filtered_df.groupby("neighbourhood")["price"]
                .mean()
                .nlargest(top_n)
                .sort_values()
                .reset_index()
            )

            fig = px.bar(
                avg_area_price,
                x="price",
                y="neighbourhood",
                orientation="h",
                color="price",
                color_continuous_scale="Sunset",
                text_auto=".2f",
                title="💰 Top Neighbourhoods by Average Price"
            )

            show_chart(fig, "location_price")

    c3, c4 = st.columns(2)

    with c3:
        if has_col("neighbourhood") and has_col("number_of_reviews"):

            popular_area = (
                filtered_df.groupby("neighbourhood")["number_of_reviews"]
                .sum()
                .nlargest(top_n)
                .sort_values()
                .reset_index()
            )

            fig = px.bar(
                popular_area,
                x="number_of_reviews",
                y="neighbourhood",
                orientation="h",
                color="number_of_reviews",
                color_continuous_scale="Teal",
                title="💬 Most Reviewed Neighbourhoods"
            )

            show_chart(fig, "location_reviews")

    with c4:
        if has_col("neighbourhood_group") and has_col("room_type"):

            room_area = (
                filtered_df.groupby(["neighbourhood_group", "room_type"])
                .size()
                .reset_index(name="Listings")
            )

            fig = px.bar(
                room_area,
                x="neighbourhood_group",
                y="Listings",
                color="room_type",
                barmode="stack",
                title="🏠 Room Type by Neighbourhood",
                color_discrete_sequence=px.colors.qualitative.Bold
            )

            show_chart(fig, "location_room_types")

# =========================================================
# PRICING TAB
# =========================================================
with tabs[2]:

    st.markdown("## 💰 Pricing & Revenue Insights")

    c1, c2 = st.columns(2)

    with c1:
        if has_col("neighbourhood_group") and has_col("price"):

            group_price = (
                filtered_df.groupby("neighbourhood_group")["price"]
                .mean()
                .sort_values(ascending=False)
                .reset_index()
            )

            fig = px.bar(
                group_price,
                x="neighbourhood_group",
                y="price",
                color="price",
                color_continuous_scale="Plasma",
                text_auto=".2f",
                title="💵 Average Price by Neighbourhood Group"
            )

            show_chart(fig, "pricing_area")

    with c2:
        if has_col("room_type") and has_col("price"):

            room_price = (
                filtered_df.groupby("room_type")["price"]
                .mean()
                .sort_values(ascending=False)
                .reset_index()
            )

            fig = px.bar(
                room_price,
                x="room_type",
                y="price",
                color="room_type",
                text_auto=".2f",
                color_discrete_sequence=px.colors.qualitative.Pastel,
                title="🏠 Average Price by Room Type"
            )

            show_chart(fig, "pricing_room")

    c3, c4 = st.columns(2)

    with c3:
        if has_col("price"):

            fig = px.box(
                filtered_df,
                y="price",
                points=False,
                title="📦 Price Spread",
                color_discrete_sequence=["#F472B6"]
            )

            show_chart(fig, "pricing_box")

    with c4:
        if has_col("price") and has_col("service_fee"):

            fig = px.scatter(
                filtered_df.sample(min(5000, len(filtered_df)), random_state=42),
                x="price",
                y="service_fee",
                color="room_type" if has_col("room_type") else None,
                opacity=0.65,
                title="💳 Price vs Service Fee",
                color_discrete_sequence=px.colors.qualitative.Vivid
            )

            show_chart(fig, "pricing_scatter")

    # Correlation heatmap
    corr_cols = [
        "price", "service_fee", "minimum_nights",
        "number_of_reviews", "reviews_per_month",
        "review_rate_number", "availability_365",
        "calculated_host_listings_count"
    ]

    available_corr_cols = [
        c for c in corr_cols if c in filtered_df.columns
    ]

    if len(available_corr_cols) >= 2:

        corr = filtered_df[available_corr_cols].corr()

        fig = px.imshow(
            corr,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu",
            zmin=-1,
            zmax=1,
            title="🔥 Correlation Heatmap"
        )

        show_chart(fig, "pricing_corr")

# =========================================================
# AVAILABILITY TAB
# =========================================================
with tabs[3]:

    st.markdown("## 📅 Availability Insights")

    c1, c2 = st.columns(2)

    with c1:
        if has_col("Month") and has_col("availability_365"):

            month_data = (
                filtered_df.groupby("Month")["availability_365"]
                .mean()
                .reset_index()
            )

            month_names = {
                1:"Jan", 2:"Feb", 3:"Mar", 4:"Apr",
                5:"May", 6:"Jun", 7:"Jul", 8:"Aug",
                9:"Sep", 10:"Oct", 11:"Nov", 12:"Dec"
            }

            month_data["Month_Name"] = month_data["Month"].map(month_names)

            fig = px.line(
                month_data,
                x="Month_Name",
                y="availability_365",
                markers=True,
                title="📈 Monthly Average Availability",
                color_discrete_sequence=["#C084FC"]
            )

            fig.update_traces(
                line=dict(width=4),
                marker=dict(size=9)
            )

            show_chart(fig, "availability_month")

    with c2:
        if has_col("Year") and has_col("availability_365"):

            yearly = (
                filtered_df.groupby("Year")["availability_365"]
                .mean()
                .reset_index()
                .dropna()
            )

            fig = px.area(
                yearly,
                x="Year",
                y="availability_365",
                markers=True,
                title="🗓️ Average Availability by Review Year",
                color_discrete_sequence=["#38BDF8"]
            )

            show_chart(fig, "availability_year")

    c3, c4 = st.columns(2)

    with c3:
        if has_col("availability_365"):

            fig = px.histogram(
                filtered_df,
                x="availability_365",
                nbins=30,
                title="📊 Availability Distribution",
                color_discrete_sequence=["#2DD4BF"]
            )

            show_chart(fig, "availability_distribution")

    with c4:
        if has_col("availability_365") and has_col("room_type"):

            room_avail = (
                filtered_df.groupby("room_type")["availability_365"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                room_avail,
                x="room_type",
                y="availability_365",
                color="room_type",
                title="🏠 Availability by Room Type",
                color_discrete_sequence=px.colors.qualitative.Bold
            )

            show_chart(fig, "availability_room")

# =========================================================
# HOSTS & REVIEWS TAB
# =========================================================
with tabs[4]:

    st.markdown("## 👥 Host & Customer Insights")

    c1, c2 = st.columns(2)

    with c1:
        if has_col("host_name"):

            host_counts = (
                filtered_df["host_name"]
                .value_counts()
                .head(top_n)
                .sort_values()
                .reset_index()
            )

            host_counts.columns = ["Host", "Listings"]

            fig = px.bar(
                host_counts,
                x="Listings",
                y="Host",
                orientation="h",
                color="Listings",
                color_continuous_scale="Turbo",
                title="🏆 Top Hosts by Number of Listings"
            )

            show_chart(fig, "hosts_top")

    with c2:
        if has_col("host_identity_verified") and has_col("review_rate_number"):

            verified_rating = (
                filtered_df.groupby("host_identity_verified")["review_rate_number"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                verified_rating,
                x="host_identity_verified",
                y="review_rate_number",
                color="host_identity_verified",
                text_auto=".2f",
                title="🪪 Rating by Host Verification Status",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )

            show_chart(fig, "hosts_verified")

    c3, c4 = st.columns(2)

    with c3:
        if has_col("neighbourhood") and has_col("number_of_reviews"):

            rating_area = (
                filtered_df.groupby("neighbourhood")["number_of_reviews"]
                .mean()
                .nlargest(top_n)
                .sort_values()
                .reset_index()
            )

            fig = px.bar(
                rating_area,
                x="number_of_reviews",
                y="neighbourhood",
                orientation="h",
                color="number_of_reviews",
                color_continuous_scale="Mint",
                title="⭐ Average Reviews by Neighbourhood"
            )

            show_chart(fig, "reviews_area")

    with c4:
        if has_col("room_type") and has_col("review_rate_number"):

            room_rating = (
                filtered_df.groupby("room_type")["review_rate_number"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                room_rating,
                x="room_type",
                y="review_rate_number",
                color="room_type",
                title="🌟 Average Rating by Room Type",
                color_discrete_sequence=px.colors.qualitative.Vivid
            )

            show_chart(fig, "reviews_room")

    # Reviews vs price
    if has_col("number_of_reviews") and has_col("price"):

        scatter_data = filtered_df.sample(
            min(5000, len(filtered_df)),
            random_state=42
        )

        fig = px.scatter(
            scatter_data,
            x="price",
            y="number_of_reviews",
            color="room_type" if has_col("room_type") else None,
            hover_data=[
                c for c in ["NAME", "neighbourhood", "review_rate_number"]
                if c in scatter_data.columns
            ],
            opacity=0.65,
            title="💬 Price vs Number of Reviews",
            color_discrete_sequence=px.colors.qualitative.Bold
        )

        show_chart(fig, "reviews_scatter")

# =========================================================
# OUTLIERS TAB
# =========================================================
with tabs[5]:

    st.markdown("## 🚨 Outlier & Anomaly Detection")

    if has_col("price"):

        price_clean = filtered_df["price"].dropna()

        if len(price_clean) > 0:

            q1 = price_clean.quantile(0.25)
            q3 = price_clean.quantile(0.75)
            iqr = q3 - q1

            lower_limit = max(0, q1 - 1.5 * iqr)
            upper_limit = q3 + 1.5 * iqr

            outliers = filtered_df[
                (filtered_df["price"] < lower_limit) |
                (filtered_df["price"] > upper_limit)
            ]

            o1, o2, o3 = st.columns(3)

            o1.metric("Lower Bound", money(lower_limit))
            o2.metric("Upper Bound", money(upper_limit))
            o3.metric("🚨 Outliers Found", f"{len(outliers):,}")

            c1, c2 = st.columns(2)

            with c1:
                fig = px.box(
                    filtered_df,
                    y="price",
                    points="outliers",
                    title="📦 Price Outlier Box Plot",
                    color_discrete_sequence=["#FB923C"]
                )

                show_chart(fig, "outlier_box")

            with c2:
                fig = px.histogram(
                    filtered_df,
                    x="price",
                    nbins=50,
                    title="💸 Price Distribution with Outliers",
                    color_discrete_sequence=["#F472B6"]
                )

                show_chart(fig, "outlier_hist")

            st.markdown("### 🔎 Outlier Listings")

            columns_to_show = [
                c for c in [
                    "NAME", "host_name", "neighbourhood",
                    "room_type", "price", "service_fee",
                    "number_of_reviews", "availability_365"
                ]
                if c in outliers.columns
            ]

            st.dataframe(
                outliers[columns_to_show].sort_values(
                    "price", ascending=False
                ),
                use_container_width=True,
                height=400
            )

            st.download_button(
                "⬇️ Download Outlier Data",
                outliers[columns_to_show].to_csv(index=False),
                file_name="airbnb_outliers.csv",
                mime="text/csv"
            )

# =========================================================
# DATA EXPLORER TAB
# =========================================================
with tabs[6]:

    st.markdown("## 📋 Dataset Explorer")

    st.markdown("### 👀 Preview Data")

    st.dataframe(
        filtered_df.head(1000),
        use_container_width=True,
        height=450
    )

    st.caption("Showing first 1,000 rows to keep the dashboard responsive.")

    st.markdown("### 🧩 Select Columns")

    selected_columns = st.multiselect(
        "Choose columns to view",
        options=filtered_df.columns.tolist(),
        default=filtered_df.columns.tolist()[:8]
    )

    if selected_columns:

        st.dataframe(
            filtered_df[selected_columns].head(1000),
            use_container_width=True
        )

    st.markdown("### 📊 Missing Values")

    missing = (
        filtered_df.isnull().sum()
        .reset_index()
    )

    missing.columns = ["Column", "Missing Values"]

    missing = missing[missing["Missing Values"] > 0]

    if not missing.empty:

        fig = px.bar(
            missing.sort_values("Missing Values", ascending=False).head(20),
            x="Column",
            y="Missing Values",
            color="Missing Values",
            color_continuous_scale="Sunset",
            title="🧹 Missing Values by Column"
        )

        show_chart(fig, "missing_values")

    else:
        st.success("🎉 No missing values found in the selected dataset.")

    st.markdown("### 📥 Download Filtered Data")

    st.download_button(
        "⬇️ Download Filtered Dataset",
        filtered_df.to_csv(index=False),
        file_name="airbnb_filtered_data.csv",
        mime="text/csv"
    )

# =========================================================
# FOOTER
# =========================================================
st.markdown("---")

st.markdown("""
<div style="text-align:center;color:#A5B4FC;">
    🏡 Airbnb Analytics Studio
    <br>
    Built with Python • Streamlit • Plotly
    <br>
    ✨ Explore • Analyze • Discover
</div>
""", unsafe_allow_html=True)
