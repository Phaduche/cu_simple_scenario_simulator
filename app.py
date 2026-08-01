
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="CU Simple Scenario Simulator", layout="wide")
st.title("CU Home Taste — Simple What-if Simulator")
st.caption("Three scenarios + break-even analysis. No black-box AI prediction.")

st.info(
    "This tool calculates outcomes from visible assumptions. "
    "It does not claim to predict actual sales."
)

st.subheader("1. Reachable customer base")
c1, c2, c3, c4 = st.columns(4)
with c1:
    population = st.number_input("Chinese residents", value=980670, step=1000)
with c2:
    age_share = st.slider("Target age share", 0, 100, 65) / 100
with c3:
    convenience_use = st.slider("Convenience-store usage", 0, 100, 80) / 100
with c4:
    cu_reach = st.slider("CU reach", 0, 100, 38) / 100

reachable = population * age_share * convenience_use * cu_reach
st.metric("Reachable target customers", f"{reachable:,.0f}")

st.latex(
    r"""
    Reachable\ Customers =
    Population \times Target\ Share \times Convenience\ Use \times CU\ Reach
    """
)

st.subheader("2. Unit economics")
a, b, c = st.columns(3)
with a:
    average_price = st.number_input("Weighted average price (KRW)", value=2640, step=100)
with b:
    unit_contribution = st.number_input(
        "Contribution per purchase (KRW)", value=800, step=50
    )
with c:
    fixed_cost = st.number_input(
        "Fixed launch cost (KRW)", value=110000000, step=10000000
    )

st.latex(
    r"""
    Annual\ Revenue =
    Reachable\ Customers \times Trial\ Rate
    \times Monthly\ Purchases \times 12 \times Average\ Price
    """
)

st.latex(
    r"""
    Project\ Contribution =
    Annual\ Units \times Contribution\ Per\ Purchase - Fixed\ Cost
    """
)

st.subheader("3. Low / Base / High scenarios")
scenarios = pd.DataFrame({
    "Scenario": ["Conservative", "Base", "Upside"],
    "Trial rate (%)": [5.0, 10.0, 15.0],
    "Monthly purchases": [1.0, 2.0, 3.0],
})
scenarios = st.data_editor(scenarios, hide_index=True, use_container_width=True)

scenarios["Buyers"] = reachable * scenarios["Trial rate (%)"] / 100
scenarios["Annual units"] = scenarios["Buyers"] * scenarios["Monthly purchases"] * 12
scenarios["Annual revenue"] = scenarios["Annual units"] * average_price
scenarios["Project contribution"] = (
    scenarios["Annual units"] * unit_contribution - fixed_cost
)

m1, m2, m3 = st.columns(3)
for col, (_, row) in zip([m1, m2, m3], scenarios.iterrows()):
    with col:
        st.metric(
            row["Scenario"],
            f"Revenue ₩{row['Annual revenue']/1e8:.2f}억",
            f"Contribution ₩{row['Project contribution']/1e8:.2f}억",
        )

fig = px.bar(
    scenarios,
    x="Scenario",
    y="Annual revenue",
    text_auto=".3s",
    title="Annual Revenue by Scenario",
)
st.plotly_chart(fig, use_container_width=True)

base_monthly = float(scenarios.loc[scenarios["Scenario"] == "Base", "Monthly purchases"].iloc[0])
break_even_trial = fixed_cost / (
    reachable * base_monthly * 12 * unit_contribution
)

st.subheader("4. Break-even threshold")
st.metric(
    "Required trial rate to cover launch cost",
    f"{break_even_trial*100:.1f}%",
    help="Uses the Base scenario's monthly purchase frequency.",
)

rates = np.linspace(0, max(0.15, break_even_trial * 1.8), 150)
contribution = (
    reachable * rates * base_monthly * 12 * unit_contribution - fixed_cost
)
fig2 = go.Figure()
fig2.add_trace(
    go.Scatter(
        x=rates * 100,
        y=contribution,
        mode="lines",
        name="Project contribution",
    )
)
fig2.add_hline(y=0)
fig2.add_vline(
    x=break_even_trial * 100,
    line_dash="dash",
    annotation_text=f"Break-even {break_even_trial*100:.1f}%",
)
fig2.update_layout(
    title="Break-even Trial Rate",
    xaxis_title="Trial conversion rate (%)",
    yaxis_title="Project contribution (KRW)",
)
st.plotly_chart(fig2, use_container_width=True)

st.warning(
    "Contribution is not audited net income. Taxes, headquarters overhead, "
    "franchise-level costs, and unverified behavioral assumptions are excluded."
)
