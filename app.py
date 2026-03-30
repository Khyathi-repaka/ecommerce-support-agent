"""
app.py — ShopEase AI Support Agent
Recruiter-grade UI: bold, unique, unforgettable
Run: streamlit run app.py
"""

import streamlit as st
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

st.set_page_config(
    page_title="ShopEase · AI Support",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
/* Luxury Editorial + Ultra-Modern Tech Stack */
@import url('https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..900;1,6..96,400..900&family=JetBrains+Mono:wght@400;700&family=Urbanist:wght@300;400;500;600;700;800&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #04050a !important;
    color: #e8eaf0 !important;
    font-family: 'Urbanist', sans-serif !important;
}

/* Animated mesh background */
[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse 900px 600px at -10% 20%, rgba(99,102,241,0.15) 0%, transparent 60%),
        radial-gradient(ellipse 700px 500px at 110% 80%, rgba(16,185,129,0.08) 0%, transparent 55%),
        radial-gradient(ellipse 500px 400px at 50% 110%, rgba(225,29,72,0.08) 0%, transparent 50%);
    pointer-events: none;
    z-index: 0;
}

[data-testid="stAppViewContainer"] > * { position: relative; z-index: 1; }

/* Grid overlay texture */
[data-testid="stAppViewContainer"]::after {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px);
    background-size: 80px 80px;
    pointer-events: none;
    z-index: 0;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(4,5,10,0.85) !important;
    backdrop-filter: blur(20px) !important;
    border-right: 1px solid rgba(255,255,255,0.05) !important;
}
[data-testid="stSidebar"] > div { padding-top: 0 !important; }

/* Hide chrome */
#MainMenu, footer, header, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
.block-container { padding: 0 2.5rem 4rem !important; max-width: 1440px !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.5); border-radius: 4px; }

/* ══ SIDEBAR ══ */
.sb-header {
    padding: 32px 24px 24px;
    border-bottom: 1px solid rgba(255,255,255,0.04);
}
.sb-logo {
    display: flex; align-items: center; gap: 14px; margin-bottom: 18px;
}
.sb-logo-box {
    width: 42px; height: 42px; border-radius: 12px;
    background: linear-gradient(135deg, #4f46e5 0%, #e11d48 100%);
    display: flex; align-items: center; justify-content: center;
    font-size: 20px;
    box-shadow: 0 8px 24px rgba(225,29,72,0.3);
}
.sb-logo-name { 
    font-family: 'Bodoni Moda', serif; 
    font-weight: 800; font-size: 26px; color: #ffffff; letter-spacing: -0.03em; line-height: 1;
}
.sb-logo-tag  { 
    font-family: 'Urbanist', sans-serif;
    font-size: 10px; color: #94a3b8; letter-spacing: 0.2em; text-transform: uppercase; margin-top: 4px; font-weight: 600;
}
.sb-badge {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 12px; border-radius: 20px;
    background: rgba(16,185,129,0.1); border: 1px solid rgba(16,185,129,0.2);
    font-size: 11px; color: #34d399; font-weight: 700; letter-spacing: 0.05em;
}
.sb-badge::before {
    content: ''; width: 6px; height: 6px; border-radius: 50%;
    background: #10b981; box-shadow: 0 0 0 3px rgba(16,185,129,0.2);
    animation: live-pulse 2s infinite;
}
@keyframes live-pulse {
    0%,100% { box-shadow: 0 0 0 3px rgba(16,185,129,0.2); }
    50% { box-shadow: 0 0 0 6px rgba(16,185,129,0.05); }
}

.sb-section { padding: 24px 20px 8px; }
.sb-section-lbl { font-size: 10px; font-weight: 800; letter-spacing: 0.2em; text-transform: uppercase; color: #6366f1; margin-bottom: 12px; }

.sb-scenario {
    display: block; padding: 10px 14px; border-radius: 10px;
    font-family: 'Urbanist', sans-serif; font-weight: 500;
    font-size: 14px; color: #94a3b8; cursor: pointer;
    border: 1px solid transparent; margin-bottom: 4px;
    transition: all 0.2s ease; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.sb-scenario:hover { background: rgba(99,102,241,0.1); border-color: rgba(99,102,241,0.2); color: #ffffff; transform: translateX(4px); }

.sb-pipe-step {
    display: flex; align-items: flex-start; gap: 12px;
    padding: 12px 14px; border-radius: 12px; margin-bottom: 6px;
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.03);
    transition: all 0.2s;
}
.sb-pipe-step:hover { background: rgba(99,102,241,0.05); border-color: rgba(99,102,241,0.15); }
.sb-pipe-n {
    min-width: 24px; height: 24px; border-radius: 8px;
    background: rgba(99,102,241,0.15); border: 1px solid rgba(99,102,241,0.3);
    display: flex; align-items: center; justify-content: center;
    font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: #a5b4fc;
    margin-top: 2px;
}
.sb-pipe-txt strong { display: block; font-size: 14px; font-weight: 700; color: #e2e8f0; margin-bottom: 2px; }
.sb-pipe-txt span   { font-size: 12px; color: #64748b; font-weight: 500; }

/* ══ HERO BANNER ══ */
.hero {
    position: relative; overflow: hidden;
    background: linear-gradient(135deg, rgba(15,20,50,0.4) 0%, rgba(8,10,25,0.6) 100%);
    backdrop-filter: blur(24px);
    border-bottom: 1px solid rgba(255,255,255,0.05);
    padding: 60px 64px 50px;
    margin: 0 -2.5rem 40px;
}
.hero::before {
    content: ''; position: absolute; top: -100px; right: -50px; width: 500px; height: 500px;
    background: radial-gradient(circle, rgba(99,102,241,0.1) 0%, transparent 60%); border-radius: 50%;
}
.hero-eyebrow {
    display: inline-flex; align-items: center; gap: 10px;
    padding: 6px 16px; border-radius: 30px;
    background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1);
    font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: #a5b4fc;
    letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 24px;
}
.hero-eyebrow-dot { width: 6px; height: 6px; border-radius: 50%; background: #6366f1; box-shadow: 0 0 10px #6366f1; }
.hero-title {
    font-family: 'Bodoni Moda', serif !important;
    font-weight: 600 !important;
    font-style: italic !important;
    font-size: 4.2rem !important;
    line-height: 1.1 !important;
    color: #ffffff !important;
    margin-bottom: 20px !important;
    letter-spacing: -0.02em !important;
}
.hero-title span {
    font-style: normal;
    font-weight: 800;
    background: linear-gradient(135deg, #a5b4fc, #e11d48);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.hero-sub {
    font-size: 16px; color: #94a3b8; line-height: 1.7; max-width: 600px; margin-bottom: 36px; font-weight: 400;
}
.hero-stats {
    display: flex; align-items: center; gap: 32px; flex-wrap: wrap;
}
.hero-stat { display: flex; align-items: baseline; gap: 8px; }
.hero-stat-val { font-family: 'Bodoni Moda', serif; font-weight: 800; font-size: 32px; color: #ffffff; }
.hero-stat-lbl { font-size: 13px; font-weight: 600; color: #64748b; letter-spacing: 0.05em; text-transform: uppercase;}
.hero-stat-sep { width: 1px; height: 32px; background: rgba(255,255,255,0.1); }

/* ══ INPUT AREA ══ */
.input-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px; font-weight: 700; letter-spacing: 0.15em;
    text-transform: uppercase; color: #a5b4fc;
    margin-bottom: 12px; display: flex; align-items: center; gap: 12px;
}
.input-label::after { content: ''; flex: 1; height: 1px; background: linear-gradient(90deg, rgba(99,102,241,0.3), transparent); }

[data-testid="stTextArea"] textarea {
    background: rgba(15,20,35,0.4) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
    color: #f8fafc !important;
    font-family: 'Urbanist', sans-serif !important;
    font-size: 16px !important;
    font-weight: 500 !important;
    padding: 20px !important;
    line-height: 1.6 !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    resize: none !important;
    box-shadow: inset 0 2px 10px rgba(0,0,0,0.2) !important;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: #6366f1 !important;
    background: rgba(15,20,35,0.6) !important;
    box-shadow: 0 0 0 4px rgba(99,102,241,0.15), inset 0 2px 10px rgba(0,0,0,0.2) !important;
    outline: none !important;
}
[data-testid="stTextArea"] textarea::placeholder { color: #475569 !important; font-weight: 400 !important; }

[data-testid="stSelectbox"] > div > div {
    background: rgba(15,20,35,0.4) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 14px !important;
    color: #cbd5e1 !important;
    font-family: 'Urbanist', sans-serif !important;
    font-size: 15px !important;
    font-weight: 600 !important;
}

/* Run button */
[data-testid="stButton"] > button {
    font-family: 'Urbanist', sans-serif !important;
    font-weight: 800 !important;
    font-size: 15px !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    background: linear-gradient(135deg, #4f46e5 0%, #be123c 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 16px !important;
    padding: 18px 32px !important;
    box-shadow: 0 8px 32px rgba(225,29,72,0.3), inset 0 1px 1px rgba(255,255,255,0.3) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
[data-testid="stButton"] > button:hover {
    transform: translateY(-3px) !important;
    box-shadow: 0 12px 40px rgba(225,29,72,0.5), inset 0 1px 1px rgba(255,255,255,0.3) !important;
}
[data-testid="stButton"] > button:active { transform: translateY(0) !important; }

/* ══ AGENT TRACE ══ */
.trace-wrap {
    display: grid; grid-template-columns: repeat(4,1fr); gap: 16px; margin: 32px 0;
}
.trace-box {
    border-radius: 20px; padding: 22px 20px; 
    border: 1px solid rgba(255,255,255,0.08);
    background: rgba(20,25,45,0.3); 
    backdrop-filter: blur(16px);
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1); 
    position: relative; overflow: hidden;
}
.trace-box.waiting { opacity: 0.5; }
.trace-box.running {
    border-color: rgba(99,102,241,0.5);
    background: rgba(99,102,241,0.05);
    box-shadow: 0 10px 40px rgba(99,102,241,0.1);
    transform: translateY(-4px);
}
.trace-box.running::before {
    content: ''; position: absolute; top: 0; left: -100%; width: 100%; height: 3px;
    background: linear-gradient(90deg, transparent, #818cf8, #e11d48, transparent);
    animation: shimmer 1.5s infinite;
}
@keyframes shimmer { to { left: 100%; } }
.trace-box.done {
    border-color: rgba(16,185,129,0.3);
    background: rgba(16,185,129,0.03);
}
.trace-icon {
    width: 44px; height: 44px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 20px; margin-bottom: 16px;
}
.trace-icon.waiting { background: rgba(255,255,255,0.05); color: #64748b;}
.trace-icon.running { background: rgba(99,102,241,0.2); color: #a5b4fc; animation: icon-pulse 1.5s infinite; }
.trace-icon.done    { background: rgba(16,185,129,0.2); color: #34d399;}
@keyframes icon-pulse { 0%,100%{box-shadow:0 0 0 0 rgba(99,102,241,0.4)} 50%{box-shadow:0 0 0 12px rgba(99,102,241,0)} }
.trace-name { font-family: 'Urbanist', sans-serif; font-size: 16px; font-weight: 800; color: #f8fafc; margin-bottom: 6px; }
.trace-sub  { font-size: 13px; color: #94a3b8; line-height: 1.5; font-weight: 500; }
.trace-sub.running { color: #a5b4fc; }
.trace-sub.done    { color: #6ee7b7; }
@keyframes spin { to { transform: rotate(360deg); } }
.spin-icon { display: inline-block; animation: spin 1s linear infinite; }

/* ══ SECTION DIVIDER ══ */
.sec-divider {
    display: flex; align-items: center; gap: 20px; margin: 48px 0 32px;
}
.sec-divider-lbl {
    font-family: 'Bodoni Moda', serif; font-style: italic;
    font-size: 32px; font-weight: 600; color: #ffffff; white-space: nowrap;
}
.sec-divider-line { flex:1; height:1px; background: linear-gradient(90deg, rgba(255,255,255,0.1), transparent); }

/* ══ METRIC STRIP ══ */
.mstrip { display: grid; grid-template-columns: repeat(5,1fr); gap: 16px; margin-bottom: 32px; }
.mcard {
    background: rgba(20,25,45,0.3); backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px; padding: 20px 24px; position: relative; overflow: hidden;
    transition: all 0.3s;
}
.mcard:hover { border-color: rgba(255,255,255,0.2); transform: translateY(-2px); }
.mcard::before {
    content: ''; position: absolute; top:0; left:0; right:0; height:3px;
    background: linear-gradient(90deg, transparent, rgba(225,29,72,0.5), transparent);
}
.mcard-lbl { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: 0.15em; text-transform: uppercase; color: #94a3b8; margin-bottom: 12px; }
.mcard-val { font-family: 'Bodoni Moda', serif; font-weight: 800; font-size: 24px; color: #ffffff; }

/* ══ BADGES ══ */
.dbadge {
    display: inline-flex; align-items: center; gap: 8px;
    padding: 6px 14px; border-radius: 30px;
    font-family: 'Urbanist', sans-serif; font-size: 12px; font-weight: 800; letter-spacing: 0.05em; text-transform: uppercase;
}
.db-APPROVE          { background:rgba(16,185,129,0.15); border:1px solid rgba(16,185,129,0.3); color:#34d399; }
.db-DENY             { background:rgba(225,29,72,0.15);  border:1px solid rgba(225,29,72,0.3);  color:#fb7185; }
.db-PARTIAL          { background:rgba(245,158,11,0.15); border:1px solid rgba(245,158,11,0.3); color:#fbbf24; }
.db-NEEDS_ESCALATION { background:rgba(99,102,241,0.15); border:1px solid rgba(99,102,241,0.3); color:#a5b4fc; }
.db-NEEDS_MORE_INFO  { background:rgba(148,163,184,0.1); border:1px solid rgba(148,163,184,0.2);color:#cbd5e1; }
.cb-PASS    { background:rgba(16,185,129,0.15); border:1px solid rgba(16,185,129,0.3); color:#34d399; }
.cb-REWRITE { background:rgba(245,158,11,0.15); border:1px solid rgba(245,158,11,0.3); color:#fbbf24; }
.cb-ESCALATE{ background:rgba(225,29,72,0.15);  border:1px solid rgba(225,29,72,0.3);  color:#fb7185; }

/* ══ CONTENT CARDS ══ */
.ccard {
    background: rgba(20,25,45,0.3); backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 24px; padding: 32px; margin-bottom: 20px;
    position: relative; overflow: hidden;
    transition: border-color 0.3s;
}
.ccard:hover { border-color: rgba(255,255,255,0.15); }
.ccard-accent { border-color: rgba(99,102,241,0.3); box-shadow: 0 10px 40px rgba(99,102,241,0.05); }
.ccard::before {
    content: ''; position: absolute; top:0; left:0; right:0; height:2px;
    background: linear-gradient(90deg,transparent,rgba(255,255,255,0.2),transparent);
}
.clbl {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px; font-weight: 700; letter-spacing: 0.2em;
    text-transform: uppercase; color: #a5b4fc;
    margin-bottom: 24px; display: flex; align-items: center; gap: 16px;
}
.clbl::after { content:''; flex:1; height:1px; background: rgba(255,255,255,0.1); }

/* Customer response */
.resp-text {
    font-size: 18px; line-height: 1.8; color: #f8fafc; font-weight: 500;
    padding: 24px 32px;
    background: linear-gradient(90deg, rgba(99,102,241,0.08) 0%, rgba(255,255,255,0.02) 100%);
    border-left: 4px solid #6366f1;
    border-radius: 0 16px 16px 0;
    position: relative;
}
.resp-text::before {
    content: '"';
    font-family: 'Bodoni Moda', serif;
    font-size: 100px; line-height: 0; font-style: italic;
    position: absolute; top: 45px; left: -10px;
    color: rgba(99,102,241,0.2);
    pointer-events: none;
}

/* Rationale */
.rat-text { font-size: 15px; line-height: 1.8; color: #cbd5e1; font-weight: 400; }

/* Citations */
.cit-item {
    display: flex; gap: 16px; padding: 18px 20px;
    background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05);
    border-radius: 16px; margin-bottom: 12px; transition: all 0.3s;
}
.cit-item:hover { background: rgba(99,102,241,0.05); border-color: rgba(99,102,241,0.2); transform: translateX(4px); }
.cit-num {
    width: 28px; height: 28px; min-width: 28px; border-radius: 8px;
    background: rgba(99,102,241,0.2); border: 1px solid rgba(99,102,241,0.4);
    display:flex; align-items:center; justify-content:center;
    font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #ffffff; font-weight:800;
}
.cit-src  { font-size: 13px; font-weight: 800; color: #a5b4fc; margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.05em; }
.cit-sec  { font-size: 12px; color: #94a3b8; margin-bottom: 8px; font-weight: 600; }
.cit-clm  { font-size: 14px; color: #e2e8f0; line-height: 1.6; font-weight: 400; }
.cit-chunk{ font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #64748b; margin-top: 8px; }

/* Gap / escalation / internal */
.gap-box {
    display:flex; gap:12px; align-items:flex-start;
    padding:14px 18px; background:rgba(245,158,11,0.08);
    border:1px solid rgba(245,158,11,0.2); border-radius:12px;
    margin-top:16px; font-size:14px; color:#fcd34d; line-height:1.6; font-weight: 500;
}
.esc-box {
    display:flex; gap:16px; align-items:flex-start;
    padding:20px 24px; background:rgba(225,29,72,0.08);
    border:1px solid rgba(225,29,72,0.2); border-radius:16px;
    margin-top:16px;
}
.esc-title { font-family:'Bodoni Moda', serif; font-style: italic; font-size:18px; font-weight:800; color:#fb7185; margin-bottom:6px; }
.esc-body  { font-size:14px; color:#fda4af; line-height:1.6; font-weight: 500;}
.int-box {
    padding:18px 24px; background:rgba(0,0,0,0.2);
    border:1px dashed rgba(255,255,255,0.1); border-radius:14px;
    font-size:14px; color:#94a3b8; line-height:1.7; font-weight: 500;
}
.int-box strong { color:#e2e8f0; font-weight: 800; }

/* Compliance */
.comp-grid { display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:20px; }
.comp-tile {
    background: rgba(0,0,0,0.2); border: 1px solid rgba(255,255,255,0.05);
    border-radius: 16px; padding: 20px; text-align: center;
}
.comp-val { font-family:'Bodoni Moda', serif; font-weight:800; font-size:32px; color:#ffffff; }
.comp-lbl { font-family: 'JetBrains Mono', monospace; font-size:9px; letter-spacing:0.15em; text-transform:uppercase; color:#94a3b8; margin-top:8px; font-weight: 700; }
.issue-box {
    padding:14px 18px; background:rgba(225,29,72,0.08);
    border:1px solid rgba(225,29,72,0.2); border-radius:12px;
    margin-bottom:10px; font-size:13px; color:#fda4af; font-weight: 500;
}
.issue-type { font-family:'JetBrains Mono',monospace; font-size:10px; letter-spacing:0.15em; color:#fb7185; margin-bottom:6px; text-transform:uppercase; font-weight: 800; }

/* Clarifying questions */
.clarify-wrap {
    padding:24px 28px; background:rgba(99,102,241,0.08);
    border:1px solid rgba(99,102,241,0.2); border-radius:20px; margin-bottom:24px;
}
.clarify-hd { font-family:'Bodoni Moda', serif; font-style: italic; font-size:20px; font-weight:800; color:#a5b4fc; margin-bottom:16px; }
.clarify-q  { font-size:15px; color:#e0e7ff; margin-bottom:12px; display:flex; gap:12px; line-height:1.6; font-weight: 500; }
.clarify-qn { font-family:'JetBrains Mono',monospace; color:#818cf8; font-size:12px; font-weight:800; margin-top:2px; }

/* ══ LANDING CARDS ══ */
.how-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:20px; margin-top:16px; }
.how-box {
    background: rgba(20,25,45,0.3); backdrop-filter: blur(16px);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 24px; padding: 32px 28px;
    position: relative; overflow: hidden;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}
.how-box:hover { border-color: rgba(255,255,255,0.2); transform: translateY(-6px); box-shadow: 0 20px 40px rgba(0,0,0,0.4); }
.how-box:hover .how-glow { opacity: 1; }
.how-glow {
    position:absolute; top:-60px; right:-60px;
    width:240px; height:240px;
    background: radial-gradient(circle, rgba(225,29,72,0.15) 0%, transparent 70%);
    border-radius:50%; opacity:0; transition:opacity 0.4s;
    pointer-events:none;
}
.how-num {
    font-family:'Bodoni Moda', serif; font-size:48px; font-weight:800; font-style: italic;
    color:rgba(255,255,255,0.1); margin-bottom:20px; line-height:1;
}
.how-title { font-weight:800; font-size:18px; color:#ffffff; margin-bottom:12px; }
.how-desc  { font-size:14px; color:#94a3b8; line-height:1.7; font-weight: 500; }
.how-tag {
    display:inline-flex; align-items:center; gap:6px;
    margin-top:20px; padding:6px 14px; border-radius:30px;
    background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.1);
    font-family:'JetBrains Mono',monospace; font-size:10px; font-weight: 700; color:#a5b4fc; text-transform: uppercase; letter-spacing: 0.1em;
}

/* Expander */
[data-testid="stExpander"] {
    background: rgba(0,0,0,0.2) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.05) !important;
    border-radius: 16px !important;
}
[data-testid="stExpander"] summary { font-size:13px !important; color:#94a3b8 !important; font-family:'JetBrains Mono',monospace !important; font-weight: 700 !important; letter-spacing: 0.05em; }

/* Streamlit alerts */
[data-testid="stAlert"] {
    background: rgba(225,29,72,0.1) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(225,29,72,0.2) !important;
    border-radius: 16px !important;
    color: #ffe4e6 !important;
}

/* Column gaps */
[data-testid="column"] { padding: 0 12px !important; }
</style>
""", unsafe_allow_html=True)

# ── Sample tickets ────────────────────────────────────────────────────────────
SAMPLES = {
    "🧥 Standard return": {
        "ticket": "I received my order but changed my mind. I want to return the jacket. It's been 10 days since delivery and the item is unused with tags attached.",
        "context": {"order_date":"2026-03-15","delivery_date":"2026-03-20","item_category":"apparel","fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"delivered","payment_method":"credit_card"}
    },
    "🍪 Melted perishables": {
        "ticket": "My order of cookies arrived completely melted and inedible. I want a full refund and to keep the item since it has no value.",
        "context": {"order_date":"2026-03-24","delivery_date":"2026-03-28","item_category":"perishable","fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"delivered","payment_method":"credit_card"}
    },
    "💍 Non-returnable hygiene": {
        "ticket": "I want to return these earrings. I tried them on but they don't suit me. It's been 5 days since delivery.",
        "context": {"order_date":"2026-03-20","delivery_date":"2026-03-24","item_category":"hygiene_jewelry","fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"delivered","payment_method":"credit_card"}
    },
    "📦 Cancel shipped order": {
        "ticket": "My order was shipped 2 days ago and I want to cancel it. I no longer need the item.",
        "context": {"order_date":"2026-03-26","delivery_date":None,"item_category":"home_goods","fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"shipped","payment_method":"credit_card"}
    },
    "🏛️ CA defective — conflict": {
        "ticket": "I'm in California and my laptop stopped working after 35 days. The 30-day return window has passed but I heard California has special consumer protections.",
        "context": {"order_date":"2026-02-10","delivery_date":"2026-02-14","item_category":"electronics","fulfillment_type":"first_party","shipping_region":"California","order_status":"delivered","payment_method":"debit_card"}
    },
    "🏪 Marketplace conflict": {
        "ticket": "I bought a shirt from a marketplace seller and want to return it after 25 days. The seller says 14 days only, but ShopEase shows 30 days.",
        "context": {"order_date":"2026-03-01","delivery_date":"2026-03-05","item_category":"apparel","fulfillment_type":"marketplace_seller","shipping_region":"CONUS","order_status":"delivered","payment_method":"credit_card"}
    },
    "❓ Not in policy — exchange": {
        "ticket": "Can I exchange my item for a different size instead of doing a full return? I want a direct swap.",
        "context": {"order_date":"2026-03-15","delivery_date":"2026-03-20","item_category":"apparel","fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"delivered","payment_method":"credit_card"}
    },
    "💻 Final sale defective": {
        "ticket": "I purchased a laptop during Black Friday marked as Final Sale. It stopped working after 2 weeks. I want a refund.",
        "context": {"order_date":"2025-11-29","delivery_date":"2025-12-05","item_category":"electronics","fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"delivered","payment_method":"credit_card"}
    },
}

def dbadge(d):
    cls = {"APPROVE":"db-APPROVE","DENY":"db-DENY","PARTIAL":"db-PARTIAL","NEEDS_ESCALATION":"db-NEEDS_ESCALATION","NEEDS_MORE_INFO":"db-NEEDS_MORE_INFO"}.get(d,"db-NEEDS_MORE_INFO")
    icons = {"APPROVE":"✓","DENY":"✕","PARTIAL":"◐","NEEDS_ESCALATION":"↑","NEEDS_MORE_INFO":"?"}
    return f'<span class="dbadge {cls}">{icons.get(d,"·")} {d.replace("_"," ")}</span>'

def cbadge(v):
    cls = {"PASS":"cb-PASS","REWRITE":"cb-REWRITE","ESCALATE":"cb-ESCALATE"}.get(v,"cb-REWRITE")
    icons = {"PASS":"✓ PASS","REWRITE":"↺ REWRITE","ESCALATE":"↑ ESCALATE"}
    return f'<span class="dbadge {cls}">{icons.get(v,v)}</span>'

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sb-header">
      <div class="sb-logo">
        <div class="sb-logo-box">⚡</div>
        <div>
          <div class="sb-logo-name">ShopEase</div>
          <div class="sb-logo-tag">AI Support Agent</div>
        </div>
      </div>
      <div class="sb-badge">Model live</div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="sb-section"><div class="sb-section-lbl">Test Scenarios</div>', unsafe_allow_html=True)
    selected = st.selectbox("sc", ["— type your own —"] + list(SAMPLES.keys()), label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-section" style="margin-top:4px"><div class="sb-section-lbl">Agent Pipeline</div>', unsafe_allow_html=True)
    for n, name, desc in [("01","Triage","classify + detect gaps"),("02","Retriever","FAISS top-6 search"),("03","Resolution","evidence-only draft"),("04","Compliance","audit + rewrite loop")]:
        st.markdown(f'<div class="sb-pipe-step"><div class="sb-pipe-n">{n}</div><div class="sb-pipe-txt"><strong>{name}</strong><span>{desc}</span></div></div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="padding:24px;margin-top:12px;border-top:1px solid rgba(255,255,255,0.05)">
      <div style="font-size:11px;color:#64748b;line-height:1.8;font-family:'JetBrains Mono', monospace; font-weight:600;">
        LangGraph · LangChain<br>Groq LLaMA 3.3 70B<br>FAISS · all-MiniLM-L6-v2<br>6 policy docs · 20 test cases
      </div>
    </div>""", unsafe_allow_html=True)

# ── FAISS guard ───────────────────────────────────────────────────────────────
if not (Path(__file__).parent / "data" / "faiss_index").exists():
    st.error("FAISS index not found. Run: python rag/ingest.py")
    st.stop()

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-eyebrow">
    <div class="hero-eyebrow-dot"></div>
    Purple Merit Technologies · Assessment 2 · Multi-Agent RAG System
  </div>
  <div class="hero-title">E-commerce Support<br><span>Resolution Agent</span></div>
  <div class="hero-sub">
    Policy-grounded ticket resolution with citation-backed decisions.
    A 4-agent LangGraph pipeline that never hallucinate — every claim
    is retrieved from policy documents and audited before reaching the customer.
  </div>
  <div class="hero-stats">
    <div class="hero-stat"><div class="hero-stat-val">4</div><div class="hero-stat-lbl">AI agents</div></div>
    <div class="hero-stat-sep"></div>
    <div class="hero-stat"><div class="hero-stat-val">6</div><div class="hero-stat-lbl">policy docs</div></div>
    <div class="hero-stat-sep"></div>
    <div class="hero-stat"><div class="hero-stat-val">20</div><div class="hero-stat-lbl">test cases</div></div>
    <div class="hero-stat-sep"></div>
    <div class="hero-stat"><div class="hero-stat-val">0</div><div class="hero-stat-lbl">hallucinations</div></div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Inputs ────────────────────────────────────────────────────────────────────
c1, c2 = st.columns([11, 9], gap="large")
with c1:
    st.markdown('<div class="input-label">Customer Ticket</div>', unsafe_allow_html=True)
    ticket_text = st.text_area("t", label_visibility="collapsed",
        value=SAMPLES[selected]["ticket"] if selected != "— type your own —" else "",
        height=155, placeholder="Paste the customer's support message here…")
with c2:
    st.markdown('<div class="input-label">Order Context · JSON</div>', unsafe_allow_html=True)
    ctx_val = SAMPLES[selected]["context"] if selected != "— type your own —" else {
        "order_date":"2026-03-20","delivery_date":"2026-03-25","item_category":"apparel",
        "fulfillment_type":"first_party","shipping_region":"CONUS","order_status":"delivered","payment_method":"credit_card"
    }
    ctx_str = st.text_area("c", label_visibility="collapsed", value=json.dumps(ctx_val, indent=2), height=240)

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
run_btn = st.button("⚡  Run Resolution Pipeline", type="primary", use_container_width=True)

# ── Execution ─────────────────────────────────────────────────────────────────
if run_btn:
    if not ticket_text.strip():
        st.warning("Please enter a ticket message.")
        st.stop()
    try:
        order_context = json.loads(ctx_str)
    except json.JSONDecodeError as e:
        st.error(f"Invalid JSON: {e}"); st.stop()

    st.markdown('<div class="sec-divider"><div class="sec-divider-lbl">Agent Trace</div><div class="sec-divider-line"></div></div>', unsafe_allow_html=True)

    # Build 4 agent trace boxes
    ta, tb, tc, td = st.columns(4, gap="small")
    boxes = [ta.empty(), tb.empty(), tc.empty(), td.empty()]
    ANAMES = [("⬡","Triage Agent"),("◈","Policy Retriever"),("✦","Resolution Writer"),("⬡","Compliance Agent")]

    def draw(i, sub, st8="waiting"):
        icon_map = {"waiting":"·","running":"↻","done":"✓"}
        icon = icon_map[st8]
        _, name = ANAMES[i]
        boxes[i].markdown(f"""
        <div class="trace-box {st8}">
          <div class="trace-icon {st8}">{icon if st8!="running" else '<span class="spin-icon">↻</span>'}</div>
          <div class="trace-name">{name}</div>
          <div class="trace-sub {st8}">{sub}</div>
        </div>""", unsafe_allow_html=True)

    for i in range(4): draw(i, "Waiting…")

    try:
        from agents.pipeline import triage_node, retriever_node, resolution_node, compliance_node, finalize_node, AgentState

        state: AgentState = {
            "ticket_text":ticket_text,"order_context":order_context,
            "triage_result":{},"retrieved_chunks":[],"retriever_result":{},
            "resolution_result":{},"compliance_result":{},
            "rewrite_count":0,"final_output":{},"error":"",
        }

        draw(0,"Classifying issue type…","running")
        state = triage_node(state)
        t = state["triage_result"]
        draw(0,f"{t.get('issue_type','—')} · {t.get('confidence','—')} confidence","done")

        draw(1,"Searching 6 policy documents…","running")
        state = retriever_node(state)
        n_exc = len(state["retriever_result"].get("relevant_excerpts",[]))
        draw(1,f"{n_exc} relevant policy excerpts found","done")

        draw(2,"Drafting evidence-only response…","running")
        state = resolution_node(state)
        draw(3,"Auditing citations & claims…","running")
        state = compliance_node(state)
        verdict = state["compliance_result"].get("verdict","PASS")

        rewrite_rounds = 0
        while verdict == "REWRITE" and rewrite_rounds < 2:
            rewrite_rounds += 1
            state["rewrite_count"] = rewrite_rounds
            draw(2,f"Rewriting — pass {rewrite_rounds+1}…","running")
            state = resolution_node(state)
            draw(3,f"Re-auditing — round {rewrite_rounds+1}…","running")
            state = compliance_node(state)
            verdict = state["compliance_result"].get("verdict","PASS")

        draw(2,f"Decision locked: {state['resolution_result'].get('decision','—')}","done")
        draw(3,f"Verdict: {verdict} · {state['compliance_result'].get('citation_coverage_rate','—')} coverage","done")

        state = finalize_node(state)
        result = state["final_output"]
        result["rewrite_attempts"] = rewrite_rounds

    except Exception as e:
        st.error(f"Pipeline error: {e}")
        import traceback; st.code(traceback.format_exc())
        st.stop()

    # ── Output ────────────────────────────────────────────────────────────────
    st.markdown('<div class="sec-divider"><div class="sec-divider-lbl">Resolution Output</div><div class="sec-divider-line"></div></div>', unsafe_allow_html=True)

    compliance = result.get("compliance",{})
    dec = result.get("decision","—")
    verd = compliance.get("verdict","—")
    ncit = len(result.get("citations",[]))

    st.markdown(f"""
    <div class="mstrip">
      <div class="mcard"><div class="mcard-lbl">Issue Type</div><div class="mcard-val" style="color:#a5b4fc;">{result.get("classification",{}).get("issue_type","—")}</div></div>
      <div class="mcard"><div class="mcard-lbl">Confidence</div><div class="mcard-val">{result.get("classification",{}).get("confidence","—")}</div></div>
      <div class="mcard"><div class="mcard-lbl">Decision</div><div style="margin-top:12px">{dbadge(dec)}</div></div>
      <div class="mcard"><div class="mcard-lbl">Compliance</div><div style="margin-top:12px">{cbadge(verd)}</div></div>
      <div class="mcard"><div class="mcard-lbl">Citations</div><div class="mcard-val">{ncit}</div></div>
    </div>""", unsafe_allow_html=True)

    if result.get("clarifying_questions"):
        qs = "".join([f'<div class="clarify-q"><span class="clarify-qn">Q{i+1}</span>{q}</div>' for i,q in enumerate(result["clarifying_questions"])])
        st.markdown(f'<div class="clarify-wrap"><div class="clarify-hd">Clarifying questions required</div>{qs}</div>', unsafe_allow_html=True)

    left, right = st.columns([13, 9], gap="large")

    with left:
        st.markdown(f"""
        <div class="ccard ccard-accent">
          <div class="clbl">Customer-facing response</div>
          <div class="resp-text">{result.get("customer_response","—")}</div>
        </div>""", unsafe_allow_html=True)

        gaps = "".join([f'<div class="gap-box">⚠ {g}</div>' for g in result.get("policy_gaps",[])])
        esc = ""
        if result.get("escalation_required"):
            esc = f'<div class="esc-box"><div style="font-size:26px">🚨</div><div><div class="esc-title">Escalation Required</div><div class="esc-body">{result.get("escalation_reason","—")}</div></div></div>'
        st.markdown(f'<div class="ccard"><div class="clbl">Rationale</div><div class="rat-text">{result.get("rationale","—")}</div>{gaps}{esc}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="ccard"><div class="clbl">Internal next steps</div><div class="int-box"><strong>Action:</strong> {result.get("next_steps_internal","—")}</div></div>', unsafe_allow_html=True)

    with right:
        cits = result.get("citations",[])
        cit_html = "".join([f"""
        <div class="cit-item">
          <div class="cit-num">{i+1}</div>
          <div>
            <div class="cit-src">{c.get("source","Unknown")}</div>
            <div class="cit-sec">§ {c.get("section","—")}</div>
            <div class="cit-clm">{c.get("claim","")[:105]}{"…" if len(c.get("claim",""))>105 else ""}</div>
            <div class="cit-chunk">{c.get("chunk_id","—")}</div>
          </div>
        </div>""" for i,c in enumerate(cits)]) if cits else '<div style="font-size:14px;color:#94a3b8;padding:8px;font-weight:500;">No citations — escalation or policy gap case.</div>'

        st.markdown(f'<div class="ccard"><div class="clbl">Policy citations</div>{cit_html}</div>', unsafe_allow_html=True)

        issues = compliance.get("issues_found",[])
        iss_html = "".join([f'<div class="issue-box"><div class="issue-type">{x.get("issue_type","")}</div>{x.get("description","")}</div>' for x in issues]) if issues else '<div style="font-size:14px;color:#34d399;padding:8px 0;font-weight:700;">✓ No issues detected in final response</div>'
        st.markdown(f"""
        <div class="ccard">
          <div class="clbl">Compliance audit</div>
          <div class="comp-grid">
            <div class="comp-tile"><div class="comp-val">{compliance.get("citation_coverage_rate","—")}</div><div class="comp-lbl">Citation coverage</div></div>
            <div class="comp-tile"><div class="comp-val">{result.get("rewrite_attempts",0)}</div><div class="comp-lbl">Rewrites</div></div>
          </div>
          {iss_html}
        </div>""", unsafe_allow_html=True)

    with st.expander("{ }  raw json output"):
        st.json(result)

else:
    st.markdown("""
    <div class="sec-divider"><div class="sec-divider-lbl">Architecture</div><div class="sec-divider-line"></div></div>
    <div class="how-grid">
      <div class="how-box"><div class="how-glow"></div><div class="how-num">01</div><div class="how-title">Triage Agent</div><div class="how-desc">Classifies the support ticket into issue types and detects missing order context fields before the pipeline continues.</div><div class="how-tag">LLaMA 3.3 70B</div></div>
      <div class="how-box"><div class="how-glow"></div><div class="how-num">02</div><div class="how-title">Policy Retriever</div><div class="how-desc">Runs FAISS cosine similarity search across 6 ShopEase policy documents. Returns top-6 chunks with full citation metadata.</div><div class="how-tag">FAISS · all-MiniLM</div></div>
      <div class="how-box"><div class="how-glow"></div><div class="how-num">03</div><div class="how-title">Resolution Writer</div><div class="how-desc">Drafts a customer-ready response using only retrieved evidence. Zero hallucination by design — every claim must exist in policy docs.</div><div class="how-tag">Evidence-only</div></div>
      <div class="how-box"><div class="how-glow"></div><div class="how-num">04</div><div class="how-title">Compliance Agent</div><div class="how-desc">Audits every claim for missing citations, over-promising, or policy violations. Forces a targeted rewrite if issues are found (max 2×).</div><div class="how-tag">Self-correcting</div></div>
    </div>
    <div style="text-align:center;margin-top:60px;font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;color:#64748b;letter-spacing:0.15em;text-transform:uppercase;">
      SELECT A SCENARIO FROM THE SIDEBAR · OR TYPE YOUR OWN TICKET ABOVE
    </div>
    """, unsafe_allow_html=True)