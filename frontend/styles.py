"""
styles.py
=========
Color constants and the global CSS injected into every Streamlit page.
Change colors here and they update everywhere automatically.
"""

# ─── Color palette ────────────────────────────────────────────────────────────
DEMOCRAT_BLUE  = "#2166ac"
REPUBLICAN_RED = "#d6604d"
NEUTRAL_ORANGE = "#f5a623"   # used for grid-model curves
NEUTRAL_GRAY   = "#aaaaaa"

# ─── Global CSS ───────────────────────────────────────────────────────────────
GLOBAL_CSS = """
<style>
  /* Page padding */
  .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

  /* Headings */
  h1 { color: #1a1a2e; }
  h2 { color: #16213e; border-bottom: 2px solid #e0e0e0; padding-bottom: 6px; }
  h3 { color: #0f3460; }

  /* Info / explainer boxes */
  .explainer {
    background: #eef4fb;
    border-radius: 8px;
    padding: 14px 18px;
    font-size: 0.93rem;
    color: #333;
    margin: 10px 0 18px 0;
    border-left: 3px solid #2166ac;
  }

  /* Metric cards on the Home page */
  .metric-card {
    background: #f8f9fa;
    border-radius: 10px;
    padding: 16px;
    border-left: 4px solid #2166ac;
    margin-bottom: 8px;
  }

  /* Footer */
  .footer {
    color: #999;
    font-size: 0.78rem;
    text-align: center;
    margin-top: 40px;
  }
</style>
"""
