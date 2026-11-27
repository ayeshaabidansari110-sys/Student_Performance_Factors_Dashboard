from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# PAGE SETTINGS
# =========================================================
st.set_page_config(
    page_title="Student Performance | Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# PROFESSIONAL THEME
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background: #f4f7fb;
    }
    [data-testid="stSidebar"] {
        background: #101c36;
    }
    [data-testid="stSidebar"] * {
        color: #f8fafc !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #172554 !important;
    }
    .hero {
        background: linear-gradient(115deg, #14213d 0%, #1d4e89 58%, #2878a8 100%);
        padding: 30px 34px;
        border-radius: 18px;
        color: white;
        margin: 4px 0 24px 0;
        box-shadow: 0 10px 28px rgba(20, 33, 61, .15);
    }
    .hero h1 {
        color: white;
        font-size: 2.15rem;
        font-weight: 800;
        margin: 0 0 8px 0;
    }
    .hero p {
        color: #dbeafe;
        font-size: 1rem;
        margin: 0;
    }
    .section-title {
        color: #14213d;
        font-size: 1.28rem;
        font-weight: 800;
        margin: 12px 0 12px 0;
    }
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e5eaf2;
        border-radius: 15px;
        padding: 17px 18px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, .045);
    }
    div[data-testid="stMetricLabel"] {
        color: #64748b;
        font-weight: 600;
    }
    div[data-testid="stMetricValue"] {
        color: #14213d;
        font-weight: 800;
    }
    div[data-testid="stPlotlyChart"] {
        background: #ffffff;
        border: 1px solid #e5eaf2;
        border-radius: 15px;
        padding: 8px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, .035);
    }
    .insight-card {
        background: #ffffff;
        border: 1px solid #e5eaf2;
        border-left: 5px solid #2878a8;
        padding: 15px 17px;
        border-radius: 12px;
        margin-bottom: 11px;
        color: #334155;
    }
    .small-note {
        color: #64748b;
        font-size: .88rem;
    }
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Consistent Plotly styling
PLOT_TEMPLATE = "plotly_white"
BLUE = "#2878a8"
NAVY = "#14213d"
TEAL = "#2a9d8f"
PURPLE = "#8064a2"
GOLD = "#e9a23b"


# =========================================================
# DATA LOADING
# Put the CSV file in the same folder as app.py.
# =========================================================
DATA_PATH = Path(__file__).resolve().parent / "StudentPerformanceFactors.csv"


@st.cache_data
def load_data(csv_path: str) -> pd.DataFrame:
    data = pd.read_csv(csv_path)
    data.columns = data.columns.str.strip()

    # Convert expected numeric columns safely.
    numeric_columns = [
        "Exam_Score",
        "Attendance",
        "Hours_Studied",
        "Sleep_Hours",
        "Previous_Scores",
        "Tutoring_Sessions",
        "Physical_Activity",
    ]
    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    return data


st.sidebar.markdown("## 🎓 Student Analytics")
st.sidebar.caption("Explore the factors behind academic performance.")
st.sidebar.markdown("---")

if not DATA_PATH.exists():
    st.error(
        "Dataset file not found. Put **StudentPerformanceFactors.csv** "
        "in the same folder as **app.py**."
    )
    st.code(
        "your_project_folder/\n"
        "├── app.py\n"
        "├── requirements.txt\n"
        "└── StudentPerformanceFactors.csv"
    )
    st.stop()

try:
    df = load_data(str(DATA_PATH))
except Exception as error:
    st.error(f"Unable to read the CSV file: {error}")
    st.stop()


# =========================================================
# VALIDATE DATASET
# =========================================================
required_columns = [
    "Exam_Score",
    "Attendance",
    "Hours_Studied",
    "Sleep_Hours",
    "Motivation_Level",
    "Parental_Involvement",
    "Access_to_Resources",
]
missing_columns = [column for column in required_columns if column not in df.columns]

if missing_columns:
    st.error("The following required columns are missing: " + ", ".join(missing_columns))
    st.write("Columns found in your CSV:", list(df.columns))
    st.stop()

if df.empty:
    st.error("Your CSV file has no rows.")
    st.stop()


# =========================================================
# SIDEBAR FILTERS
# =========================================================
st.sidebar.markdown("### Filter the data")

motivation_values = sorted(df["Motivation_Level"].dropna().astype(str).unique())
parent_values = sorted(df["Parental_Involvement"].dropna().astype(str).unique())
resource_values = sorted(df["Access_to_Resources"].dropna().astype(str).unique())

selected_motivation = st.sidebar.multiselect(
    "Motivation level",
    motivation_values,
    default=motivation_values,
)
selected_parent = st.sidebar.multiselect(
    "Parental involvement",
    parent_values,
    default=parent_values,
)
selected_resources = st.sidebar.multiselect(
    "Access to resources",
    resource_values,
    default=resource_values,
)

score_min = float(df["Exam_Score"].min())
score_max = float(df["Exam_Score"].max())
score_range = st.sidebar.slider(
    "Exam score range",
    min_value=score_min,
    max_value=score_max,
    value=(score_min, score_max),
)

filtered = df[
    df["Motivation_Level"].astype(str).isin(selected_motivation)
    & df["Parental_Involvement"].astype(str).isin(selected_parent)
    & df["Access_to_Resources"].astype(str).isin(selected_resources)
    & df["Exam_Score"].between(score_range[0], score_range[1], inclusive="both")
].copy()

st.sidebar.markdown("---")
st.sidebar.caption(f"Filtered students: {len(filtered):,} / {len(df):,}")
st.sidebar.caption("Use the filters to explore different student groups.")

# =========================================================
# PAGE HEADER
# =========================================================
st.markdown(
    """
    <div class="hero">
        <h1>Student Performance Dashboard</h1>
        <p>Understanding how attendance, study habits, motivation and support
        relate to students' exam performance.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No students match these filters. Please change one or more filters.")
    st.stop()


# =========================================================
# KPI CARDS
# =========================================================
st.markdown('<div class="section-title">At a glance</div>', unsafe_allow_html=True)

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Students", f"{len(filtered):,}")
kpi2.metric("Average exam score", f"{filtered['Exam_Score'].mean():.2f}")
kpi3.metric("Average attendance", f"{filtered['Attendance'].mean():.2f}%")
kpi4.metric("Average study hours", f"{filtered['Hours_Studied'].mean():.2f}")

st.markdown("<br>", unsafe_allow_html=True)


# =========================================================
# SECTION 1 — UNIVARIATE ANALYSIS
# =========================================================
st.markdown('<div class="section-title">01 · Student overview</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    fig = px.histogram(
        filtered,
        x="Exam_Score",
        nbins=25,
        title="Distribution of Exam Scores",
        labels={"Exam_Score": "Exam score", "count": "Number of students"},
        color_discrete_sequence=[BLUE],
        template=PLOT_TEMPLATE,
    )
    fig.update_layout(
        height=390,
        bargap=0.08,
        title_font_size=17,
        margin=dict(l=25, r=20, t=60, b=35),
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    motivation_count = (
        filtered["Motivation_Level"]
        .value_counts()
        .rename_axis("Motivation level")
        .reset_index(name="Students")
    )
    fig = px.bar(
        motivation_count,
        x="Motivation level",
        y="Students",
        color="Motivation level",
        text="Students",
        title="Students by Motivation Level",
        color_discrete_sequence=["#a8c7e8", BLUE, NAVY],
        template=PLOT_TEMPLATE,
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        height=390,
        showlegend=False,
        title_font_size=17,
        margin=dict(l=25, r=20, t=60, b=35),
    )
    st.plotly_chart(fig, use_container_width=True)

# Outlier distribution graph for Hours_Studied (question 3)
fig = px.box(
    filtered,
    y="Hours_Studied",
    points="outliers",
    title="Spread and Outliers in Study Hours",
    labels={"Hours_Studied": "Hours studied per week"},
    color_discrete_sequence=[TEAL],
    template=PLOT_TEMPLATE,
)
fig.update_layout(height=350, title_font_size=17)
st.plotly_chart(fig, use_container_width=True)


# =========================================================
# SECTION 2 — BIVARIATE ANALYSIS
# =========================================================
st.markdown('<div class="section-title">02 · Relationships between factors</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    fig = px.scatter(
        filtered,
        x="Attendance",
        y="Exam_Score",
        title="Attendance vs Exam Score",
        labels={"Attendance": "Attendance (%)", "Exam_Score": "Exam score"},
        opacity=0.55,
        color_discrete_sequence=[TEAL],
        
        template=PLOT_TEMPLATE,
    )
    fig.update_layout(height=410, title_font_size=17)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.scatter(
        filtered,
        x="Hours_Studied",
        y="Exam_Score",
        title="Study Hours vs Exam Score",
        labels={"Hours_Studied": "Hours studied per week", "Exam_Score": "Exam score"},
        opacity=0.55,
        color_discrete_sequence=[PURPLE],
         
        template=PLOT_TEMPLATE,
    )
    fig.update_layout(height=410, title_font_size=17)
    st.plotly_chart(fig, use_container_width=True)

fig = px.scatter(
    filtered,
    x="Sleep_Hours",
    y="Exam_Score",
    title="Sleep Hours vs Exam Score",
    labels={"Sleep_Hours": "Sleep hours per night", "Exam_Score": "Exam score"},
    opacity=0.5,
    color_discrete_sequence=[GOLD],
    template=PLOT_TEMPLATE,
)
fig.update_layout(height=380, title_font_size=17)
st.plotly_chart(fig, use_container_width=True)


# =========================================================
# SECTION 3 — GROUP COMPARISONS
# =========================================================
st.markdown('<div class="section-title">03 · Comparing student groups</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    fig = px.box(
        filtered,
        x="Parental_Involvement",
        y="Exam_Score",
        category_orders={"Parental_Involvement": ["Low", "Medium", "High"]},
        color="Parental_Involvement",
        title="Exam Score by Parental Involvement",
        labels={
            "Parental_Involvement": "Parental involvement",
            "Exam_Score": "Exam score",
        },
        color_discrete_sequence=["#b8cce4", "#5d8fbd", NAVY],
        template=PLOT_TEMPLATE,
    )
    fig.update_layout(height=410, showlegend=False, title_font_size=17)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.box(
        filtered,
        x="Access_to_Resources",
        y="Exam_Score",
        category_orders={"Access_to_Resources": ["Low", "Medium", "High"]},
        color="Access_to_Resources",
        title="Exam Score by Access to Resources",
        labels={
            "Access_to_Resources": "Access to resources",
            "Exam_Score": "Exam score",
        },
        color_discrete_sequence=["#d6c8ed", "#a58bc9", PURPLE],
        template=PLOT_TEMPLATE,
    )
    fig.update_layout(height=410, showlegend=False, title_font_size=17)
    st.plotly_chart(fig, use_container_width=True)


# =========================================================
# SECTION 4 — CORRELATION HEATMAP
# =========================================================
st.markdown('<div class="section-title">04 · Correlation analysis</div>', unsafe_allow_html=True)

numeric_data = filtered.select_dtypes(include=np.number)
if numeric_data.shape[1] >= 2:
    correlation = numeric_data.corr()
    fig = px.imshow(
        correlation,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Correlation Heatmap of Numeric Variables",
        template=PLOT_TEMPLATE,
    )
    fig.update_layout(height=600, title_font_size=17)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("There are not enough numeric columns to create a correlation heatmap.")


# =========================================================
# SECTION 5 — AUTOMATIC FINDINGS
# =========================================================
st.markdown('<div class="section-title">05 · Key findings</div>', unsafe_allow_html=True)

def correlation_description(value):
    if pd.isna(value):
        return "could not be calculated"
    if abs(value) >= 0.60:
        strength = "strong"
    elif abs(value) >= 0.30:
        strength = "moderate"
    else:
        strength = "weak"
    direction = "positive" if value > 0 else "negative" if value < 0 else "no"
    return f"{strength} {direction} relationship (r = {value:.2f})"


attendance_corr = filtered[["Attendance", "Exam_Score"]].corr().iloc[0, 1]
study_corr = filtered[["Hours_Studied", "Exam_Score"]].corr().iloc[0, 1]
sleep_corr = filtered[["Sleep_Hours", "Exam_Score"]].corr().iloc[0, 1]

finding1, finding2 = st.columns(2)
with finding1:
    st.markdown(
        f'<div class="insight-card"><b>Attendance and performance</b><br>'
        f'Attendance has a {correlation_description(attendance_corr)} with exam score '
        f'in the selected data.</div>',
        unsafe_allow_html=True,
    )
with finding2:
    st.markdown(
        f'<div class="insight-card"><b>Study time and performance</b><br>'
        f'Study hours have a {correlation_description(study_corr)} with exam score '
        f'in the selected data.</div>',
        unsafe_allow_html=True,
    )

parent_means = filtered.groupby("Parental_Involvement")["Exam_Score"].mean().dropna()
resource_means = filtered.groupby("Access_to_Resources")["Exam_Score"].mean().dropna()

finding3, finding4 = st.columns(2)
with finding3:
    if not parent_means.empty:
        best_parent = parent_means.idxmax()
        st.markdown(
            f'<div class="insight-card"><b>Parental involvement</b><br>'
            f'{best_parent} involvement has the highest average exam score '
            f'({parent_means.max():.2f}) among the selected groups.</div>',
            unsafe_allow_html=True,
        )
with finding4:
    if not resource_means.empty:
        best_resource = resource_means.idxmax()
        st.markdown(
            f'<div class="insight-card"><b>Learning resources</b><br>'
            f'{best_resource} resource access has the highest average exam score '
            f'({resource_means.max():.2f}) among the selected groups.</div>',
            unsafe_allow_html=True,
        )

st.caption(
    "Note: Correlation shows association, not proof of cause and effect. "
    "Findings update when sidebar filters change."
)


# =========================================================
# RAW DATA CHECKBOX
# =========================================================
st.markdown("---")
show_raw_data = st.checkbox("Show raw student dataset")

if show_raw_data:
    st.markdown('<div class="section-title">Raw Dataset</div>', unsafe_allow_html=True)
    st.dataframe(filtered, use_container_width=True, height=420)
    st.download_button(
        "⬇ Download filtered data (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="student_performance_filtered.csv",
        mime="text/csv",
    )


# =========================================================
# FOOTER
# =========================================================
st.markdown("---")
st.markdown(
    '<p class="small-note" style="text-align:center;">'
    'Student Performance Factors · Exploratory Data Analysis Project'
    '</p>',
    unsafe_allow_html=True,
)
