
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0B1020, #151A30, #20203B);
    color: white;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #151A30, #252044);
}

.main-title {
    font-size: 38px;
    font-weight: 900;
    text-align: center;
    color: #C4B5FD;
    padding: 12px;
}

.subtitle {
    text-align: center;
    color: #A5B4FC;
    font-size: 16px;
    margin-bottom: 25px;
}

.kpi-card {
    background: linear-gradient(135deg, #292653, #39316C);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #6656A5;
    text-align: center;
    box-shadow: 0 5px 18px rgba(0,0,0,0.25);
    margin-bottom: 12px;
}

.kpi-label {
    color: #C4B5FD;
    font-size: 14px;
    font-weight: 600;
}

.kpi-value {
    color: white;
    font-size: 27px;
    font-weight: 900;
    margin-top: 8px;
}

.section-title {
    color: #C4B5FD;
    font-size: 24px;
    font-weight: 800;
    padding: 10px 0;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #292653, #39316C);
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #6656A5;
}

.stTabs [data-baseweb="tab"] {
    color: #C4B5FD;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# PLOTLY THEME
# ==========================================

COLORS = [
    "#A78BFA", "#38BDF8", "#F472B6",
    "#FBBF24", "#34D399", "#FB7185",
    "#818CF8", "#2DD4BF", "#C084FC"
]

def style_chart(fig, height=420):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(20,25,48,0.75)",
        font=dict(
            family="Arial",
            size=12,
            color="#E5E7EB"
        ),
        title_font=dict(
            size=19,
            color="#C4B5FD"
        ),
        margin=dict(l=25, r=25, t=65, b=35),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="#292653",
            font_size=13
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="rgba(255,255,255,0.10)",
        zeroline=False
    )

    return fig


# ==========================================
# DATA CLEANING FUNCTIONS
# ==========================================

@st.cache_data(show_spinner=False)
def load_data(file_bytes):

    import io

    df = pd.read_csv(
        io.BytesIO(file_bytes),
        low_memory=False
    )

    # Standardize column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    # Remove unnecessary columns
    df = df.drop(
        columns=[
            "id", "lat", "long", "country_code",
            "house_rules"
        ],
        errors="ignore"
    )

    # Convert numeric columns
    numeric_cols = [
        "price",
        "service_fee",
        "construction_year",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "review_rate_number",
        "calculated_host_listings_count",
        "availability_365"
    ]

    for col in numeric_cols:
        if col in df.columns:

            df[col] = pd.to_numeric(
                df[col].astype(str)
                .str.replace(r"[$,]", "", regex=True)
                .str.strip(),
                errors="coerce"
            )

    # Convert date
    if "last_review" in df.columns:
        df["last_review"] = pd.to_datetime(
            df["last_review"],
            errors="coerce"
        )

    # Fill missing categorical values
    categorical_cols = df.select_dtypes(
        include=["object", "category"]
    ).columns

    for col in categorical_cols:
        df[col] = df[col].fillna("Unknown")

    # Fill numeric missing values with median
    for col in numeric_cols:
        if col in df.columns:
            if df[col].notna().any():
                df[col] = df[col].fillna(
                    df[col].median()
                )

    # Correct neighbourhood names
    if "neighbourhood_group" in df.columns:
        df["neighbourhood_group"] = (
            df["neighbourhood_group"]
            .replace({
                "brookln": "Brooklyn",
                "manhatan": "Manhattan"
            })
        )

    # Remove invalid negative values
    for col in [
        "price", "service_fee", "minimum_nights",
        "number_of_reviews", "reviews_per_month",
        "availability_365"
    ]:
        if col in df.columns:
            df.loc[df[col] < 0, col] = np.nan

    # Create date features
    if "last_review" in df.columns:
        df["year"] = df["last_review"].dt.year
        df["month"] = df["last_review"].dt.month
        df["month_name"] = df["last_review"].dt.month_name()

    return df


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def has_columns(data, columns):
    return all(col in data.columns for col in columns)


def top_bar(data, x, y, title, color=None, horizontal=False):

    if data.empty:
        st.info("No data available for this chart.")
        return

    if horizontal:
        fig = px.bar(
            data,
            x=y,
            y=x,
            orientation="h",
            color=x,
            color_discrete_sequence=COLORS,
            title=title,
            text_auto=".2s"
        )
    else:
        fig = px.bar(
            data,
            x=x,
            y=y,
            color=color if color else x,
            color_discrete_sequence=COLORS,
            title=title,
            text_auto=".2s"
        )

    fig.update_traces(
        marker_line_width=0,
        textposition="outside"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


def metric_card(label, value, icon):

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{icon} {label}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🏡 AIRBNB DATA ANALYTICS</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">✨ Interactive Business Intelligence Dashboard | '
    'Explore • Analyze • Visualize ✨</div>',
    unsafe_allow_html=True
)


# ==========================================
# SIDEBAR - FILE UPLOAD
# ==========================================

st.sidebar.markdown("# 🏡 Airbnb Analytics")

st.sidebar.markdown("### 📂 Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload Airbnb CSV File",
    type=["csv"],
    help="Upload your Airbnb_Open_Data.csv file here."
)

if uploaded_file is None:

    st.markdown("## 👋 Welcome to Airbnb Analytics!")

    st.info(
        "📂 Please upload your Airbnb CSV dataset using "
        "the upload button in the left sidebar."
    )

    st.markdown("""
    ### ✨ Dashboard Features

    - 📊 Overall Airbnb performance
    - 📍 Neighbourhood analysis
    - 💰 Pricing analysis
    - 🛏️ Room type analysis
    - 📅 Availability trends
    - ⭐ Reviews and ratings
    - 👨‍💼 Host performance
    - 🔍 Interactive filters
    """)

    st.stop()


# ==========================================
# LOAD DATASET
# ==========================================

try:

    with st.spinner("🚀 Loading and cleaning your dataset..."):

        df = load_data(uploaded_file.getvalue())

    st.sidebar.success("✅ Dataset Loaded Successfully!")

except Exception as e:

    st.error(f"❌ Error loading CSV: {e}")
    st.stop()


if df.empty:
    st.error("Your uploaded CSV is empty.")
    st.stop()


st.sidebar.markdown("---")
st.sidebar.markdown("### 📌 Dataset Information")

st.sidebar.write(f"📄 Rows: {len(df):,}")
st.sidebar.write(f"📊 Columns: {len(df.columns):,}")
st.sidebar.write(
    f"💾 Size: {uploaded_file.size / (1024 * 1024):.2f} MB"
)


# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎯 Dashboard Filters")

filtered_df = df.copy()

if "neighbourhood_group" in df.columns:

    neighbourhood_options = sorted(
        df["neighbourhood_group"].dropna().unique().tolist()
    )

    selected_neighbourhood = st.sidebar.multiselect(
        "📍 Select Neighbourhood Group",
        neighbourhood_options,
        default=neighbourhood_options
    )

    filtered_df = filtered_df[
        filtered_df["neighbourhood_group"].isin(
            selected_neighbourhood
        )
    ]


if "room_type" in df.columns:

    room_options = sorted(
        df["room_type"].dropna().unique().tolist()
    )

    selected_room = st.sidebar.multiselect(
        "🛏️ Select Room Type",
        room_options,
        default=room_options
    )

    filtered_df = filtered_df[
        filtered_df["room_type"].isin(selected_room)
    ]


if "price" in df.columns and not df["price"].dropna().empty:

    min_price = float(df["price"].min())
    max_price = float(df["price"].max())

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

st.sidebar.caption(
    "💜 Airbnb Data Analytics Dashboard | Built with Python & Streamlit"
)


if filtered_df.empty:
    st.warning("No records match your selected filters.")
    st.stop()


# ==========================================
# KPI CALCULATIONS
# ==========================================

total_listings = len(filtered_df)

avg_price = (
    filtered_df["price"].mean()
    if "price" in filtered_df.columns else 0
)

avg_availability = (
    filtered_df["availability_365"].mean()
    if "availability_365" in filtered_df.columns else 0
)

total_hosts = (
    filtered_df["host_id"].nunique()
    if "host_id" in filtered_df.columns else 0
)

total_reviews = (
    filtered_df["number_of_reviews"].sum()
    if "number_of_reviews" in filtered_df.columns else 0
)


st.markdown('<div class="section-title">📊 Overall Performance</div>',
            unsafe_allow_html=True)

k1, k2, k3, k4, k5 = st.columns(5)

with k1:
    metric_card("Total Listings", f"{total_listings:,}", "🏡")

with k2:
    metric_card("Average Price", f"${avg_price:,.0f}", "💰")

with k3:
    metric_card("Avg Availability", f"{avg_availability:.1f}", "📅")

with k4:
    metric_card("Total Hosts", f"{total_hosts:,}", "👨‍💼")

with k5:
    metric_card("Total Reviews", f"{total_reviews:,.0f}", "⭐")


st.markdown("---")


# ==========================================
# TABS
# ==========================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏠 Overview",
    "📍 Location",
    "💰 Pricing",
    "📅 Availability",
    "👨‍💼 Hosts",
    "⭐ Reviews"
])


# ==========================================
# TAB 1 - OVERVIEW
# ==========================================

with tab1:

    st.markdown("### 🌟 Airbnb Business Overview")

    col1, col2 = st.columns(2)

    with col1:

        if "room_type" in filtered_df.columns:

            room_count = (
                filtered_df["room_type"]
                .value_counts()
                .reset_index()
            )

            room_count.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_count,
                names="Room Type",
                values="Listings",
                hole=0.55,
                title="🛏️ Room Type Distribution",
                color_discrete_sequence=COLORS
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

    with col2:

        if "neighbourhood_group" in filtered_df.columns:

            ng = (
                filtered_df["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            ng.columns = ["Neighbourhood", "Listings"]

            top_bar(
                ng,
                "Neighbourhood",
                "Listings",
                "📍 Listings Across Neighbourhood Groups"
            )

    col1, col2 = st.columns(2)

    with col1:

        if has_columns(filtered_df, ["price", "room_type"]):

            room_price = (
                filtered_df.groupby("room_type")["price"]
                .mean()
                .reset_index()
                .sort_values("price", ascending=False)
            )

            top_bar(
                room_price,
                "room_type",
                "price",
                "💰 Average Price by Room Type"
            )

    with col2:

        if has_columns(filtered_df, ["neighbourhood_group", "price"]):

            group_price = (
                filtered_df.groupby("neighbourhood_group")["price"]
                .mean()
                .reset_index()
                .sort_values("price", ascending=False)
            )

            top_bar(
                group_price,
                "neighbourhood_group",
                "price",
                "🏙️ Average Price by Neighbourhood"
            )

    st.markdown("### 📋 Dataset Preview")

    st.dataframe(
        filtered_df.head(100),
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# TAB 2 - LOCATION ANALYSIS
# ==========================================

with tab2:

    st.markdown("### 📍 Location & Neighbourhood Analysis")

    if "neighbourhood" in filtered_df.columns:

        col1, col2 = st.columns(2)

        with col1:

            top_neighbourhoods = (
                filtered_df["neighbourhood"]
                .value_counts()
                .head(10)
                .reset_index()
            )

            top_neighbourhoods.columns = [
                "Neighbourhood", "Listings"
            ]

            fig = px.bar(
                top_neighbourhoods,
                x="Listings",
                y="Neighbourhood",
                orientation="h",
                color="Listings",
                color_continuous_scale="Purples",
                title="🏆 Top 10 Neighbourhoods by Listings",
                text_auto=True
            )

            fig.update_layout(yaxis=dict(autorange="reversed"))

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with col2:

            if "number_of_reviews" in filtered_df.columns:

                most_reviews = (
                    filtered_df.groupby("neighbourhood")[
                        "number_of_reviews"
                    ].sum()
                    .nlargest(10)
                    .reset_index()
                )

                fig = px.bar(
                    most_reviews,
                    x="neighbourhood",
                    y="number_of_reviews",
                    color="number_of_reviews",
                    color_continuous_scale="Teal",
                    title="⭐ Top 10 Neighbourhoods by Reviews",
                    text_auto=".2s"
                )

                fig.update_layout(xaxis_tickangle=-45)

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True
                )

        if has_columns(
            filtered_df,
            ["neighbourhood_group", "room_type"]
        ):

            room_group = (
                filtered_df.groupby(
                    ["neighbourhood_group", "room_type"]
                ).size()
                .reset_index(name="Listings")
            )

            fig = px.bar(
                room_group,
                x="neighbourhood_group",
                y="Listings",
                color="room_type",
                barmode="group",
                title="🛏️ Room Types by Neighbourhood Group",
                color_discrete_sequence=COLORS
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        if has_columns(filtered_df, ["neighbourhood", "price"]):

            neighbourhood_price = (
                filtered_df.groupby("neighbourhood")["price"]
                .mean()
                .nlargest(10)
                .reset_index()
            )

            top_bar(
                neighbourhood_price,
                "neighbourhood",
                "price",
                "💰 Top 10 Neighbourhoods by Average Price",
                horizontal=True
            )

    else:
        st.info("Neighbourhood column not available.")


# ==========================================
# TAB 3 - PRICING ANALYSIS
# ==========================================

with tab3:

    st.markdown("### 💰 Airbnb Pricing Analysis")

    if "price" in filtered_df.columns:

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                filtered_df,
                x="price",
                nbins=40,
                title="💰 Price Distribution",
                color_discrete_sequence=["#A78BFA"]
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with col2:

            fig = px.box(
                filtered_df,
                y="price",
                color_discrete_sequence=["#F472B6"],
                title="📦 Price Outlier Analysis",
                points="outliers"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        if "room_type" in filtered_df.columns:

            room_price = (
                filtered_df.groupby("room_type")["price"]
                .mean()
                .reset_index()
                .sort_values("price", ascending=False)
            )

            top_bar(
                room_price,
                "room_type",
                "price",
                "🛏️ Average Price by Room Type"
            )

        if has_columns(
            filtered_df,
            ["neighbourhood_group", "price"]
        ):

            group_price = (
                filtered_df.groupby("neighbourhood_group")["price"]
                .mean()
                .reset_index()
                .sort_values("price", ascending=False)
            )

            col1, col2 = st.columns(2)

            with col1:

                top_bar(
                    group_price,
                    "neighbourhood_group",
                    "price",
                    "🔝 Highest Average Price"
                )

            with col2:

                lowest = group_price.sort_values(
                    "price", ascending=True
                )

                top_bar(
                    lowest,
                    "neighbourhood_group",
                    "price",
                    "🔻 Lowest Average Price"
                )

        # Correlation analysis
        corr_cols = [
            "price", "service_fee", "minimum_nights",
            "number_of_reviews", "reviews_per_month",
            "review_rate_number",
            "calculated_host_listings_count",
            "availability_365"
        ]

        corr_cols = [
            c for c in corr_cols
            if c in filtered_df.columns
        ]

        if len(corr_cols) >= 2:

            corr = filtered_df[corr_cols].corr()

            fig = px.imshow(
                corr,
                text_auto=".2f",
                color_continuous_scale="Purples",
                aspect="auto",
                title="🔥 Correlation Heatmap"
            )

            st.plotly_chart(
                style_chart(fig, 550),
                use_container_width=True
            )

    else:
        st.info("Price column not available.")


# ==========================================
# TAB 4 - AVAILABILITY ANALYSIS
# ==========================================

with tab4:

    st.markdown("### 📅 Airbnb Availability Analysis")

    if "availability_365" in filtered_df.columns:

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                filtered_df,
                x="availability_365",
                nbins=35,
                title="📅 Availability Distribution",
                color_discrete_sequence=["#38BDF8"]
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with col2:

            fig = px.box(
                filtered_df,
                y="availability_365",
                title="📦 Availability Outliers",
                color_discrete_sequence=["#34D399"]
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        if "neighbourhood" in filtered_df.columns:

            neighbourhood_availability = (
                filtered_df.groupby("neighbourhood")[
                    "availability_365"
                ].mean()
                .nlargest(10)
                .reset_index()
            )

            top_bar(
                neighbourhood_availability,
                "neighbourhood",
                "availability_365",
                "🏆 Top 10 Neighbourhoods by Availability",
                horizontal=True
            )

        if "last_review" in filtered_df.columns:

            date_data = filtered_df.dropna(
                subset=["last_review"]
            ).copy()

            if not date_data.empty:

                yearly = (
                    date_data.groupby(
                        date_data["last_review"].dt.year
                    )["availability_365"]
                    .mean()
                    .reset_index()
                )

                yearly.columns = ["Year", "Average Availability"]

                fig = px.line(
                    yearly,
                    x="Year",
                    y="Average Availability",
                    markers=True,
                    title="📈 Average Availability by Last Review Year",
                    color_discrete_sequence=["#C084FC"]
                )

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True
                )

                monthly = (
                    date_data.groupby(
                        date_data["last_review"].dt.month
                    )["availability_365"]
                    .mean()
                    .reset_index()
                )

                monthly.columns = [
                    "Month", "Average Availability"
                ]

                monthly["Month"] = pd.to_datetime(
                    monthly["Month"],
                    format="%m"
                ).dt.month_name()

                fig = px.line(
                    monthly,
                    x="Month",
                    y="Average Availability",
                    markers=True,
                    title="📆 Availability by Month of Last Review",
                    color_discrete_sequence=["#F472B6"]
                )

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True
                )

                st.caption(
                    "Note: These charts use the date of the last review, "
                    "not actual historical daily availability."
                )

    else:
        st.info("Availability column not available.")


# ==========================================
# TAB 5 - HOST ANALYSIS
# ==========================================

with tab5:

    st.markdown("### 👨‍💼 Host Performance Analysis")

    if "host_name" in filtered_df.columns:

        host_listings = (
            filtered_df.groupby("host_name")
            .size()
            .sort_values(ascending=False)
            .head(10)
            .reset_index(name="Listings")
        )

        fig = px.bar(
            host_listings,
            x="host_name",
            y="Listings",
            color="Listings",
            color_continuous_scale="Rainbow",
            title="🏆 Top 10 Hosts by Number of Listings",
            text_auto=True
        )

        fig.update_layout(xaxis_tickangle=-45)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        col1, col2 = st.columns(2)

        if "number_of_reviews" in filtered_df.columns:

            with col1:

                host_reviews = (
                    filtered_df.groupby("host_name")[
                        "number_of_reviews"
                    ].mean()
                    .nlargest(10)
                    .reset_index()
                )

                top_bar(
                    host_reviews,
                    "host_name",
                    "number_of_reviews",
                    "⭐ Average Reviews by Host",
                    horizontal=True
                )

        if "host_identity_verified" in filtered_df.columns:

            with col2:

                host_verification = (
                    filtered_df.groupby("host_identity_verified")
                    .size()
                    .reset_index(name="Hosts")
                )

                fig = px.pie(
                    host_verification,
                    names="host_identity_verified",
                    values="Hosts",
                    hole=0.5,
                    title="✅ Host Identity Verification",
                    color_discrete_sequence=COLORS
                )

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True
                )

        if has_columns(
            filtered_df,
            ["host_identity_verified", "review_rate_number"]
        ):

            host_rating = (
                filtered_df.groupby("host_identity_verified")[
                    "review_rate_number"
                ].mean()
                .reset_index()
            )

            top_bar(
                host_rating,
                "host_identity_verified",
                "review_rate_number",
                "⭐ Average Rating by Verification Status"
            )

    else:
        st.info("Host name column not available.")


# ==========================================
# TAB 6 - REVIEWS ANALYSIS
# ==========================================

with tab6:

    st.markdown("### ⭐ Customer Reviews & Preferences")

    if "room_type" in filtered_df.columns:

        col1, col2 = st.columns(2)

        with col1:

            room_count = (
                filtered_df["room_type"]
                .value_counts()
                .reset_index()
            )

            room_count.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_count,
                names="Room Type",
                values="Listings",
                hole=0.5,
                title="❤️ Most Popular Room Types",
                color_discrete_sequence=COLORS
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with col2:

            if "number_of_reviews" in filtered_df.columns:

                room_reviews = (
                    filtered_df.groupby("room_type")[
                        "number_of_reviews"
                    ].mean()
                    .reset_index()
                )

                top_bar(
                    room_reviews,
                    "room_type",
                    "number_of_reviews",
                    "⭐ Average Reviews by Room Type"
                )

    if has_columns(
        filtered_df,
        ["minimum_nights", "number_of_reviews"]
    ):

        col1, col2 = st.columns(2)

        with col1:

            fig = px.scatter(
                filtered_df,
                x="minimum_nights",
                y="number_of_reviews",
                opacity=0.5,
                color="room_type" if "room_type" in filtered_df.columns else None,
                title="🌙 Minimum Nights vs Number of Reviews",
                color_discrete_sequence=COLORS
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with col2:

            if "availability_365" in filtered_df.columns:

                fig = px.scatter(
                    filtered_df,
                    x="availability_365",
                    y="number_of_reviews",
                    opacity=0.5,
                    color="room_type" if "room_type" in filtered_df.columns else None,
                    title="📅 Availability vs Number of Reviews",
                    color_discrete_sequence=COLORS
                )

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True
                )

    if has_columns(
        filtered_df,
        ["price", "number_of_reviews"]
    ):

        fig = px.scatter(
            filtered_df,
            x="price",
            y="number_of_reviews",
            opacity=0.5,
            color="room_type" if "room_type" in filtered_df.columns else None,
            title="💰 Price vs Number of Reviews",
            color_discrete_sequence=COLORS
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    if "neighbourhood" in filtered_df.columns:

        neighbourhood_reviews = (
            filtered_df.groupby("neighbourhood")[
                "number_of_reviews"
            ].sum()
            .nlargest(10)
            .reset_index()
            if "number_of_reviews" in filtered_df.columns
            else pd.DataFrame()
        )

        if not neighbourhood_reviews.empty:

            top_bar(
                neighbourhood_reviews,
                "neighbourhood",
                "number_of_reviews",
                "🏆 Top 10 Neighbourhoods by Total Reviews",
                horizontal=True
            )


# ==========================================
# DOWNLOAD CLEANED DATA
# ==========================================

st.markdown("---")

st.markdown("### 📥 Download Your Cleaned Dataset")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Cleaned CSV",
    data=csv_data,
    file_name="Airbnb_Cleaned_Data.csv",
    mime="text/csv"
)


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:20px;">

<h3 style="color:#C4B5FD;">
🏡 Airbnb Data Analytics Dashboard
</h3>

<p style="color:#A5B4FC;">
Built with Python | Streamlit | Plotly | Pandas
</p>

<p style="color:#F472B6;">
✨ Explore Data • Discover Insights • Make Better Decisions ✨
</p>

</div>
""", unsafe_allow_html=True)
