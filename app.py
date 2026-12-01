import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="Airbnb Insights | Analytics",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. COLOR PALETTE
# =========================================================
COLORS = [
    "#8B5CF6",
    "#06B6D4",
    "#F472B6",
    "#F59E0B",
    "#10B981",
    "#6366F1",
    "#FB7185",
    "#38BDF8"
]

BG = "#0B1120"
CARD = "#141E30"

CHART_THEME = go.layout.Template(
    base="plotly_dark",
    layout=dict(
        paper_bgcolor=BG,
        plot_bgcolor=CARD,
        font=dict(
            color="#E5E7EB",
            family="Arial",
            size=13
        ),
        title=dict(
            font=dict(
                color="#C4B5FD",
                size=20
            )
        ),
        xaxis=dict(
            gridcolor="#2D3A55",
            linecolor="#475569",
            zerolinecolor="#475569"
        ),
        yaxis=dict(
            gridcolor="#2D3A55",
            linecolor="#475569",
            zerolinecolor="#475569"
        ),
        legend=dict(
            font=dict(color="#E5E7EB"),
            bgcolor="rgba(0,0,0,0)"
        ),
        margin=dict(t=65, b=45, l=50, r=30)
    )
)
# =========================================================
# 3. CUSTOM CSS DESIGN
# =========================================================
st.markdown("""
<style>

/* Main Background */
.stApp {
    background: linear-gradient(135deg, #0B1120, #111A2E, #17142B);
    color: #F8FAFC;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #1B1640, #101827);
    border-right: 1px solid #312E81;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #E9D5FF !important;
}

/* Main headings */
.stMarkdown h1 {
    color: #E9D5FF !important;
    font-weight: 900 !important;
    font-size: 42px !important;
    text-shadow: 0px 0px 15px rgba(139, 92, 246, 0.35);
    letter-spacing: 1px;
}

.stMarkdown h2, .stMarkdown h3 {
    color: #C4B5FD !important;
    font-weight: 800 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1C2940, #222044);
    border: 1px solid #49417F;
    border-radius: 16px;
    padding: 18px 16px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.20);
}

/* Metric labels */
[data-testid="stMetricLabel"] {
    color: #A5B4FC !important;
}

/* Metric values */
[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 800 !important;
}

/* Dropdown boxes */
div[data-baseweb="select"] > div {
    background-color: #202B42 !important;
    border: 1px solid #6655C7 !important;
    border-radius: 10px !important;
}

/* Sliders */
div[data-testid="stSlider"] {
    padding-top: 8px;
}

/* Tabs */
button[data-baseweb="tab"] {
    color: #C4B5FD !important;
    font-weight: 600 !important;
}

button[data-baseweb="tab"][aria-selected="true"] {
    color: #22D3EE !important;
    border-bottom-color: #22D3EE !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #7C3AED, #2563EB);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    transition: 0.3s;
}

.stButton > button:hover {
    border: 1px solid #67E8F9;
    color: white;
    transform: scale(1.02);
}

/* File uploader */
[data-testid="stFileUploader"] {
    background-color: #141E30;
    border: 1px dashed #7C3AED;
    border-radius: 14px;
    padding: 12px;
}

/* Dividers */
hr {
    border-color: #343B65 !important;
}

/* Expander */
[data-testid="stExpander"] {
    background-color: #141E30;
    border: 1px solid #3B3B72;
    border-radius: 12px;
}

/* Info boxes */
[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# 4. HEADER
# =========================================================
st.markdown("""
# 🏡 Airbnb Insights Studio
### ✨ Explore • Analyze • Discover Insights
""")

st.markdown("""
Welcome to your interactive Airbnb analytics experience.
Explore listing trends, pricing patterns, hosts, guest reviews and availability.
""")

st.divider()

# =========================================================
# 5. DATA UPLOAD
# =========================================================
uploaded_file = st.file_uploader(
    "📂 Upload your Airbnb dataset (CSV)",
    type=["csv"]
)

if uploaded_file is None:
    st.markdown("### 🚀 Ready to explore?")
    st.info("Upload your Airbnb CSV file to unlock the interactive dashboard.")
    st.stop()

# =========================================================
# 6. DATA CLEANING
# =========================================================
@st.cache_data
def load_data(file):

    df = pd.read_csv(file, low_memory=False)

    df.columns = df.columns.str.strip()

    # Rename dataset columns
    df = df.rename(columns={
        'host id': 'host_id',
        'host name': 'host_name',
        'neighbourhood group': 'neighbourhood_group',
        'room type': 'room_type',
        'Construction year': 'Construction_year',
        'service fee': 'service_fee',
        'minimum nights': 'minimum_nights',
        'number of reviews': 'number_of_reviews',
        'last review': 'last_review',
        'reviews per month': 'reviews_per_month',
        'review rate number': 'review_rate_number',
        'calculated host listings count': 'calculated_host_listings_count',
        'availability 365': 'availability_365'
    })

    # Remove unnecessary columns
    df = df.drop(
        columns=['id', 'lat', 'long', 'country code', 'house_rules'],
        errors='ignore'
    )

    # Categorical columns
    cat_cols = [
        'NAME', 'host_name', 'host_identity_verified',
        'neighbourhood_group', 'neighbourhood', 'country',
        'instant_bookable', 'cancellation_policy', 'license',
        'room_type'
    ]

    for col in cat_cols:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str)

    # Numeric columns
    numeric_cols = [
        'price', 'service_fee', 'minimum_nights',
        'number_of_reviews', 'reviews_per_month',
        'review_rate_number', 'calculated_host_listings_count',
        'availability_365', 'Construction_year'
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = (
                df[col].astype(str)
                .str.replace(r'[$,]', '', regex=True)
                .str.strip()
            )
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Correct spellings
    if 'neighbourhood_group' in df.columns:
        df['neighbourhood_group'] = df['neighbourhood_group'].replace({
            'brookln': 'Brooklyn',
            'manhatan': 'Manhattan'
        })

    # Date conversion
    if 'last_review' in df.columns:
        df['last_review'] = pd.to_datetime(
            df['last_review'], errors='coerce'
        )

    return df


df = load_data(uploaded_file)

# =========================================================
# 7. SIDEBAR FILTERS
# =========================================================
st.sidebar.markdown("# 🎛️ Control Center")
st.sidebar.markdown("### ✨ Customize Your Dashboard")

# Reset filters
filter_keys = [
    "neighbourhood_filter",
    "room_filter",
    "verification_filter",
    "policy_filter",
    "booking_filter",
    "price_filter",
    "availability_filter"
]

if st.sidebar.button("🔄 Reset All Filters", use_container_width=True):
    for key in filter_keys:
        st.session_state.pop(key, None)
    st.rerun()

st.sidebar.markdown("---")

filtered_df = df.copy()

# Neighbourhood dropdown
if 'neighbourhood_group' in df.columns:

    neighbourhood_options = sorted(
        df['neighbourhood_group'].dropna().unique().tolist()
    )

    st.sidebar.markdown("📍 **Location**")

    selected_neighbourhood = st.sidebar.selectbox(
        "Neighbourhood Group",
        ["All Neighbourhoods"] + neighbourhood_options,
        key="neighbourhood_filter"
    )

    if selected_neighbourhood != "All Neighbourhoods":
        filtered_df = filtered_df[
            filtered_df['neighbourhood_group'] == selected_neighbourhood
        ]

# Room type dropdown
if 'room_type' in df.columns:

    room_options = sorted(
        df['room_type'].dropna().unique().tolist()
    )

    st.sidebar.markdown("🛏️ **Accommodation**")

    selected_room = st.sidebar.selectbox(
        "Room Type",
        ["All Room Types"] + room_options,
        key="room_filter"
    )

    if selected_room != "All Room Types":
        filtered_df = filtered_df[
            filtered_df['room_type'] == selected_room
        ]

# Verification dropdown
if 'host_identity_verified' in df.columns:

    verification_options = sorted(
        df['host_identity_verified'].dropna().unique().tolist()
    )

    st.sidebar.markdown("👤 **Host Details**")

    selected_verification = st.sidebar.selectbox(
        "Host Identity Verified",
        ["All"] + verification_options,
        key="verification_filter"
    )

    if selected_verification != "All":
        filtered_df = filtered_df[
            filtered_df['host_identity_verified'] == selected_verification
        ]

# Cancellation policy dropdown
if 'cancellation_policy' in df.columns:

    policy_options = sorted(
        df['cancellation_policy'].dropna().unique().tolist()
    )

    st.sidebar.markdown("📜 **Booking Preferences**")

    selected_policy = st.sidebar.selectbox(
        "Cancellation Policy",
        ["All Policies"] + policy_options,
        key="policy_filter"
    )

    if selected_policy != "All Policies":
        filtered_df = filtered_df[
            filtered_df['cancellation_policy'] == selected_policy
        ]

# Instant booking dropdown
if 'instant_bookable' in df.columns:

    booking_options = sorted(
        df['instant_bookable'].dropna().unique().tolist()
    )

    selected_booking = st.sidebar.selectbox(
        "⚡ Instant Bookable",
        ["All"] + booking_options,
        key="booking_filter"
    )

    if selected_booking != "All":
        filtered_df = filtered_df[
            filtered_df['instant_bookable'] == selected_booking
        ]

# Price range slider
if 'price' in df.columns and df['price'].notna().any():

    min_price = max(0, int(df['price'].min()))
    max_price = int(df['price'].max())

    if min_price < max_price:

        price_range = st.sidebar.slider(
            "💰 Price Range",
            min_value=min_price,
            max_value=max_price,
            value=(min_price, max_price),
            key="price_filter"
        )

        filtered_df = filtered_df[
            filtered_df['price'].between(
                price_range[0], price_range[1]
            )
        ]

# Availability slider
if 'availability_365' in df.columns and df['availability_365'].notna().any():

    st.sidebar.markdown("📅 **Availability**")

    avail_range = st.sidebar.slider(
        "Days Available",
        min_value=0,
        max_value=365,
        value=(0, 365),
        key="availability_filter"
    )

    filtered_df = filtered_df[
        filtered_df['availability_365'].between(
            avail_range[0], avail_range[1]
        )
    ]

st.sidebar.markdown("---")
st.sidebar.success(f"🎯 Listings matching filters: {len(filtered_df):,}")
st.sidebar.caption("💡 Change filters to explore different Airbnb segments.")

# =========================================================
# 8. KPI CALCULATIONS
# =========================================================
total_listings = len(filtered_df)

avg_price = (
    filtered_df['price'].mean()
    if 'price' in filtered_df.columns else 0
)

avg_availability = (
    filtered_df['availability_365'].mean()
    if 'availability_365' in filtered_df.columns else 0
)

total_hosts = (
    filtered_df['host_id'].nunique()
    if 'host_id' in filtered_df.columns else 0
)

total_reviews = (
    filtered_df['number_of_reviews'].sum()
    if 'number_of_reviews' in filtered_df.columns else 0
)

# =========================================================
# 9. KPI CARDS
# =========================================================
st.markdown("## 🌟 Dashboard Overview")

m1, m2, m3, m4, m5 = st.columns(5)

m1.metric("🏠 Total Listings", f"{total_listings:,}")
m2.metric("💰 Average Price", f"${avg_price:,.0f}")
m3.metric("📅 Avg Availability", f"{avg_availability:.1f} Days")
m4.metric("👥 Total Hosts", f"{total_hosts:,}")
m5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")

st.divider()

# =========================================================
# 10. TABS
# =========================================================
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🏡 Overview",
    "📍 Location",
    "💰 Pricing",
    "📅 Availability",
    "👤 Hosts",
    "⭐ Reviews",
    "🔍 Outliers"
])

# =========================================================
# TAB 1 — OVERVIEW
# =========================================================
with tab1:

    st.markdown("## 🏡 Airbnb at a Glance")

    c1, c2 = st.columns(2)

    # Room type pie chart
    with c1:
        if 'room_type' in filtered_df.columns:

            room_count = filtered_df['room_type'].value_counts().reset_index()
            room_count.columns = ['Room Type', 'Listings']

            fig = px.pie(
                room_count,
                names='Room Type',
                values='Listings',
                hole=0.55,
                title="🛏️ Room Type Distribution",
                color_discrete_sequence=COLORS
            )

            fig.update_traces(
                textinfo='label+percent',
                textfont_size=13
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

    # Neighbourhood chart
    with c2:
        if 'neighbourhood_group' in filtered_df.columns:

            ng = filtered_df['neighbourhood_group'].value_counts().reset_index()
            ng.columns = ['Neighbourhood', 'Listings']

            fig = px.bar(
                ng,
                x='Neighbourhood',
                y='Listings',
                color='Neighbourhood',
                title="📍 Listings by Neighbourhood",
                text='Listings',
                color_discrete_sequence=COLORS
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

    # Price distribution
    if 'price' in filtered_df.columns:

        fig = px.histogram(
            filtered_df,
            x='price',
            nbins=40,
            title="💸 Airbnb Price Distribution",
            color_discrete_sequence=["#22D3EE"]
        )

        fig.update_layout(template=CHART_THEME)
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# TAB 2 — LOCATION
# =========================================================
with tab2:

    st.markdown("## 📍 Location Insights")

    c1, c2 = st.columns(2)

    # Listing counts
    with c1:
        if 'neighbourhood_group' in filtered_df.columns:

            loc_count = filtered_df['neighbourhood_group'].value_counts().reset_index()
            loc_count.columns = ['Neighbourhood', 'Listings']

            fig = px.bar(
                loc_count,
                x='Neighbourhood',
                y='Listings',
                color='Listings',
                text='Listings',
                title="🏙️ Listings Across Neighbourhoods",
                color_continuous_scale='Teal'
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

    # Top neighbourhoods
    with c2:
        if 'neighbourhood' in filtered_df.columns:

            top_neighbourhoods = (
                filtered_df['neighbourhood']
                .value_counts()
                .head(10)
                .reset_index()
            )

            top_neighbourhoods.columns = ['Neighbourhood', 'Listings']

            fig = px.bar(
                top_neighbourhoods,
                x='Listings',
                y='Neighbourhood',
                orientation='h',
                color='Listings',
                text='Listings',
                title="🔥 Top 10 Neighbourhoods",
                color_continuous_scale='Plasma'
            )

            fig.update_layout(
                template=CHART_THEME,
                yaxis={'categoryorder': 'total ascending'}
            )

            st.plotly_chart(fig, use_container_width=True)

    # Room types by neighbourhood
    if all(c in filtered_df.columns for c in ['neighbourhood_group', 'room_type']):

        room_loc = filtered_df.groupby(
            ['neighbourhood_group', 'room_type']
        ).size().reset_index(name='Listings')

        fig = px.bar(
            room_loc,
            x='neighbourhood_group',
            y='Listings',
            color='room_type',
            barmode='group',
            title="🛏️ Room Types Across Neighbourhoods",
            color_discrete_sequence=COLORS
        )

        fig.update_layout(template=CHART_THEME)
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# TAB 3 — PRICING
# =========================================================
with tab3:

    st.markdown("## 💰 Pricing Intelligence")

    if 'price' in filtered_df.columns:

        c1, c2 = st.columns(2)

        # Average price by neighbourhood
        with c1:
            if 'neighbourhood_group' in filtered_df.columns:

                avg_price_group = (
                    filtered_df.groupby('neighbourhood_group')['price']
                    .mean()
                    .sort_values(ascending=False)
                    .reset_index()
                )

                fig = px.bar(
                    avg_price_group,
                    x='neighbourhood_group',
                    y='price',
                    color='price',
                    title="💵 Average Price by Neighbourhood",
                    text_auto='.0f',
                    color_continuous_scale='Sunset'
                )

                fig.update_layout(template=CHART_THEME)
                st.plotly_chart(fig, use_container_width=True)

        # Average price by room type
        with c2:
            if 'room_type' in filtered_df.columns:

                room_price = (
                    filtered_df.groupby('room_type')['price']
                    .mean()
                    .sort_values(ascending=False)
                    .reset_index()
                )

                fig = px.bar(
                    room_price,
                    x='room_type',
                    y='price',
                    color='room_type',
                    title="🛏️ Average Price by Room Type",
                    text_auto='.0f',
                    color_discrete_sequence=COLORS
                )

                fig.update_layout(template=CHART_THEME)
                st.plotly_chart(fig, use_container_width=True)

        # Highest and lowest price
        if 'neighbourhood_group' in filtered_df.columns:

            st.markdown("### 🏆 Highest & Lowest Average Price")

            price_groups = (
                filtered_df.groupby('neighbourhood_group')['price']
                .mean()
                .dropna()
                .sort_values()
                .reset_index()
            )

            if not price_groups.empty:

                low_group = price_groups.iloc[0]
                high_group = price_groups.iloc[-1]

                c1, c2 = st.columns(2)

                c1.metric(
                    "🟢 Lowest Average Price",
                    f"${low_group['price']:,.0f}",
                    low_group['neighbourhood_group']
                )

                c2.metric(
                    "🔴 Highest Average Price",
                    f"${high_group['price']:,.0f}",
                    high_group['neighbourhood_group']
                )

        # Interactive price comparison
        num_cols = filtered_df.select_dtypes(include=np.number).columns.tolist()

        if len(num_cols) > 1:

            st.markdown("### 🔎 Interactive Price Comparison")

            selected_y = st.selectbox(
                "Select a variable to compare with Price",
                [c for c in num_cols if c != 'price'],
                key="price_compare"
            )

            fig = px.scatter(
                filtered_df,
                x='price',
                y=selected_y,
                color='room_type' if 'room_type' in filtered_df.columns else None,
                title=f"💰 Price vs {selected_y}",
                opacity=0.65,
                color_discrete_sequence=COLORS
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

# =========================================================
# TAB 4 — AVAILABILITY
# =========================================================
with tab4:

    st.markdown("## 📅 Availability Insights")

    if 'availability_365' in filtered_df.columns:

        c1, c2 = st.columns(2)

        # Availability distribution
        with c1:

            fig = px.histogram(
                filtered_df,
                x='availability_365',
                nbins=30,
                title="📅 Availability Distribution",
                color_discrete_sequence=["#A78BFA"]
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

        # Availability by room type
        with c2:
            if 'room_type' in filtered_df.columns:

                room_avail = (
                    filtered_df.groupby('room_type')['availability_365']
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    room_avail,
                    x='room_type',
                    y='availability_365',
                    color='room_type',
                    title="🛏️ Average Availability by Room",
                    text_auto='.1f',
                    color_discrete_sequence=COLORS
                )

                fig.update_layout(template=CHART_THEME)
                st.plotly_chart(fig, use_container_width=True)

        # Trends by review year and month
        if 'last_review' in filtered_df.columns:

            review_date_df = filtered_df.dropna(subset=['last_review']).copy()

            if not review_date_df.empty:

                review_date_df['Year'] = review_date_df['last_review'].dt.year

                year_avail = (
                    review_date_df.groupby('Year')['availability_365']
                    .mean()
                    .reset_index()
                )

                if not year_avail.empty:

                    fig = px.line(
                        year_avail,
                        x='Year',
                        y='availability_365',
                        markers=True,
                        title="📈 Average Availability by Review Year"
                    )

                    fig.update_traces(line_color="#22D3EE")
                    fig.update_layout(template=CHART_THEME)
                    st.plotly_chart(fig, use_container_width=True)

                review_date_df['Month'] = review_date_df['last_review'].dt.month

                month_avail = (
                    review_date_df.groupby('Month')['availability_365']
                    .mean()
                    .reset_index()
                )

                if not month_avail.empty:

                    fig = px.line(
                        month_avail,
                        x='Month',
                        y='availability_365',
                        markers=True,
                        title="🌤️ Monthly Availability Trend"
                    )

                    fig.update_traces(line_color="#F472B6")

                    fig.update_layout(
                        template=CHART_THEME,
                        xaxis=dict(
                            tickmode='array',
                            tickvals=list(range(1, 13)),
                            ticktext=[
                                'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                                'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'
                            ]
                        )
                    )

                    st.plotly_chart(fig, use_container_width=True)

# =========================================================
# TAB 5 — HOST ANALYSIS
# =========================================================
with tab5:

    st.markdown("## 👤 Host Performance")

    c1, c2 = st.columns(2)

    # Top hosts
    with c1:
        if 'host_name' in filtered_df.columns:

            top_hosts = (
                filtered_df['host_name']
                .value_counts()
                .head(10)
                .reset_index()
            )

            top_hosts.columns = ['Host', 'Listings']

            fig = px.bar(
                top_hosts,
                x='Listings',
                y='Host',
                orientation='h',
                color='Listings',
                title="🏆 Top 10 Hosts by Listings",
                color_continuous_scale='Sunset'
            )

            fig.update_layout(
                template=CHART_THEME,
                yaxis={'categoryorder': 'total ascending'}
            )

            st.plotly_chart(fig, use_container_width=True)

    # Host verification and price
    with c2:
        if 'host_identity_verified' in filtered_df.columns and 'price' in filtered_df.columns:

            verification = (
                filtered_df.groupby('host_identity_verified')['price']
                .mean()
                .reset_index()
            )

            fig = px.bar(
                verification,
                x='host_identity_verified',
                y='price',
                color='host_identity_verified',
                title="🔐 Average Price by Host Verification",
                color_discrete_sequence=COLORS
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

    # Hosts by average reviews
    if 'host_name' in filtered_df.columns and 'number_of_reviews' in filtered_df.columns:

        host_reviews = (
            filtered_df.groupby('host_name')['number_of_reviews']
            .mean()
            .nlargest(10)
            .reset_index()
        )

        fig = px.bar(
            host_reviews,
            x='host_name',
            y='number_of_reviews',
            color='number_of_reviews',
            title="⭐ Top Hosts by Average Reviews",
            text_auto='.1f',
            color_continuous_scale='Viridis'
        )

        fig.update_layout(template=CHART_THEME)
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# TAB 6 — REVIEWS
# =========================================================
with tab6:

    st.markdown("## ⭐ Guest Reviews & Ratings")

    c1, c2 = st.columns(2)

    # Average reviews by neighbourhood
    with c1:
        if 'neighbourhood' in filtered_df.columns and 'number_of_reviews' in filtered_df.columns:

            avg_reviews = (
                filtered_df.groupby('neighbourhood')['number_of_reviews']
                .mean()
                .nlargest(10)
                .reset_index()
            )

            fig = px.bar(
                avg_reviews,
                x='number_of_reviews',
                y='neighbourhood',
                orientation='h',
                color='number_of_reviews',
                title="💬 Top Neighbourhoods by Reviews",
                color_continuous_scale='Teal'
            )

            fig.update_layout(
                template=CHART_THEME,
                yaxis={'categoryorder': 'total ascending'}
            )

            st.plotly_chart(fig, use_container_width=True)

    # Average rating by neighbourhood
    with c2:
        if 'neighbourhood' in filtered_df.columns and 'review_rate_number' in filtered_df.columns:

            avg_rating = (
                filtered_df.groupby('neighbourhood')['review_rate_number']
                .mean()
                .nlargest(10)
                .reset_index()
            )

            fig = px.bar(
                avg_rating,
                x='review_rate_number',
                y='neighbourhood',
                orientation='h',
                color='review_rate_number',
                title="🌟 Top Neighbourhoods by Rating",
                color_continuous_scale='Sunset'
            )

            fig.update_layout(
                template=CHART_THEME,
                yaxis={'categoryorder': 'total ascending'}
            )

            st.plotly_chart(fig, use_container_width=True)

    # Price and review relationship
    if 'number_of_reviews' in filtered_df.columns and 'price' in filtered_df.columns:

        fig = px.scatter(
            filtered_df,
            x='price',
            y='number_of_reviews',
            color='room_type' if 'room_type' in filtered_df.columns else None,
            title="💰 Price vs Number of Reviews",
            opacity=0.6,
            color_discrete_sequence=COLORS
        )

        fig.update_layout(template=CHART_THEME)
        st.plotly_chart(fig, use_container_width=True)

    # Reviews by room type
    if 'room_type' in filtered_df.columns and 'number_of_reviews' in filtered_df.columns:

        reviews_room = (
            filtered_df.groupby('room_type')['number_of_reviews']
            .mean()
            .reset_index()
        )

        fig = px.bar(
            reviews_room,
            x='room_type',
            y='number_of_reviews',
            color='room_type',
            title="🛏️ Average Reviews by Room Type",
            text_auto='.1f',
            color_discrete_sequence=COLORS
        )

        fig.update_layout(template=CHART_THEME)
        st.plotly_chart(fig, use_container_width=True)

# =========================================================
# TAB 7 — OUTLIERS
# =========================================================
with tab7:

    st.markdown("## 🔍 Outliers & Hidden Patterns")

    if 'price' in filtered_df.columns:

        c1, c2 = st.columns(2)

        # Price outliers box plot
        with c1:

            fig = px.box(
                filtered_df,
                y='price',
                title="📦 Price Outlier Detection",
                points='outliers',
                color_discrete_sequence=["#A78BFA"]
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

        # Highest priced listings
        with c2:

            price_sorted = filtered_df.sort_values(
                'price', ascending=False
            ).head(10)

            fig = px.bar(
                price_sorted,
                x='price',
                y='NAME' if 'NAME' in filtered_df.columns else None,
                orientation='h',
                color='price',
                title="💎 10 Highest Priced Listings",
                color_continuous_scale='Plasma'
            )

            fig.update_layout(template=CHART_THEME)
            st.plotly_chart(fig, use_container_width=True)

        # Neighbourhood comparison
        if 'neighbourhood' in filtered_df.columns:

            c1, c2 = st.columns(2)

            # Most expensive neighbourhoods
            with c1:

                neighbourhood_price = (
                    filtered_df.groupby('neighbourhood')['price']
                    .mean()
                    .nlargest(10)
                    .reset_index()
                )

                fig = px.bar(
                    neighbourhood_price,
                    x='price',
                    y='neighbourhood',
                    orientation='h',
                    color='price',
                    title="💰 10 Most Expensive Neighbourhoods",
                    color_continuous_scale='Sunset'
                )

                fig.update_layout(
                    template=CHART_THEME,
                    yaxis={'categoryorder': 'total ascending'}
                )

                st.plotly_chart(fig, use_container_width=True)

            # Availability neighbourhoods
            with c2:
                if 'availability_365' in filtered_df.columns:

                    neighbourhood_availability = (
                        filtered_df.groupby('neighbourhood')['availability_365']
                        .mean()
                        .nlargest(10)
                        .reset_index()
                    )

                    fig = px.bar(
                        neighbourhood_availability,
                        x='availability_365',
                        y='neighbourhood',
                        orientation='h',
                        color='availability_365',
                        title="📅 10 Neighbourhoods with Highest Availability",
                        color_continuous_scale='Teal'
                    )

                    fig.update_layout(
                        template=CHART_THEME,
                        yaxis={'categoryorder': 'total ascending'}
                    )

                    st.plotly_chart(fig, use_container_width=True)

# =========================================================
# 11. DATA TABLE & DOWNLOAD
# =========================================================
st.divider()

st.markdown("## 📂 Explore Your Data")

with st.expander("👀 View Filtered Dataset"):

    st.write(f"Showing **{len(filtered_df):,} listings** after applying filters.")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )

    st.download_button(
        "📥 Download Filtered Dataset",
        data=filtered_df.to_csv(index=False).encode('utf-8'),
        file_name="airbnb_filtered_data.csv",
        mime="text/csv"
    )

# =========================================================
# 12. FOOTER
# =========================================================
st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:15px;">

<h3 style="color:#A78BFA;">
🏡 Airbnb Insights Studio
</h3>

<p style="color:#94A3B8;">
✨ Built with Streamlit • Python • Pandas • Plotly
</p>

<p style="color:#22D3EE;">
Explore Data. Discover Insights. Make Better Decisions. 🚀
</p>

</div>
""", unsafe_allow_html=True)
