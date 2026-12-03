
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide"
)

# =====================================================
# 2. CUSTOM CSS
# =====================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #101827, #17243b);
    color: #ffffff;
}

h1, h2, h3 {
    color: #ffffff !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #24364c, #303c59);
    border: 1px solid #475569;
    padding: 18px;
    border-radius: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #c4b5fd;
}

div[data-testid="stMetricValue"] {
    color: #ffffff;
}

div[data-testid="stSelectbox"] label,
div[data-testid="stMultiSelect"] label {
    color: #c4b5fd;
    font-weight: bold;
}

div[data-testid="stFileUploader"] {
    background-color: #1e293b;
    padding: 15px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    color: #c4b5fd;
    font-weight: bold;
}

.stTabs [aria-selected="true"] {
    color: #38bdf8 !important;
}

</style>
""", unsafe_allow_html=True)

COLORS = px.colors.qualitative.Bold
THEME = "plotly_dark"

# =====================================================
# 3. TITLE
# =====================================================
st.title("🏡 Airbnb Analytics Dashboard")
st.markdown(
    "### ✨ Explore Listings | Pricing | Availability | Hosts | Reviews"
)

st.markdown("---")

# =====================================================
# 4. FILE UPLOAD
# =====================================================
uploaded_file = st.file_uploader(
    "📂 Upload Your Airbnb CSV Dataset",
    type=["csv"]
)

if uploaded_file is None:
    st.info("👆 Please upload your Airbnb CSV dataset to begin.")
    st.stop()

# =====================================================
# 5. LOAD AND CLEAN DATA
# =====================================================
@st.cache_data(show_spinner="Loading Airbnb dataset...")
def load_data(file_bytes):

    df = pd.read_csv(
        file_bytes,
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
            "id", "lat", "long",
            "country_code", "house_rules"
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
        "host_id"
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

    # Categorical cleaning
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


df = load_data(uploaded_file.getvalue())

# =====================================================
# 6. MAIN PAGE DROPDOWN FILTERS
# =====================================================
st.markdown("## 🎛️ Dashboard Filters")

st.caption("Select your parameters below to update the dashboard.")

filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

filtered_df = df.copy()

# Neighbourhood dropdown
with filter_col1:

    if "neighbourhood_group" in df.columns:

        neighbourhood_options = sorted(
            df["neighbourhood_group"].dropna().unique()
        )

        selected_neighbourhood = st.selectbox(
            "📍 Neighbourhood",
            ["All"] + list(neighbourhood_options)
        )

        if selected_neighbourhood != "All":

            filtered_df = filtered_df[
                filtered_df["neighbourhood_group"]
                == selected_neighbourhood
            ]

# Room type dropdown
with filter_col2:

    if "room_type" in df.columns:

        room_options = sorted(
            df["room_type"].dropna().unique()
        )

        selected_room = st.selectbox(
            "🏠 Room Type",
            ["All"] + list(room_options)
        )

        if selected_room != "All":

            filtered_df = filtered_df[
                filtered_df["room_type"] == selected_room
            ]

# Host verification dropdown
with filter_col3:

    if "host_identity_verified" in df.columns:

        verify_options = sorted(
            df["host_identity_verified"].dropna().unique()
        )

        selected_verify = st.selectbox(
            "👤 Host Verification",
            ["All"] + list(verify_options)
        )

        if selected_verify != "All":

            filtered_df = filtered_df[
                filtered_df["host_identity_verified"]
                == selected_verify
            ]

# Cancellation policy dropdown
with filter_col4:

    if "cancellation_policy" in df.columns:

        policy_options = sorted(
            df["cancellation_policy"].dropna().unique()
        )

        selected_policy = st.selectbox(
            "📋 Cancellation Policy",
            ["All"] + list(policy_options)
        )

        if selected_policy != "All":

            filtered_df = filtered_df[
                filtered_df["cancellation_policy"]
                == selected_policy
            ]

# Additional filters
extra1, extra2, extra3 = st.columns(3)

with extra1:

    if "instant_bookable" in df.columns:

        booking_options = sorted(
            df["instant_bookable"].dropna().unique()
        )

        selected_booking = st.selectbox(
            "⚡ Instant Bookable",
            ["All"] + list(booking_options)
        )

        if selected_booking != "All":

            filtered_df = filtered_df[
                filtered_df["instant_bookable"]
                == selected_booking
            ]

with extra2:

    if "price" in df.columns and df["price"].notna().any():

        price_min = max(0, int(df["price"].min()))
        price_max = int(df["price"].max())

        if price_min < price_max:

            price_range = st.select_slider(
                "💰 Price Range",
                options=np.linspace(
                    price_min, price_max, 20
                ).astype(int).tolist(),
                value=(price_min, price_max)
            )

            filtered_df = filtered_df[
                filtered_df["price"].between(
                    price_range[0], price_range[1]
                )
            ]

with extra3:

    if "availability_365" in df.columns:

        avail_range = st.selectbox(
            "📅 Availability",
            [
                "All",
                "0–90 Days",
                "91–180 Days",
                "181–270 Days",
                "271–365 Days"
            ]
        )

        if avail_range != "All":

            ranges = {
                "0–90 Days": (0, 90),
                "91–180 Days": (91, 180),
                "181–270 Days": (181, 270),
                "271–365 Days": (271, 365)
            }

            low, high = ranges[avail_range]

            filtered_df = filtered_df[
                filtered_df["availability_365"].between(low, high)
            ]

st.markdown("---")

# =====================================================
# 7. KPI CARDS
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

k1.metric("🏠 Total Listings", f"{total_listings:,}")
k2.metric("💰 Average Price", f"${avg_price:,.0f}")
k3.metric("📅 Availability", f"{avg_availability:.1f} Days")
k4.metric("👤 Total Hosts", f"{total_hosts:,}")
k5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")

st.markdown("---")

# =====================================================
# 8. COLUMN INFORMATION
# =====================================================
numeric_columns = filtered_df.select_dtypes(
    include=np.number
).columns.tolist()

categorical_columns = filtered_df.select_dtypes(
    include=["object", "category"]
).columns.tolist()

# =====================================================
# 9. DASHBOARD TABS
# =====================================================
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🏠 Overview",
    "📍 Location",
    "💰 Pricing",
    "📅 Availability",
    "👤 Hosts",
    "⭐ Reviews",
    "🔍 Outliers & Custom Analysis"
])

# =====================================================
# TAB 1 - OVERVIEW
# =====================================================
with tab1:

    st.subheader("🏠 Airbnb Overview")

    c1, c2 = st.columns(2)

    with c1:

        if "room_type" in filtered_df.columns:

            room_data = (
                filtered_df["room_type"]
                .value_counts()
                .reset_index()
            )

            room_data.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_data,
                names="Room Type",
                values="Listings",
                hole=0.5,
                title="Room Type Distribution",
                color_discrete_sequence=COLORS
            )

            fig.update_traces(
                textinfo="label+percent"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with c2:

        if "neighbourhood_group" in filtered_df.columns:

            loc_data = (
                filtered_df["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            loc_data.columns = ["Neighbourhood", "Listings"]

            fig = px.bar(
                loc_data,
                x="Neighbourhood",
                y="Listings",
                color="Listings",
                text="Listings",
                title="Listings by Neighbourhood",
                color_continuous_scale="Viridis"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    if "price" in filtered_df.columns:

        fig = px.histogram(
            filtered_df,
            x="price",
            nbins=40,
            title="💰 Price Distribution",
            color_discrete_sequence=["#00CC96"]
        )

        fig.update_layout(template=THEME)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# =====================================================
# TAB 2 - LOCATION ANALYSIS
# =====================================================
with tab2:

    st.subheader("📍 Location Analysis")

    if categorical_columns:

        loc_col = st.selectbox(
            "Select Location Parameter",
            categorical_columns,
            index=(
                categorical_columns.index("neighbourhood")
                if "neighbourhood" in categorical_columns else 0
            ),
            key="loc_parameter"
        )

        top_n = st.selectbox(
            "Select Top Locations",
            [5, 10, 15, 20, 30],
            key="loc_top"
        )

        loc_data = (
            filtered_df[loc_col]
            .value_counts()
            .head(top_n)
            .reset_index()
        )

        loc_data.columns = ["Location", "Listings"]

        fig = px.bar(
            loc_data,
            x="Listings",
            y="Location",
            orientation="h",
            color="Listings",
            text="Listings",
            title=f"Top {top_n} by {loc_col}",
            color_continuous_scale="Turbo"
        )

        fig.update_layout(
            template=THEME,
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    if all(c in filtered_df.columns for c in [
        "neighbourhood_group", "room_type"
    ]):

        room_loc = (
            filtered_df.groupby(
                ["neighbourhood_group", "room_type"]
            ).size().reset_index(name="Listings")
        )

        fig = px.bar(
            room_loc,
            x="neighbourhood_group",
            y="Listings",
            color="room_type",
            barmode="group",
            title="Room Types by Neighbourhood"
        )

        fig.update_layout(template=THEME)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# =====================================================
# TAB 3 - PRICING ANALYSIS
# =====================================================
with tab3:

    st.subheader("💰 Pricing Analysis")

    if "price" in filtered_df.columns and categorical_columns:

        price_group = st.selectbox(
            "Select Parameter for Price Comparison",
            categorical_columns,
            key="price_group"
        )

        aggregation = st.selectbox(
            "Select Price Calculation",
            ["Average", "Median", "Minimum", "Maximum"],
            key="price_agg"
        )

        top_n = st.selectbox(
            "Select Top Categories",
            [5, 10, 15, 20],
            key="price_top"
        )

        if aggregation == "Average":
            price_data = filtered_df.groupby(price_group)["price"].mean()

        elif aggregation == "Median":
            price_data = filtered_df.groupby(price_group)["price"].median()

        elif aggregation == "Minimum":
            price_data = filtered_df.groupby(price_group)["price"].min()

        else:
            price_data = filtered_df.groupby(price_group)["price"].max()

        price_data = (
            price_data.dropna()
            .sort_values(ascending=False)
            .head(top_n)
            .reset_index()
        )

        price_data.columns = ["Category", "Price"]

        fig = px.bar(
            price_data,
            x="Price",
            y="Category",
            orientation="h",
            color="Price",
            text_auto=".0f",
            title=f"{aggregation} Price by {price_group}",
            color_continuous_scale="Plasma"
        )

        fig.update_layout(
            template=THEME,
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        c1, c2 = st.columns(2)

        with c1:

            fig = px.histogram(
                filtered_df,
                x="price",
                nbins=40,
                title="Price Distribution"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with c2:

            if "room_type" in filtered_df.columns:

                fig = px.box(
                    filtered_df,
                    x="room_type",
                    y="price",
                    color="room_type",
                    title="Price by Room Type"
                )

                fig.update_layout(template=THEME)

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    # Price comparison with numerical parameter
    if "price" in numeric_columns:

        other_numeric = [
            c for c in numeric_columns if c != "price"
        ]

        if other_numeric:

            compare_col = st.selectbox(
                "Compare Price With",
                other_numeric,
                key="price_compare"
            )

            plot_df = filtered_df.dropna(
                subset=["price", compare_col]
            )

            if len(plot_df) > 5000:
                plot_df = plot_df.sample(5000, random_state=42)

            fig = px.scatter(
                plot_df,
                x="price",
                y=compare_col,
                color="room_type" if "room_type" in plot_df.columns else None,
                title=f"Price vs {compare_col}",
                opacity=0.6
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

# =====================================================
# TAB 4 - AVAILABILITY ANALYSIS
# =====================================================
with tab4:

    st.subheader("📅 Availability Analysis")

    if "availability_365" in filtered_df.columns:

        if categorical_columns:

            avail_group = st.selectbox(
                "Select Parameter",
                categorical_columns,
                key="avail_group"
            )

            avail_data = (
                filtered_df.groupby(avail_group)["availability_365"]
                .mean()
                .nlargest(10)
                .reset_index()
            )

            fig = px.bar(
                avail_data,
                x=avail_group,
                y="availability_365",
                color="availability_365",
                text_auto=".1f",
                title=f"Average Availability by {avail_group}"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        c1, c2 = st.columns(2)

        with c1:

            fig = px.histogram(
                filtered_df,
                x="availability_365",
                nbins=30,
                title="Availability Distribution"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with c2:

            if "room_type" in filtered_df.columns:

                avail_room = (
                    filtered_df.groupby("room_type")["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    avail_room,
                    x="room_type",
                    y="availability_365",
                    color="room_type",
                    title="Availability by Room Type",
                    text_auto=".1f"
                )

                fig.update_layout(template=THEME)

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        # Monthly availability based on last review date
        if "last_review" in filtered_df.columns:

            date_df = filtered_df.dropna(
                subset=["last_review"]
            ).copy()

            date_df["Month"] = date_df["last_review"].dt.month

            month_data = (
                date_df.groupby("Month")["availability_365"]
                .mean()
                .reset_index()
            )

            if not month_data.empty:

                fig = px.line(
                    month_data,
                    x="Month",
                    y="availability_365",
                    markers=True,
                    title="Availability by Last Review Month"
                )

                fig.update_layout(
                    template=THEME,
                    xaxis=dict(
                        tickmode="array",
                        tickvals=list(range(1, 13)),
                        ticktext=[
                            "Jan", "Feb", "Mar", "Apr",
                            "May", "Jun", "Jul", "Aug",
                            "Sep", "Oct", "Nov", "Dec"
                        ]
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

# =====================================================
# TAB 5 - HOST ANALYSIS
# =====================================================
with tab5:

    st.subheader("👤 Host Analysis")

    if "host_name" in filtered_df.columns:

        top_hosts = st.selectbox(
            "Select Number of Hosts",
            [5, 10, 15, 20],
            key="host_top"
        )

        host_data = (
            filtered_df["host_name"]
            .value_counts()
            .head(top_hosts)
            .reset_index()
        )

        host_data.columns = ["Host", "Listings"]

        fig = px.bar(
            host_data,
            x="Listings",
            y="Host",
            orientation="h",
            color="Listings",
            title=f"Top {top_hosts} Hosts by Listings"
        )

        fig.update_layout(
            template=THEME,
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    if "host_identity_verified" in filtered_df.columns:

        host_metrics = [
            c for c in numeric_columns
            if c in [
                "price",
                "number_of_reviews",
                "review_rate_number",
                "availability_365"
            ]
        ]

        if host_metrics:

            selected_metric = st.selectbox(
                "Select Host Analysis Parameter",
                host_metrics,
                key="host_metric"
            )

            verify_data = (
                filtered_df.groupby("host_identity_verified")[selected_metric]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                verify_data,
                x="host_identity_verified",
                y=selected_metric,
                color="host_identity_verified",
                title=f"{selected_metric} by Host Verification"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

# =====================================================
# TAB 6 - REVIEWS ANALYSIS
# =====================================================
with tab6:

    st.subheader("⭐ Reviews & Ratings Analysis")

    review_metrics = [
        c for c in [
            "number_of_reviews",
            "reviews_per_month",
            "review_rate_number"
        ]
        if c in numeric_columns
    ]

    if review_metrics and categorical_columns:

        c1, c2 = st.columns(2)

        with c1:

            review_metric = st.selectbox(
                "Select Review Parameter",
                review_metrics,
                key="review_metric"
            )

        with c2:

            review_group = st.selectbox(
                "Group Reviews By",
                categorical_columns,
                key="review_group"
            )

        review_top = st.selectbox(
            "Select Top Categories",
            [5, 10, 15, 20],
            key="review_top"
        )

        review_data = (
            filtered_df.groupby(review_group)[review_metric]
            .mean()
            .nlargest(review_top)
            .reset_index()
        )

        fig = px.bar(
            review_data,
            x=review_metric,
            y=review_group,
            orientation="h",
            color=review_metric,
            text_auto=".2f",
            title=f"{review_metric} by {review_group}"
        )

        fig.update_layout(
            template=THEME,
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Price versus reviews
    if all(c in filtered_df.columns for c in [
        "price", "number_of_reviews"
    ]):

        scatter_df = filtered_df.dropna(
            subset=["price", "number_of_reviews"]
        )

        if len(scatter_df) > 5000:
            scatter_df = scatter_df.sample(
                5000, random_state=42
            )

        fig = px.scatter(
            scatter_df,
            x="price",
            y="number_of_reviews",
            color="room_type" if "room_type" in scatter_df.columns else None,
            title="Price vs Number of Reviews",
            opacity=0.6
        )

        fig.update_layout(template=THEME)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# =====================================================
# TAB 7 - OUTLIERS & CUSTOM ANALYSIS
# =====================================================
with tab7:

    st.subheader("🔍 Outlier Detection")

    if "price" in filtered_df.columns:

        c1, c2 = st.columns(2)

        with c1:

            fig = px.box(
                filtered_df,
                y="price",
                points="outliers",
                title="Price Outlier Detection"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with c2:

            high_price = (
                filtered_df.nlargest(10, "price")
            )

            fig = px.bar(
                high_price,
                x="price",
                y="name" if "name" in high_price.columns else None,
                orientation="h",
                color="price",
                title="Top 10 Highest Priced Listings"
            )

            fig.update_layout(template=THEME)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.markdown("---")

    st.subheader("🎨 Create Your Own Interactive Chart")

    if numeric_columns:

        c1, c2, c3 = st.columns(3)

        with c1:

            chart_type = st.selectbox(
                "Select Chart Type",
                [
                    "Bar Chart",
                    "Line Chart",
                    "Scatter Plot",
                    "Histogram",
                    "Box Plot"
                ]
            )

        with c2:

            x_parameter = st.selectbox(
                "Select X-axis Parameter",
                filtered_df.columns.tolist(),
                key="custom_x"
            )

        with c3:

            y_parameter = st.selectbox(
                "Select Y-axis Parameter",
                numeric_columns,
                key="custom_y"
            )

        color_options = ["None"] + filtered_df.columns.tolist()

        color_parameter = st.selectbox(
            "Select Color Parameter",
            color_options,
            key="custom_color"
        )

        color_col = (
            None if color_parameter == "None"
            else color_parameter
        )

        top_n = st.selectbox(
            "Select Top Categories",
            [5, 10, 15, 20, 30],
            key="custom_top"
        )

        chart_df = filtered_df.copy()

        try:

            if chart_type == "Bar Chart":

                chart_df = (
                    chart_df.groupby(x_parameter)[y_parameter]
                    .mean()
                    .nlargest(top_n)
                    .reset_index()
                )

                fig = px.bar(
                    chart_df,
                    x=x_parameter,
                    y=y_parameter,
                    color=y_parameter,
                    text_auto=".2f",
                    title=f"{y_parameter} by {x_parameter}"
                )

            elif chart_type == "Line Chart":

                chart_df = (
                    chart_df.groupby(x_parameter)[y_parameter]
                    .mean()
                    .reset_index()
                    .sort_values(x_parameter)
                )

                fig = px.line(
                    chart_df,
                    x=x_parameter,
                    y=y_parameter,
                    markers=True,
                    title=f"{y_parameter} Trend"
                )

            elif chart_type == "Scatter Plot":

                chart_df = chart_df.dropna(
                    subset=[x_parameter, y_parameter]
                )

                if len(chart_df) > 10000:
                    chart_df = chart_df.sample(
                        10000, random_state=42
                    )

                fig = px.scatter(
                    chart_df,
                    x=x_parameter,
                    y=y_parameter,
                    color=color_col,
                    opacity=0.6,
                    title=f"{x_parameter} vs {y_parameter}"
                )

            elif chart_type == "Histogram":

                fig = px.histogram(
                    chart_df,
                    x=x_parameter,
                    color=color_col,
                    nbins=40,
                    title=f"Distribution of {x_parameter}"
                )

            else:

                fig = px.box(
                    chart_df,
                    x=x_parameter,
                    y=y_parameter,
                    color=color_col,
                    title=f"{y_parameter} by {x_parameter}"
                )

            fig.update_layout(
                template=THEME,
                height=550
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        except Exception as e:

            st.warning(
                "Please select suitable parameters for this chart."
            )

            st.caption(str(e))

# =====================================================
# 10. DATA PREVIEW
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
        mime="text/csv"
    )

st.markdown("---")

st.markdown(
    "<center>🏡 Airbnb Analytics Dashboard | "
    "Built with Python, Streamlit & Plotly ✨</center>",
    unsafe_allow_html=True
)
