# Deployment Guide — Get the Dashboard Live for Free

## Recommended: Streamlit Community Cloud

Better than Hugging Face Spaces for this use case — no aggressive storage
caps, wakes up faster from idle, deploys straight from GitHub with zero
config, and is purpose-built for exactly this kind of data dashboard.

### Steps

1. **Push this project to GitHub** (if you haven't already):
   ```bash
   cd air-ops-dashboard
   git init
   git add .
   git commit -m "Air Operations Analytics Dashboard"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/air-ops-dashboard.git
   git push -u origin main
   ```

2. **Go to** [share.streamlit.io](https://share.streamlit.io) and sign in
   with your GitHub account (free, no credit card).

3. Click **New app** →
   - Repository: `YOUR-USERNAME/air-ops-dashboard`
   - Branch: `main`
   - Main file path: `app.py`

4. Click **Deploy**. It installs everything from `requirements.txt`
   automatically and gives you a live URL like:
   `https://your-app-name.streamlit.app`

5. Paste that URL into `README.md` under **Live Dashboard**.

That's it — no server management, no Docker, free forever for public repos.

### Run it locally first (recommended, catches issues before deploying)
```bash
pip install -r requirements.txt
streamlit run app.py
```
Opens at `http://localhost:8501`.

---

## Other free options (if you outgrow Streamlit Cloud)

| Platform | Good for | Free tier notes |
|---|---|---|
| **Render** | Any Python web app, more control | Free web service tier, sleeps after inactivity |
| **Railway** | Full-stack apps | Free trial credit, not indefinitely free |
| **Vercel** | Frontend/static + serverless functions | Great for a React/Next.js version of this dashboard |
| **PythonAnywhere** | Simple Flask/Streamlit hosting | Free tier is limited CPU/traffic |
| **GitHub Pages** | Static HTML only | No Python backend — would need a static export |

Streamlit Community Cloud remains the best fit here because `app.py`
already IS a Streamlit app — no rewrite needed.

---

## Optional: also publish the Power BI version

If you still want a `.pbix` alongside the Streamlit app (some recruiters
specifically look for Power BI):

1. Build it using `powerbi/Build_Guide.md` and `powerbi/DAX_Measures.md`
2. Power BI Desktop → **Publish** → sign in → choose "My workspace"
3. Open in [app.powerbi.com](https://app.powerbi.com) → **File → Embed
   report → Publish to web (public)** for a shareable link
4. Add both links to your README — Streamlit as the primary live demo,
   Power BI as the enterprise-tool proof point

---

## Where the SQL layer runs (optional)

If you want the full SQL-backed version instead of reading the CSV
directly:
- **Azure SQL Database** (free tier) or **Supabase** (Postgres, free tier)
- Run `sql/01_schema.sql` → `sql/02_load_staging.sql` → `sql/03_views.sql`
- Point `app.py` at the database instead of the CSV using `sqlalchemy` or
  `psycopg2` if you want a true production-style data layer
