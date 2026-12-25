import streamlit as st
from app_model.db import connect_database
from app_model.records import RecordRepository
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()
repo = RecordRepository(conn)

try:
    df = repo.get_all()
except Exception:
    st.info("No records table found. Run `python load_data.py` first.")
    st.stop()

left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", repo.get_columns())
search_text = right.text_input("Contains")
if search_text:
    df = repo.search(search_column, search_text)

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {repo.count()} rows")
st.dataframe(df, hide_index=True)
conn.close()