# --- PROJECT A.E.G.I.S. (COGNITIVE UX EDITION) ---
# Principles: Explainable AI (XAI), Progressive Disclosure, Universal Design

import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import hashlib
import json
import time

# --- 1. UNIVERSAL DESIGN SYSTEM (The "CSS" Layer) ---
st.set_page_config(page_title="AEGIS: Cognitive Overwatch", layout="wide", page_icon="🛡️")

# We use a "Slate & Signal" theme.
# Dark Navy backgrounds (easier on eyes than pitch black) with high-vis accents.
st.markdown("""
    <style>
    /* Main Container */
    .stApp {
        background-color: #0F172A; /* Slate 900 */
        color: #F8FAFC; /* Slate 50 */
        font-family: 'Inter', system-ui, sans-serif;
    }

    /* The "Insight Card" - Based on Material Design principles */
    .insight-card {
        background-color: #1E293B; /* Slate 800 */
        border-left: 4px solid #3B82F6; /* Blue Accent */
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        transition: transform 0.2s;
    }
    .insight-card:hover {
        transform: translateY(-2px);
    }

    /* Risk Levels (Universal Color + Icon Coding) */
    .risk-high { border-left-color: #EF4444; } /* Red */
    .risk-med { border-left-color: #F59E0B; }  /* Amber */
    .risk-low { border-left-color: #10B981; }  /* Emerald */

    /* Typography */
    h1, h2, h3 { color: #E2E8F0; letter-spacing: -0.5px; }
    .stat-label { font-size: 0.8rem; text-transform: uppercase; color: #94A3B8; letter-spacing: 1px; }
    .stat-value { font-size: 1.8rem; font-weight: 700; color: #F8FAFC; }

    /* Custom Badge */
    .badge {
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 0.75rem;
        font-weight: bold;
        text-transform: uppercase;
    }
    .badge-ai { background-color: #3B82F6; color: white; }

    </style>
    """, unsafe_allow_html=True)


# --- 2. INTELLIGENT LOGIC (The "Forgiving" Brain) ---

def auto_map_columns(df):
    """
    UX Principle: 'Forgiving Interface'.
    Tries to guess columns so the user doesn't have to work.
    """
    cols = df.columns.str.lower()

    # Fuzzy matching for Cost
    cost_candidates = [c for c in cols if any(x in c for x in ['cost', 'amount', 'price', 'total', '$'])]
    cost_col = df.columns[list(cols).index(cost_candidates[0])] if cost_candidates else df.columns[0]

    # Fuzzy matching for Labels
    label_candidates = [c for c in cols if any(x in c for x in ['item', 'desc', 'name', 'project'])]
    label_col = df.columns[list(cols).index(label_candidates[0])] if label_candidates else df.columns[0]

    # Fuzzy matching for Categories
    cat_candidates = [c for c in cols if any(x in c for x in ['dept', 'cat', 'group', 'agency'])]
    cat_col = df.columns[list(cols).index(cat_candidates[0])] if cat_candidates else None

    return cost_col, label_col, cat_col


def explainable_ai_scan(df, cost_col, cat_col=None):
    """
    UX Principle: 'Explainability'.
    Doesn't just flag items; generates a human-readable 'Reason'.
    """
    anomalies = []

    # 1. Global Average Check
    global_avg = df[cost_col].mean()
    global_std = df[cost_col].std()

    # 2. Category Context Check (if category exists)
    if cat_col:
        cat_stats = df.groupby(cat_col)[cost_col].agg(['mean', 'std']).to_dict('index')

    for index, row in df.iterrows():
        val = row[cost_col]
        risk_score = 0
        reasons = []

        # Check A: Massive Global Spike
        if val > (global_avg + (3 * global_std)):
            risk_score += 50
            reasons.append(f"Amount is extreme outlier ({round(val / global_avg, 1)}x global average)")

        # Check B: Contextual Spike (The "Smart" Check)
        if cat_col:
            cat = row[cat_col]
            if cat in cat_stats:
                c_avg = cat_stats[cat]['mean']
                c_std = cat_stats[cat]['std']
                if val > (c_avg + (2 * c_std)) and val > 500:  # Ignore cheap stuff
                    risk_score += 40
                    reasons.append(f"Suspiciously high for '{cat}' department")

        # Check C: Benford's Law (simplified - leading digit check for massive fraud)
        first_digit = int(str(int(val))[0])
        if first_digit == 9 and val > 10000:  # 9 is rare in natural financial data
            risk_score += 10
            reasons.append("Statistical anomaly (Benford's Law Warning)")

        if risk_score > 40:
            anomalies.append({
                "row": row,
                "risk": risk_score,
                "reasons": reasons,
                "confidence": min(risk_score, 99)  # Cap at 99%
            })

    # Sort by risk (Highest first - Principle of Hierarchy)
    return sorted(anomalies, key=lambda x: x['risk'], reverse=True)


# --- 3. THE INTERFACE (Cognitive Layout) ---

# A. THE HEADER (Clear Orientation)
c1, c2 = st.columns([3, 1])
with c1:
    st.title("PROJECT A.E.G.I.S.")
    st.markdown("##### 🛡️ Automated Expenditure & Governance Intelligence System")
with c2:
    st.markdown(" <div style='text-align: right; opacity: 0.7;'>V7.0 // COGNITIVE BUILD</div>", unsafe_allow_html=True)

# B. THE "DROP ZONE" (Minimalist Input)
uploaded_file = st.file_uploader("", type=['xlsx', 'csv'], help="Upload a financial ledger. We accept Excel or CSV.")

if not uploaded_file:
    # Empty State (UX Principle: Don't leave the user staring at nothing)
    st.info("👆 **Awaiting Data Stream.** Please upload a budget file to begin the audit.")
    st.markdown("---")
    st.markdown("**Core Directives:**")
    st.markdown("1. **Ingest** financial artifacts.")
    st.markdown("2. **Analyze** for statistical deviations.")
    st.markdown("3. **Report** actionable intelligence.")

if uploaded_file:
    # --- DATA LOADING ---
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    # --- AUTO-MAPPING & CONFIRMATION ---
    cost_col, label_col, cat_col = auto_map_columns(df)

    # Progressive Disclosure: Hide the "Settings" unless the user needs them
    with st.expander("⚙️ Sensor Calibration (Data Mapping)", expanded=False):
        c1, c2, c3 = st.columns(3)
        cost_col = c1.selectbox("Cost Column", df.columns, index=list(df.columns).index(cost_col))
        label_col = c2.selectbox("Item Name", df.columns, index=list(df.columns).index(label_col))
        cat_col_opts = ["None"] + list(df.columns)
        cat_col = c3.selectbox("Category (Optional)", cat_col_opts,
                               index=0 if not cat_col else cat_col_opts.index(cat_col))
        if cat_col == "None": cat_col = None

    # --- AI EXECUTION ---
    with st.spinner("🤖 Analyzing spending patterns..."):
        results = explainable_ai_scan(df, cost_col, cat_col)
        time.sleep(0.8)  # Artificial delay for "weight" (UX Psychology)

    # --- C. THE DASHBOARD (Hierarchy of Information) ---

    # 1. THE "HEADS UP" DISPLAY (Key Metrics)
    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(f"<div class='stat-label'>Total Spend</div><div class='stat-value'>${df[cost_col].sum():,.0f}</div>",
                unsafe_allow_html=True)
    m2.markdown(f"<div class='stat-label'>Transactions</div><div class='stat-value'>{len(df)}</div>",
                unsafe_allow_html=True)

    risk_color = "#EF4444" if len(results) > 0 else "#10B981"
    m3.markdown(
        f"<div class='stat-label'>Anomalies</div><div class='stat-value' style='color:{risk_color}'>{len(results)}</div>",
        unsafe_allow_html=True)

    avg_risk = np.mean([r['risk'] for r in results]) if results else 0
    m4.markdown(f"<div class='stat-label'>Avg Threat Level</div><div class='stat-value'>{avg_risk:.0f}%</div>",
                unsafe_allow_html=True)
    st.markdown("---")

    # 2. THE VISUALIZER vs. THE INVESTIGATOR (Tabs)
    tab_cards, tab_viz, tab_data = st.tabs(["🧠 INTELLIGENCE FEED", "📊 VISUAL PATTERNS", "💾 RAW DATA"])

    # --- TAB 1: THE INSIGHT CARDS (The "New" UX) ---
    with tab_cards:
        if not results:
            st.success("✅ System Clean. No significant anomalies detected.")
        else:
            st.markdown(f"### 🚨 {len(results)} Priority Flags Detected")
            st.markdown("The system has flagged these transactions based on statistical deviation.")

            for item in results:
                # Determine Color Class
                r_class = "risk-high" if item['risk'] > 80 else "risk-med"

                # Render Card HTML
                st.markdown(f"""
                <div class='insight-card {r_class}'>
                    <div style='display:flex; justify-content:space-between; align-items:center;'>
                        <div>
                            <span class='badge badge-ai'>AI Confidence: {item['confidence']}%</span>
                            <h3 style='margin: 5px 0 0 0;'>{item['row'][label_col]}</h3>
                            <div style='color: #94A3B8; font-size: 0.9rem;'>
                                {item['row'][cat_col] if cat_col else 'General Ledger'}
                            </div>
                        </div>
                        <div style='text-align:right;'>
                            <div class='stat-value'>${item['row'][cost_col]:,.2f}</div>
                        </div>
                    </div>
                    <hr style='border-color: #334155; margin: 15px 0;'>
                    <div style='color: #CBD5E1;'>
                        <strong>⚠️ Why was this flagged?</strong><br>
                        {'<br>'.join([f"• {r}" for r in item['reasons']])}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # --- TAB 2: VISUALIZATION (Context) ---
    with tab_viz:
        st.markdown("### 🔭 Topography of Expenditure")
        # Treemap is best for hierarchical budgets
        path = [cat_col, label_col] if cat_col else [label_col]
        fig = px.treemap(
            df,
            path=path,
            values=cost_col,
            color=cost_col,
            color_continuous_scale='RdBu_r',  # Red is high cost (intuitive)
            title="Budget Heatmap (Size = Cost)"
        )
        fig.update_layout(
            paper_bgcolor="#0F172A",
            plot_bgcolor="#0F172A",
            font_color="#F8FAFC"
        )
        st.plotly_chart(fig, use_container_width=True)

    # --- TAB 3: RAW DATA (Validation) ---
    with tab_data:
        st.dataframe(df, use_container_width=True)
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("⬇️ Download Full Ledger", csv, "aegis_ledger.csv", "text/csv")
