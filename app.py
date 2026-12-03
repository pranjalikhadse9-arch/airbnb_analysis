import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #E0F2FE, #FCE7F3, #EDE9FE);
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    text-align: center;
    color: #312E81;
}

.sub-title {
    text-align: center;
    color: #475569;
    font-size: 17px;
}

div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #FFFFFF, #DBEAFE);
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #C4B5FD;
    box-shadow: 0px 4px 12px rgba(49,46,129,0.12);
}

div[data-testid="stMetricLabel"] {
    color: #4338CA;
    font-weight: bold;
}

div[data-testid="stMetricValue"] {
    color: #1E1B4B;
}

div[data-testid="stFileUploader"] {
    background: white;
    padding: 15px;
    border-radius: 12px;
}

div[data-testid="stSelectbox"] {
    background: white;
    border-radius: 10px;
}

h2, h3 {
    color: #312E81;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.markdown(
    '<div class="main-title">🏡 Airbnb Data Analytics Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Explore Airbnb Listings, Pricing, Hosts and Customer Reviews</div>',
    unsafe_allow_html=True
)

st.write("")


# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

st.markdown("## 📂 Upload Your Airbnb Dataset")

uploaded_file = st.file_uploader(
    "Upload Airbnb CSV File",
    type=["csv"]
)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data
def load_data(file):
    df = pd.read_csv(file, low_memory=False)

    df.columns = df.columns.str.strip()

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

    # Clean text columns
    text_columns = [
        'NAME', 'host_identity_verified', 'host_name',
        'neighbourhood_group', 'neighbourhood', 'country',
        'instant_bookable', 'cancellation_policy', 'room_type'
    ]

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].fillna('Unknown').astype(str).str.strip()

    # Fix neighbourhood names
    if 'neighbourhood_group' in df.columns:
        df['neighbourhood_group'] = df['neighbourhood_group'].replace({
            'brookln': 'Brooklyn',
            'manhatan': 'Manhattan'
        })

    # Clean numeric columns
    numeric_columns = [
        'price', 'service_fee', 'Construction_year',
        'minimum_nights', 'number_of_reviews',
        'reviews_per_month', 'review_rate_number',
        'calculated_host_listings_count', 'availability_365'
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str).str.replace(r'[$,]', '', regex=True),
                errors='coerce'
            )

    # Fill numeric missing values
    for col in numeric_columns:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].median())

    # Date conversion
    if 'last_review' in df.columns:
        df['last_review'] = pd.to_datetime(
            df['last_review'], errors='coerce'
        )

        df['Year'] = df['last_review'].dt.year
        df['Month'] = df['last_review'].dt.month

    return df


if uploaded_file is not None:

    try:
        df = load_data(uploaded_file)

        st.success("✅ Dataset Loaded Successfully!")

        # --------------------------------------------------
        # FILTER DROPDOWNS - NO SIDEBAR
        # --------------------------------------------------

        st.markdown("## 🎛️ Dashboard Filters")

        f1, f2, f3 = st.columns(3)

        with f1:
            neighbourhood_options = (
                ['All'] +
                sorted(df['neighbourhood_group'].dropna().unique().tolist())
                if 'neighbourhood_group' in df.columns else ['All']
            )

            selected_neighbourhood = st.selectbox(
                "Select Neighbourhood",
                neighbourhood_options
            )

        with f2:
            room_options = (
                ['All'] +
                sorted(df['room_type'].dropna().unique().tolist())
                if 'room_type' in df.columns else ['All']
            )

            selected_room = st.selectbox(
                "Select Room Type",
                room_options
            )

        with f3:
            host_options = (
                ['All'] +
                sorted(df['host_identity_verified'].dropna().unique().tolist())
                if 'host_identity_verified' in df.columns else ['All']
            )

            selected_host = st.selectbox(
                "Host Verification",
                host_options
            )

        # Apply filters
        filtered_df = df.copy()

        if selected_neighbourhood != 'All':
            filtered_df = filtered_df[
                filtered_df['neighbourhood_group'] ==
                selected_neighbourhood
            ]

        if selected_room != 'All':
            filtered_df = filtered_df[
                filtered_df['room_type'] == selected_room
            ]

        if selected_host != 'All':
            filtered_df = filtered_df[
                filtered_df['host_identity_verified'] ==
                selected_host
            ]

        # --------------------------------------------------
        # KPI CARDS
        # --------------------------------------------------

        st.markdown("---")
        st.markdown("## 📊 Dashboard Overview")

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
            if 'host_id' in filtered_df.columns
            else filtered_df['host_name'].nunique()
            if 'host_name' in filtered_df.columns else 0
        )

        total_reviews = (
            filtered_df['number_of_reviews'].sum()
            if 'number_of_reviews' in filtered_df.columns else 0
        )

        c1, c2, c3, c4, c5 = st.columns(5)

        c1.metric("🏠 Total Listings", f"{total_listings:,}")
        c2.metric("💰 Average Price", f"${avg_price:,.2f}")
        c3.metric("📅 Avg Availability", f"{avg_availability:,.1f}")
        c4.metric("👥 Total Hosts", f"{total_hosts:,}")
        c5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")

        st.caption("All KPI values update automatically when filters change.")

        # --------------------------------------------------
        # CHART HELPER
        # --------------------------------------------------

        def show_chart(fig):
            fig.update_layout(
                template="plotly_white",
                height=450,
                title_font=dict(size=19, color="#312E81"),
                font=dict(color="#334155", size=12),
                margin=dict(l=30, r=30, t=65, b=40),
                legend_title_text="",
                hoverlabel=dict(
                    bgcolor="white",
                    font_size=13
                )
            )

            st.plotly_chart(fig, use_container_width=True)

        # --------------------------------------------------
        # ANALYSIS DROPDOWN
        # --------------------------------------------------

        st.markdown("---")
        st.markdown("## 📈 Detailed Data Analysis")

        analysis = st.selectbox(
            "Choose Analysis Parameter",
            [
                "Location & Listings Analysis",
                "Pricing Analysis",
                "Availability Trends",
                "Host Analysis",
                "Customer Preferences",
                "Anomaly Detection & Outliers",
                "Reviews & Rating Analysis"
            ]
        )

        # --------------------------------------------------
        # 1. LOCATION & LISTINGS
        # --------------------------------------------------

        if analysis == "Location & Listings Analysis":

            st.subheader("📍 Location & Listings Analysis")

            col1, col2 = st.columns(2)

            if 'neighbourhood_group' in filtered_df.columns:

                location_count = (
                    filtered_df['neighbourhood_group']
                    .value_counts()
                    .reset_index()
                )

                location_count.columns = [
                    'Neighbourhood', 'Listings'
                ]

                with col1:
                    fig = px.bar(
                        location_count,
                        x='Neighbourhood',
                        y='Listings',
                        color='Neighbourhood',
                        title='Listings Across Neighbourhood Groups',
                        color_discrete_sequence=px.colors.qualitative.Bold,
                        text_auto=True
                    )
                    show_chart(fig)

            if 'neighbourhood' in filtered_df.columns:

                top_neighbourhood = (
                    filtered_df['neighbourhood']
                    .value_counts()
                    .head(10)
                    .reset_index()
                )

                top_neighbourhood.columns = [
                    'Neighbourhood', 'Listings'
                ]

                with col2:
                    fig = px.bar(
                        top_neighbourhood,
                        x='Listings',
                        y='Neighbourhood',
                        orientation='h',
                        color='Listings',
                        title='Top 10 Neighbourhoods',
                        color_continuous_scale='Turbo'
                    )
                    show_chart(fig)

            if {'neighbourhood_group', 'room_type'}.issubset(filtered_df.columns):

                room_location = (
                    filtered_df.groupby(
                        ['neighbourhood_group', 'room_type']
                    ).size().reset_index(name='Listings')
                )

                fig = px.bar(
                    room_location,
                    x='neighbourhood_group',
                    y='Listings',
                    color='room_type',
                    barmode='group',
                    title='Room Types by Neighbourhood',
                    color_discrete_sequence=px.colors.qualitative.Vivid
                )

                show_chart(fig)

        # --------------------------------------------------
        # 2. PRICING ANALYSIS
        # --------------------------------------------------

        elif analysis == "Pricing Analysis":

            st.subheader("💰 Pricing Analysis")

            if 'price' in filtered_df.columns:

                col1, col2 = st.columns(2)

                if 'neighbourhood_group' in filtered_df.columns:

                    price_location = (
                        filtered_df.groupby('neighbourhood_group')['price']
                        .mean().reset_index()
                    )

                    with col1:
                        fig = px.bar(
                            price_location,
                            x='neighbourhood_group',
                            y='price',
                            color='price',
                            title='Average Price by Neighbourhood',
                            color_continuous_scale='Plasma',
                            text_auto='.2f'
                        )
                        show_chart(fig)

                with col2:
                    fig = px.histogram(
                        filtered_df,
                        x='price',
                        nbins=40,
                        title='Price Distribution',
                        color_discrete_sequence=['#8B5CF6']
                    )
                    show_chart(fig)

                if 'room_type' in filtered_df.columns:

                    room_price = (
                        filtered_df.groupby('room_type')['price']
                        .mean().reset_index()
                    )

                    fig = px.bar(
                        room_price,
                        x='room_type',
                        y='price',
                        color='room_type',
                        title='Average Price by Room Type',
                        color_discrete_sequence=px.colors.qualitative.Set2,
                        text_auto='.2f'
                    )
                    show_chart(fig)

                if {'price', 'service_fee'}.issubset(filtered_df.columns):

                    fig = px.scatter(
                        filtered_df,
                        x='price',
                        y='service_fee',
                        color='room_type' if 'room_type' in filtered_df.columns else None,
                        title='Price vs Service Fee',
                        opacity=0.6
                    )
                    show_chart(fig)

        # --------------------------------------------------
        # 3. AVAILABILITY TRENDS
        # --------------------------------------------------

        elif analysis == "Availability Trends":

            st.subheader("📅 Availability Trends")

            if 'availability_365' in filtered_df.columns:

                col1, col2 = st.columns(2)

                with col1:
                    fig = px.histogram(
                        filtered_df,
                        x='availability_365',
                        nbins=30,
                        title='Availability Distribution',
                        color_discrete_sequence=['#06B6D4']
                    )
                    show_chart(fig)

                if 'room_type' in filtered_df.columns:

                    availability_room = (
                        filtered_df.groupby('room_type')['availability_365']
                        .mean().reset_index()
                    )

                    with col2:
                        fig = px.bar(
                            availability_room,
                            x='room_type',
                            y='availability_365',
                            color='room_type',
                            title='Average Availability by Room Type'
                        )
                        show_chart(fig)

            if {'Year', 'availability_365'}.issubset(filtered_df.columns):

                yearly = (
                    filtered_df.groupby('Year')['availability_365']
                    .mean().reset_index().dropna()
                )

                fig = px.line(
                    yearly,
                    x='Year',
                    y='availability_365',
                    markers=True,
                    title='Average Availability Over the Years',
                    color_discrete_sequence=['#EC4899']
                )

                show_chart(fig)

            if {'Month', 'availability_365'}.issubset(filtered_df.columns):

                monthly = (
                    filtered_df.groupby('Month')['availability_365']
                    .mean().reset_index().dropna()
                )

                fig = px.area(
                    monthly,
                    x='Month',
                    y='availability_365',
                    title='Monthly Availability Trends',
                    markers=True,
                    color_discrete_sequence=['#8B5CF6']
                )

                show_chart(fig)

        # --------------------------------------------------
        # 4. HOST ANALYSIS
        # --------------------------------------------------

        elif analysis == "Host Analysis":

            st.subheader("👥 Host Analysis")

            col1, col2 = st.columns(2)

            if 'host_name' in filtered_df.columns:

                top_hosts = (
                    filtered_df['host_name']
                    .value_counts()
                    .head(10).reset_index()
                )

                top_hosts.columns = ['Host', 'Listings']

                with col1:
                    fig = px.bar(
                        top_hosts,
                        x='Listings',
                        y='Host',
                        orientation='h',
                        color='Listings',
                        title='Top 10 Hosts by Listings',
                        color_continuous_scale='Viridis'
                    )
                    show_chart(fig)

            if 'host_identity_verified' in filtered_df.columns:

                if 'review_rate_number' in filtered_df.columns:

                    host_rating = (
                        filtered_df.groupby('host_identity_verified')
                        ['review_rate_number'].mean()
                        .reset_index()
                    )

                    with col2:
                        fig = px.bar(
                            host_rating,
                            x='host_identity_verified',
                            y='review_rate_number',
                            color='host_identity_verified',
                            title='Average Rating by Host Verification'
                        )
                        show_chart(fig)

            if {'host_name', 'number_of_reviews'}.issubset(filtered_df.columns):

                host_reviews = (
                    filtered_df.groupby('host_name')['number_of_reviews']
                    .mean().nlargest(10).reset_index()
                )

                host_reviews.columns = ['Host', 'Average Reviews']

                fig = px.bar(
                    host_reviews,
                    x='Host',
                    y='Average Reviews',
                    color='Average Reviews',
                    title='Top 10 Hosts by Average Reviews',
                    color_continuous_scale='Turbo'
                )
                show_chart(fig)

        # --------------------------------------------------
        # 5. CUSTOMER PREFERENCES
        # --------------------------------------------------

        elif analysis == "Customer Preferences":

            st.subheader("❤️ Customer Preferences")

            col1, col2 = st.columns(2)

            if 'room_type' in filtered_df.columns:

                room_count = (
                    filtered_df['room_type']
                    .value_counts().reset_index()
                )

                room_count.columns = ['Room Type', 'Listings']

                with col1:
                    fig = px.pie(
                        room_count,
                        names='Room Type',
                        values='Listings',
                        hole=0.45,
                        title='Popular Room Types',
                        color_discrete_sequence=px.colors.qualitative.Pastel
                    )
                    show_chart(fig)

            if {'neighbourhood', 'number_of_reviews'}.issubset(filtered_df.columns):

                review_location = (
                    filtered_df.groupby('neighbourhood')
                    ['number_of_reviews'].sum()
                    .nlargest(10).reset_index()
                )

                with col2:
                    fig = px.bar(
                        review_location,
                        x='number_of_reviews',
                        y='neighbourhood',
                        orientation='h',
                        color='number_of_reviews',
                        title='Top 10 Neighbourhoods by Reviews',
                        color_continuous_scale='Plasma'
                    )
                    show_chart(fig)

            if {'minimum_nights', 'number_of_reviews'}.issubset(filtered_df.columns):

                fig = px.scatter(
                    filtered_df,
                    x='minimum_nights',
                    y='number_of_reviews',
                    color='room_type' if 'room_type' in filtered_df.columns else None,
                    title='Minimum Nights vs Number of Reviews',
                    opacity=0.5
                )
                show_chart(fig)

        # --------------------------------------------------
        # 6. ANOMALY DETECTION & OUTLIERS
        # --------------------------------------------------

        elif analysis == "Anomaly Detection & Outliers":

            st.subheader("⚠️ Anomaly Detection & Outliers")

            if 'price' in filtered_df.columns:

                col1, col2 = st.columns(2)

                with col1:
                    fig = px.box(
                        filtered_df,
                        y='price',
                        title='Price Outlier Detection',
                        color_discrete_sequence=['#F97316']
                    )
                    show_chart(fig)

                with col2:
                    fig = px.violin(
                        filtered_df,
                        y='price',
                        box=True,
                        title='Price Distribution - Violin Plot',
                        color_discrete_sequence=['#A855F7']
                    )
                    show_chart(fig)

                q1 = filtered_df['price'].quantile(0.25)
                q3 = filtered_df['price'].quantile(0.75)
                iqr = q3 - q1

                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr

                outliers = filtered_df[
                    (filtered_df['price'] < lower) |
                    (filtered_df['price'] > upper)
                ]

                st.metric("Number of Price Outliers", f"{len(outliers):,}")

                st.dataframe(
                    outliers.head(100),
                    use_container_width=True
                )

            if {'neighbourhood', 'price'}.issubset(filtered_df.columns):

                neighbourhood_price = (
                    filtered_df.groupby('neighbourhood')['price']
                    .mean().nlargest(10).reset_index()
                )

                fig = px.scatter(
                    neighbourhood_price,
                    x='neighbourhood',
                    y='price',
                    size='price',
                    color='price',
                    title='Top 10 Neighbourhoods by Average Price',
                    color_continuous_scale='Turbo'
                )
                show_chart(fig)

        # --------------------------------------------------
        # 7. REVIEWS & RATINGS
        # --------------------------------------------------

        elif analysis == "Reviews & Rating Analysis":

            st.subheader("⭐ Reviews & Rating Analysis")

            col1, col2 = st.columns(2)

            if {'neighbourhood', 'number_of_reviews'}.issubset(filtered_df.columns):

                avg_reviews = (
                    filtered_df.groupby('neighbourhood')
                    ['number_of_reviews'].mean()
                    .nlargest(10).reset_index()
                )

                with col1:
                    fig = px.bar(
                        avg_reviews,
                        x='neighbourhood',
                        y='number_of_reviews',
                        color='number_of_reviews',
                        title='Average Reviews by Neighbourhood'
                    )
                    show_chart(fig)

            if {'neighbourhood', 'review_rate_number'}.issubset(filtered_df.columns):

                avg_rating = (
                    filtered_df.groupby('neighbourhood')
                    ['review_rate_number'].mean()
                    .nlargest(10).reset_index()
                )

                with col2:
                    fig = px.bar(
                        avg_rating,
                        x='neighbourhood',
                        y='review_rate_number',
                        color='review_rate_number',
                        title='Average Rating by Neighbourhood'
                    )
                    show_chart(fig)

            if {'price', 'number_of_reviews'}.issubset(filtered_df.columns):

                fig = px.scatter(
                    filtered_df,
                    x='price',
                    y='number_of_reviews',
                    color='room_type' if 'room_type' in filtered_df.columns else None,
                    title='Price vs Number of Reviews',
                    opacity=0.5
                )

                show_chart(fig)

        # --------------------------------------------------
        # DATA TABLE
        # --------------------------------------------------

        st.markdown("---")
        st.markdown("## 📋 Filtered Airbnb Dataset")

        st.write("Total filtered records:", f"{len(filtered_df):,}")

        st.dataframe(
            filtered_df.head(500),
            use_container_width=True,
            height=350
        )

        # --------------------------------------------------
        # DOWNLOAD CSV
        # --------------------------------------------------

        st.markdown("## 📥 Download Filtered Dataset")

        csv = filtered_df.to_csv(index=False).encode('utf-8')

        st.download_button(
            label="⬇️ Download Filtered Data CSV",
            data=csv,
            file_name="Airbnb_Filtered_Data.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.markdown("---")

        st.markdown(
            "<h4 style='text-align:center;color:#312E81;'>"
            "🏡 Airbnb Data Analytics Dashboard | Created with Python & Streamlit"
            "</h4>",
            unsafe_allow_html=True
        )

    except Exception as e:
        st.error(f"Error loading dataset: {e}")

else:

    st.info("👆 Please upload your Airbnb CSV dataset to start exploring.")

    st.markdown("""
    ### ✨ Dashboard Features

    - Interactive Airbnb data analysis
    - Location and pricing analysis
    - Host and customer preferences
    - Availability and review trends
    - Colorful interactive Plotly charts
    - Download filtered dataset
    """)
