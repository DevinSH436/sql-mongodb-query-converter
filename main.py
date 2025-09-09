import streamlit as st
import json
from converter.sql_to_mongo import sql_to_mongo
from converter.mongo_to_sql import mongo_to_sql


st.title("MongoDB ⇄ SQL Query Converter")

mode = st.radio("Choose conversion direction:", ["MongoDB → SQL", "SQL → MongoDB"])

if mode == "MongoDB → SQL":
    mongo_input = st.text_area("Enter MongoDB query (JSON):")
    if st.button("Convert to SQL"):
        try:
            mongo_query = json.loads(mongo_input)
            sql = mongo_to_sql(mongo_query)
            st.code(sql, language="sql")
        except Exception as e:
            st.error(f"Error: {e}")

else:
    sql_input = st.text_area("Enter SQL query:")
    if st.button("Convert to MongoDB"):
        try:
            mongo_query = sql_to_mongo(sql_input)
            st.json(mongo_query)
        except Exception as e:
            st.error(f"Error: {e}")
