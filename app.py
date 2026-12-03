
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import io

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide"
)

# =====================================================
# 2. PREMIUM DARK DASHBOARD DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0B1120, #111827, #172554);
    color: #F8FAFC;
}

[data-testid="stMain"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827, #1E1B4B, #172554);
    border-right: 1px solid #374151;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color: #DDD6FE !important;
    font-weight: 600;
}

h1, h2, h3 {
    color: #C4B5FD !important;
    font-weight: 700;
}

p, label {
    color: #E2E8F0;
}

[data-baseweb="select"] > div {
    background-color: #1E293B !important;
    border: 1px solid #6366F1 !important;
    border-radius: 10px !important;
    color: white !important;
}

[data-baseweb="select"] span {
    color: white !important;
}

[data-testid="stSlider"] {
    color: #A78BFA;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #1E293B, #312E81);
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #6366F1;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.15);
}

[data-testid="stMetricLabel"] {
    color: #C4B5FD !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

button[data-baseweb="tab"] {
    color: #C4B5FD !important;
    font-weight: 600;
}

[data-testid="stFileUploader"] {
    background: #1E293B;
    border: 1px dashed #818CF8;
    border-radius: 12px;
    padding: 12px;
}

[data-testid="stExpander"] {
    background: #1E293B;
    border: 1px solid #6366F1;
    border-radius: 12px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #6366F1;
    border-radius: 10px;
}

hr {
    border-color: #475569;
}

.stButton > button {
    background: linear-gradient(90deg, #6366F1, #9333EA);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #7C3AED, #4F46E5);
    color: white;
    border: none;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. COLORS AND DARK CHART THEME
# =====================================================

COLORS = px.colors.qualitative.Bold

def apply_dark_theme(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#111827",
        font=dict(
            color="#F8FAFC",
            size=13,
            family="Arial"
        ),
        title_font=dict(
            color="#C4B5FD",
            size=20
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="#374151",
            zerolinecolor="#6366F1"
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#374151",
            zerolinecolor="#6366F1"
        ),
        margin=dict(
            l=40,
            r=30,
            t=65,
            b=45
        )
    )

    return fig

# =====================================================
# 4. LOAD AND CLEAN DATA
# =====================================================

@st.cache_data(show_spinner="Loading Airbnb dataset...")

def load_data(file_bytes):

    df = pd.read_csv(
        io.BytesIO(file_bytes),
        low_memory=False
    )

    # Standardize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    # Remove unnecessary columns
    df.drop(
        columns=[
            "id",
            "lat",
            "long",
            "country_code",
            "house_rules"
        ],
        errors="ignore",
        inplace=True
    )

    # Numeric columns
    numeric_cols = [
        "price",
        "service_fee",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "review_rate_number",
        "calculated_host_listings_count",
        "availability_365",
        "construction_year",
        "host_id",
        "number_of_reviews_ltm"
    ]

    for col in numeric_cols:

        if col in df.columns:

            df[col] = (
                df[col]
                .astype(str)
                .str.replace(r"[$,]", "", regex=True)
                .str.strip()
            )

            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

    # Date conversion
    if "last_review" in df.columns:

        df["last_review"] = pd.to_datetime(
            df["last_review"],
            errors="coerce"
        )

    # Clean categorical columns
    for col in df.select_dtypes(include="object").columns:

        df[col] = (
            df[col]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

    # Correct spelling
    if "neighbourhood_group" in df.columns:

        df["neighbourhood_group"] = (
            df["neighbourhood_group"].replace({
                "brookln": "Brooklyn",
                "manhatan": "Manhattan"
            })
        )

    return df


# =====================================================
# 5. ADVANCED DYNAMIC CHART BUILDER FUNCTION
# =====================================================

def render_chart_builder(
    data,
    numeric_columns,
    section_key,
    default_x=None,
    default_y=None
):

    st.markdown("---")

    st.markdown("### 🎨 Create Your Own Interactive Graph")

    st.caption(
        "Choose your parameters and create a new visualization."
    )

    if data.empty:

        st.warning("No data available for chart creation.")
        return

    if not numeric_columns:

        st.warning(
            "No numeric columns found in the selected dataset."
        )
        return

    all_columns = data.columns.tolist()

    # Default X parameter
    if default_x not in all_columns:
        default_x = all_columns[0]

    # Default Y parameter
    if default_y not in numeric_columns:
        default_y = numeric_columns[0]

    # -----------------------------
    # CHART SETTINGS
    # -----------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        chart_type = st.selectbox(
            "📊 Select Chart Type",
            [
                "Bar Chart",
                "Line Chart",
                "Area Chart",
                "Scatter Plot",
                "Pie Chart",
                "Histogram",
                "Box Plot",
                "Violin Plot",
                "Treemap",
                "Funnel Chart"
            ],
            key=f"{section_key}_chart"
        )

    with col2:

        x_parameter = st.selectbox(
            "📌 Select X-axis / Category",
            all_columns,
            index=all_columns.index(default_x),
            key=f"{section_key}_x"
        )

    with col3:

        y_parameter = st.selectbox(
            "📈 Select Y-axis Parameter",
            numeric_columns,
            index=numeric_columns.index(default_y),
            key=f"{section_key}_y"
        )

    col4, col5, col6 = st.columns(3)

    with col4:

        aggregation = st.selectbox(
            "🧮 Select Calculation",
            [
                "Average",
                "Sum",
                "Count",
                "Minimum",
                "Maximum",
                "Median"
            ],
            key=f"{section_key}_aggregation"
        )

    with col5:

        color_options = ["None"] + all_columns

        color_parameter = st.selectbox(
            "🎨 Select Color Parameter",
            color_options,
            key=f"{section_key}_color"
        )

    with col6:

        top_n = st.selectbox(
            "🔢 Show Categories",
            [5, 10, 15, 20, 30, 50, "All"],
            key=f"{section_key}_top"
        )

    color_col = (
        None if color_parameter == "None"
        else color_parameter
    )

    if color_col == x_parameter:
        color_col = None

    # -----------------------------
    # PREPARE DATA
    # -----------------------------

    try:

        chart_df = data.copy()

        # For raw-data chart types
        raw_chart_types = [
            "Scatter Plot",
            "Histogram",
            "Box Plot",
            "Violin Plot"
        ]

        if chart_type in raw_chart_types:

            required_columns = [x_parameter]

            if chart_type != "Histogram":
                required_columns.append(y_parameter)

            chart_df = chart_df.dropna(
                subset=required_columns
            )

            if len(chart_df) > 10000:

                chart_df = chart_df.sample(
                    10000,
                    random_state=42
                )

            # Apply top category filter
            if top_n != "All":

                top_categories = (
                    chart_df[x_parameter]
                    .value_counts()
                    .head(top_n)
                    .index
                )

                chart_df = chart_df[
                    chart_df[x_parameter].isin(top_categories)
                ]

            plot_data = chart_df.copy()

        else:

            # Group data
            chart_df = chart_df.dropna(
                subset=[x_parameter]
            )

            group_columns = [x_parameter]

            if color_col is not None:
                group_columns.append(color_col)

            if aggregation == "Count":

                plot_data = (
                    chart_df.groupby(
                        group_columns,
                        dropna=False
                    )
                    .size()
                    .reset_index(name="Chart_Value")
                )

            else:

                chart_df = chart_df.dropna(
                    subset=[y_parameter]
                )

                agg_functions = {
                    "Average": "mean",
                    "Sum": "sum",
                    "Minimum": "min",
                    "Maximum": "max",
                    "Median": "median"
                }

                plot_data = (
                    chart_df.groupby(
                        group_columns,
                        dropna=False
                    )[y_parameter]
                    .agg(agg_functions[aggregation])
                    .reset_index()
                    .rename(
                        columns={
                            y_parameter: "Chart_Value"
                        }
                    )
                )

            # Top categories
            if top_n != "All":

                top_categories = (
                    plot_data.groupby(x_parameter)["Chart_Value"]
                    .sum()
                    .nlargest(top_n)
                    .index
                )

                plot_data = plot_data[
                    plot_data[x_parameter].isin(top_categories)
                ]

        # -----------------------------
        # CREATE GRAPH
        # -----------------------------

        if plot_data.empty:

            st.warning(
                "No data available for these selected parameters."
            )
            return

        st.markdown("### 📊 Your Interactive Visualization")

        fig = None

        # BAR CHART
        if chart_type == "Bar Chart":

            fig = px.bar(
                plot_data,
                x=x_parameter,
                y="Chart_Value",
                color=color_col,
                barmode="group",
                title=f"{aggregation} {y_parameter} by {x_parameter}",
                color_discrete_sequence=COLORS
            )

        # LINE CHART
        elif chart_type == "Line Chart":

            fig = px.line(
                plot_data,
                x=x_parameter,
                y="Chart_Value",
                color=color_col,
                markers=True,
                title=f"{aggregation} {y_parameter} Trend",
                color_discrete_sequence=COLORS
            )

        # AREA CHART
        elif chart_type == "Area Chart":

            fig = px.area(
                plot_data,
                x=x_parameter,
                y="Chart_Value",
                color=color_col,
                title=f"{y_parameter} Area Analysis",
                color_discrete_sequence=COLORS
            )

        # SCATTER PLOT
        elif chart_type == "Scatter Plot":

            fig = px.scatter(
                plot_data,
                x=x_parameter,
                y=y_parameter,
                color=color_col,
                opacity=0.7,
                title=f"{x_parameter} vs {y_parameter}",
                color_discrete_sequence=COLORS
            )

        # PIE CHART
        elif chart_type == "Pie Chart":

            pie_data = (
                plot_data.groupby(x_parameter)["Chart_Value"]
                .sum()
                .reset_index()
            )

            fig = px.pie(
                pie_data,
                names=x_parameter,
                values="Chart_Value",
                hole=0.45,
                title=f"{aggregation} {y_parameter} Distribution",
                color_discrete_sequence=COLORS
            )

            fig.update_traces(
                textinfo="label+percent"
            )

        # HISTOGRAM
        elif chart_type == "Histogram":

            if not pd.api.types.is_numeric_dtype(
                plot_data[x_parameter]
            ):

                st.warning(
                    "Histogram requires a numeric X-axis parameter."
                )

            else:

                fig = px.histogram(
                    plot_data,
                    x=x_parameter,
                    color=color_col,
                    nbins=40,
                    title=f"Distribution of {x_parameter}",
                    color_discrete_sequence=COLORS
                )

        # BOX PLOT
        elif chart_type == "Box Plot":

            fig = px.box(
                plot_data,
                x=x_parameter,
                y=y_parameter,
                color=color_col,
                title=f"{y_parameter} Box Plot",
                color_discrete_sequence=COLORS
            )

        # VIOLIN PLOT
        elif chart_type == "Violin Plot":

            fig = px.violin(
                plot_data,
                x=x_parameter,
                y=y_parameter,
                color=color_col,
                box=True,
                points="outliers",
                title=f"{y_parameter} Violin Plot",
                color_discrete_sequence=COLORS
            )

        # TREEMAP
        elif chart_type == "Treemap":

            tree_data = (
                plot_data.groupby(x_parameter)["Chart_Value"]
                .sum()
                .reset_index()
            )

            fig = px.treemap(
                tree_data,
                path=[x_parameter],
                values="Chart_Value",
                color="Chart_Value",
                title=f"{y_parameter} Treemap",
                color_continuous_scale="Viridis"
            )

        # FUNNEL CHART
        elif chart_type == "Funnel Chart":

            funnel_data = (
                plot_data.groupby(x_parameter)["Chart_Value"]
                .sum()
                .reset_index()
                .sort_values(
                    "Chart_Value",
                    ascending=False
                )
            )

            fig = px.funnel(
                funnel_data,
                x="Chart_Value",
                y=x_parameter,
                title=f"{y_parameter} Funnel Analysis",
                color_discrete_sequence=COLORS
            )

        # -----------------------------
        # DISPLAY CHART
        # -----------------------------

        if fig is not None:

            fig = apply_dark_theme(fig)

            fig.update_layout(
                height=550,
                title_x=0.5,
                hovermode="closest"
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                theme=None,
                key=f"{section_key}_plot"
            )

            # -----------------------------
            # CHART INFORMATION
            # -----------------------------

            st.markdown("### 📌 Chart Information")

            m1, m2, m3 = st.columns(3)

            m1.metric(
                "📊 Chart Type",
                chart_type
            )

            m2.metric(
                "📁 Categories",
                f"{plot_data[x_parameter].nunique():,}"
            )

            m3.metric(
                "📌 Records",
                f"{len(plot_data):,}"
            )

            # -----------------------------
            # DOWNLOAD DATA
            # -----------------------------

            st.markdown("### 📥 Download Your Analysis")

            csv_data = plot_data.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                "⬇️ Download Chart Data (CSV)",
                data=csv_data,
                file_name=f"airbnb_{section_key}_analysis.csv",
                mime="text/csv",
                key=f"{section_key}_download"
            )

    except Exception as e:

        st.error(
            "Unable to create this graph. "
            "Please try different parameters."
        )

        st.caption(str(e))


# =====================================================
# 6. DASHBOARD TITLE
# =====================================================

st.title("🏡 Airbnb Analytics Dashboard")

st.markdown(
    "### ✨ Explore Listings | Pricing | Availability | Hosts | Reviews"
)

st.markdown("---")


# =====================================================
# 7. FILE UPLOAD
# =====================================================

uploaded_file = st.file_uploader(
    "📂 Upload Your Airbnb CSV Dataset",
    type=["csv"]
)

if uploaded_file is None:

    st.info(
        "👆 Please upload your Airbnb CSV dataset to begin."
    )

    st.stop()


# =====================================================
# 8. LOAD DATA
# =====================================================

df = load_data(uploaded_file.getvalue())

if df.empty:

    st.error("Your uploaded dataset is empty.")
    st.stop()


# =====================================================
# 9. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("## 🎛️ Dashboard Filters")

st.sidebar.caption(
    "Customize your Airbnb analysis"
)

filtered_df = df.copy()

# Neighbourhood
if "neighbourhood_group" in df.columns:

    options = (
        ["All"] +
        sorted(df["neighbourhood_group"].dropna().unique().tolist())
    )

    selected = st.sidebar.selectbox(
        "📍 Neighbourhood",
        options
    )

    if selected != "All":

        filtered_df = filtered_df[
            filtered_df["neighbourhood_group"] == selected
        ]


# Room Type
if "room_type" in df.columns:

    options = (
        ["All"] +
        sorted(df["room_type"].dropna().unique().tolist())
    )

    selected = st.sidebar.selectbox(
        "🏠 Room Type",
        options
    )

    if selected != "All":

        filtered_df = filtered_df[
            filtered_df["room_type"] == selected
        ]


# Host Verification
if "host_identity_verified" in df.columns:

    options = (
        ["All"] +
        sorted(df["host_identity_verified"].dropna().unique().tolist())
    )

    selected = st.sidebar.selectbox(
        "👤 Host Verification",
        options
    )

    if selected != "All":

        filtered_df = filtered_df[
            filtered_df["host_identity_verified"] == selected
        ]


# Cancellation Policy
if "cancellation_policy" in df.columns:

    options = (
        ["All"] +
        sorted(df["cancellation_policy"].dropna().unique().tolist())
    )

    selected = st.sidebar.selectbox(
        "📋 Cancellation Policy",
        options
    )

    if selected != "All":

        filtered_df = filtered_df[
            filtered_df["cancellation_policy"] == selected
        ]


# Instant Bookable
if "instant_bookable" in df.columns:

    options = (
        ["All"] +
        sorted(df["instant_bookable"].dropna().unique().tolist())
    )

    selected = st.sidebar.selectbox(
        "⚡ Instant Bookable",
        options
    )

    if selected != "All":

        filtered_df = filtered_df[
            filtered_df["instant_bookable"] == selected
        ]


# Price Range
if "price" in df.columns and df["price"].notna().any():

    min_price = int(df["price"].min())
    max_price = int(df["price"].max())

    if min_price < max_price:

        price_range = st.sidebar.slider(
            "💰 Price Range",
            min_price,
            max_price,
            (min_price, max_price)
        )

        filtered_df = filtered_df[
            filtered_df["price"].between(*price_range)
        ]


# Availability
if "availability_365" in df.columns:

    selected = st.sidebar.selectbox(
        "📅 Availability",
        ["All", "Available", "Not Available"]
    )

    if selected == "Available":

        filtered_df = filtered_df[
            filtered_df["availability_365"] > 0
        ]

    elif selected == "Not Available":

        filtered_df = filtered_df[
            filtered_df["availability_365"] == 0
        ]


# =====================================================
# 10. KPI CARDS
# =====================================================

st.markdown("## 📊 Key Performance Indicators")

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

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "🏠 Total Listings",
    f"{total_listings:,}"
)

k2.metric(
    "💰 Average Price",
    f"${avg_price:,.0f}"
)

k3.metric(
    "📅 Availability",
    f"{avg_availability:.1f} Days"
)

k4.metric(
    "👤 Total Hosts",
    f"{total_hosts:,}"
)

k5.metric(
    "⭐ Total Reviews",
    f"{total_reviews:,.0f}"
)

st.markdown("---")


# =====================================================
# 11. DETECT COLUMN TYPES
# =====================================================

numeric_columns = filtered_df.select_dtypes(
    include=np.number
).columns.tolist()

categorical_columns = filtered_df.select_dtypes(
    include=["object", "category"]
).columns.tolist()


# =====================================================
# 12. DASHBOARD TABS
# =====================================================

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🏠 Overview",
    "📍 Location",
    "💰 Pricing",
    "📅 Availability",
    "👤 Hosts",
    "⭐ Reviews",
    "🎨 Advanced Analysis"
])


# =====================================================
# TAB 1 - OVERVIEW
# =====================================================

with tab1:

    st.subheader("🏠 Airbnb Overview")

    st.markdown(
        "Explore your overall Airbnb dataset."
    )

    default_x = (
        "room_type"
        if "room_type" in filtered_df.columns
        else filtered_df.columns[0]
    )

    default_y = (
        "price"
        if "price" in numeric_columns
        else numeric_columns[0] if numeric_columns else None
    )

    render_chart_builder(
        filtered_df,
        numeric_columns,
        "overview",
        default_x,
        default_y
    )


# =====================================================
# TAB 2 - LOCATION ANALYSIS
# =====================================================

with tab2:

    st.subheader("📍 Location Analysis")

    st.markdown(
        "Explore neighbourhoods, locations and listing patterns."
    )

    default_x = (
        "neighbourhood_group"
        if "neighbourhood_group" in filtered_df.columns
        else "neighbourhood"
        if "neighbourhood" in filtered_df.columns
        else filtered_df.columns[0]
    )

    default_y = (
        "price"
        if "price" in numeric_columns
        else numeric_columns[0] if numeric_columns else None
    )

    render_chart_builder(
        filtered_df,
        numeric_columns,
        "location",
        default_x,
        default_y
    )


# =====================================================
# TAB 3 - PRICING ANALYSIS
# =====================================================

with tab3:

    st.subheader("💰 Pricing Analysis")

    st.markdown(
        "Compare Airbnb prices with different dataset parameters."
    )

    default_x = (
        "room_type"
        if "room_type" in filtered_df.columns
        else filtered_df.columns[0]
    )

    default_y = (
        "price"
        if "price" in numeric_columns
        else numeric_columns[0] if numeric_columns else None
    )

    render_chart_builder(
        filtered_df,
        numeric_columns,
        "pricing",
        default_x,
        default_y
    )


# =====================================================
# TAB 4 - AVAILABILITY ANALYSIS
# =====================================================

with tab4:

    st.subheader("📅 Availability Analysis")

    st.markdown(
        "Understand availability patterns and property activity."
    )

    default_x = (
        "room_type"
        if "room_type" in filtered_df.columns
        else filtered_df.columns[0]
    )

    default_y = (
        "availability_365"
        if "availability_365" in numeric_columns
        else numeric_columns[0] if numeric_columns else None
    )

    render_chart_builder(
        filtered_df,
        numeric_columns,
        "availability",
        default_x,
        default_y
    )


# =====================================================
# TAB 5 - HOST ANALYSIS
# =====================================================

with tab5:

    st.subheader("👤 Host Analysis")

    st.markdown(
        "Explore host performance, listings and verification."
    )

    default_x = (
        "host_name"
        if "host_name" in filtered_df.columns
        else "host_identity_verified"
        if "host_identity_verified" in filtered_df.columns
        else filtered_df.columns[0]
    )

    default_y = (
        "calculated_host_listings_count"
        if "calculated_host_listings_count" in numeric_columns
        else "price"
        if "price" in numeric_columns
        else numeric_columns[0] if numeric_columns else None
    )

    render_chart_builder(
        filtered_df,
        numeric_columns,
        "hosts",
        default_x,
        default_y
    )


# =====================================================
# TAB 6 - REVIEWS ANALYSIS
# =====================================================

with tab6:

    st.subheader("⭐ Reviews & Ratings Analysis")

    st.markdown(
        "Explore guest reviews, ratings and customer engagement."
    )

    default_x = (
        "room_type"
        if "room_type" in filtered_df.columns
        else filtered_df.columns[0]
    )

    default_y = (
        "number_of_reviews"
        if "number_of_reviews" in numeric_columns
        else "reviews_per_month"
        if "reviews_per_month" in numeric_columns
        else numeric_columns[0] if numeric_columns else None
    )

    render_chart_builder(
        filtered_df,
        numeric_columns,
        "reviews",
        default_x,
        default_y
    )


# =====================================================
# TAB 7 - ADVANCED ANALYSIS
# =====================================================

with tab7:

    st.subheader("🎨 Advanced Dynamic Chart Builder")

    st.markdown(
        "### ✨ Create Any Chart Using Any Dataset Parameter"
    )

    st.info(
        "Choose any column, chart type, calculation and colors "
        "to create your own interactive visualization."
    )

    default_x = (
        "neighbourhood_group"
        if "neighbourhood_group" in filtered_df.columns
        else filtered_df.columns[0]
    )

    default_y = (
        "price"
        if "price" in numeric_columns
        else numeric_columns[0] if numeric_columns else None
    )

    render_chart_builder(
        filtered_df,
        numeric_columns,
        "advanced",
        default_x,
        default_y
    )


# =====================================================
# 13. DATA PREVIEW
# =====================================================

st.markdown("---")

with st.expander("📋 View Filtered Airbnb Dataset"):

    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )

    st.download_button(
        "⬇️ Download Filtered Dataset",
        data=filtered_df.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_filtered_data.csv",
        mime="text/csv",
        key="download_filtered_dataset"
    )


# =====================================================
# 14. FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    """
    <center>
    🏡 Airbnb Analytics Dashboard |
    Built with Python, Streamlit & Plotly ✨
    </center>
    """,
    unsafe_allow_html=True
)
