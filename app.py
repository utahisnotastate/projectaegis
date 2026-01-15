# --- PROJECT A.E.G.I.S. (FUSION EDITION) ---
# UX: Cognitive/Universal Design
# CORE: Immutable Blockchain Ledger (SHA-256)

import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import hashlib
import json
import time
from datetime import datetime


# --- 1. THE BLOCKCHAIN ENGINE (The Truth Anchor) ---
# Based on 'Hands-On Blockchain for Python Developers'

class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        # We dump the data to a string to seal it
        block_string = json.dumps(self.data, sort_keys=True, default=str) + str(self.previous_hash)
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, datetime.now(), "GENESIS_BLOCK_AEGIS_V8", "0")

    def add_block(self, data):
        previous_block = self.chain[-1]
        new_block = Block(len(self.chain), datetime.now(), data, previous_block.hash)
        self.chain.append(new_block)
        return new_block

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.previous_hash != previous.hash:
                return False
            if current.hash != current.calculate_hash():
                return False
        return True


# --- 2. UNIVERSAL UX SYSTEM (The Interface) ---
st.set_page_config(page_title="AEGIS: Immutable Audit", layout="wide", page_icon="🛡️")

st.markdown("""
    <style>
    .stApp { background-color: #0F172A; color: #F8FAFC; font-family: 'Inter', sans-serif; }

    /* THE INSIGHT CARD (UX Friendly) */
    .insight-card {
        background-color: #1E293B; border-left: 4px solid #3B82F6;
        border-radius: 8px; padding: 20px; margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .risk-high { border-left-color: #EF4444; }
    .risk-med { border-left-color: #F59E0B; }

    /* THE BLOCK CARD (Blockchain Tech) */
    .block-card {
        background-color: #0F172A; border: 1px solid #334155;
        font-family: 'Courier New', monospace; font-size: 0.85rem;
        padding: 10px; margin-bottom: 10px; border-radius: 4px;
    }
    .hash-text { color: #64748B; word-break: break-all; }
    .valid-chain { color: #10B981; font-weight: bold; }
    .tampered-chain { color: #EF4444; font-weight: bold; }

    h1, h2, h3 { color: #E2E8F0; }
    .stat-label { font-size: 0.8rem; text-transform: uppercase; color: #94A3B8; }
    .stat-value { font-size: 1.8rem; font-weight: 700; color: #F8FAFC; }
    </style>
    """, unsafe_allow_html=True)


# --- 3. HELPER LOGIC ---
@st.cache_resource
def get_blockchain():
    return Blockchain()


def auto_map(df):
    cols = df.columns.str.lower()
    cost_c = [c for c in cols if any(x in c for x in ['cost', 'amount', '$', 'price'])]
    label_c = [c for c in cols if any(x in c for x in ['item', 'desc', 'name'])]

    cost = df.columns[list(cols).index(cost_c[0])] if cost_c else df.columns[0]
    label = df.columns[list(cols).index(label_c[0])] if label_c else df.columns[0]
    return cost, label


# --- 4. MAIN APP ---

# HEADER
c1, c2 = st.columns([3, 1])
with c1:
    st.title("PROJECT A.E.G.I.S.")
    st.markdown("##### 🛡️ Immutable Ledger & Governance System")
with c2:
    # Live Integrity Check
    bc = get_blockchain()
    status = "SECURE" if bc.is_chain_valid() else "COMPROMISED"
    color = "green" if status == "SECURE" else "red"
    st.markdown(
        f"<div style='text-align:right; border:1px solid {color}; padding: 10px; border-radius: 5px; color:{color};'>SYSTEM INTEGRITY: {status}</div>",
        unsafe_allow_html=True)

# UPLOAD
uploaded_file = st.file_uploader("Ingest Artifact (Excel/CSV)", type=['xlsx', 'csv'])

if uploaded_file:
    # LOAD
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    cost_col, label_col = auto_map(df)

    # ---------------------------------------------------------
    # THE "MAGIC": Convert Data to Blockchain IMMEDIATELY
    # ---------------------------------------------------------
    if 'data_hashed' not in st.session_state:
        # We simulate adding the uploaded rows to the blockchain
        with st.spinner("⛓️ Minting Genesis Blocks... Hashing Data..."):
            # Clear old chain for new file
            st.session_state.blockchain = Blockchain()

            # Add every row as a block
            records = df.to_dict('records')
            for record in records:
                st.session_state.blockchain.add_block(record)

            st.session_state.data_hashed = True
            time.sleep(1)  # Dramatic pause for effect

    chain_ref = st.session_state.blockchain

    # ---------------------------------------------------------
    # DASHBOARD
    # ---------------------------------------------------------

    # METRICS
    m1, m2, m3 = st.columns(3)
    m1.markdown(f"<div class='stat-label'>Ledger Volume</div><div class='stat-value'>${df[cost_col].sum():,.0f}</div>",
                unsafe_allow_html=True)
    m2.markdown(f"<div class='stat-label'>Blocks Minted</div><div class='stat-value'>{len(chain_ref.chain)}</div>",
                unsafe_allow_html=True)
    m3.markdown(f"<div class='stat-label'>Chain Height</div><div class='stat-value'>{len(df)} Nodes</div>",
                unsafe_allow_html=True)
    st.markdown("---")

    # TABS
    tab_ai, tab_chain, tab_vis = st.tabs(["🧠 AI INTELLIGENCE", "🔗 THE BLOCKCHAIN", "📊 VISUAL PATTERNS"])

    # TAB 1: AI (The User Friendly Part)
    with tab_ai:
        # Simple Outlier Logic (Z-Score)
        df['z_score'] = (df[cost_col] - df[cost_col].mean()) / df[cost_col].std()
        anomalies = df[df['z_score'] > 3]  # 3 Standard Deviations

        if not anomalies.empty:
            st.error(f"🚨 {len(anomalies)} High-Risk Transactions Detected")
            for i, row in anomalies.iterrows():
                # Find the block associated with this row
                block_hash = chain_ref.chain[i + 1].hash  # +1 because of Genesis block

                st.markdown(f"""
                <div class='insight-card risk-high'>
                    <div style='display:flex; justify-content:space-between;'>
                        <h3>{row[label_col]}</h3>
                        <div class='stat-value'>${row[cost_col]:,.2f}</div>
                    </div>
                    <div style='color:#94A3B8; margin-top:10px;'>
                        <strong>Reason:</strong> Statistical deviation ({row['z_score']:.1f}x Sigma).<br>
                        <strong>Immutable Proof (Hash):</strong> <span style='font-family:monospace; font-size:0.8em;'>{block_hash}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("System Clean. No anomalies.")

    # TAB 2: THE BLOCKCHAIN (The Tech Part)
    with tab_chain:
        st.markdown("### ⛓️ Immutable Chain of Custody")
        st.markdown("Every transaction below is cryptographically sealed. Any change breaks the chain.")

        # Visualize the last 5 blocks
        st.markdown("**Latest Blocks on the Ledger:**")

        # Reverse list to show newest first
        for block in reversed(chain_ref.chain[-10:]):
            st.markdown(f"""
            <div class='block-card'>
                <div style='color:#3B82F6; font-weight:bold;'>BLOCK #{block.index} <span style='color:#64748B; float:right;'>{block.timestamp}</span></div>
                <div style='margin-top:5px;'><strong>Data:</strong> {block.data if block.index > 0 else 'GENESIS'}</div>
                <div style='margin-top:5px;'><strong>Previous Hash:</strong> <span class='hash-text'>{block.previous_hash}</span></div>
                <div><strong>Current Hash:</strong> <span class='hash-text' style='color:#10B981;'>{block.hash}</span></div>
            </div>
            """, unsafe_allow_html=True)
            if block.index > 0:
                st.markdown("<div style='text-align:center; color:#334155;'>⬇️ LINKED VIA SHA-256 ⬇️</div>",
                            unsafe_allow_html=True)

    # TAB 3: VISUALS
    with tab_vis:
        fig = px.bar(
            df.sort_values(cost_col, ascending=False).head(20),
            x=label_col, y=cost_col, color=cost_col,
            template="plotly_dark", title="Top 20 Expenditures",
            color_continuous_scale="Viridis"
        )
        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Waiting for data stream...")
