import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------
# PAGE CONFIG + THEME
# ---------------------------------------------------------
st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

BG = "#0B1020"
CARD = "#151D32"
TEXT = "#F4F7FB"
MUTED = "#AAB6CC"
ACCENT = "#8B5CF6"

PALETTE = [
    "#8B5CF6", "#06B6D4", "#F59E0B", "#EC4899",
    "#22C55E", "#F97316", "#60A5FA", "#E879F9"
]

st.markdown(f"""
<style>
    .stApp {{ background: {BG}; color: {TEXT}; }}
    [data-testid="stSidebar"] {{ background: #11182B; }}

    [data-testid="stMetric"] {{
        background: {CARD};
        border: 1px solid #283653;
        padding: 18px 20px;
        border-radius: 16px;
    }}

    [data-testid="stMetricLabel"] {{ color: {MUTED}; }}
    [data-testid="stMetricValue"] {{ color: {TEXT}; }}
    h1, h2, h3 {{ color: {TEXT}; }}

    div[data-testid="stFileUploader"] {{
        background: {CARD};
        padding: 16px;
        border-radius: 14px;
        border: 1px dashed #64748b;
    }}

    .small-note {{
        color: {MUTED};
        font-size: 0.9rem;
    }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------
def standardize_columns(data):

    data = data.copy()
    data.columns = [str(c).strip() for c in data.columns]

    rename_map = {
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
        "availability 365": "availability_365",
        "host identity verified": "host_identity_verified",
        "country code": "country_code"
    }

    data = data.rename(columns=rename_map)

    return data


def clean_airbnb_data(raw):

    data = standardize_columns(raw)

    # Remove unnecessary columns
    data = data.drop(
        columns=[
            c for c in [
                "id", "lat", "long",
                "country_code", "house_rules"
            ] if c in data.columns
        ],
        errors="ignore"
    )

    # Convert numeric columns
    numeric_cols = [
        "price",
        "service_fee",
        "Construction_year",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "review_rate_number",
        "calculated_host_listings_count",
        "availability_365"
    ]

    for col in numeric_cols:

        if col in data.columns:

            cleaned = (
                data[col]
                .astype(str)
                .str.replace(r"[$,]", "", regex=True)
                .str.strip()
                .replace({
                    "": np.nan,
                    "nan": np.nan,
                    "None": np.nan
                })
            )

            data[col] = pd.to_numeric(
                cleaned,
                errors="coerce"
            )

    # Convert date column
    if "last_review" in data.columns:

        data["last_review"] = pd.to_datetime(
            data["last_review"],
            errors="coerce"
        )

        data["Year"] = data["last_review"].dt.year
        data["Month"] = data["last_review"].dt.month

    # Fill missing text values
    text_cols = data.select_dtypes(
        include=["object", "string"]
    ).columns

    for col in text_cols:

        data[col] = (
            data[col]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

        data[col] = data[col].replace({
            "": "Unknown",
            "nan": "Unknown"
        })

    # Correct spelling variations
    if "neighbourhood_group" in data.columns:

        data["neighbourhood_group"] = (
            data["neighbourhood_group"].replace({
                "brookln": "Brooklyn",
                "manhatan": "Manhattan"
            })
        )

    return data


def has_cols(data, cols):
    return all(c in data.columns for c in cols)


def chart_layout(fig, height=390):

    fig.update_layout(
        height=height,
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font=dict(
            color=TEXT,
            family="Arial",
            size=12
        ),
        title=dict(
            font=dict(
                size=17,
                color="#E9D5FF"
            ),
            x=0.02
        ),
        margin=dict(
            l=20,
            r=20,
            t=65,
            b=35
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hoverlabel=dict(
            bgcolor="#202B45",
            font_color=TEXT
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED)
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor="#2B3853",
        zeroline=False,
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED)
    )

    return fig


def show_chart(fig, key=None):

    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True,
        config={
            "displaylogo": False,
            "scrollZoom": True
        },
        key=key
    )


def top_bar(data, category, value, title, top_n=10, color=None):

    temp = (
        data.groupby(category, dropna=False)[value]
        .mean()
        .nlargest(top_n)
        .reset_index()
    )

    fig = px.bar(
        temp,
        x=value,
        y=category,
        orientation="h",
        color=color or category,
        color_discrete_sequence=PALETTE,
        text_auto=".2s",
        title=title
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        showlegend=False
    )

    return fig


# ---------------------------------------------------------
# NEW CUSTOM GRAPH BUILDER
# Original graphs are not removed.
# This function adds extra graphs below existing graphs.
# ---------------------------------------------------------
def render_custom_graph_builder(data, section_key):

    st.markdown("---")

    st.subheader("🎨 Create Your Own Graph")

    st.caption(
        "Choose any available columns and create an additional graph. "
        "Your original graphs above are unchanged."
    )

    if data.empty:
        st.info("No data available for custom graph.")
        return

    all_columns = data.columns.tolist()

    numeric_columns = data.select_dtypes(
        include=np.number
    ).columns.tolist()

    if not all_columns:
        st.info("No columns are available.")
        return

    with st.expander(
        "✨ Open Custom Graph Builder",
        expanded=False
    ):

        c1, c2, c3 = st.columns(3)

        with c1:

            chart_type = st.selectbox(
                "Graph type",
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
                key=f"{section_key}_chart_type"
            )

        with c2:

            x_col = st.selectbox(
                "X-axis / Category",
                all_columns,
                key=f"{section_key}_x"
            )

        with c3:

            y_options = (
                numeric_columns
                if numeric_columns
                else all_columns
            )

            y_col = st.selectbox(
                "Y-axis / Values",
                y_options,
                key=f"{section_key}_y"
            )

        c4, c5, c6 = st.columns(3)

        with c4:

            aggregation = st.selectbox(
                "Aggregation",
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

        with c5:

            color_options = (
                ["None"] +
                [c for c in all_columns if c != x_col]
            )

            color_col = st.selectbox(
                "Color / Group (optional)",
                color_options,
                key=f"{section_key}_color"
            )

        with c6:

            top_n = st.slider(
                "Top categories",
                5,
                30,
                10,
                key=f"{section_key}_top_n"
            )

        # ---------------------------------------------
        # HISTOGRAM
        # ---------------------------------------------
        if chart_type == "Histogram":

            if not pd.api.types.is_numeric_dtype(data[x_col]):

                st.warning(
                    "For Histogram, please select a numeric column in X-axis."
                )

                return

            plot_data = data[
                [x_col] +
                ([color_col] if color_col != "None" else [])
            ].dropna(subset=[x_col])

            fig = px.histogram(
                plot_data,
                x=x_col,
                color=None if color_col == "None" else color_col,
                nbins=35,
                color_discrete_sequence=PALETTE,
                title=f"Distribution of {x_col}"
            )

        # ---------------------------------------------
        # SCATTER PLOT
        # ---------------------------------------------
        elif chart_type == "Scatter Plot":

            if not numeric_columns:

                st.warning(
                    "Scatter Plot ke liye numeric columns required hain."
                )

                return

            y_col = st.selectbox(
                "Scatter Y-axis",
                numeric_columns,
                key=f"{section_key}_scatter_y"
            )

            if not pd.api.types.is_numeric_dtype(data[x_col]):

                st.warning(
                    "Scatter Plot ke X-axis ke liye numeric column select karo."
                )

                return

            plot_data = data[
                [x_col, y_col] +
                ([color_col] if color_col != "None" else [])
            ].dropna(subset=[x_col, y_col])

            fig = px.scatter(
                plot_data,
                x=x_col,
                y=y_col,
                color=None if color_col == "None" else color_col,
                opacity=0.65,
                color_discrete_sequence=PALETTE,
                title=f"{y_col} vs {x_col}"
            )

        # ---------------------------------------------
        # BOX PLOT AND VIOLIN PLOT
        # ---------------------------------------------
        elif chart_type in ["Box Plot", "Violin Plot"]:

            if not numeric_columns:

                st.warning(
                    "Box/Violin Plot ke liye numeric column required hai."
                )

                return

            y_col = st.selectbox(
                "Numeric value",
                numeric_columns,
                key=f"{section_key}_distribution_y"
            )

            plot_data = data[
                [x_col, y_col] +
                ([color_col] if color_col != "None" else [])
            ].dropna(subset=[y_col])

            if chart_type == "Box Plot":

                fig = px.box(
                    plot_data,
                    x=x_col,
                    y=y_col,
                    color=None if color_col == "None" else color_col,
                    color_discrete_sequence=PALETTE,
                    title=f"{y_col} by {x_col}"
                )

            else:

                fig = px.violin(
                    plot_data,
                    x=x_col,
                    y=y_col,
                    color=None if color_col == "None" else color_col,
                    box=True,
                    points="outliers",
                    color_discrete_sequence=PALETTE,
                    title=f"{y_col} by {x_col}"
                )

        # ---------------------------------------------
        # BAR, LINE, AREA, PIE, TREEMAP, FUNNEL
        # ---------------------------------------------
        else:

            value_col = y_col

            if aggregation == "Count":

                group_cols = (
                    [x_col] +
                    ([color_col] if color_col != "None" else [])
                )

                grouped = (
                    data.groupby(
                        group_cols,
                        dropna=False
                    )
                    .size()
                    .reset_index(name="Chart_Value")
                )

                y_label = "Count"

            else:

                if not pd.api.types.is_numeric_dtype(data[value_col]):

                    st.warning(
                        "Selected Y-axis column must be numeric for this aggregation."
                    )

                    return

                agg_map = {
                    "Average": "mean",
                    "Sum": "sum",
                    "Minimum": "min",
                    "Maximum": "max",
                    "Median": "median"
                }

                group_cols = (
                    [x_col] +
                    ([color_col] if color_col != "None" else [])
                )

                grouped = (
                    data.groupby(
                        group_cols,
                        dropna=False
                    )[value_col]
                    .agg(agg_map[aggregation])
                    .reset_index(name="Chart_Value")
                )

                y_label = f"{aggregation} of {value_col}"

            grouped = (
                grouped.sort_values(
                    "Chart_Value",
                    ascending=False
                )
                .head(top_n)
            )

            color_arg = (
                None if color_col == "None"
                else color_col
            )

            if chart_type == "Bar Chart":

                fig = px.bar(
                    grouped,
                    x=x_col,
                    y="Chart_Value",
                    color=color_arg,
                    barmode="group",
                    text_auto=".2s",
                    color_discrete_sequence=PALETTE,
                    title=f"{y_label} by {x_col}"
                )

            elif chart_type == "Line Chart":

                fig = px.line(
                    grouped,
                    x=x_col,
                    y="Chart_Value",
                    color=color_arg,
                    markers=True,
                    color_discrete_sequence=PALETTE,
                    title=f"{y_label} by {x_col}"
                )

            elif chart_type == "Area Chart":

                fig = px.area(
                    grouped,
                    x=x_col,
                    y="Chart_Value",
                    color=color_arg,
                    color_discrete_sequence=PALETTE,
                    title=f"{y_label} by {x_col}"
                )

            elif chart_type == "Pie Chart":

                pie_data = (
                    grouped.groupby(
                        x_col,
                        as_index=False
                    )["Chart_Value"]
                    .sum()
                )

                fig = px.pie(
                    pie_data,
                    names=x_col,
                    values="Chart_Value",
                    hole=0.4,
                    color_discrete_sequence=PALETTE,
                    title=f"{y_label} by {x_col}"
                )

            elif chart_type == "Treemap":

                fig = px.treemap(
                    grouped,
                    path=[x_col],
                    values="Chart_Value",
                    color="Chart_Value",
                    color_continuous_scale="Purples",
                    title=f"{y_label} by {x_col}"
                )

            else:

                fig = px.funnel(
                    grouped,
                    x="Chart_Value",
                    y=x_col,
                    color_discrete_sequence=PALETTE,
                    title=f"{y_label} by {x_col}"
                )

        # ---------------------------------------------
        # CUSTOM GRAPH STYLING
        # ---------------------------------------------
        fig.update_layout(
            paper_bgcolor=CARD,
            plot_bgcolor=CARD,
            font=dict(color=TEXT),
            title=dict(
                font=dict(
                    color="#E9D5FF",
                    size=18
                )
            ),
            margin=dict(
                l=20,
                r=20,
                t=65,
                b=35
            )
        )

        fig.update_xaxes(
            showgrid=False,
            tickfont=dict(color=MUTED),
            title_font=dict(color=MUTED)
        )

        fig.update_yaxes(
            showgrid=True,
            gridcolor="#2B3853",
            tickfont=dict(color=MUTED),
            title_font=dict(color=MUTED)
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displaylogo": False},
            key=f"{section_key}_custom_chart"
        )


# ---------------------------------------------------------
# HEADER + FILE UPLOAD
# ---------------------------------------------------------
st.title("🏡 Airbnb Data Analytics Dashboard")

st.markdown(
    "<p class='small-note'>Interactive insights into listings, pricing, "
    "availability, hosts, customer preferences and reviews.</p>",
    unsafe_allow_html=True
)

with st.container():

    st.subheader("📂 Upload your Airbnb dataset")

    uploaded_file = st.file_uploader(
        "Choose your CSV file (the 35 MB dataset can stay on your computer)",
        type=["csv"],
        help="Upload the CSV whenever you open the Streamlit app. The dataset does not need to be committed to GitHub."
    )

if uploaded_file is None:

    st.info(
        "👆 Upload your Airbnb_Open_Data.csv file to display the dashboard."
    )

    st.markdown("""
    **How this works**

    1. Keep the large CSV file on your computer.
    2. Upload it using the button above after opening the Streamlit app.
    3. Only the Python app code needs to be deployed to GitHub.
    """)

    st.stop()


@st.cache_data(show_spinner="Reading and cleaning your Airbnb data...")
def load_data(file_bytes):

    from io import BytesIO

    raw = pd.read_csv(
        BytesIO(file_bytes),
        low_memory=False
    )

    return clean_airbnb_data(raw)


try:

    df = load_data(uploaded_file.getvalue())

except Exception as e:

    st.error(f"Could not read this CSV file: {e}")
    st.stop()


if df.empty:

    st.error("The uploaded CSV has no rows.")
    st.stop()


st.success(
    f"Dataset loaded successfully: {len(df):,} rows × {len(df.columns):,} columns"
)


# ---------------------------------------------------------
# SIDEBAR FILTERS
# ---------------------------------------------------------
st.sidebar.title("🎛️ Dashboard Filters")

filtered = df.copy()


if "neighbourhood_group" in filtered.columns:

    options = sorted(
        filtered["neighbourhood_group"].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        "Neighbourhood group",
        options,
        default=options
    )

    if selected:
        filtered = filtered[
            filtered["neighbourhood_group"].isin(selected)
        ]


if "room_type" in filtered.columns:

    options = sorted(
        filtered["room_type"].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        "Room type",
        options,
        default=options
    )

    if selected:
        filtered = filtered[
            filtered["room_type"].isin(selected)
        ]


if "neighbourhood" in filtered.columns:

    options = sorted(
        filtered["neighbourhood"].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        "Neighbourhood",
        options,
        default=options[:min(20, len(options))]
    )

    if selected:
        filtered = filtered[
            filtered["neighbourhood"].isin(selected)
        ]


if "price" in filtered.columns and filtered["price"].notna().any():

    pmin = float(filtered["price"].min())
    pmax = float(filtered["price"].max())

    if pmin < pmax:

        price_range = st.sidebar.slider(
            "Price range",
            min_value=pmin,
            max_value=pmax,
            value=(pmin, pmax),
            step=max(1.0, (pmax-pmin)/200)
        )

        filtered = filtered[
            filtered["price"].between(*price_range)
        ]


st.sidebar.caption(
    f"Showing {len(filtered):,} of {len(df):,} listings"
)


if filtered.empty:

    st.warning(
        "No rows match the selected filters. Change the filters in the sidebar."
    )

    st.stop()


# ---------------------------------------------------------
# KPI CARDS
# ---------------------------------------------------------
def metric_sum(col):

    return (
        filtered[col].sum()
        if col in filtered.columns
        else 0
    )


def metric_mean(col):

    return (
        filtered[col].mean()
        if col in filtered.columns
        else np.nan
    )


k1, k2, k3, k4, k5 = st.columns(5)

k1.metric(
    "🏠 Total Listings",
    f"{len(filtered):,}"
)

k2.metric(
    "💰 Average Price",
    f"${metric_mean('price'):,.0f}"
    if pd.notna(metric_mean("price"))
    else "N/A"
)

k3.metric(
    "📅 Avg Availability",
    f"{metric_mean('availability_365'):.1f} days"
    if pd.notna(metric_mean("availability_365"))
    else "N/A"
)

k4.metric(
    "👤 Total Hosts",
    f"{filtered['host_id'].nunique():,}"
    if "host_id" in filtered.columns
    else (
        f"{filtered['host_name'].nunique():,}"
        if "host_name" in filtered.columns
        else "N/A"
    )
)

k5.metric(
    "⭐ Total Reviews",
    f"{metric_sum('number_of_reviews'):,.0f}"
    if "number_of_reviews" in filtered.columns
    else "N/A"
)


st.divider()


# ---------------------------------------------------------
# TABS
# ---------------------------------------------------------
tabs = st.tabs([
    "📊 Overview",
    "📍 Location",
    "💸 Pricing",
    "📅 Availability",
    "👤 Hosts",
    "❤️ Customer Preferences",
    "⭐ Reviews",
    "🚨 Outliers",
    "🧾 Data"
])


# ---------------------------------------------------------
# OVERVIEW
# ---------------------------------------------------------
with tabs[0]:

    st.subheader("✨ Airbnb at a glance")

    c1, c2 = st.columns(2)

    with c1:

        if "room_type" in filtered.columns:

            counts = (
                filtered["room_type"]
                .value_counts()
                .reset_index()
            )

            counts.columns = [
                "room_type",
                "listings"
            ]

            fig = px.pie(
                counts,
                names="room_type",
                values="listings",
                hole=0.55,
                color_discrete_sequence=PALETTE,
                title="Room Type Distribution"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )

            show_chart(
                fig,
                "overview_room"
            )

        elif "neighbourhood_group" in filtered.columns:

            counts = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            counts.columns = [
                "area",
                "listings"
            ]

            show_chart(
                px.bar(
                    counts,
                    x="area",
                    y="listings",
                    title="Listings by Area",
                    color="area",
                    color_discrete_sequence=PALETTE
                ),
                "overview_area"
            )

    with c2:

        if has_cols(
            filtered,
            ["neighbourhood_group", "price"]
        ):

            show_chart(
                px.bar(
                    filtered.groupby(
                        "neighbourhood_group",
                        as_index=False
                    )["price"].mean(),
                    x="neighbourhood_group",
                    y="price",
                    color="neighbourhood_group",
                    color_discrete_sequence=PALETTE,
                    title="Average Price by Area",
                    text_auto=".2s"
                ),
                "overview_price"
            )

        elif "price" in filtered.columns:

            show_chart(
                px.histogram(
                    filtered,
                    x="price",
                    nbins=30,
                    title="Price Distribution",
                    color_discrete_sequence=[ACCENT]
                ),
                "overview_price_hist"
            )

    if has_cols(
        filtered,
        ["neighbourhood", "price"]
    ):

        show_chart(
            top_bar(
                filtered,
                "neighbourhood",
                "price",
                "Top 10 Neighbourhoods by Average Price"
            ),
            "overview_top_neigh"
        )

    st.caption(
        "All charts respond to the sidebar filters."
    )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "overview"
    )


# ---------------------------------------------------------
# LOCATION
# ---------------------------------------------------------
with tabs[1]:

    st.subheader("📍 Location & Listings Analysis")

    c1, c2 = st.columns(2)

    with c1:

        if "neighbourhood_group" in filtered.columns:

            counts = (
                filtered["neighbourhood_group"]
                .value_counts()
                .rename_axis("Area")
                .reset_index(name="Listings")
            )

            show_chart(
                px.bar(
                    counts,
                    x="Area",
                    y="Listings",
                    color="Area",
                    color_discrete_sequence=PALETTE,
                    text="Listings",
                    title="Listings Across Neighbourhood Groups"
                ),
                "loc_groups"
            )

    with c2:

        if "neighbourhood" in filtered.columns:

            counts = (
                filtered["neighbourhood"]
                .value_counts()
                .head(10)
                .reset_index()
            )

            counts.columns = [
                "Neighbourhood",
                "Listings"
            ]

            show_chart(
                px.bar(
                    counts,
                    x="Listings",
                    y="Neighbourhood",
                    orientation="h",
                    color="Listings",
                    color_continuous_scale="Purples",
                    title="Top 10 Neighbourhoods by Listings",
                    text="Listings"
                ),
                "loc_top"
            )

    if has_cols(
        filtered,
        ["neighbourhood_group", "room_type"]
    ):

        cross = (
            filtered.groupby(
                ["neighbourhood_group", "room_type"]
            )
            .size()
            .reset_index(name="Listings")
        )

        show_chart(
            px.bar(
                cross,
                x="neighbourhood_group",
                y="Listings",
                color="room_type",
                barmode="group",
                color_discrete_sequence=PALETTE,
                title="Room Types by Neighbourhood Group"
            ),
            "loc_room"
        )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "location"
    )


# ---------------------------------------------------------
# PRICING
# ---------------------------------------------------------
with tabs[2]:

    st.subheader("💸 Pricing Analysis")

    c1, c2 = st.columns(2)

    with c1:

        if has_cols(
            filtered,
            ["neighbourhood_group", "price"]
        ):

            avg = (
                filtered.groupby(
                    "neighbourhood_group",
                    as_index=False
                )["price"]
                .mean()
                .sort_values(
                    "price",
                    ascending=False
                )
            )

            show_chart(
                px.bar(
                    avg,
                    x="neighbourhood_group",
                    y="price",
                    color="price",
                    color_continuous_scale="Sunset",
                    text_auto=".2s",
                    title="Average Price by Neighbourhood Group"
                ),
                "price_area"
            )

    with c2:

        if has_cols(
            filtered,
            ["room_type", "price"]
        ):

            avg = (
                filtered.groupby(
                    "room_type",
                    as_index=False
                )["price"]
                .mean()
                .sort_values(
                    "price",
                    ascending=False
                )
            )

            show_chart(
                px.bar(
                    avg,
                    x="room_type",
                    y="price",
                    color="room_type",
                    color_discrete_sequence=PALETTE,
                    text_auto=".2s",
                    title="Average Price by Room Type"
                ),
                "price_room"
            )

    if "price" in filtered.columns:

        show_chart(
            px.histogram(
                filtered.dropna(subset=["price"]),
                x="price",
                nbins=40,
                marginal="box",
                color_discrete_sequence=[ACCENT],
                title="Price Distribution (with box plot)"
            ),
            "price_hist"
        )

    corr_cols = [
        c for c in [
            "price",
            "service_fee",
            "minimum_nights",
            "number_of_reviews",
            "reviews_per_month",
            "review_rate_number",
            "calculated_host_listings_count",
            "availability_365"
        ]
        if c in filtered.columns
    ]

    if len(corr_cols) >= 2:

        corr = filtered[corr_cols].corr(
            numeric_only=True
        )

        fig = px.imshow(
            corr,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Correlation Between Numeric Features"
        )

        show_chart(
            fig,
            "price_corr"
        )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "pricing"
    )


# ---------------------------------------------------------
# AVAILABILITY
# ---------------------------------------------------------
with tabs[3]:

    st.subheader("📅 Availability Trends")

    if "availability_365" in filtered.columns:

        c1, c2 = st.columns(2)

        with c1:

            show_chart(
                px.histogram(
                    filtered,
                    x="availability_365",
                    nbins=30,
                    color_discrete_sequence=["#06B6D4"],
                    title="Availability Days Distribution"
                ),
                "avail_hist"
            )

        with c2:

            if "room_type" in filtered.columns:

                avg = (
                    filtered.groupby(
                        "room_type",
                        as_index=False
                    )["availability_365"]
                    .mean()
                )

                show_chart(
                    px.bar(
                        avg,
                        x="room_type",
                        y="availability_365",
                        color="room_type",
                        color_discrete_sequence=PALETTE,
                        text_auto=".2f",
                        title="Average Availability by Room Type"
                    ),
                    "avail_room"
                )

    if (
        "Month" in filtered.columns
        and "availability_365" in filtered.columns
    ):

        monthly = (
            filtered.dropna(subset=["Month"])
            .groupby(
                "Month",
                as_index=False
            )["availability_365"]
            .mean()
        )

        monthly["Month"] = monthly["Month"].astype(int)

        show_chart(
            px.line(
                monthly,
                x="Month",
                y="availability_365",
                markers=True,
                title="Monthly Availability Trend",
                color_discrete_sequence=["#E879F9"]
            ),
            "avail_month"
        )

    elif (
        "Year" in filtered.columns
        and "availability_365" in filtered.columns
    ):

        yearly = (
            filtered.dropna(subset=["Year"])
            .groupby(
                "Year",
                as_index=False
            )["availability_365"]
            .mean()
        )

        show_chart(
            px.line(
                yearly,
                x="Year",
                y="availability_365",
                markers=True,
                title="Average Availability by Last Review Year",
                color_discrete_sequence=["#E879F9"]
            ),
            "avail_year"
        )

    else:

        st.info(
            "A valid 'last review' date column is needed for monthly/yearly trends."
        )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "availability"
    )


# ---------------------------------------------------------
# HOSTS
# ---------------------------------------------------------
with tabs[4]:

    st.subheader("👤 Host Analysis")

    host_col = (
        "host_name"
        if "host_name" in filtered.columns
        else None
    )

    if host_col:

        counts = (
            filtered[host_col]
            .value_counts()
            .head(10)
            .rename_axis("Host")
            .reset_index(name="Listings")
        )

        show_chart(
            px.bar(
                counts,
                x="Listings",
                y="Host",
                orientation="h",
                color="Listings",
                color_continuous_scale="Teal",
                title="Top 10 Hosts by Listings",
                text="Listings"
            ),
            "host_top"
        )

    c1, c2 = st.columns(2)

    with c1:

        if has_cols(
            filtered,
            ["host_identity_verified", "review_rate_number"]
        ):

            rating = (
                filtered.groupby(
                    "host_identity_verified",
                    as_index=False
                )["review_rate_number"]
                .mean()
            )

            show_chart(
                px.bar(
                    rating,
                    x="host_identity_verified",
                    y="review_rate_number",
                    color="host_identity_verified",
                    color_discrete_sequence=PALETTE,
                    title="Average Rating by Verification Status"
                ),
                "host_verified_rating"
            )

    with c2:

        if has_cols(
            filtered,
            ["host_name", "number_of_reviews"]
        ):

            reviews = (
                filtered.groupby(
                    "host_name",
                    as_index=False
                )["number_of_reviews"]
                .mean()
                .nlargest(
                    10,
                    "number_of_reviews"
                )
            )

            show_chart(
                px.bar(
                    reviews,
                    x="number_of_reviews",
                    y="host_name",
                    orientation="h",
                    color="number_of_reviews",
                    color_continuous_scale="Purples",
                    title="Top Hosts by Average Reviews"
                ),
                "host_reviews"
            )

    if has_cols(
        filtered,
        ["room_type", "number_of_reviews"]
    ):

        avg = (
            filtered.groupby(
                "room_type",
                as_index=False
            )["number_of_reviews"]
            .mean()
        )

        show_chart(
            px.bar(
                avg,
                x="room_type",
                y="number_of_reviews",
                color="room_type",
                color_discrete_sequence=PALETTE,
                title="Average Reviews by Room Type"
            ),
            "host_room_reviews"
        )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "hosts"
    )


# ---------------------------------------------------------
# CUSTOMER PREFERENCES
# ---------------------------------------------------------
with tabs[5]:

    st.subheader("❤️ Customer Preferences")

    c1, c2 = st.columns(2)

    with c1:

        if "room_type" in filtered.columns:

            counts = (
                filtered["room_type"]
                .value_counts()
                .reset_index()
            )

            counts.columns = [
                "Room Type",
                "Listings"
            ]

            show_chart(
                px.pie(
                    counts,
                    names="Room Type",
                    values="Listings",
                    hole=0.5,
                    color_discrete_sequence=PALETTE,
                    title="Most Popular Room Types"
                ),
                "pref_room"
            )

    with c2:

        if has_cols(
            filtered,
            ["neighbourhood", "number_of_reviews"]
        ):

            rev = (
                filtered.groupby(
                    "neighbourhood",
                    as_index=False
                )["number_of_reviews"]
                .sum()
                .nlargest(
                    10,
                    "number_of_reviews"
                )
            )

            show_chart(
                px.bar(
                    rev,
                    x="number_of_reviews",
                    y="neighbourhood",
                    orientation="h",
                    color="number_of_reviews",
                    color_continuous_scale="Sunset",
                    title="Top Neighbourhoods by Total Reviews"
                ),
                "pref_reviews"
            )

    c1, c2 = st.columns(2)

    with c1:

        if has_cols(
            filtered,
            ["minimum_nights", "number_of_reviews"]
        ):

            temp = filtered[
                ["minimum_nights", "number_of_reviews"]
            ].dropna()

            temp = temp[
                temp["minimum_nights"].between(1, 365)
            ]

            show_chart(
                px.scatter(
                    temp,
                    x="minimum_nights",
                    y="number_of_reviews",
                    opacity=0.35,
                    color="number_of_reviews",
                    color_continuous_scale="Viridis",
                    title="Minimum Nights vs Number of Reviews"
                ),
                "pref_min"
            )

    with c2:

        if has_cols(
            filtered,
            ["availability_365", "number_of_reviews"]
        ):

            show_chart(
                px.scatter(
                    filtered,
                    x="availability_365",
                    y="number_of_reviews",
                    opacity=0.35,
                    color="number_of_reviews",
                    color_continuous_scale="Plasma",
                    title="Availability vs Number of Reviews"
                ),
                "pref_avail"
            )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "preferences"
    )


# ---------------------------------------------------------
# REVIEWS
# ---------------------------------------------------------
with tabs[6]:

    st.subheader("⭐ Reviews & Rating Analysis")

    c1, c2 = st.columns(2)

    with c1:

        if has_cols(
            filtered,
            ["neighbourhood", "number_of_reviews"]
        ):

            avg = (
                filtered.groupby(
                    "neighbourhood",
                    as_index=False
                )["number_of_reviews"]
                .mean()
                .nlargest(
                    10,
                    "number_of_reviews"
                )
            )

            show_chart(
                px.bar(
                    avg,
                    x="number_of_reviews",
                    y="neighbourhood",
                    orientation="h",
                    color="number_of_reviews",
                    color_continuous_scale="Blues",
                    title="Top Neighbourhoods by Average Reviews"
                ),
                "review_neigh"
            )

    with c2:

        if has_cols(
            filtered,
            ["neighbourhood", "review_rate_number"]
        ):

            avg = (
                filtered.groupby(
                    "neighbourhood",
                    as_index=False
                )["review_rate_number"]
                .mean()
                .nlargest(
                    10,
                    "review_rate_number"
                )
            )

            show_chart(
                px.bar(
                    avg,
                    x="review_rate_number",
                    y="neighbourhood",
                    orientation="h",
                    color="review_rate_number",
                    color_continuous_scale="Purples",
                    title="Top Neighbourhoods by Average Rating"
                ),
                "rating_neigh"
            )

    if has_cols(
        filtered,
        ["price", "number_of_reviews"]
    ):

        show_chart(
            px.scatter(
                filtered,
                x="price",
                y="number_of_reviews",
                opacity=0.35,
                color=(
                    "review_rate_number"
                    if "review_rate_number" in filtered.columns
                    else None
                ),
                color_continuous_scale="Turbo",
                title="Price vs Number of Reviews"
            ),
            "review_price"
        )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "reviews"
    )


# ---------------------------------------------------------
# OUTLIERS
# ---------------------------------------------------------
with tabs[7]:

    st.subheader("🚨 Anomaly Detection & Outliers")

    if "price" in filtered.columns:

        price_data = filtered.dropna(
            subset=["price"]
        )

        c1, c2 = st.columns(2)

        with c1:

            show_chart(
                px.box(
                    price_data,
                    y="price",
                    points="outliers",
                    color_discrete_sequence=["#F59E0B"],
                    title="Price Outlier Detection"
                ),
                "out_price"
            )

        with c2:

            show_chart(
                px.histogram(
                    price_data,
                    x="price",
                    nbins=50,
                    color_discrete_sequence=["#EC4899"],
                    title="Price Frequency"
                ),
                "out_price_hist"
            )

        if not price_data.empty:

            q1, q3 = price_data["price"].quantile(
                [0.25, 0.75]
            )

            iqr = q3 - q1

            low = q1 - 1.5 * iqr
            high = q3 + 1.5 * iqr

            outliers = price_data[
                (price_data["price"] < low)
                |
                (price_data["price"] > high)
            ]

            st.metric(
                "Potential price outliers (IQR method)",
                f"{len(outliers):,}"
            )

            st.dataframe(
                outliers.head(100),
                use_container_width=True
            )

    if has_cols(
        filtered,
        ["neighbourhood", "price", "availability_365"]
    ):

        c1, c2 = st.columns(2)

        with c1:

            show_chart(
                top_bar(
                    filtered,
                    "neighbourhood",
                    "price",
                    "Top Neighbourhoods by Average Price"
                ),
                "out_neigh_price"
            )

        with c2:

            show_chart(
                top_bar(
                    filtered,
                    "neighbourhood",
                    "availability_365",
                    "Top Neighbourhoods by Average Availability"
                ),
                "out_neigh_avail"
            )

    # NEW GRAPH OPTION
    render_custom_graph_builder(
        filtered,
        "outliers"
    )


# ---------------------------------------------------------
# DATA
# ---------------------------------------------------------
with tabs[8]:

    st.subheader("🧾 Dataset Preview & Data Quality")

    st.write(
        "**Rows and columns:**",
        f"{len(filtered):,} × {len(filtered.columns):,}"
    )

    st.dataframe(
        filtered.head(500),
        use_container_width=True,
        height=420
    )

    quality = pd.DataFrame({
        "Column": filtered.columns,
        "Data Type": filtered.dtypes.astype(str).values,
        "Missing Values": filtered.isna().sum().values,
        "Missing (%)": (
            filtered.isna().mean().values * 100
        ).round(2)
    })

    st.markdown("#### Data quality summary")

    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True
    )

    csv = filtered.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "⬇️ Download filtered data as CSV",
        csv,
        "airbnb_filtered_data.csv",
        "text/csv"
    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")

st.markdown(
    "<p class='small-note'>Built with Python, Streamlit, Pandas and Plotly • "
    "Upload your CSV locally when the app opens; the dataset file is not required in GitHub.</p>",
    unsafe_allow_html=True
)
