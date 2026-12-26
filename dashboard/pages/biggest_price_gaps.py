import streamlit as st
from data import PLAN_TYPES, load_comparison

def find_gaps(data):
    ordered = data.sort_values("typical_price")
    gaps = ordered.groupby(["procedure_name", "insurer"], as_index=False).agg(
        hospitals=("hospital", "count"),
        cheapest=("hospital", "first"),
        lowest=("typical_price", "first"),
        priciest=("hospital", "last"),
        highest=("typical_price", "last"),
    )
    gaps = gaps[gaps["hospitals"] >= 2].copy()
    gaps["difference"] = gaps["highest"] - gaps["lowest"]
    gaps["times_more"] = gaps["highest"] / gaps["lowest"]
    return gaps

st.title("Biggest price gaps")
plan_label = st.selectbox("Type of insurance", list(PLAN_TYPES))
sort_label = st.radio("Rank by", ["Dollars", "Times more"], horizontal=True)
sort_column = "difference" if sort_label == "Dollars" else "times_more"

data = load_comparison()
data = data[data["plan_type"] == PLAN_TYPES[plan_label]]
gaps = find_gaps(data).sort_values(sort_column, ascending=False)

st.dataframe(
    gaps.head(20),
    hide_index=True,
    column_config={
        "lowest": st.column_config.NumberColumn(format="$%.2f"),
        "highest": st.column_config.NumberColumn(format="$%.2f"),
        "difference": st.column_config.NumberColumn(format="$%.2f"),
        "times_more": st.column_config.NumberColumn(format="%.1fx"),
    },
)