import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import spearmanr

st.set_page_config(page_title="Tri-Semester Research Dashboard", page_icon="📊", layout="wide")

MAROON = "#691C30"
ROSE = "#F4E9EC"
PALETTE = ["#691C30", "#A94A63", "#D7A5B2", "#B8A5AA", "#6B5960"]

st.markdown("""
<style>
    .stApp { background-color: #FAF7F4; }
    h1, h2, h3 { color: #691C30 !important; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #ead9df; padding: 16px;
        border-radius: 12px;
    }
    .intro { background:#F4E9EC; padding:16px 20px; border-radius:12px; color:#3F1421; }
</style>
""", unsafe_allow_html=True)

st.title("Student Research Dashboard")
st.subheader("Impact of Transition from Bi-Semester to Tri-Semester System on Students’ Education")
st.markdown('<div class="intro">Interactive survey dashboard: explore respondent profiles, response patterns, average scores, agreement levels and relationships between survey items.</div>', unsafe_allow_html=True)

st.sidebar.header("Dashboard Controls")
uploaded = st.sidebar.file_uploader("Upload the research Excel file (.xlsx)", type=["xlsx"])
if uploaded is None:
    st.info("To display the live charts and results, upload the survey Excel file used in this research. The dashboard will read the responses and build the charts automatically.")
    st.markdown("**Expected file format:** one Timestamp column, four respondent-profile columns, and seven Likert-question columns.")
    st.stop()

try:
    raw = pd.read_excel(uploaded)
except Exception as e:
    st.error(f"Could not read this Excel file: {e}")
    st.stop()

if len(raw.columns) < 12:
    st.error("This file does not appear to have the expected 12 columns. Please upload the original research questionnaire Excel file.")
    st.stop()

cols = raw.columns.tolist()
profile_cols = cols[1:5]
question_cols = cols[5:12]
item_names = ["Academic Pressure", "Learning Quality", "Syllabus Completion",
              "Examination Preparation", "Mental Well-being",
              "Academic Performance", "Overall Effectiveness"]

data = raw.copy()
university_col, year_col, age_col, location_col = profile_cols
likert_map = {
    "strongly disagree": 1, "disagree": 2, "neutral": 3,
    "agree": 4, "strongly agree": 5
}
for c in question_cols:
    data[c] = data[c].astype(str).str.strip().str.lower().map(likert_map)

# Filters
st.sidebar.subheader("Filter respondents")
def options_for(col):
    return sorted(data[col].dropna().astype(str).unique().tolist())

year_options = options_for(year_col)
age_options = options_for(age_col)
loc_options = options_for(location_col)
uni_options = options_for(university_col)

years = st.sidebar.multiselect("Academic year", year_options, default=year_options)
ages = st.sidebar.multiselect("Age group", age_options, default=age_options)
locations = st.sidebar.multiselect("Residence", loc_options, default=loc_options)
universities = st.sidebar.multiselect("University type", uni_options, default=uni_options)

filtered = data[
    data[year_col].astype(str).isin(years) &
    data[age_col].astype(str).isin(ages) &
    data[location_col].astype(str).isin(locations) &
    data[university_col].astype(str).isin(universities)
].copy()

if filtered.empty:
    st.warning("No respondents match these filters. Select at least one option in each filter.")
    st.stop()

responses = filtered[question_cols]
means = responses.mean()
agreement = responses.isin([4, 5]).mean() * 100
overall = responses[question_cols[-1]].mean()
pressure_agree = agreement.iloc[0]
n = len(filtered)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Responses in current view", n)
m2.metric("Academic pressure mean", f"{means.iloc[0]:.2f} / 5")
m3.metric("Learning quality mean", f"{means.iloc[1]:.2f} / 5")
m4.metric("Overall effectiveness mean", f"{overall:.2f} / 5")

tabs = st.tabs(["Overview", "Respondent Profile", "Response Distribution", "Scores & Agreement", "Correlation", "Data Table"])

with tabs[0]:
    st.header("Research Overview")
    st.write("This view summarises students’ reported perceptions. A high score on the first six statements indicates stronger agreement with a concern or negative impact. The final item is positively worded and should be interpreted separately.")
    summary = pd.DataFrame({"Research area": item_names, "Mean score (1–5)": means.values, "Agree / Strongly Agree (%)": agreement.values})
    fig = px.bar(summary, x="Research area", y="Mean score (1–5)", color="Research area",
                 color_discrete_sequence=PALETTE, range_y=[0,5], title="Average response score")
    fig.update_layout(showlegend=False, xaxis_tickangle=-25)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(summary.round(2), use_container_width=True)
    st.caption("Descriptive results only; this survey does not by itself prove cause and effect.")

with tabs[1]:
    st.header("Respondent Profile")
    c1, c2 = st.columns(2)
    with c1:
        y = filtered[year_col].astype(str).value_counts().rename_axis("Academic year").reset_index(name="Responses")
        st.plotly_chart(px.pie(y, names="Academic year", values="Responses", title="Respondents by academic year", color_discrete_sequence=PALETTE), use_container_width=True)
        a = filtered[age_col].astype(str).value_counts().rename_axis("Age group").reset_index(name="Responses")
        st.plotly_chart(px.bar(a, x="Age group", y="Responses", color="Age group", title="Respondents by age group", color_discrete_sequence=PALETTE), use_container_width=True)
    with c2:
        l = filtered[location_col].astype(str).value_counts().rename_axis("Residence").reset_index(name="Responses")
        st.plotly_chart(px.pie(l, names="Residence", values="Responses", title="Respondents by residence", color_discrete_sequence=PALETTE), use_container_width=True)
        u = filtered[university_col].astype(str).value_counts().rename_axis("University type").reset_index(name="Responses")
        st.plotly_chart(px.bar(u, x="University type", y="Responses", color="University type", title="University type", color_discrete_sequence=PALETTE), use_container_width=True)

with tabs[2]:
    st.header("Likert Response Distribution")
    labels = ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"]
    dist_rows = []
    for name, col in zip(item_names, question_cols):
        counts = responses[col].value_counts().reindex([1,2,3,4,5], fill_value=0)
        for score, label in zip([1,2,3,4,5], labels):
            dist_rows.append({"Research area": name, "Response": label, "Count": int(counts.loc[score])})
    dist = pd.DataFrame(dist_rows)
    fig = px.bar(dist, x="Research area", y="Count", color="Response", barmode="stack",
                 category_orders={"Response": labels}, color_discrete_sequence=PALETTE,
                 title="Number of students selecting each response")
    fig.update_layout(xaxis_tickangle=-25)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(dist.pivot(index="Research area", columns="Response", values="Count").reindex(columns=labels).fillna(0), use_container_width=True)

with tabs[3]:
    st.header("Average Scores and Agreement")
    c1, c2 = st.columns(2)
    score_df = pd.DataFrame({"Research area": item_names, "Mean score": means.values})
    agreement_df = pd.DataFrame({"Research area": item_names, "Agreement (%)": agreement.values})
    with c1:
        st.plotly_chart(px.bar(score_df, x="Research area", y="Mean score", range_y=[0,5], color="Research area", color_discrete_sequence=PALETTE, title="Average Likert score (1–5)").update_layout(showlegend=False, xaxis_tickangle=-30), use_container_width=True)
    with c2:
        st.plotly_chart(px.bar(agreement_df, x="Research area", y="Agreement (%)", range_y=[0,100], color="Research area", color_discrete_sequence=PALETTE, title="Agree or Strongly Agree (%)").update_layout(showlegend=False, xaxis_tickangle=-30), use_container_width=True)
    st.dataframe(pd.DataFrame({"Research area": item_names, "Mean score": means.values.round(2), "Agree + Strongly Agree (%)": agreement.values.round(1)}), use_container_width=True)
    st.caption("Overall Effectiveness is a positively worded item; the first six items describe concerns.")

with tabs[4]:
    st.header("Correlation Between Survey Items")
    corr = responses.corr()
    corr.index = item_names
    corr.columns = item_names
    fig = px.imshow(corr, text_auto=".2f", color_continuous_scale=["#F4E9EC", "#A94A63", "#691C30"],
                    zmin=-1, zmax=1, title="Pearson correlation matrix")
    fig.update_layout(height=650)
    st.plotly_chart(fig, use_container_width=True)
    st.write("Correlation shows whether two response scores tend to move together. It does not prove that one factor causes another.")

with tabs[5]:
    st.header("Filtered Survey Data")
    st.dataframe(filtered, use_container_width=True)
    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered responses as CSV", data=csv, file_name="filtered_research_responses.csv", mime="text/csv")
    summary_csv = pd.DataFrame({"Research area": item_names, "Mean score": means.values, "Agreement (%)": agreement.values}).to_csv(index=False).encode("utf-8")
    st.download_button("Download summary results as CSV", data=summary_csv, file_name="research_summary.csv", mime="text/csv")

st.sidebar.success(f"Dashboard ready — {n} responses currently shown.")
st.caption("Research project dashboard | Student perceptions | Descriptive analysis")
