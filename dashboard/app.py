import streamlit as st
from data import BILLING_NOTES, HOSPITALS, PLAN_TYPES, load_comparison

# title and instructions
st.set_page_config(layout="wide")
st.title("Atlanta Hospital Price Comparer")
with st.expander("How to use this"):
    st.markdown("""
1. Ask your doctor's office for the **procedure code**.
2. Pick your type of insurance, procedure and insurance company below.
3. Compare the hospitals, then **confirm the price** with your insurer and the hospital.
4. Ask your doctor to send the order to the hospital you choose.

This is for planned care. **In an emergency, go to the nearest ER.**
""")

# dropdown boxes
data = load_comparison()
plan_label = st.selectbox("Type of insurance", list(PLAN_TYPES))
data = data[data["plan_type"] == PLAN_TYPES[plan_label]]

codes = dict(zip(data["procedure_name"], data["code"]))
procedure = st.selectbox(
    "Procedure (type a name or code)",
    sorted(codes),
    format_func=lambda name: f"{name} ({codes[name]})",
)
matches = data[data["procedure_name"] == procedure]
insurer = st.selectbox("Insurance company", sorted(matches["insurer"].unique()))
matches = matches[matches["insurer"] == insurer]

# prices at each hospital
prices = dict(zip(matches["hospital"], matches["typical_price"]))
for column, hospital in zip(st.columns(len(HOSPITALS)), HOSPITALS):
    if hospital in prices:
        column.metric(hospital, f"${prices[hospital]:,.2f}")
    else:
        column.metric(hospital, "Not listed")
# how big the gap is
if len(prices) >= 2:
    cheapest = min(prices, key=prices.get)
    priciest = max(prices, key=prices.get)
    times_more = prices[priciest] / prices[cheapest]
    if times_more < 1.1:
        st.write("Prices are about the same at these hospitals.")
    else:
        st.write(f"**{priciest}** costs {times_more:.1f} times as much as **{cheapest}**.")
    if PLAN_TYPES[plan_label] == "medicare" and times_more > 2:
        st.warning("Medicare Advantage prices are usually similar everywhere, so a gap this big may be a mistake in a hospital's file. Check with the hospital.")

category = matches["category"].iloc[0]
st.info(f"**This is only the hospital's price.** {BILLING_NOTES[category]}")

# chart
st.bar_chart(matches, x="hospital", y="typical_price",
             x_label="Hospital", y_label="Typical price ($)")
st.caption("Typical outpatient price for the plan type you picked, from each hospital's published price file. Your own cost depends on your plan.")
