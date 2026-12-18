# Tri-Semester Research Dashboard

Interactive Streamlit dashboard for the project:
**The Impact of Transition from Bi-Semester to Tri-Semester System on Students' Education**

## Run it on your computer
1. Install Python 3.10 or newer.
2. Open a terminal/Command Prompt in this folder.
3. Install packages:
   `pip install -r requirements.txt`
4. Start the dashboard:
   `streamlit run app.py`
5. Open the local URL Streamlit shows (usually http://localhost:8501).
6. Upload the original questionnaire Excel file using the left sidebar.

## Publish it online for your teacher
1. Create a GitHub repository and upload `app.py` and `requirements.txt`.
2. Do **not** upload raw student-level survey data publicly unless you have permission.
3. Go to https://share.streamlit.io/ and sign in with GitHub.
4. Choose your repository, branch, and `app.py` as the main file.
5. Deploy the app. Share the resulting Streamlit URL with your teacher.
6. Your teacher will upload the Excel data into the app to view charts and filters.

## Dashboard features
- Respondent count and headline metrics
- Filters for academic year, age, residence, and university type
- Respondent profile charts
- Stacked Likert response distribution
- Mean scores and agreement percentages
- Pearson correlation matrix
- Filtered data and CSV downloads

## Important note
This dashboard presents survey responses descriptively. It does not prove causation or represent all university students. The final positively worded Overall Effectiveness item is interpreted separately from the six concern statements.
