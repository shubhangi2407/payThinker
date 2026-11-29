# Merchant Intelligence Copilot (prototype)

A Streamlit prototype for the Paytm Build for India hackathon. It uses synthetic data only. No real payment, lending or data sharing happens.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the address Streamlit prints (usually http://localhost:8501).

Optional AI summaries: copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and add your Gemini key. Without a key, the app shows rule-based summaries. Never commit `secrets.toml`.

## Deploy on Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Go to share.streamlit.io, choose the repository, and set the main file to `app.py`.
3. Open Settings → Secrets and add `GEMINI_API_KEY = "your-key"` (optional).
4. Deploy.

## Pages

- Merchant home (`app.py`): Home, Feedback, Suppliers & AI order, Stock loan.
- Merchant pool (`pages/2_Merchant_Pool.py`): anchor stock, order, find nearby, exchange.
- Customer view (`pages/1_Customer.py`): payments, rate your purchase, find nearby, requests.

## Demo disclaimer

All shops, customers, feedback, prices and loan offers are synthetic and seeded. Figures are for demonstration only.
