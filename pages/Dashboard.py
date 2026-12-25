import streamlit as st
from app_model.db import connect_database
from app_model.records import RecordRepository
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
repo = RecordRepository(conn)

try:
    df = repo.get_all()
except Exception:
    st.info("No records table found. Run `python load_data.py` first.")
    st.stop()

conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

text_columns = [c for c in df.select_dtypes(exclude="number").columns if c != "time"] or list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by", text_columns)
value = st.sidebar.selectbox("Measure", number_columns)

choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Filter {category}", choices, default=choices)
filtered = df[df[category].isin(chosen)].dropna(subset=[value])

if filtered.empty:
    st.warning("No rows match the selected filter.")
    st.stop()

c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(filtered))
c2.metric(f"Average {value}", round(float(filtered[value].mean()), 2))
c3.metric(f"Highest {value}", float(filtered[value].max()))

left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(filtered[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(filtered.groupby(category)[value].mean())

st.subheader(f"Series: {value}")
st.line_chart(filtered[value].reset_index(drop=True))