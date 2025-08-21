import pandas as pd

def simple_mmm(data):
    # Very simplified: calculate ROI per channel as ratio of Sales to Spend
    roi = data.groupby('Channel').apply(
        lambda x: x['Sales'].sum() / x['Spend'].sum() if x['Spend'].sum() > 0 else 0
    )
    return roi.to_dict()

from scipy.optimize import minimize

def optimize_budget(roi_dict, total_budget):
    channels = list(roi_dict.keys())
    roi_values = list(roi_dict.values())

    # Objective: maximize sales = sum(roi * spend)
    def objective(x):
        return -sum([roi * spend for roi, spend in zip(roi_values, x)])

    # Constraints: Sum of spends equals total_budget, spends >= 0
    constraints = ({'type': 'eq', 'fun': lambda x: sum(x) - total_budget})
    bounds = [(0, total_budget) for _ in channels]
    initial_guess = [total_budget / len(channels)] * len(channels)

    result = minimize(objective, initial_guess, bounds=bounds, constraints=constraints)
    optimized_spends = {channel: spend for channel, spend in zip(channels, result.x)}
    return optimized_spends

import streamlit as st
import pandas as pd

# Import MMM and optimizer functions from above here (or keep in the same file)

st.title("Dabur MMM Budget Optimization - Starter Tool")

uploaded_file = st.file_uploader("Upload sales & marketing spend data CSV", type=["csv"])
if uploaded_file:
    data = pd.read_csv(uploaded_file)

    st.write("Sample of your data:")
    st.write(data.head())

    total_budget = st.slider("Set Total Marketing Budget (₹)", 100000, 10000000, 1000000)

    if st.button("Run Budget Optimization"):
        roi = simple_mmm(data)
        st.write("Calculated ROI per Channel:")
        st.write(roi)

        optimized_spend = optimize_budget(roi, total_budget)
        st.write("Recommended Budget Allocation:")
        st.bar_chart(pd.Series(optimized_spend))
