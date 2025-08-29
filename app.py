import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="India Income Tax Calculator", layout="wide")

st.title("🇮🇳 Income Tax Calculator — India (interactive)")

st.markdown("""
This app computes your annual and monthly income-tax liability under **Old** and **New** tax regimes (basic, illustrative). 
- Enter your **monthly salary** and **80C investments**.  
- The app applies **Section 80C** (up to ₹1,50,000) and a **standard deduction** depending on the regime (Old: ₹50,000; New: ₹75,000).  
- 4% Health & Education Cess is added on tax.  
**Sources:** Government tax pages and tax guides. (See README for links/notes.)
""")

with st.sidebar:
    st.header("Inputs")
    monthly_salary = st.number_input("Monthly salary (₹)", min_value=0.0, value=50000.0, step=1000.0, format="%.2f")
    annual_other_income = st.number_input("Other annual taxable income (interest/others) ₹", min_value=0.0, value=0.0, step=1000.0, format="%.2f")
    saving_80c = st.number_input("Declared savings under Section 80C (₹)", min_value=0.0, value=50000.0, step=1000.0, format="%.2f")
    regime = st.selectbox("Tax regime", ["Old (with 80C & exemptions)", "New (lower slabs, fewer exemptions)"])
    show_slabs = st.checkbox("Show tax slab details", value=True)
    st.caption("This calculator does NOT include advanced items like surcharge, capital gains, LTA exemptions, or professional tax. It is illustrative.")

# --- Constants / rules ---
LIMIT_80C = 150000.0  # Section 80C cap
STD_DED_OLD = 50000.0  # standard deduction for old regime (typical)
STD_DED_NEW = 75000.0  # standard deduction for new regime as per recent changes
CESS_RATE = 0.04

# Slabs - simplified versions (based on government/authoritative sources - see README)
# These are *marginal* tax slabs (upper bounds inclusive where applicable) for the respective regimes.
OLD_SLABS = [
    (250000, 0.0),
    (500000, 0.05),
    (1000000, 0.20),
    (float("inf"), 0.30)
]

NEW_SLABS = [
    (300000, 0.0),
    (500000, 0.05),
    (700000, 0.10),
    (1000000, 0.15),
    (1200000, 0.20),
    (1500000, 0.25),
    (float("inf"), 0.30)
]

def compute_tax_from_slabs(taxable_income, slabs):
    tax = 0.0
    lower = 0.0
    for upper, rate in slabs:
        if taxable_income > upper:
            slab_amount = upper - lower
            tax += slab_amount * rate
            lower = upper
        else:
            slab_amount = max(0.0, taxable_income - lower)
            tax += slab_amount * rate
            break
    return tax

# Annual gross income
annual_salary = monthly_salary * 12.0
gross_income = annual_salary + annual_other_income

# Deductions
if regime.startswith("Old"):
    std_ded = STD_DED_OLD
    deductible_80c = min(saving_80c, LIMIT_80C)
else:
    std_ded = STD_DED_NEW
    # New regime typically does not allow 80C (except limited employer contributions) - we will NOT apply 80C in New regime here
    deductible_80c = 0.0

# Taxable income
total_deductions = std_ded + deductible_80c
taxable_income = max(0.0, gross_income - total_deductions)

# Compute tax according to regime slabs
if regime.startswith("Old"):
    base_tax = compute_tax_from_slabs(taxable_income, OLD_SLABS)
else:
    base_tax = compute_tax_from_slabs(taxable_income, NEW_SLABS)

# Section 87A rebate (simple rule): if taxable income <= 5,00,000 then rebate up to ₹12,500 (i.e., tax could be zero)
# NOTE: Real rebate rules have nuances; this is a simplified practical rule for salaried taxpayers.
rebate = 0.0
if taxable_income <= 500000:
    rebate = min(base_tax, 12500.0)
tax_after_rebate = max(0.0, base_tax - rebate)

# Add cess
cess = CESS_RATE * tax_after_rebate
total_tax = tax_after_rebate + cess

# Monthly take-home
monthly_tax = total_tax / 12.0
monthly_take_home = monthly_salary - monthly_tax

# Output
st.subheader("Summary")
col1, col2 = st.columns(2)
with col1:
    st.metric("Annual Gross Income (₹)", f"{gross_income:,.2f}")
    st.metric("Total Deductions applied (₹)", f"{total_deductions:,.2f}")
    st.metric("Taxable Income (₹)", f"{taxable_income:,.2f}")

with col2:
    st.metric("Income Tax before cess & rebate (₹)", f"{base_tax:,.2f}")
    st.metric("Rebate under Sec 87A (₹)", f"{rebate:,.2f}")
    st.metric("Health & Education Cess @4% (₹)", f"{cess:,.2f}")

st.markdown(f"### Total tax payable (annual): ₹ {total_tax:,.2f}\n")
st.markdown(f"**Estimated monthly take-home (after tax): ₹ {monthly_take_home:,.2f}**")

# Charts - breakdown
components = {
    "Take-home (annual)": max(0.0, gross_income - total_tax),
    "Tax & Cess (annual)": total_tax
}
df_chart = pd.DataFrame([{"Component": k, "Amount": v} for k, v in components.items()])
fig = px.pie(df_chart, names="Component", values="Amount", title="Annual Income: Tax vs Take-home")
st.plotly_chart(fig, use_container_width=True)

# Show slab details if requested
if show_slabs:
    st.subheader("Slab table used for calculation")
    if regime.startswith("Old"):
        slab_df = pd.DataFrame(OLD_SLABS, columns=["Upper bound (₹)", "Rate"])
    else:
        slab_df = pd.DataFrame(NEW_SLABS, columns=["Upper bound (₹)", "Rate"])
    st.table(slab_df)

st.markdown("""
---
**Notes & caveats**

- This calculator is illustrative. Real tax computation may require accounting for: HRA, professional tax, employer PF/NPS contributions, capital gains, exemptions like LTA, home loan interest, and surcharge for very high incomes. We have not applied surcharge here (applies for very high incomes).  
- Section 80C limit is assumed ₹1,50,000 and applied only under the Old regime in this calculator. Standard deduction defaults: Old ₹50,000, New ₹75,000. These figures follow official announcements but may change with budgets—see README for links to authoritative sources.
""")

st.caption("If you want, I can add: handling of HRA, professional tax, surcharge rules, or auto-compare which regime yields lower tax for your inputs.")