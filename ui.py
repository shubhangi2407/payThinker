"""Shared look: colours, top bar, and small HTML helpers. Palette lives here."""
import streamlit as st

BASE_CSS = """
<style>
.stApp { background: #EEF3F8; }
header[data-testid="stHeader"] { background: transparent; }
h1, h2, h3 { color: #0B2A5B; font-weight: 700; }
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: #FFFFFF; border-radius: 16px !important;
  box-shadow: 0 2px 10px rgba(11, 42, 91, 0.08);
}
.pt-logo { font-size: 28px; font-weight: 800; color: #0050C8; letter-spacing: -0.5px; }
.eyebrow { font-size: 12px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: #0050C8; }
.teal { font-size: 12px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: #1F9D8B; }
.badge { display: inline-block; background: #D9F5EC; color: #0F6B57; font-size: 12px;
         font-weight: 600; padding: 3px 10px; border-radius: 999px; }
.notice { background: #FFF8DC; color: #3D3420; padding: 14px 16px; border-radius: 12px; margin: 8px 0 16px; }
.copilot { background: linear-gradient(135deg, #0B2A5B, #0050C8); color: #FFFFFF;
           padding: 18px 20px; border-radius: 16px; margin-bottom: 16px; }
.copilot .sub { opacity: 0.85; font-size: 14px; }
.chip { display: inline-block; background: #EEF3F8; color: #0B2A5B; font-size: 12px;
        padding: 2px 8px; border-radius: 999px; margin-right: 4px; }
.chip-sector { background: #E4ECFB; color: #0050C8; font-weight: 600; }
.stTabs [data-baseweb="tab-highlight"] { background-color: #0050C8; }
.stTabs [aria-selected="true"] { color: #0050C8 !important; }
button[kind="primary"] { background: #0050C8 !important; border-color: #0050C8 !important; }
</style>
"""

PHONE_CSS = "<style>.block-container { max-width: 440px; padding-top: 1rem; }</style>"


def apply_theme(phone=False):
    st.markdown(BASE_CSS + (PHONE_CSS if phone else ""), unsafe_allow_html=True)


def top_bar(view):
    """Paytm wordmark and the Customer/Merchant toggle, which switches pages."""
    left, mid = st.columns([1, 2], vertical_alignment="center")
    with left:
        st.markdown('<div class="pt-logo">paytm</div>', unsafe_allow_html=True)
    with mid:
        choice = st.segmented_control(
            "View", ["Customer", "Merchant"], default=view,
            key=f"view_{view}", label_visibility="collapsed",
        )
    if choice and choice != view:
        st.switch_page("app.py" if choice == "Merchant" else "pages/1_Customer.py")


def copilot_banner(shop):
    return (
        '<div class="copilot">'
        '<div class="eyebrow" style="color:#BBD3FF">MERCHANT TOOLS</div>'
        '<div style="font-size:22px;font-weight:700;margin-top:4px">Merchant Intelligence Copilot</div>'
        f'<div class="sub">{shop} · Marol, Mumbai · synthetic demo data</div>'
        "</div>"
    )


def sector_chip(sector):
    return f'<span class="chip chip-sector">{sector}</span>'


def notice(text):
    return f'<div class="notice">{text}</div>'


def badge(text):
    return f'<span class="badge">{text}</span>'


@st.dialog("Confirm payment")
def pay_dialog(title, amount, on_pay):
    """Demo checkout. Nothing is charged. on_pay(method) records the order."""
    st.markdown(f"**{title}**")
    st.markdown("<span class='chip'>DEMO · NO REAL PAYMENT</span>", unsafe_allow_html=True)
    st.write(f"Total: **₹{amount:,}**")
    method = st.radio("Pay with", ["UPI", "Paytm Wallet", "Pay later through partner"], key="pay_method")
    if st.button(f"Pay ₹{amount:,}", type="primary", key="pay_confirm"):
        on_pay(method)
        st.rerun()
