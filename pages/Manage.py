import pandas as pd
import streamlit as st
from app_model.db import connect_database
from app_model.records import EarthquakeRecord, RecordRepository
from app_model.session import require_login

st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage the data")
conn = connect_database()
repo = RecordRepository(conn)

try:
    df = repo.get_all()
except Exception:
    st.info("No records table found. Run `python load_data.py` first.")
    st.stop()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

columns = repo.get_columns()
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    with st.form("add_form"):
        values = {}
        for col in columns:
            if is_number[col]:
                values[col] = st.number_input(col, value=0.0)
            else:
                values[col] = st.text_input(col)
        if st.form_submit_button("Add row"):
            record = EarthquakeRecord(
                time=str(values.get("time", "")),
                place=str(values.get("place", "")),
                mag=float(values.get("mag", 0.0)),
                mag_type=str(values.get("mag_type", "mb")),
                depth_km=float(values.get("depth_km", 0.0)),
                significance=int(values.get("significance", 0)),
                tsunami=int(values.get("tsunami", 0)),
            )
            repo.add(record)
            st.success("Row added.")

with edit_tab:
    row_id = st.number_input("row_id", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column", columns, key="edit_col")
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        if repo.update(int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")

with delete_tab:
    delete_id = st.number_input("row_id to delete", min_value=1, step=1, key="delete_id")
    confirm = st.checkbox("Confirm permanent deletion")
    if st.button("Delete row", disabled=not confirm):
        if repo.delete(int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()