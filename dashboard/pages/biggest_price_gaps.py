import streamlit as st
from data import PLAN_TYPES, load_comparison

st.set_page_config(layout="wide")

# turn a low and high price into text
def price_range(low, high):
    if low == high:
        return f"${low:,.2f}"
    return f"${low:,.2f} to ${high:,.2f}"

def compare_methods(cheap_method, pricey_method):
    bundled = ("case rate", "per diem")
    if "," in cheap_method or "," in pricey_method:
        return "Mixed"
    if cheap_method == pricey_method:
        return "Yes"
    if cheap_method in bundled and pricey_method in bundled:
        return "No, both may include extras"
    if pricey_method in bundled:
        return "No, priciest may include extras"
    return "No, cheapest may include extras"

# find the cheapest and priciest hospital for each procedure and insurer
def find_gaps(data):
    data = data.copy()
    data["range"] = [price_range(low, high) for low, high
                     in zip(data["low_price"], data["high_price"])]
    ordered = data.sort_values("typical_price")
    gaps = ordered.groupby(["procedure_name", "insurer"], as_index=False).agg(
        hospitals=("hospital", "count"),
        cheapest=("hospital", "first"),
        lowest=("typical_price", "first"),
        cheap_range=("range", "first"),
        cheap_method=("method", "first"),
        priciest=("hospital", "last"),
        highest=("typical_price", "last"),
        pricey_range=("range", "last"),
        pricey_method=("method", "last"),
    )
    gaps = gaps[gaps["hospitals"] >= 2].copy()
    gaps["difference"] = gaps["highest"] - gaps["lowest"]
    gaps["times_more"] = gaps["highest"] / gaps["lowest"]
    gaps["same_way"] = [compare_methods(cheap, pricey) for cheap, pricey
                        in zip(gaps["cheap_method"], gaps["pricey_method"])]
    return gaps

# put procedures with identical prices in one row
def combine_repeats(gaps):
    same = ["insurer", "cheapest", "cheap_range", "priciest", "pricey_range",
            "difference", "times_more", "same_way"]
    return gaps.groupby(same, as_index=False).agg(
        procedures=("procedure_name", ", ".join),
    )


st.title("Biggest price gaps")
plan_label = st.selectbox("Type of insurance", list(PLAN_TYPES))
sort_label = st.radio("Rank by", ["Dollars", "Times more"], horizontal=True)
sort_column = "difference" if sort_label == "Dollars" else "times_more"


data = load_comparison()
data = data[data["plan_type"] == PLAN_TYPES[plan_label]]
gaps = combine_repeats(find_gaps(data))
gaps = gaps.sort_values(sort_column, ascending=False)


number = st.column_config.NumberColumn
st.dataframe(
    gaps.head(20),
    hide_index=True,
    column_order=["procedures", "insurer", "difference", "times_more",
                  "cheapest", "cheap_range", "priciest", "pricey_range",
                  "same_way"],
    column_config={
        "procedures": st.column_config.TextColumn("Procedures", width="medium"),
        "insurer": "Insurer",
        "difference": number("Typical difference", format="$%.2f"),
        "times_more": number("Times more", format="%.1fx"),
        "cheapest": "Cheapest hospital",
        "cheap_range": "Cheapest prices",
        "priciest": "Priciest hospital",
        "pricey_range": "Priciest prices",
        "same_way": "Priced the same way?",
    },
)
st.caption("Differences use each hospital's typical (middle) price. Surgery prices are the hardest to compare, because some may leave out things like implants. Some hospitals also set one price for the whole visit, which may include extras.")