import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ================= PAGE SETTINGS =================

st.set_page_config(
    page_title="Airbnb Premium Dashboard",
    page_icon="🏡",
    layout="wide"
)

# ================= COLOUR PALETTE =================

COLORS = [
    "#A855F7", "#06B6D4", "#F472B6",
    "#22C55E", "#F59E0B", "#3B82F6",
    "#EF4444", "#E879F9", "#14B8A6",
    "#F97316"
]

BG = "#000000"

# ================= CUSTOM CSS =================

st.markdown("""
<style>

.stApp {
    background: #080808;
    color: white;
}

[data-testid="stHeader"] {
    background: #080808;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101020,#201438,#101827);
}

h1,h2,h3,h4,h5,p,label {
    color: white !important;
}

.main-title {
    text-align: center;
    font-size: 39px;
    font-weight: 900;
    color: #FFFFFF;
    letter-spacing: 2px;
}

.sub-title {
    text-align: center;
    color: #06B6D4;
    font-size: 16px;
    letter-spacing: 2px;
}

.section-title {
    font-size: 23px;
    font-weight: 900;
    color: white;
    padding: 12px 0;
}

.metric-card {
    background: linear-gradient(135deg,#17172B,#30204C,#102C3D);
    border: 1px solid #A855F7;
    border-radius: 16px;
    padding: 20px 8px;
    text-align: center;
    box-shadow: 0px 0px 12px #29204A;
}

.metric-card h4 {
    color: #B9A4FF !important;
    font-size: 13px;
}

.metric-card h2 {
    color: white !important;
    font-size: 27px;
    font-weight: 900;
}

div[data-testid="stPlotlyChart"] {
    background: #000000;
    border: 1px solid #33334A;
    border-radius: 15px;
    padding: 8px;
}

.stButton button {
    background: linear-gradient(90deg,#A855F7,#06B6D4,#EC4899);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: bold;
}

hr {
    border-color: #34344B;
}

</style>
""", unsafe_allow_html=True)


# ================= GRAPH STYLE =================

def chart_style(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#000000",
        plot_bgcolor="#000000",

        font=dict(
            color="white",
            size=12,
            family="Arial"
        ),

        title_font=dict(
            color="white",
            size=19
        ),

        legend=dict(
            font=dict(color="white")
        ),

        xaxis=dict(
            color="white",
            gridcolor="#252535",
            zerolinecolor="#555555"
        ),

        yaxis=dict(
            color="white",
            gridcolor="#252535",
            zerolinecolor="#555555"
        ),

        margin=dict(
            l=35,
            r=25,
            t=65,
            b=45
        )
    )

    return fig


# ================= SIDEBAR =================

st.sidebar.markdown("# 🖤 CONTROL CENTER")
st.sidebar.markdown("### ✨ Customize Dashboard")

uploaded_file = st.sidebar.file_uploader(
    "📂 Upload Airbnb Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is None:

    st.markdown(
        '<div class="main-title">🏡 AIRBNB ANALYTICS</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">PREMIUM BLACK NEON DASHBOARD</div>',
        unsafe_allow_html=True
    )

    st.info("Please upload your Airbnb dataset to continue.")
    st.stop()


# ================= LOAD DATA =================

try:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)

    else:
        df = pd.read_excel(uploaded_file)

except Exception as e:

    st.error(f"File Error: {e}")
    st.stop()


if df.empty:
    st.error("Dataset is empty.")
    st.stop()


# ================= FIND COLUMNS =================

def find_col(names):

    for name in names:

        for col in df.columns:

            if str(col).strip().lower() == name.lower():
                return col

    return None


location_col = find_col([
    "neighbourhood",
    "neighborhood",
    "area"
])

room_col = find_col([
    "room_type",
    "property_type"
])

price_col = find_col([
    "price"
])

review_col = find_col([
    "number_of_reviews",
    "reviews_count"
])

availability_col = find_col([
    "availability_365",
    "availability"
])

host_col = find_col([
    "host_id"
])

lat_col = find_col([
    "latitude",
    "lat"
])

lon_col = find_col([
    "longitude",
    "long",
    "lon"
])


# ================= DATA CLEANING =================

if price_col:

    df["_price"] = pd.to_numeric(
        df[price_col].astype(str).str.replace(
            r"[$,]", "", regex=True
        ),
        errors="coerce"
    )

else:

    df["_price"] = float("nan")


if review_col:

    df["_reviews"] = pd.to_numeric(
        df[review_col],
        errors="coerce"
    )

else:

    df["_reviews"] = 0


if availability_col:

    df["_availability"] = pd.to_numeric(
        df[availability_col],
        errors="coerce"
    )

else:

    df["_availability"] = 0


df["_price"] = df["_price"].where(df["_price"] >= 0)


# ================= HEADER =================

st.markdown(
    '<div class="main-title">🏡 AIRBNB INSIGHTS & ANALYTICS</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '✨ EXPLORE • DISCOVER • ANALYZE • VISUALIZE ✨'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("---")


# ================= FILTERS =================

st.sidebar.markdown("---")
st.sidebar.markdown("### 📍 LOCATION FILTER")

filtered_df = df.copy()

if location_col:

    locations = sorted(
        df[location_col].dropna().astype(str).unique()
    )

    selected_locations = st.sidebar.multiselect(
        "Select Neighbourhood",
        locations,
        default=locations
    )

    filtered_df = filtered_df[
        filtered_df[location_col].astype(str).isin(
            selected_locations
        )
    ]


st.sidebar.markdown("### 🛏️ ROOM FILTER")

if room_col:

    rooms = sorted(
        df[room_col].dropna().astype(str).unique()
    )

    selected_rooms = st.sidebar.multiselect(
        "Select Room Type",
        rooms,
        default=rooms
    )

    filtered_df = filtered_df[
        filtered_df[room_col].astype(str).isin(
            selected_rooms
        )
    ]


st.sidebar.markdown("### 💰 PRICE FILTER")

valid_prices = filtered_df["_price"].dropna()

if not valid_prices.empty and valid_prices.min() < valid_prices.max():

    price_range = st.sidebar.slider(
        "Select Price Range",
        float(valid_prices.min()),
        float(valid_prices.max()),
        (
            float(valid_prices.min()),
            float(valid_prices.max())
        )
    )

    filtered_df = filtered_df[
        filtered_df["_price"].between(*price_range)
        | filtered_df["_price"].isna()
    ]


if st.sidebar.button("🔄 RESET FILTERS"):
    st.rerun()


if filtered_df.empty:

    st.warning("No data available. Change your filters.")
    st.stop()


# ================= KPI CARDS =================

st.markdown(
    '<div class="section-title">📊 BUSINESS OVERVIEW</div>',
    unsafe_allow_html=True
)

total_listings = len(filtered_df)

avg_price = filtered_df["_price"].mean()

avg_reviews = filtered_df["_reviews"].mean()

total_hosts = (
    filtered_df[host_col].nunique()
    if host_col else 0
)

kpis = [
    ("🏠 TOTAL LISTINGS", f"{total_listings:,}"),
    ("💰 AVERAGE PRICE",
     f"${avg_price:,.2f}" if pd.notna(avg_price) else "N/A"),
    ("⭐ AVERAGE REVIEWS",
     f"{avg_reviews:.1f}" if pd.notna(avg_reviews) else "N/A"),
    ("👤 TOTAL HOSTS",
     f"{total_hosts:,}" if host_col else "N/A")
]

cols = st.columns(4)

for col, (heading, value) in zip(cols, kpis):

    with col:

        st.markdown(
            f"""
            <div class="metric-card">
                <h4>{heading}</h4>
                <h2>{value}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )


st.markdown("---")


# ================= ROOM TYPE ANALYSIS =================

st.markdown(
    '<div class="section-title">🛏️ ROOM TYPE ANALYSIS</div>',
    unsafe_allow_html=True
)

c1, c2 = st.columns(2)

if room_col:

    room_data = (
        filtered_df[room_col]
        .value_counts()
        .reset_index()
    )

    room_data.columns = ["Room Type", "Listings"]

    with c1:

        fig = px.pie(
            room_data,
            names="Room Type",
            values="Listings",
            hole=0.58,
            color_discrete_sequence=COLORS,
            title="🍩 Room Type Distribution"
        )

        fig.update_traces(
            textinfo="percent+label",
            textfont=dict(color="white", size=12),
            marker=dict(line=dict(color="#000000", width=2))
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )


# ================= NEIGHBOURHOOD ANALYSIS =================

if location_col:

    location_data = (
        filtered_df[location_col]
        .value_counts()
        .head(10)
        .reset_index()
    )

    location_data.columns = ["Neighbourhood", "Listings"]

    with c2:

        fig = px.bar(
            location_data,
            x="Neighbourhood",
            y="Listings",
            color="Neighbourhood",
            color_discrete_sequence=COLORS,
            title="📍 Top 10 Neighbourhoods",
            text_auto=True
        )

        fig.update_layout(showlegend=False)

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )


st.markdown("---")


# ================= PRICE ANALYSIS =================

st.markdown(
    '<div class="section-title">💎 PRICE ANALYSIS</div>',
    unsafe_allow_html=True
)

c3, c4 = st.columns(2)

price_df = filtered_df.dropna(subset=["_price"])

price_df = price_df[price_df["_price"] > 0]


if not price_df.empty:

    with c3:

        fig = px.histogram(
            price_df,
            x="_price",
            nbins=35,
            color_discrete_sequence=["#06B6D4"],
            title="💰 Airbnb Price Distribution"
        )

        fig.update_traces(
            marker_line_color="#FFFFFF",
            marker_line_width=0.5
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )


    if room_col:

        avg_room_price = (
            price_df.groupby(room_col)["_price"]
            .mean()
            .reset_index()
        )

        with c4:

            fig = px.bar(
                avg_room_price,
                x=room_col,
                y="_price",
                color=room_col,
                color_discrete_sequence=COLORS,
                text_auto=".2f",
                title="✨ Average Price by Room Type"
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                chart_style(fig),
                use_container_width=True
            )


st.markdown("---")


# ================= REVIEWS ANALYSIS =================

st.markdown(
    '<div class="section-title">⭐ REVIEWS & GUEST ANALYSIS</div>',
    unsafe_allow_html=True
)

c5, c6 = st.columns(2)

if review_col:

    with c5:

        fig = px.histogram(
            filtered_df,
            x="_reviews",
            nbins=30,
            color_discrete_sequence=["#F472B6"],
            title="⭐ Review Distribution"
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )


    scatter_df = filtered_df.dropna(
        subset=["_price", "_reviews"]
    )

    if not scatter_df.empty:

        with c6:

            fig = px.scatter(
                scatter_df,
                x="_reviews",
                y="_price",
                color=room_col if room_col else None,
                color_discrete_sequence=COLORS,
                opacity=0.75,
                title="📈 Price vs Number of Reviews"
            )

            fig.update_traces(marker=dict(size=8))

            st.plotly_chart(
                chart_style(fig),
                use_container_width=True
            )


st.markdown("---")


# ================= AVAILABILITY =================

st.markdown(
    '<div class="section-title">📅 AVAILABILITY ANALYSIS</div>',
    unsafe_allow_html=True
)

if availability_col:

    availability_data = filtered_df[
        "_availability"
    ].dropna()

    if not availability_data.empty:

        fig = px.histogram(
            x=availability_data,
            nbins=25,
            color_discrete_sequence=["#A855F7"],
            title="📅 Availability Throughout the Year"
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

else:

    st.info("Availability column not found.")


st.markdown("---")


# ================= LOCATION MAP =================

st.markdown(
    '<div class="section-title">🌍 AIRBNB LOCATION MAP</div>',
    unsafe_allow_html=True
)

if lat_col and lon_col:

    map_df = filtered_df.copy()

    map_df[lat_col] = pd.to_numeric(
        map_df[lat_col], errors="coerce"
    )

    map_df[lon_col] = pd.to_numeric(
        map_df[lon_col], errors="coerce"
    )

    map_df = map_df.dropna(
        subset=[lat_col, lon_col]
    )

    map_df = map_df[
        map_df[lat_col].between(-90, 90)
        & map_df[lon_col].between(-180, 180)
    ]

    if not map_df.empty:

        st.map(
            map_df[[lat_col, lon_col]].rename(
                columns={
                    lat_col: "latitude",
                    lon_col: "longitude"
                }
            ).head(5000)
        )

else:

    st.info("Latitude and longitude columns not found.")


# ================= DATA TABLE =================

st.markdown("---")

st.markdown(
    '<div class="section-title">📋 COMPLETE AIRBNB DATA</div>',
    unsafe_allow_html=True
)

st.dataframe(
    filtered_df.drop(
        columns=[
            "_price",
            "_reviews",
            "_availability"
        ],
        errors="ignore"
    ),
    use_container_width=True,
    hide_index=True
)


# ================= DOWNLOAD DATA =================

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "📥 DOWNLOAD FILTERED DATA",
    data=csv,
    file_name="Airbnb_Analysis.csv",
    mime="text/csv"
)


# ================= FOOTER =================

st.markdown("---")

st.markdown("""
<div style="
    background:linear-gradient(90deg,#17102B,#102B3A,#30152B);
    padding:25px;
    border-radius:15px;
    text-align:center;
    border:1px solid #A855F7;
">

<h2 style="color:white;">
🏡 AIRBNB INSIGHTS & ANALYTICS
</h2>

<p style="color:#06B6D4;">
✨ EXPLORE • DISCOVER • ANALYZE ✨
</p>

<p style="color:#F472B6;">
Created using Python | Streamlit | Pandas | Plotly
</p>

</div>
""", unsafe_allow_html=True)
