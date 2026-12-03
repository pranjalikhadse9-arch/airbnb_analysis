# 🏡 Airbnb Analytics Dashboard

### Interactive Data Analysis and Visualization using Python

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Framework-Streamlit-red)
![Pandas](https://img.shields.io/badge/Library-Pandas-150458)
![NumPy](https://img.shields.io/badge/Library-NumPy-013243)
![Plotly](https://img.shields.io/badge/Visualization-Plotly-3F4F75)

---

## 1. Project Overview

The **Airbnb Analytics Dashboard** is an interactive data analytics application developed using Python, Streamlit, Pandas, NumPy, and Plotly.

The purpose of this project is to analyze Airbnb listing data and convert raw CSV data into meaningful business insights through interactive charts, graphs, filters, and Key Performance Indicators (KPIs).

Users can upload their own Airbnb CSV dataset, explore different analytical categories, apply filters, compare pricing patterns, examine host performance, analyze customer reviews, and identify unusual pricing values.

The dashboard provides an easy-to-use interface with a premium dark theme and interactive visualizations.

## 2. Project Objectives

The main objectives of this project are:

- Analyze Airbnb listing data.
- Perform data cleaning and preprocessing.
- Understand listing distribution across different locations.
- Analyze property pricing patterns.
- Explore room-type distribution.
- Examine property availability.
- Identify hosts with the highest number of listings.
- Analyze customer reviews and ratings.
- Detect potential pricing outliers.
- Create an interactive data visualization dashboard.
- Allow users to generate custom charts.

## 3. Technology Stack

The following technologies and tools are used in this project.

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive dashboard and web application development |
| Pandas | Data cleaning, manipulation, grouping, and analysis |
| NumPy | Numerical operations and data processing |
| Plotly Express | Interactive charts and data visualization |
| HTML | Dashboard styling support |
| CSS | Custom dashboard design and appearance |
| Git | Version control |
| GitHub | Source code hosting and collaboration |

### Python Libraries

The project uses these Python libraries:

```python
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
```

### Development Tools

- Visual Studio Code / Jupyter Notebook
- Python
- Streamlit
- Git and GitHub
- Web Browser

## 4. Main Features

### 4.1 CSV Dataset Upload
- Upload Airbnb datasets in CSV format.
- Load data directly into the dashboard.
- Analyze user-provided datasets.

### 4.2 Data Cleaning and Preprocessing
- Standardize column names.
- Remove selected unnecessary columns when available.
- Convert numeric columns into appropriate data types.
- Clean currency symbols and commas.
- Convert review dates into datetime format.
- Handle missing categorical values.
- Correct common neighbourhood spelling variations.

### 4.3 Interactive Sidebar Filters

Users can filter Airbnb listings using:

- Neighbourhood Group
- Room Type
- Host Identity Verification
- Cancellation Policy
- Instant Bookable
- Price Range
- Availability Status

All KPIs and visualizations that use the filtered dataset update when filters change.

### 4.4 Key Performance Indicators (KPIs)

The dashboard contains five KPI cards:

| KPI | Description |
|---|---|
| Total Listings | Total number of Airbnb listings |
| Average Price | Average listing price |
| Average Availability | Average available days per year |
| Total Hosts | Number of unique hosts |
| Total Reviews | Total number of reviews |

## 5. Dashboard Modules

The application contains seven major analytical modules.

### Module 1: Overview Analysis

**Visualizations:**
- Room Type Distribution – Pie Chart
- Listings by Neighbourhood – Bar Chart
- Price Distribution – Histogram

**Analysis Questions:**
- Which room types are most common?
- Which neighbourhood groups have the highest number of listings?
- How are Airbnb prices distributed?

### Module 2: Location Analysis

**Visualizations:**
- Top Locations by Listing Count
- Room Types by Neighbourhood Group

**Analysis Questions:**
- Which locations have the most listings?
- Which neighbourhoods are more popular?
- How are room types distributed across locations?

### Module 3: Pricing Analysis

**Visualizations:**
- Average Price by Category
- Median Price by Category
- Minimum and Maximum Price Comparison
- Price Distribution Histogram
- Price by Room Type Box Plot
- Price vs Numerical Parameters Scatter Plot

**Analysis Questions:**
- Which categories have the highest average prices?
- Which room types are more expensive?
- How does pricing vary across locations?
- Are there relationships between price and other numerical variables?

### Module 4: Availability Analysis

**Visualizations:**
- Average Availability by Selected Category
- Availability Distribution
- Availability by Room Type
- Availability by Last Review Month

**Analysis Questions:**
- Which categories have the highest availability?
- Which room types are available the most?
- How does availability vary across different groups?

Note: The monthly availability chart groups availability by the month of the last review. It is not a historical monthly booking calendar.

### Module 5: Host Analysis

**Visualizations:**
- Top Hosts by Number of Listings
- Host Verification vs Selected Performance Metric

**Analysis Questions:**
- Which hosts have the highest number of listings?
- How do verified and unverified hosts compare?
- How do selected performance metrics vary by verification status?

### Module 6: Reviews Analysis

**Visualizations:**
- Review Metrics by Selected Category
- Price vs Number of Reviews Scatter Plot

**Analysis Questions:**
- Which categories have the highest review activity?
- How do reviews vary across different categories?
- Is there a visible relationship between price and review count?

### Module 7: Outliers & Custom Analysis

**Outlier Analysis:**
- Price Outlier Detection using Box Plot
- Top 10 Highest-Priced Listings

**Custom Chart Builder:**

Users can create their own charts by selecting:

- Chart Type
- X-axis Parameter
- Y-axis Parameter
- Color Parameter
- Top Categories

Available chart types:
- Bar Chart
- Line Chart
- Scatter Plot
- Histogram
- Box Plot

## 6. Dataset Description

The dashboard is designed for Airbnb listing datasets similar to Airbnb Open Data.

Important dataset columns include:

| Column Name | Description |
|---|---|
| price | Listing price |
| service_fee | Additional service fee |
| host_id | Host identifier |
| host_name | Host name |
| neighbourhood_group | Main geographical area |
| neighbourhood | Specific neighbourhood |
| room_type | Type of accommodation |
| host_identity_verified | Host verification status |
| cancellation_policy | Cancellation policy |
| instant_bookable | Instant booking availability |
| minimum_nights | Minimum required nights |
| number_of_reviews | Total number of reviews |
| reviews_per_month | Monthly review activity |
| review_rate_number | Review rating field |
| last_review | Date of last review |
| availability_365 | Availability over 365 days |
| construction_year | Property construction year |

Some dashboard features require specific columns. If a required column is missing, the corresponding filter, KPI, or visualization may not be available.

## 7. Data Cleaning and Preprocessing

The following operations are performed:

1. Load the uploaded CSV file.
2. Standardize column names.
3. Remove selected unnecessary columns.
4. Clean currency symbols and commas.
5. Convert numeric columns using Pandas.
6. Convert last_review into datetime format.
7. Handle missing categorical values using Unknown.
8. Correct selected neighbourhood spelling variations.
9. Prepare the cleaned data for analysis and visualization.

## 8. Project Folder Structure

```text
Airbnb-Analytics-Dashboard/
│
├── app.py
│
├── requirements.txt
│
├── README.md
│
├── .gitignore
│
└── datasets/
    └── Airbnb_Open_Data.csv
```

### File Description

- app.py – Main Streamlit dashboard application.
- requirements.txt – Required Python dependencies.
- README.md – Project documentation.
- .gitignore – Files excluded from Git.
- datasets/ – Optional dataset folder.

The dataset is optional in the repository because users can upload their own CSV file through the application. Only distribute a dataset if its licence permits redistribution.

## 9. Installation and Setup Guide

### Prerequisites

Before running the project, install:

- Python 3.9 or later.
- pip package manager.
- Git (optional).

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Airbnb-Analytics-Dashboard.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Airbnb-Analytics-Dashboard
```

### Step 3: Create a Virtual Environment

For Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

For macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies

Create a file named requirements.txt:

```text
streamlit
pandas
numpy
plotly
```

Install the required libraries:

```bash
pip install -r requirements.txt
```

### Step 5: Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

## 10. User Guide

Follow these steps to use the dashboard:

1. Start the Streamlit application.
2. Upload an Airbnb CSV dataset.
3. Wait for the dataset to load and preprocess.
4. Apply filters using the left sidebar.
5. Review the five KPI cards.
6. Navigate through the seven dashboard modules.
7. Explore the available visualizations.
8. Open Outliers & Custom Analysis.
9. Select a chart type and the required parameters.
10. View the filtered dataset in the data preview section.
11. Download the filtered dataset as a CSV file.

## 11. Deployment Guide

The dashboard can be deployed using Streamlit Community Cloud.

1. Create a GitHub repository.
2. Upload app.py, requirements.txt and README.md.
3. Open Streamlit Community Cloud.
4. Sign in using your GitHub account.
5. Select Create App.
6. Choose the repository and branch.
7. Set the main file path to app.py.
8. Click Deploy.
9. Open the deployed dashboard.
10. Upload your Airbnb CSV dataset.

### Deployment Checklist

- Ensure all dependencies are listed in requirements.txt.
- Check that the main file path is correct.
- Test the application locally.
- Test the deployed dashboard with a valid CSV file.
- Verify dataset column names and data types.

## 12. Limitations

- Dashboard results depend on the quality of the uploaded dataset.
- Some visualizations require specific dataset columns.
- Missing or invalid values may affect calculations.
- Monthly availability is grouped by last-review month, not historical booking records.
- Very large datasets may require additional performance optimization.
- The application currently performs exploratory analysis, not future price or booking prediction.

## 13. Future Enhancements

Possible future improvements include:

- Additional interactive chart types.
- Interactive geographical maps.
- Advanced data quality checks.
- Duplicate detection.
- Downloadable PDF reports.
- Advanced filtering and aggregation.
- Machine Learning-based price prediction.
- Performance optimization for large datasets.
- Automated testing and validation.

## 14. Skills Demonstrated

This project demonstrates practical skills in:

- Python Programming
- Data Cleaning and Preprocessing
- Exploratory Data Analysis (EDA)
- Pandas Data Manipulation
- NumPy Numerical Analysis
- Plotly Data Visualization
- Streamlit Dashboard Development
- KPI Analysis
- Git and GitHub
- Project Documentation
- Application Deployment

## 15. Conclusion

The Airbnb Analytics Dashboard provides an interactive platform for exploring and understanding Airbnb listing data.

It combines data cleaning, exploratory analysis, KPI calculations, and interactive visualization into one application. Users can explore listing distribution, pricing, availability, host performance, customer reviews, and potential outliers.

This project demonstrates how Python-based data analytics tools can transform raw datasets into meaningful visual insights and support data-driven decision-making.

## 16. Author

**Your Name**

- GitHub: https://github.com/YOUR-USERNAME
- LinkedIn: YOUR-LINKEDIN-PROFILE-URL

Update the placeholders with your actual profile details before publishing.

## 17. License

Add an appropriate open-source licence, such as MIT, if you want others to reuse or modify your code. Ensure that you have permission to distribute the dataset and third-party assets separately.

---

⭐ If you find this project useful, consider giving the repository a star!
