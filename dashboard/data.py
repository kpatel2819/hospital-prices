import os
import pandas as pd
import psycopg
import streamlit as st
from dotenv import load_dotenv

HOSPITALS = ["Emory University", "Grady", "Northside", "Piedmont", "Wellstar"]
PLAN_TYPES = {
    "Through a job (commercial)": "commercial",
    "Bought yourself (exchange)": "exchange",
    "Medicare Advantage": "medicare",
}
BILLING_NOTES = {
    "Imaging": "A doctor may bill separately for reading the scan.",
    "Heart": "A doctor may bill separately for reading the results.",
    "Lab": "Collecting the sample and the office visit may be billed separately.",
    "Procedure": "The doctor, anesthesia and lab work may be billed separately, if you need them.",
    "Emergency": "Doctors, scans and lab tests may be billed separately.",
    "Surgery": "The surgeon, anesthesia, implants, and follow-up care may be bulled seperately",
}

def connect():
    load_dotenv()
    return psycopg.connect(
        host="localhost", port=5434,
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
    )

@st.cache_data
def load_comparison():
    query = """
        SELECT code, category, plan_type, procedure_name, insurer, hospital,
               typical_price::float AS typical_price,
               low_price::float AS low_price,
               high_price::float AS high_price,
               method
        FROM analytics.hospital_comparison
    """
    with connect() as conn:
        rows = conn.execute(query).fetchall()
    return pd.DataFrame(rows, columns=[
        "code", "category", "plan_type", "procedure_name",
        "insurer", "hospital", "typical_price",
        "low_price", "high_price", "method",
    ])