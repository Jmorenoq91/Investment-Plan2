import streamlit as st
import pandas as pd
import numpy as np
import io
from fpdf import FPDF

# --- Page Config ---
st.set_page_config(page_title="Investment Growth Calculator", layout="wide")

st.title("📈 Investment Plan Projection")

# --- Sidebar Inputs ---
with st.sidebar:
    st.header("Parameters")
    with st.expander("Modify Assumptions", expanded=True):
        initial_lump_sum = st.number_input("Initial Lump Sum ($)", value=0, step=1000)
        monthly_contribution = st.number_input("Monthly Contribution ($)", value=1000, step=100)
        annual_growth_rate = st.slider("Annual Contribution Growth (%)", 0.0, 15.0, 5.0) / 100
        annual_interest_rate = st.slider("Expected Annual Return (%)", 0.0, 20.0, 10.0) / 100
        years = st.number_input("Investment Term (Years)", value=30, step=1)

# --- Calculations ---
months = years * 12
monthly_interest_rate = (1 + annual_interest_rate) ** (1 / 12) - 1

data = []
current_balance = initial_lump_sum
total_contributions = initial_lump_sum
current_monthly_deposit = monthly_contribution

for month in range(1, months + 1):
    # Increase contribution annually
    if month > 1 and (month - 1) % 12 == 0:
        current_monthly_deposit *= (1 + annual_growth_rate)
    
    interest_earned = current_balance * monthly_interest_rate
    current_balance += interest_earned + current_monthly_deposit
    total_contributions += current_monthly_deposit
    
    data.append({
        "Month": month,
        "Year": month / 12,
        "Monthly Contribution": current_monthly_deposit,
        "Cumulative Contributions": total_contributions,
        "Interest Earned": current_balance - total_contributions,
        "Total Balance": current_balance
    })

df = pd.DataFrame(data)

# --- KPI Cards ---
total_val = df["Total Balance"].iloc[-1]
total_cont = df["Cumulative Contributions"].iloc[-1]
total_int = df["Interest Earned"].iloc[-1]

col1, col2, col3 = st.columns(3)
col1.metric("Final Balance", f"${total_val:,.2f}")
col2.metric("Total Contributions", f"${total_cont:,.2f}")
col3.metric("Total Interest", f"${total_int:,.2f}")

# --- Chart ---
st.subheader("Wealth Accumulation Over Time")
chart_data = df.set_index("Year")[["Cumulative Contributions", "Interest Earned"]]
st.area_chart(chart_data)

# --- Downloader Section ---
st.divider()

# 1. Excel Downloader
def to_excel(df, inputs):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        # Sheet 1: Inputs
        inputs_df = pd.DataFrame([inputs])
        inputs_df.to_excel(writer, sheet_name='Assumptions', index=False)
        # Sheet 2: Data
        df.to_excel(writer, sheet_name='Projections', index=False)
    return output.getvalue()

# 2. PDF Downloader
def to_pdf(df, total_val):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Investment Plan Report", ln=True, align='C')
    pdf.set_font("Arial", size=12)
    pdf.ln(10)
    pdf.cell(200, 10, txt=f"Final Projected Balance: ${total_val:,.2f}", ln=True)
    pdf.ln(5)
    pdf.set_font("Arial", 'I', 10)
    pdf.cell(200, 10, txt="Refer to the attached CSV/Excel for full monthly breakdown.", ln=True)
    return pdf.output(dest='S').encode('latin-1')

inputs_dict = {
    "Initial Sum": initial_lump_sum,
    "Start Contribution": monthly_contribution,
    "Growth Rate": annual_growth_rate,
    "Return Rate": annual_interest_rate,
    "Years": years
}

btn_col1, btn_col2 = st.columns(2)
with btn_col1:
    st.download_button(
        label="📥 Download Excel Report",
        data=to_excel(df, inputs_dict),
        file_name="investment_plan.xlsx",
        mime="application/vnd.ms-excel"
    )
with btn_col2:
    st.download_button(
        label="📄 Download PDF Summary",
        data=to_pdf(df, total_val),
        file_name="investment_summary.pdf",
        mime="application/pdf"
    )