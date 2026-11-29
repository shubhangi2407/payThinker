import pandas as pd
import streamlit as st

from data import ELIGIBILITY, LENDERS, LENDING_MODELS, SHOP, TODAY_TS, all_feedback, make_transactions, session_state
from insights import (
    ai_copilot,
    ai_dashboard,
    ai_order_plan,
    build_facts,
    emi,
    evidence_line,
    feedback_facts,
    rule_answer,
    rule_summaries,
    sales_facts,
    supplier_facts,
    supplier_list,
)
from ui import apply_theme, copilot_banner, notice, pay_dialog, sector_chip, top_bar

SUPPLIER_COLUMNS = ["Item", "Supplier", "Rate per unit (₹)", "Delivery days", "Minimum order"]

st.set_page_config(page_title="Merchant Intelligence Copilot", layout="wide")
apply_theme()
top_bar("Merchant")
state = session_state()
tx = make_transactions()
fb = all_feedback(state)
facts = build_facts(tx, fb, state)
rules = rule_summaries(facts)
ai, ai_err = ai_dashboard(facts)
summary = ai or rules
m = facts["shop_metrics"]

st.markdown(copilot_banner(SHOP["name"]), unsafe_allow_html=True)
if ai is None:
    st.markdown(notice(f"AI summaries unavailable ({ai_err}). Showing rule-based summaries."), unsafe_allow_html=True)

pending = [i for i, r in enumerate(state["requests"]) if r["status"] == "Pending"]
plan = ai_order_plan(tx, supplier_list(state))
plan_total = sum(p["Units"] * p["Rate (₹)"] for p in plan)

tab_home, tab_fb, tab_sup, tab_loan = st.tabs(["Home", "Feedback", "Suppliers & AI order", "Stock loan"])

# ---------------- Home ----------------
with tab_home:
    s30 = facts["sales_30_days"]
    h1, h2, h3 = st.columns(3)
    h1.metric("Sales, last 30 days", f"₹{s30['total_sales']:,}")
    h2.metric("Transactions, last 30 days", s30["transactions"])
    h3.metric("Average rating (7 days)", facts["feedback_7_days"]["average_rating"] or "–")
    with st.container(border=True):
        st.markdown("<div class='teal'>TODAY</div>", unsafe_allow_html=True)
        st.write(
            f"**{len(pending)} customer request{'s' if len(pending) != 1 else ''} waiting** · "
            "answer them in the Feedback tab."
        )
        st.write(
            f"**AI order suggestion ready** · {sum(p['Units'] for p in plan)} units, about ₹{plan_total:,}. "
            "Review it in Suppliers & AI order."
        )
        st.page_link("pages/2_Merchant_Pool.py", label="Open merchant pool →")

    with st.container(border=True):
        st.markdown("<div class='teal'>TODAY'S ORDER SUGGESTION</div>", unsafe_allow_html=True)
        top = facts["order_candidates"][0] if facts["order_candidates"] else None
        if top:
            st.markdown(sector_chip(top["sector"]), unsafe_allow_html=True)
        st.write(summary["order_suggestion"])

    cols = st.columns(6)
    cols[0].metric("Returning customers", f"{m['returning_customers_pct']}%")
    cols[1].metric("Requests answered", f"{m['requests_answered_pct']}%")
    cols[2].metric("Unsold stock, day end", f"₹{m['unsold_stock_day_end']:,}")
    cols[3].metric("Pitches accepted", m["pitches_accepted"])
    cols[4].metric("Pool purchase (month)", f"₹{m['pool_monthly_purchase']:,}")
    cols[5].metric("Months of steady buying", m["months_steady_purchases"])

    row1 = st.columns(2)
    with row1[0]:
        with st.container(border=True):
            st.markdown("**Sales analysis**")
            st.write(summary["sales"])
            with st.expander("Open sales analysis"):
                period = st.radio("Period", ["7 days", "1 month"], horizontal=True, key="sales_period")
                days = 7 if period == "7 days" else 30
                s = sales_facts(tx, days)
                c1, c2, c3 = st.columns(3)
                c1.metric("Total sales", f"₹{s['total_sales']:,}")
                c2.metric("Transactions", s["transactions"])
                c3.metric("Evening share (5–9 PM)", f"{s['evening_share_pct']}%")
                st.caption("Sales by day")
                daily = tx[tx["date"] >= TODAY_TS - pd.Timedelta(days=days - 1)].groupby("date")["amount"].sum()
                st.bar_chart(daily)
                st.caption("Sales by hour")
                hourly = pd.Series(s["sales_by_hour"], name="Sales").sort_index()
                hourly.index = [f"{h}:00" for h in hourly.index]
                st.bar_chart(hourly)
                st.caption("Sales by sector")
                st.bar_chart(pd.Series(s["sales_by_sector"]))
                st.caption("Sales by customer type")
                st.bar_chart(pd.Series(s["sales_by_customer_type"]))

    with row1[1]:
        with st.container(border=True):
            st.markdown("**Customer feedback**")
            st.write(summary["feedback"])
            st.caption("Full breakdown and requests are in the Feedback tab.")

    with st.container(border=True):
        st.markdown("**Ask the copilot**")
        with st.expander("Ask a question"):
            question = st.text_input("Your question", placeholder="Why were evenings busier?", key="ask")
            if question.strip():
                answer, err = ai_copilot(question, facts)
                if answer is None:
                    answer = rule_answer(question, facts)
                    st.caption(f"AI unavailable ({err}). Using a rule-based answer.")
                st.success(answer)
                st.caption(evidence_line(facts))

# ---------------- Feedback ----------------
with tab_fb:
    st.subheader("Customer feedback")
    fdays = st.radio(
        "Period", [1, 3, 7, 30], horizontal=True, index=2, key="fb_period",
        format_func=lambda d: f"{d} day" + ("s" if d > 1 else ""),
    )
    f = feedback_facts(fb, fdays)
    c1, c2, c3 = st.columns(3)
    c1.metric("Feedback entries", f["count"])
    c2.metric("Average rating", f"{f['average_rating']} / 5" if f["average_rating"] else "–")
    c3.metric("Returning customers", f"{m['returning_customers_pct']}%")
    if f["themes"]:
        st.caption("Themes (number of comments)")
        st.bar_chart(pd.Series(f["themes"]))
    st.caption("Recent comments (anonymous)")
    for comment in f["recent_comments"]:
        st.write(f"- {comment}")

    st.subheader("Customer requests")
    if not pending:
        st.caption("No pending requests. Pickup and delivery requests from customers appear here.")
    for i in pending:
        r = state["requests"][i]
        with st.container(border=True):
            st.write(f"**{r['type']}** · {r['items']}")
            a, d = st.columns(2)
            if a.button("Accept", key=f"req_acc_{i}"):
                r["status"] = "Accepted"
                st.rerun()
            if d.button("Decline", key=f"req_dec_{i}"):
                r["status"] = "Declined"
                st.rerun()
    answered = [r for r in state["requests"] if r["status"] != "Pending"]
    if answered:
        st.caption(f"Answered: {len(answered)} · customers see the status in their Requests tab.")

# ---------------- Suppliers & AI order ----------------
with tab_sup:
    if summary["suppliers"]:
        st.markdown(notice(summary["suppliers"]), unsafe_allow_html=True)

    with st.expander("Upload a supplier price list (CSV)"):
        st.caption("Columns: item, supplier, rate, delivery_days, min_order. Item names must match the catalogue.")
        up = st.file_uploader("Price list", type="csv", key="upload")
        if up is not None:
            try:
                df_up = pd.read_csv(up)
                needed = ["item", "supplier", "rate", "delivery_days", "min_order"]
                if set(needed).issubset(df_up.columns):
                    state["suppliers"] = [tuple(r) for r in df_up[needed].itertuples(index=False)]
                    st.success(f"Loaded {len(df_up)} rows. The comparison below uses them.")
                else:
                    st.error(f"Missing columns. Needed: {', '.join(needed)}")
            except Exception as e:
                st.error(f"Could not read the file: {e}")

    sub_ai, sub_demand, sub_compare = st.tabs(["AI order", "In demand", "Compare suppliers"])

    with sub_ai:
        st.caption("AI suggests units from your last 7 days of sales, at the cheapest supplier rate. Edit units if needed.")
        if not plan:
            st.caption("No order suggestion this week.")
        else:
            edited = st.data_editor(
                pd.DataFrame(plan),
                key="ai_order",
                hide_index=True,
                disabled=["Item", "Supplier", "Rate (₹)", "Why"],
                column_config={"Units": st.column_config.NumberColumn(min_value=0, step=5)},
            )
            lines = [r for r in edited.to_dict("records") if r["Units"] > 0]
            order_total = int(sum(r["Units"] * r["Rate (₹)"] for r in lines))
            st.write(f"**Order total: ₹{order_total:,}**")
            if st.button("Place order", type="primary", disabled=order_total == 0, key="place_ai"):
                def place_supplier_order(method, lines=lines, total=order_total):
                    state["placed"].append({"kind": "Supplier order", "amount": total, "method": method,
                                            "items": ", ".join(r["Item"] for r in lines)})
                pay_dialog("Order from suppliers", order_total, place_supplier_order)
        if state["placed"]:
            st.subheader("Orders placed")
            st.dataframe(pd.DataFrame(state["placed"]), hide_index=True)

    with sub_demand:
        rows = supplier_facts(tx, supplier_list(state))
        if rows:
            demand_df = pd.DataFrame(rows)[["item", "sector", "best_supplier", "best_rate", "sell_price", "margin_pct", "sales_7d"]]
            demand_df.columns = ["Item", "Sector", "Best supplier", "Best rate (₹)", "Sell price (₹)", "Your margin %", "Sales (7 days)"]
            st.dataframe(demand_df, hide_index=True)
        else:
            st.caption("No items in demand with a supplier rate this week.")

    with sub_compare:
        all_rows = supplier_list(state)
        items = sorted({r[0] for r in all_rows})
        pick = st.selectbox("Item", items, key="cmp_item")
        chosen = sorted([r for r in all_rows if r[0] == pick], key=lambda r: r[2])
        cmp_df = pd.DataFrame(chosen, columns=SUPPLIER_COLUMNS)
        cmp_df.insert(0, "Best value", ["✓" if i == 0 else "" for i in range(len(cmp_df))])
        st.dataframe(cmp_df, hide_index=True)
        st.caption("Price, delivery time and minimum order, side by side. Sorted by rate.")

# ---------------- Stock loan ----------------
with tab_loan:
    L = state["loan"]
    lender_idx = st.session_state.get("loan_lender", L["lender"])
    lender = LENDERS[lender_idx]
    st.subheader("Stock loan")
    st.caption("Working capital to stock popular items. The lender is chosen per deal, based on risk.")
    step = st.radio(
        "Step", ["1. Eligibility", "2. Offers", "3. Apply", "4. Status"],
        horizontal=True, key="loan_step",
    )

    if step.startswith("1"):
        with st.container(border=True):
            st.markdown("<div class='teal'>MICROFINANCE ELIGIBILITY</div>", unsafe_allow_html=True)
            st.markdown(f"**{ELIGIBILITY['band']}** · estimated monthly repayment {ELIGIBILITY['range']}")
            st.write(
                f"Underwriting basis: {ELIGIBILITY['basis']}. "
                f"Repayment source: {ELIGIBILITY['repayment']}, as the agreement states."
            )
            st.caption("Estimate for you and the partner, not a credit score. Lending is not live in this prototype.")
        models = list(LENDING_MODELS)
        st.radio(
            "Lending model", models, index=models.index(L["model"]),
            format_func=lambda n: f"{n}: {LENDING_MODELS[n]}", key="loan_model",
        )
        st.caption("The partner decides the final model.")

    elif step.startswith("2"):
        st.radio(
            "Compare lender offers", list(range(len(LENDERS))), index=lender_idx, key="loan_lender",
            format_func=lambda i: (
                f"{LENDERS[i]['name']}"
                + (f" · {LENDERS[i]['tag']}" if LENDERS[i]["tag"] else "")
                + f" · {LENDERS[i]['rate']}% p.a. · {LENDERS[i]['tenure']} months"
            ),
        )
        st.metric(
            f"Estimated EMI with {lender['name']} (₹{L['amount']:,} over {lender['tenure']} months)",
            f"₹{round(emi(L['amount'], lender['rate'], lender['tenure'])):,} / month",
        )

    elif step.startswith("3"):
        amount = st.slider("Loan amount (₹)", 10000, 50000, L["amount"], 5000, key="loan_amount")
        tenure = st.selectbox(
            "Tenure", [3, 6, 9], index=[3, 6, 9].index(lender["tenure"]),
            format_func=lambda t: f"{t} months", key="loan_tenure",
        )
        monthly = round(emi(amount, lender["rate"], tenure))
        st.write(f"Lender: **{lender['name']}** · {lender['rate']}% p.a. · Estimated EMI **₹{monthly:,} / month**")
        consent = st.checkbox("I consent to Paytm sharing my sales summary with the lender.", value=True, key="loan_consent")
        if st.button("Apply now", type="primary", key="loan_apply"):
            if not consent:
                st.warning("Consent is needed to share your sales summary.")
            else:
                L.update(
                    status="Approved (demo)", amount=amount, tenure=tenure, lender=lender_idx,
                    monthly=monthly, model=st.session_state.get("loan_model", L["model"]),
                )
                st.success("Application submitted. Demo only, no real lending. Open the Status step.")

    else:
        if not L["status"]:
            st.info("Apply in step 3 to see the loan status here.")
        else:
            offer = LENDERS[L["lender"]]
            st.success("Loan approved (demo). No real lending happens here.")
            st.dataframe(pd.DataFrame([
                ("Amount", f"₹{L['amount']:,}"),
                ("Lender", offer["name"]),
                ("Interest rate", f"{offer['rate']}% p.a."),
                ("Tenure", f"{L['tenure']} months"),
                ("Model", L["model"]),
            ], columns=["Detail", "Value"]), hide_index=True)
            st.subheader("Repayment schedule")
            st.dataframe(pd.DataFrame(
                [(f"EMI {i}", f"₹{L['monthly']:,}") for i in range(1, L["tenure"] + 1)],
                columns=["Instalment", "Amount"],
            ), hide_index=True)
