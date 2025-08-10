import streamlit as st
st.header("💰 Profit Margin Estimator")
price = st.number_input("Selling Price per Unit", min_value=0.0)
cost = st.number_input("Cost per Unit", min_value=0.0)
units = st.number_input("Units Sold per Month", min_value=1)
if st.button("Calculate Profit"):
    profit = (price - cost) * units
    margin = ((price - cost) / price) * 100 if price > 0 else 0
    st.success(f"Monthly Profit: ₹{profit:,.2f}")
    st.info(f"Profit Margin: {margin:.2f}%")
