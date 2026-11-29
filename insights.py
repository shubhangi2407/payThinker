"""Facts from the data, rule-based text, and Gemini text.

Flow: data -> facts (pandas, exact numbers) -> Gemini writes words from the facts.
If Gemini is missing or fails, rule-based text is shown instead.
Eligibility is seeded and never comes from AI.
"""
import json
import os

import pandas as pd
import streamlit as st

from data import ANCHORS, ITEMS, SEED_METRICS, SHOP, SUPPLIERS, THEMES, TODAY_TS

DEFAULT_MODEL = "gemini-3.6-flash"  # overridden by GEMINI_MODEL in secrets
EVENING_HOURS = range(17, 21)  # 5 PM to 9 PM
SUPPLIER_COLUMNS = ["item", "supplier", "rate", "delivery_days", "min_order"]
AI_KEYS = ("brief", "sales", "feedback", "suppliers", "order_suggestion")
SHOP_KIND = "a small Indian shop that sells stationery, clothing and small creative products"


def _window(df, days):
    return df[df["date"] >= TODAY_TS - pd.Timedelta(days=days - 1)]


def supplier_list(state):
    """Uploaded price list if the shop provided one, otherwise the seeded list."""
    return state.get("suppliers") or SUPPLIERS


# ---------- facts (exact numbers, computed in Python) ----------

def sales_facts(tx, days):
    d = _window(tx, days)
    total = int(d["amount"].sum())
    evening = int(d.loc[d["hour"].isin(EVENING_HOURS), "amount"].sum())
    by_hour = d.groupby("hour")["amount"].sum()
    return {
        "days": days,
        "total_sales": total,
        "transactions": int(len(d)),
        "evening_share_pct": round(100 * evening / total) if total else 0,
        "busiest_hour": int(by_hour.idxmax()) if len(by_hour) else None,
        "sales_by_hour": {int(h): int(v) for h, v in by_hour.items()},
        "sales_by_sector": {k: int(v) for k, v in d.groupby("sector")["amount"].sum().items()},
        "sales_by_customer_type": {k: int(v) for k, v in d.groupby("customer_type")["amount"].sum().items()},
        "top_items": {k: int(v) for k, v in d.groupby("item")["amount"].sum().nlargest(3).items()},
    }


def feedback_facts(fb, days):
    f = _window(fb, days)
    lower = f["text"].str.lower()
    counts = {}
    for theme, words in THEMES.items():
        n = int(lower.apply(lambda t: any(w in t for w in words)).sum())
        if n:
            counts[theme] = n
    return {
        "days": days,
        "count": int(len(f)),
        "average_rating": round(float(f["rating"].mean()), 1) if len(f) else None,
        "themes": dict(sorted(counts.items(), key=lambda kv: -kv[1])),
        "recent_comments": f.sort_values("date", ascending=False)["text"].head(5).tolist(),
    }


def supplier_facts(tx, suppliers):
    sup = pd.DataFrame(suppliers, columns=SUPPLIER_COLUMNS)
    demand = _window(tx, 7).groupby("item").size().sort_values(ascending=False)
    rows = []
    for item, count in demand.items():
        options = sup[sup["item"] == item].sort_values("rate")
        if options.empty:
            continue
        best = options.iloc[0]
        price = ITEMS[item][2]
        row = {
            "item": item,
            "sector": ITEMS[item][0],
            "sales_7d": int(count),
            "best_supplier": best["supplier"],
            "best_rate": int(best["rate"]),
            "delivery_days": int(best["delivery_days"]),
            "min_order": int(best["min_order"]),
            "sell_price": price,
            "margin_pct": round(100 * (price - best["rate"]) / price),
        }
        if len(options) > 1:
            second = options.iloc[1]
            row["cheaper_by"] = int(second["rate"] - best["rate"])
            row["cheaper_than"] = second["supplier"]
        rows.append(row)
    return rows


def order_candidates(tx):
    sold = _window(tx, 7).groupby("item").size()
    rows = []
    for anchor in ANCHORS:
        for item, price, qty in anchor["stock"]:
            rows.append({
                "item": item,
                "sector": ITEMS[item][0],
                "sold_7d": int(sold.get(item, 0)),
                "anchor": anchor["name"],
                "anchor_price": price,
                "anchor_qty": qty,
            })
    return sorted(rows, key=lambda r: -r["sold_7d"])


def shop_metrics(tx, state):
    counts = _window(tx, 30).groupby("customer_id").size()
    returning = int((counts >= 2).sum())
    customers = int(len(counts))
    reqs = state["requests"]
    answered = sum(r["status"] in ("Accepted", "Declined") for r in reqs)
    return {
        "returning_customers_pct": round(100 * returning / customers) if customers else 0,
        "requests_answered_pct": round(100 * answered / len(reqs)) if reqs else 0,
        "unsold_stock_day_end": SEED_METRICS["unsold_stock_day_end"],
        "pitches_accepted": sum(p["status"] == "Accepted" for p in state["pitches"]),
        "pool_monthly_purchase": SEED_METRICS["pool_monthly_purchase"]
        + sum(o["qty"] * o["price"] for o in state["orders"]),
        "months_steady_purchases": SEED_METRICS["months_steady"],
    }


def build_facts(tx, fb, state):
    return {
        "shop": SHOP["name"],
        "sectors": SECTOR_NAMES_LIST,
        "sales_7_days": sales_facts(tx, 7),
        "sales_30_days": sales_facts(tx, 30),
        "feedback_7_days": feedback_facts(fb, 7),
        "supplier_comparison": supplier_facts(tx, supplier_list(state)),
        "order_candidates": order_candidates(tx),
        "shop_metrics": shop_metrics(tx, state),
    }


SECTOR_NAMES_LIST = ["Stationery", "Clothing", "Creative"]


def emi(principal, annual_rate, months):
    """Reducing-balance monthly instalment in rupees."""
    r = annual_rate / 1200
    return principal * r / (1 - (1 + r) ** -months)


def ai_order_plan(tx, suppliers):
    """Order plan for the top-selling items: units from 7-day sales, cheapest supplier rate.
    Rule-based numbers, so the table is exact even when Gemini is unavailable."""
    plan = []
    for row in supplier_facts(tx, suppliers)[:3]:
        units = max(row["min_order"], int(round(row["sales_7d"] * 1.5 / 5) * 5))
        plan.append({
            "Item": row["item"],
            "Supplier": row["best_supplier"],
            "Rate (₹)": row["best_rate"],
            "Units": units,
            "Why": f"{row['sales_7d']} sold in the last 7 days",
        })
    return plan


def evidence_line(facts):
    s = facts["sales_7_days"]
    f = facts["feedback_7_days"]
    return f"Evidence: last 7 days · {s['transactions']} transactions · {f['count']} feedback entries"


# ---------- rule-based text (always works, no API) ----------

def rule_summaries(facts):
    s = facts["sales_7_days"]
    f = facts["feedback_7_days"]
    cheaper = next((r for r in facts["supplier_comparison"] if "cheaper_by" in r), None)
    top = facts["order_candidates"][0] if facts["order_candidates"] else None

    sales_txt = (
        f"Sales were ₹{s['total_sales']:,} in the last 7 days from {s['transactions']} transactions. "
        f"Evenings (5–9 PM) brought in {s['evening_share_pct']}% of that."
    )
    if s["sales_by_sector"]:
        best_sector, best_amount = max(s["sales_by_sector"].items(), key=lambda kv: kv[1])
        share = round(100 * best_amount / s["total_sales"]) if s["total_sales"] else 0
        sales_txt += f" {best_sector} led with {share}% of sales."
    if f["themes"]:
        top_theme, top_n = next(iter(f["themes"].items()))
        fb_txt = (
            f"{f['count']} feedback entries this week, averaging {f['average_rating']} out of 5. "
            f"Most mentioned: {top_theme.lower()} ({top_n})."
        )
    else:
        fb_txt = "No feedback this week yet."
    if cheaper:
        sup_txt = (
            f"Buy {cheaper['item']} from {cheaper['best_supplier']}: it is ₹{cheaper['cheaper_by']} "
            f"cheaper per unit than {cheaper['cheaper_than']}."
        )
    else:
        sup_txt = "No supplier comparison is available for current demand."
    if top:
        order_txt = (
            f"Order {top['item']} today. {top['anchor']} lists {top['anchor_qty']} at ₹{top['anchor_price']} "
            f"per unit, and it sold {top['sold_7d']} times this week."
        )
    else:
        order_txt = "No anchor stock is listed today."
    return {
        "brief": f"{sales_txt} {order_txt}",
        "sales": sales_txt,
        "feedback": fb_txt,
        "suppliers": sup_txt,
        "order_suggestion": order_txt,
    }


def rule_answer(question, facts):
    q = question.lower()
    s = facts["sales_7_days"]
    summaries = rule_summaries(facts)
    if any(w in q for w in ["evening", "busy", "busier", "hour", "sales"]):
        return (
            f"Evenings (5–9 PM) made {s['evening_share_pct']}% of sales in the last 7 days. "
            f"The busiest hour was {s['busiest_hour']}:00."
        )
    if any(w in q for w in ["feedback", "customer", "complain", "review", "rating"]):
        return summaries["feedback"]
    if any(w in q for w in ["supplier", "cheap", "margin", "price", "rate", "order"]):
        return summaries["suppliers"] + " " + summaries["order_suggestion"]
    return summaries["brief"]


# ---------- Gemini (optional) ----------

DASHBOARD_PROMPT = f"""You write summaries for the owner of {SHOP_KIND}. The business uses Paytm.
Rules:
- Use only the numbers and product names in FACTS. Never invent figures.
- Money is in rupees (₹). Keep each summary to one or two plain sentences.
- Mention the sector (Stationery, Clothing or Creative) when it helps the owner.
- Reply with only a JSON object with the keys "brief", "sales", "feedback", "suppliers" and "order_suggestion".
- "brief" is a short overview of the week. "suppliers" suggests one concrete supplier action.
- "order_suggestion" names one item to order today, from the anchor stock in FACTS.
FACTS:
"""

COPILOT_PROMPT = f"""You answer questions for the owner of {SHOP_KIND}.
Rules: answer in two or three plain sentences, using only the numbers and product names in FACTS.
If FACTS cannot answer the question, say so.
"""


def _secret(name):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:
        pass
    return os.getenv(name)


def _ask_gemini(prompt):
    key = _secret("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    from google import genai

    client = genai.Client(api_key=key)
    resp = client.models.generate_content(model=_secret("GEMINI_MODEL") or DEFAULT_MODEL, contents=prompt)
    if not resp.text:
        raise RuntimeError("Empty reply from Gemini")
    return resp.text


# Cached per facts, so a page refresh does not spend another request.
# Exceptions are not cached, so a failed call is retried on the next render.
@st.cache_data(ttl=3600, show_spinner=False)
def _ai_dashboard(facts_json):
    cleaned = _ask_gemini(DASHBOARD_PROMPT + facts_json).strip().strip("`")
    if cleaned.lower().startswith("json"):
        cleaned = cleaned[4:]
    data = json.loads(cleaned)
    return {k: str(data[k]) for k in AI_KEYS}


def ai_dashboard(facts):
    try:
        return _ai_dashboard(json.dumps(facts, sort_keys=True)), None
    except Exception as e:
        return None, str(e)


@st.cache_data(ttl=3600, show_spinner=False)
def _ai_copilot(question, facts_json):
    return _ask_gemini(COPILOT_PROMPT + f"\nQUESTION: {question}\nFACTS: {facts_json}").strip()


def ai_copilot(question, facts):
    try:
        return _ai_copilot(question, json.dumps(facts, sort_keys=True)), None
    except Exception as e:
        return None, str(e)
