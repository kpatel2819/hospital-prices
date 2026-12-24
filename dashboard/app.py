import os
import pandas as pd
import psycopg
import streamlit as st
from dotenv import load_dotenv

HOSPITALS = ["Emory University", "Grady", "Wellstar"]
PLAN_TYPES = {
    "Through a job (commercial)": "commercial",
    "Bought yourself (exchange)": "exchange",
    "Medicare Advantage": "medicare",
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
        SELECT plan_type, procedure_name, insurer, hospital,
               typical_price::float AS typical_price
        FROM analytics.hospital_comparison
    """
    with connect() as conn:
        rows = conn.execute(query).fetchall()
    return pd.DataFrame(rows, columns=["plan_type", "procedure_name", "insurer", "hospital", "typical_price"])
    
#for the title and dropdown boxes
st.title("Atlanta Hospital Price Comparer")
data = load_comparison()
plan_label = st.selectbox("Type of insurance", list(PLAN_TYPES))
data = data[data["plan_type"] == PLAN_TYPES[plan_label]]
procedure = st.selectbox("Procedure", sorted(data["procedure_name"].unique()))
matches = data[data["procedure_name"] == procedure]
insurer = st.selectbox("Insurance company", sorted(matches["insurer"].unique()))
matches = matches[matches["insurer"] == insurer]

#to display prices
prices = dict(zip(matches["hospital"], matches["typical_price"]))
for column, hospital in zip(st.columns(3), HOSPITALS):
    if hospital in prices:
        column.metric(hospital, f"${prices[hospital]:,.2f}")
    else:
        column.metric(hospital, "No price listed")

if len(prices) >= 2:
    cheapest = min(prices, key=prices.get)
    priciest = max(prices, key=prices.get)
    times_more = prices[priciest] / prices[cheapest]
    if times_more < 1.1:
        st.write("Prices are about the same at these hospitals.")
    else:
        st.write(f"**{priciest}** costs {times_more:.1f} times as much as **{cheapest}**.")    
st.bar_chart(matches, x="hospital", y="typical_price",
             x_label="Hospital", y_label="Typical price ($)")
st.caption("Typical outpatient price for the plan type you picked, from each hospital's published price file. Your own cost depends on your plan.")