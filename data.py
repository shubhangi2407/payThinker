"""Synthetic, seeded demo data. One shop, products from three sectors. Nothing here is real."""
import random

import pandas as pd
import streamlit as st

TODAY_TS = pd.Timestamp("2026-11-29")
SEED = 7
TX_COUNT = 600
FB_COUNT = 80
FEEDBACK_COLUMNS = ["date", "item", "text", "rating"]
RATING_DIMS = ["Quality", "Price", "Availability"]
SHOP = {"name": "Kapoor Stationery & Xerox", "locality": "Marol, Mumbai"}
SECTOR_NAMES = ["Stationery", "Clothing", "Creative"]

# item -> (sector, category, selling price per unit in rupees)
ITEMS = {
    "A4 paper (500-sheet ream)": ("Stationery", "Paper", 260),
    "Ball pens (pack of 10)": ("Stationery", "Pens", 60),
    "Gel pens (pack of 5)": ("Stationery", "Pens", 95),
    "Notebook (200 pages)": ("Stationery", "Notebooks", 55),
    "Geometry box": ("Stationery", "School", 120),
    "Cotton kurta (M/L)": ("Clothing", "Kurtas", 799),
    "Denim jeans": ("Clothing", "Bottoms", 1299),
    "Kids' school shirt": ("Clothing", "Kids", 399),
    "Cotton dupatta": ("Clothing", "Accessories", 349),
    "Handmade greeting card": ("Creative", "Cards", 60),
    "Custom photo mug": ("Creative", "Gifts", 350),
    "Gift wrap roll": ("Creative", "Packaging", 90),
    "Acrylic paint set": ("Creative", "Art supplies", 280),
    "Canvas board (A4)": ("Creative", "Art supplies", 150),
    "Custom name keychain": ("Creative", "Gifts", 120),
}

# (item, supplier, rate per unit, delivery days, minimum order)
SUPPLIERS = [
    ("A4 paper (500-sheet ream)", "Supplier A", 210, 1, 10),
    ("A4 paper (500-sheet ream)", "Supplier B", 198, 2, 10),
    ("Ball pens (pack of 10)", "Supplier A", 42, 1, 20),
    ("Ball pens (pack of 10)", "Supplier C", 46, 1, 20),
    ("Notebook (200 pages)", "Supplier B", 38, 2, 50),
    ("Notebook (200 pages)", "Supplier C", 41, 1, 50),
    ("Gel pens (pack of 5)", "Supplier C", 70, 1, 20),
    ("Gel pens (pack of 5)", "Supplier A", 74, 2, 20),
    ("Cotton kurta (M/L)", "Surat Looms", 520, 3, 20),
    ("Cotton kurta (M/L)", "Gujarat Textiles", 540, 2, 20),
    ("Denim jeans", "Ludhiana Fabrics", 860, 4, 20),
    ("Denim jeans", "Denim Hub", 880, 2, 20),
    ("Kids' school shirt", "Textile Hub", 240, 3, 30),
    ("Kids' school shirt", "Garment Co", 255, 2, 30),
    ("Cotton dupatta", "Surat Looms", 180, 3, 40),
    ("Cotton dupatta", "Textile Hub", 190, 2, 40),
    ("Canvas board (A4)", "Art Hub", 95, 2, 50),
    ("Canvas board (A4)", "Canvas Co", 102, 3, 50),
    ("Gift wrap roll", "PaperCraft", 52, 2, 20),
    ("Gift wrap roll", "GiftWorks", 58, 1, 20),
    ("Acrylic paint set", "ColorPlanet", 190, 3, 10),
    ("Acrylic paint set", "PaintWorld", 205, 2, 10),
    ("Custom photo mug", "MugSource", 140, 4, 20),
    ("Custom photo mug", "MugDepot", 150, 2, 20),
]

# (item, comment, rating out of 5)
FEEDBACK_SAMPLES = [
    ("Ball pens (pack of 10)", "Pens write smoothly, great pack.", 5),
    ("A4 paper (500-sheet ream)", "A4 paper was thin for double-sided printing.", 2),
    ("Notebook (200 pages)", "Notebooks are good and the price is fair.", 4),
    ("Gel pens (pack of 5)", "Gel pens dried out quickly.", 2),
    ("Geometry box", "Geometry box was out of stock, please restock.", 2),
    ("Cotton kurta (M/L)", "Kurta fits well and the fabric is soft.", 5),
    ("Denim jeans", "Jeans in size M ran small.", 2),
    ("Cotton dupatta", "Dupatta colour faded after the first wash.", 2),
    ("Kids' school shirt", "Good price for the school shirts.", 4),
    ("Cotton kurta (M/L)", "Staff suggested the right size, thank you.", 5),
    ("Handmade greeting card", "Card print was sharp and neat.", 5),
    ("Custom photo mug", "The mug arrived with a chip, packing needs work.", 2),
    ("Custom name keychain", "Delivery took four days, that's slow.", 2),
    ("Acrylic paint set", "Lovely colours in the paint set.", 5),
    ("Custom name keychain", "Keychain spelling was correct, thank you.", 5),
    ("Gift wrap roll", "Gift wrap is thin, I'd like a thicker one.", 3),
]

# theme -> keywords used to group comments
THEMES = {
    "Product quality": ["thin", "dried", "faded", "chip"],
    "Print and finish": ["print", "sharp", "neat", "colours"],
    "Fit and size": ["fit", "size", "small", "xl"],
    "Price is good": ["price", "fair", "value"],
    "Stock availability": ["out of stock", "restock", "keep more"],
    "Delivery and packing": ["delivery", "slow", "packing"],
    "Service": ["helped", "staff"],
}

PAYMENT_MERCHANTS = [
    "Kapoor Stationery & Xerox",
    "Metro Paper & Stationery Wholesale",
    "Meera Fabrics & Garments",
    "Andheri Garment Wholesale",
    "Chitra Crafts & Printing",
    "Mumbai Craft Supplies",
]

ANCHORS = [
    {
        "name": "Metro Paper & Stationery Wholesale",
        "distance_km": 2.4,
        "members": 22,
        "stock": [
            ("A4 paper (500-sheet ream)", 198, 200),
            ("Notebook (200 pages)", 38, 400),
            ("Ball pens (pack of 10)", 42, 150),
        ],
    },
    {
        "name": "Andheri Garment Wholesale",
        "distance_km": 3.1,
        "members": 14,
        "stock": [
            ("Kids' school shirt", 280, 300),
            ("Cotton dupatta", 210, 150),
        ],
    },
    {
        "name": "Mumbai Craft Supplies",
        "distance_km": 2.8,
        "members": 16,
        "stock": [
            ("Acrylic paint set", 190, 80),
            ("Canvas board (A4)", 95, 300),
        ],
    },
]
TAGGED_ANCHORS = ["Metro Paper & Stationery Wholesale", "Mumbai Craft Supplies"]

POOL_MEMBERS = [
    ("Sharma Book Depot", "Marol"),
    ("Balaji Stationers", "Andheri East"),
    ("Shreeji Tailors", "Andheri West"),
    ("Vastra Mart", "Versova"),
    ("Colour Corner", "Vile Parle"),
    ("Art Nook", "Juhu"),
]

PITCHES_SEED = [
    ("Sharma Book Depot", "A4 paper (20 reams)", "Geometry box (10)", "open"),
    ("Shreeji Tailors", "Denim jeans (20 pieces)", "Kids' school shirts (30)", "open"),
    ("Colour Corner", "Canvas boards (50)", "Gift wrap rolls (20)", "open"),
    ("Balaji Stationers", "Gel pens (30 packs)", "Notebooks (30)", "open"),
]

REQUESTS_SEED = [
    ("Delivery", "A4 paper (5 reams), Ball pens (2 packs)", "Pending"),
    ("Pickup", "Cotton kurta (2)", "Pending"),
    ("Delivery", "Custom photo mugs (3)", "Pending"),
    ("Pickup", "Notebooks (10)", "Accepted"),
]

NEARBY_SHOPS = [
    ("A4 paper (500-sheet ream)", "Kapoor Stationery & Xerox", 0.2, 260, "In stock", 8),
    ("A4 paper (500-sheet ream)", "Mahavir Xerox Point", 0.8, 255, "In stock", 22),
    ("Gel pens (pack of 5)", "Balaji Stationers", 1.1, 90, "In stock", 15),
    ("Kids' school shirt", "Lotus Boutique", 1.2, 399, "In stock", 12),
    ("Cotton dupatta", "Vastra Mart", 1.9, 349, "Low stock", 35),
    ("Acrylic paint set", "Colour Corner", 1.3, 300, "In stock", 18),
    ("Canvas board (A4)", "Paper Lane", 2.2, 160, "Low stock", 50),
    ("Custom photo mug", "Art Nook", 3.0, 380, "In stock", 27),
]

SEED_METRICS = {"unsold_stock_day_end": 8600, "pool_monthly_purchase": 75000, "months_steady": 8}

ELIGIBILITY = {
    "band": "Band B",
    "range": "₹15,000–25,000",
    "model": "Paytm-supported",
    "basis": "Anchor performance",
    "repayment": "Anchor performance",
}

# Seeded partner lenders for the demo. Not live offers.
LENDERS = [
    {"name": "Lender A", "rate": 12, "tenure": 6, "tag": "Recommended"},
    {"name": "Lender B", "rate": 13.5, "tenure": 6, "tag": ""},
    {"name": "Lender C", "rate": 14, "tenure": 9, "tag": ""},
]

LENDING_MODELS = {
    "Partner-led": "A lending partner funds you directly.",
    "Paytm-supported": "Paytm lends or supports the partner's lending.",
    "Tri-party agreement": "Paytm, your anchor and you agree roles, risk and repayment.",
}


def sector_of(item):
    return ITEMS[item][0]


def nearby_rows():
    """Retail shops nearby, plus the anchors' stock, for Find nearby."""
    rows = list(NEARBY_SHOPS)
    for anchor in ANCHORS:
        for item, price, _qty in anchor["stock"]:
            rows.append((item, anchor["name"], anchor["distance_km"], price, "In stock", 15))
    return rows


@st.cache_data
def make_transactions():
    rng = random.Random(SEED)
    items = list(ITEMS)
    hours = list(range(8, 22))
    weights = [2, 3, 4, 4, 5, 5, 6, 7, 9, 10, 11, 12, 10, 7]  # busier in the evening
    rows = []
    for n in range(TX_COUNT):
        item = rng.choice(items)
        sector, category, price = ITEMS[item]
        rows.append({
            "txn_id": n + 1,
            "date": TODAY_TS - pd.Timedelta(days=rng.randint(0, 29)),
            "hour": rng.choices(hours, weights=weights)[0],
            "item": item,
            "sector": sector,
            "category": category,
            "customer_id": rng.randint(1, 200),
            "customer_type": rng.choice(["Regular", "Regular", "New"]),
            "amount": price * (rng.randint(1, 3) if price < 300 else 1),  # keeps sector mix balanced
        })
    return pd.DataFrame(rows)


@st.cache_data
def make_feedback():
    rng = random.Random(SEED + 1)
    rows = []
    for _ in range(FB_COUNT):
        item, text, rating = rng.choice(FEEDBACK_SAMPLES)
        rows.append({
            "date": TODAY_TS - pd.Timedelta(days=rng.randint(0, 29)),
            "item": item,
            "text": text,
            "rating": rating,
        })
    return pd.DataFrame(rows, columns=FEEDBACK_COLUMNS)


def session_state():
    """Shared session state for the whole app: feedback, ratings, requests, pitches, orders."""
    if "shop_state" not in st.session_state:
        st.session_state.shop_state = {
            "feedback": [],
            "rated": {},  # txn_id -> average rating given
            "requests": [{"type": t, "items": i, "status": s} for t, i, s in REQUESTS_SEED],
            "pitches": [
                {"id": n + 1, "shop": shop, "offer": offer, "wants": wants, "status": status}
                for n, (shop, offer, wants, status) in enumerate(PITCHES_SEED)
            ],
            "orders": [],  # anchor items ordered through the pool (paid in demo)
            "placed": [],  # every demo payment, for the order log
            "joined": False,
            "qty_ver": 0,  # bumped after an order so unit steppers reset
            "loan": {"status": None, "amount": 50000, "tenure": 6, "lender": 0, "model": ELIGIBILITY["model"]},
        }
    return st.session_state.shop_state


def all_feedback(state):
    """Seeded feedback plus anything customers submitted in this session."""
    base = make_feedback()
    extra = pd.DataFrame(state["feedback"], columns=FEEDBACK_COLUMNS)
    return pd.concat([base, extra], ignore_index=True) if len(extra) else base
