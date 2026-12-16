import hmac, hashlib, time
import json, os, glob, datetime, re, base64, random, math, calendar as pycal, urllib.request, urllib.error, urllib.parse
import pandas as pd
import warnings; warnings.filterwarnings('ignore', message=r"The default engine for reading")   # peringatan pandas (ribuan baris per hari) memenuhi log sehingga error asli sulit terlihat
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title='Dashboard Dealer', page_icon='🐺', layout='wide')
_T0 = time.perf_counter(); _TICKS = []
def _tick(label_):
    """Catat waktu tahap pemuatan (ditampilkan untuk admin di sidebar → 'Waktu muat')."""
    _TICKS.append((label_, time.perf_counter() - _T0))
st.markdown("""<style>
[data-testid="stSidebar"] { background-color: #3B4EFF !important; background-image: linear-gradient(180deg, #4318FF 0%, #3B6BFF 100%) !important; border-right: 2px solid #3B18FF !important; min-width: 245px !important; max-width: 265px !important; }
[data-testid="stSidebar"] > div:first-child { padding: 1.2rem 1.1rem 0 1.1rem !important; }
[data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]):not(.material-icons) { color: #FFFFFF !important; }
[data-testid="stSidebar"] hr { margin: 12px 0px !important; border: none !important; border-top: 1px solid rgba(255,255,255,0.35) !important; }
[data-testid="stSidebar"] h3 { font-size: 16.5px !important; font-weight: 800 !important; margin: 2px 0 6px 0 !important; padding-bottom: 0px !important; letter-spacing: 0.3px; }
[data-testid="stSidebar"] div[role="radiogroup"] { gap: 4px !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label { padding: 6px 6px !important; margin: 0px !important; border: none !important; font-size: 16px !important; font-weight: 800 !important; min-height: 38px !important; align-items: center !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label p { font-size: 16px !important; font-weight: 800 !important; margin: 0px !important; line-height: 1.25 !important; letter-spacing: .2px; }
[data-testid="stSidebar"] div[role="radiogroup"] label:hover { background-color: rgba(255,255,255,0.14) !important; border-radius: 5px !important; }
[data-testid="stSidebar"] div[data-testid="stDateInput"] label p { font-size: 12.5px !important; font-weight: 700 !important; margin-bottom: 4px !important; color: #FFFFFF !important; }
[data-testid="stSidebar"] div[data-baseweb="input"] { background-color: #FFFFFF !important; border: 1.5px solid #4318FF !important; border-radius: 7px !important; min-height: 36px !important; }
[data-testid="stSidebar"] div[data-baseweb="input"] input { color: #1E3A8A !important; -webkit-text-fill-color: #1E3A8A !important; font-weight: 800 !important; font-size: 13.5px !important; background-color: #FFFFFF !important; padding: 6px 10px !important; }
[data-testid="stSidebar"] div[data-baseweb="calendar"] * { color: #1E3A8A !important; }
[data-testid="stSidebar"] div[data-baseweb="textarea"], [data-testid="stSidebar"] div[data-baseweb="textarea"] textarea { background-color: #FFFFFF !important; color: #1E3A8A !important; -webkit-text-fill-color: #1E3A8A !important; font-weight: 700 !important; font-size: 12.5px !important; }
.azura-logo-box { display: flex; flex-direction: column; align-items: flex-start; justify-content: center; margin: -8px 0 10px 0; padding-bottom: 12px; border-bottom: 1px solid rgba(255,255,255,0.35); }
.azura-logo-img { max-width: 195px; max-height: 90px; width: auto; height: auto; object-fit: contain; border-radius: 6px; box-shadow: 0 2px 8px rgba(0,0,0,0.35); background-color: transparent; }
.azura-fallback-badge { width: 72px; height: 72px; border-radius: 12px; background: radial-gradient(circle, #0051FF 0%, #FFFFFF 85%); border: 2px solid #94A3B8; box-shadow: 0 0 10px rgba(0,0,0,0.45); display: flex; flex-direction: column; align-items: center; justify-content: center; }
.target-ideal-caption { font-size: 12.5px !important; font-weight: 700 !important; color: #FFFFFF !important; margin-top: 6px; padding-bottom: 10px; border-bottom: 1px solid rgba(255,255,255,0.35); }
.main-title { font-size: 44px !important; font-weight: 800 !important; color: #4318FF !important; margin-bottom: 2px; line-height: 1.1; }
.sub-title { font-size: 15px; font-weight: 600; color: #3B5BC8 !important; margin-bottom: 15px; }
.section-title { font-size: 22px !important; font-weight: 700 !important; color: #4318FF !important; margin: 10px 0 12px 0; }
/* PEMAMPATAN OTOMATIS: jarak antar tabel / grafik / judul di area utama dirapatkan */
[data-testid="stMain"] [data-testid="stVerticalBlock"], section.main [data-testid="stVerticalBlock"] { gap: 0.5rem !important; }
[data-testid="stMain"] iframe { display: block; margin: 0 !important; }
.compact-table-wrap, .ultra-compact-wrap { margin-bottom: 2px !important; }
.cap-title-banner { background: linear-gradient(90deg, #4318FF 0%, #3B6BFF 100%); color: #FFFFFF !important; font-family: 'Source Sans Pro', sans-serif; font-size: 15px; font-weight: 800; padding: 9px 14px; border-bottom: 2px solid #3B18FF; letter-spacing: 0.4px; text-align: left; }
.compact-table-wrap { width: 100%; overflow-x: auto; margin-bottom: 4px; border-radius: 8px; border: 1px solid #8FA8F0; background-color: #FFFFFF; }
table.compact-tbl { width: 100%; border-collapse: collapse; font-family: 'Source Sans Pro', sans-serif; font-size: 13px; background-color: #FFFFFF; }
table.compact-tbl th { background-color: #EAF0FF; color: #1E3A8A; font-weight: 700; padding: 7px 6px; border-bottom: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; text-align: right; white-space: nowrap; }
table.compact-tbl th:first-child, table.compact-tbl td:first-child { text-align: left; padding-left: 10px; }
table.compact-tbl td { padding: 6px 6px; border-bottom: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; text-align: right; white-space: nowrap; font-weight: 600; }
table.compact-tbl tr:hover td, table.ultra-compact-tbl tr:hover td { background-color: rgba(67,24,255,0.07); }
.ultra-compact-wrap { width: 100%; overflow-x: hidden; margin-bottom: 4px; border-radius: 8px; border: 1px solid #8FA8F0; background-color: #FFFFFF; }
table.ultra-compact-tbl { width: 100%; table-layout: fixed; border-collapse: collapse; font-family: 'Source Sans Pro', sans-serif; font-size: 13.5px; background-color: #FFFFFF; }
table.ultra-compact-tbl th { background-color: #EAF0FF; color: #1E3A8A; font-weight: 800; padding: 6px 3px; border-bottom: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; text-align: center; white-space: normal; line-height: 1.15; font-size: 11.5px; word-break: break-word; }
table.ultra-compact-tbl th:first-child, table.ultra-compact-tbl td:first-child { width: 17.5%; text-align: left; padding-left: 8px; font-size: 12px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
table.ultra-compact-tbl td { padding: 5px 5px; border-bottom: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; text-align: right; white-space: nowrap; font-weight: 700; font-size: 13.5px; overflow: hidden; }
table.narrative-tbl { width: 100%; border-collapse: collapse; font-family: 'Source Sans Pro', sans-serif; font-size: 13.5px; background-color: #FFFFFF; }
table.narrative-tbl th { background-color: #4318FF; color: #FFFFFF; font-weight: 700; padding: 10px 14px; border: 1px solid #8FA8F0; text-align: left; font-size: 13.5px; }
table.narrative-tbl td { padding: 10px 14px; border: 1px solid #8FA8F0; text-align: left; vertical-align: top; color: #1E3A8A; line-height: 1.55; font-weight: 400; white-space: normal; }
table.narrative-tbl td.item-col { width: 15%; color: #1E3A8A; text-align: left; background-color: #EAF0FF; white-space: nowrap; font-weight: 600; }
table.narrative-tbl td.cond-col { width: 42.5%; background-color: #FFFFFF; }
table.narrative-tbl td.plan-col { width: 42.5%; background-color: #EAF0FF; }
p.nar-p { margin: 0 0 6px 0; padding: 0; color: #1E3A8A; font-weight: 400; line-height: 1.55; text-align: left; }
p.nar-p:last-of-type { margin-bottom: 4px; }
.focus-alert-box { margin-top: 14px; padding: 11px 16px; background: linear-gradient(90deg, rgba(255,0,127,0.14) 0%, #1E3A8A 100%); border-left: 4px solid #E0115F; border-top: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; border-bottom: 1px solid #8FA8F0; border-radius: 6px; font-size: 13.5px; line-height: 1.65; color: #1E3A8A; }
.unmapped-sales-box { margin: 4px 0 12px 0; padding: 10px 14px; background: linear-gradient(90deg, rgba(255,234,0,0.12) 0%, #1E3A8A 100%); border-left: 4px solid #D68A00; border-top: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; border-bottom: 1px solid #8FA8F0; border-radius: 6px; font-size: 13px; line-height: 1.6; color: #1E3A8A; }
.unmapped-badge { display: inline-block; background-color: #EAF0FF; color: #D68A00; border: 1px solid #8FA8F0; border-radius: 4px; padding: 2px 8px; margin: 2px 4px 2px 0; font-size: 12px; font-weight: 700; }
</style>""", unsafe_allow_html=True)
st.markdown("""<style>
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) { background-color: rgba(255,255,255,0.24) !important; border-radius: 6px !important; box-shadow: inset 3px 0 0 #FFFFFF !important; padding-left: 9px !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stSidebarContent"], [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stSidebarHeader"], [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { background: transparent !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="input"], [data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="base-input"], [data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="select"] > div, [data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="textarea"] { background-color: #FFFFFF !important; border-color: #FFFFFF !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="input"] *, [data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="select"] *, [data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="textarea"] *, [data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="calendar"] * { color: #1E3A8A !important; -webkit-text-fill-color: #1E3A8A !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="input"] svg, [data-testid="stSidebar"][data-testid="stSidebar"] div[data-baseweb="select"] svg { fill: #1E3A8A !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] .stButton button, [data-testid="stSidebar"][data-testid="stSidebar"] .stButton button *, [data-testid="stSidebar"][data-testid="stSidebar"] .stDownloadButton button, [data-testid="stSidebar"][data-testid="stSidebar"] .stDownloadButton button * { color: #4318FF !important; -webkit-text-fill-color: #4318FF !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] .stButton button, [data-testid="stSidebar"][data-testid="stSidebar"] .stDownloadButton button { background-color: #FFFFFF !important; border: 1.5px solid #FFFFFF !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] div[data-testid="stAlert"] *, [data-testid="stSidebar"][data-testid="stSidebar"] div[data-testid="stAlertContainer"] * { color: #1E3A8A !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details * { color: #1E3A8A !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details { background-color: #FFFFFF !important; }
div[data-testid="stTabs"] button[data-baseweb="tab"], .stTabs button[data-baseweb="tab"] { padding: 10px 16px !important; }
div[data-testid="stTabs"] button[data-baseweb="tab"] p, .stTabs button[data-baseweb="tab"] p { font-size: 15px !important; font-weight: 700 !important; }
div[data-testid="stTabs"] button[aria-selected="true"] p, .stTabs button[aria-selected="true"] p { color: #4318FF !important; }
div[data-testid="stTabs"] [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-highlight"] { background-color: #4318FF !important; height: 3px !important; }
@media (max-width: 768px) { .main-title { font-size: 28px !important; } .section-title { font-size: 18px !important; } .block-container { padding: 1rem 0.8rem 3rem 0.8rem !important; } }
</style>""", unsafe_allow_html=True)

st.markdown("""<style>
:root { color-scheme: light !important; }
html, body, .stApp, [data-testid="stApp"], [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stMainBlockContainer"], section.main, .main, [data-testid="stBottom"], [data-testid="stBottomBlockContainer"], [data-testid="stHeader"], [data-testid="stToolbar"] { background-color: #FFFFFF !important; color: #1E3A8A !important; }
[data-testid="stHeader"] { border-bottom: 1px solid #8FA8F0 !important; }
/* indikator proses (Running...) berwarna biru */
[data-testid="stStatusWidget"], [data-testid="stStatusWidget"] *, [data-testid="stStatusWidget"] label { color: #2563EB !important; font-weight: 700 !important; }
[data-testid="stStatusWidget"] svg, [data-testid="stStatusWidget"] img { filter: invert(27%) sepia(96%) saturate(2500%) hue-rotate(215deg) brightness(95%) !important; }
[data-testid="stStatusWidget"] svg circle, [data-testid="stStatusWidget"] svg path { stroke: #2563EB !important; }
[data-testid="stDecoration"] { background-image: linear-gradient(90deg, #2563EB, #4318FF) !important; }
h1, h2, h3, h4, h5, h6, label, label p, [data-testid="stWidgetLabel"] *, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] *, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] *,
[data-testid="stMarkdownContainer"] p:not([style]), [data-testid="stMarkdownContainer"] li:not([style]), [data-testid="stMarkdownContainer"] strong, [data-testid="stExpander"] summary *, [data-testid="stFileUploader"] *, [data-testid="stRadio"] *, [data-testid="stCheckbox"] *, [data-testid="stToggle"] * { color: #1E3A8A !important; }
a, a:visited { color: #4318FF !important; }
html body .mk-red, html body [data-testid="stMarkdownContainer"] .mk-red { color: #D32F2F !important; -webkit-text-fill-color: #D32F2F !important; font-weight: 800 !important; }
hr, [data-testid="stDivider"] hr { border-color: #8FA8F0 !important; background-color: #8FA8F0 !important; }
[data-testid="stDivider"] { margin: 0 !important; padding: 0 !important; }
[data-testid="stDivider"] hr, hr:not([style]) { margin: 4px 0 !important; }
div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="select"] > div, div[data-baseweb="textarea"], textarea, input, [data-testid="stNumberInput"] button { background-color: #FFFFFF !important; color: #1E3A8A !important; -webkit-text-fill-color: #1E3A8A !important; border-color: #8FA8F0 !important; }
div[data-baseweb="select"] svg, div[data-baseweb="input"] svg, [data-testid="stNumberInput"] svg { fill: #1E3A8A !important; color: #1E3A8A !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"], ul[role="listbox"], li[role="option"], [data-baseweb="calendar"] { background-color: #FFFFFF !important; color: #1E3A8A !important; border-color: #8FA8F0 !important; }
li[role="option"] *, [data-baseweb="menu"] * { color: #1E3A8A !important; }
li[role="option"]:hover, li[aria-selected="true"] { background-color: #EAF0FF !important; }
[data-baseweb="tag"] { background-color: #EAF0FF !important; } [data-baseweb="tag"] * { color: #1E3A8A !important; }
.stButton > button, .stDownloadButton > button, [data-testid="stBaseButton-secondary"], [data-testid="stFormSubmitButton"] > button { background-color: #FFFFFF !important; color: #4318FF !important; border: 1.5px solid #4318FF !important; }
.stButton > button *, .stDownloadButton > button *, [data-testid="stBaseButton-secondary"] * { color: #4318FF !important; }
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stBaseButton-secondary"]:hover { background-color: #EAF0FF !important; }
[data-testid="stBaseButton-primary"], .stButton > button[kind="primary"] { background-color: #4318FF !important; border: 1.5px solid #4318FF !important; }
[data-testid="stBaseButton-primary"] *, .stButton > button[kind="primary"] * { color: #FFFFFF !important; }
[data-testid="stAlert"], [data-testid="stAlertContainer"] { background-color: #EAF0FF !important; border: 1px solid #8FA8F0 !important; border-radius: 10px !important; }
[data-testid="stAlert"] *, [data-testid="stAlertContainer"] * { color: #1E3A8A !important; }
[data-testid="stToast"], [data-testid="stNotification"] { background-color: #FFFFFF !important; border: 1.5px solid #4318FF !important; box-shadow: 0 6px 20px rgba(67,24,255,0.20) !important; } [data-testid="stToast"] *, [data-testid="stNotification"] * { color: #1E3A8A !important; }
[data-testid="stExpander"], [data-testid="stExpander"] details { background-color: #FFFFFF !important; border: 1px solid #8FA8F0 !important; border-radius: 10px !important; }
[data-testid="stExpander"] summary:hover { background-color: #EAF0FF !important; }
[data-testid="stFileUploaderDropzone"] { background-color: #EAF0FF !important; border: 1.5px dashed #4318FF !important; }
div[data-baseweb="tab-border"] { background-color: #8FA8F0 !important; }
button[data-baseweb="tab"] p { color: #3B5BC8 !important; } button[data-baseweb="tab"][aria-selected="true"] p { color: #4318FF !important; }
pre, code, [data-testid="stCodeBlock"] { background-color: #EAF0FF !important; color: #1E3A8A !important; }
[data-testid="stProgress"] > div > div { background-color: #EAF0FF !important; } [data-testid="stProgress"] > div > div > div { background-color: #4318FF !important; }
[data-testid="stTooltipContent"], [role="tooltip"] { background-color: #FFFFFF !important; color: #1E3A8A !important; border: 1px solid #8FA8F0 !important; }
[data-testid="stDataFrame"], [data-testid="stDataEditor"], [data-testid="stDataFrameGlideDataEditor"] { border: 1px solid #8FA8F0 !important; border-radius: 8px !important; --gdg-bg-cell: #FFFFFF; --gdg-bg-cell-medium: #F4F7FF; --gdg-bg-header: #EAF0FF; --gdg-bg-header-has-focus: #DCE6FF; --gdg-bg-header-hovered: #DCE6FF; --gdg-text-dark: #1E3A8A; --gdg-text-medium: #3B5BC8; --gdg-text-light: #3B5BC8; --gdg-text-header: #1E3A8A; --gdg-border-color: #8FA8F0; --gdg-horizontal-border-color: #8FA8F0; --gdg-accent-color: #4318FF; --gdg-accent-light: rgba(67,24,255,0.12); --gdg-bg-bubble: #EAF0FF; }
</style>""", unsafe_allow_html=True)

st.markdown("""<style>
.stButton > button[data-testid="stBaseButton-primary"], .stButton > button[kind="primary"], .stDownloadButton > button[data-testid="stBaseButton-primary"] { background-color: #2563EB !important; border: 1.5px solid #2563EB !important; color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; }
.stButton > button[data-testid="stBaseButton-primary"] *, .stButton > button[kind="primary"] *, .stDownloadButton > button[data-testid="stBaseButton-primary"] * { color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; fill: #FFFFFF !important; }
.stButton > button[data-testid="stBaseButton-primary"]:hover, .stButton > button[kind="primary"]:hover, .stDownloadButton > button[data-testid="stBaseButton-primary"]:hover { background-color: #1D4ED8 !important; border-color: #1D4ED8 !important; }
</style>""", unsafe_allow_html=True)

st.markdown("""<style>
[data-testid="stSidebar"] > div:first-child { padding: 0.7rem 1.0rem 0 1.0rem !important; }
[data-testid="stSidebar"] [data-testid="stSidebarContent"] [data-testid="stVerticalBlock"] { gap: 0.4rem !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { margin: 0 !important; }
[data-testid="stSidebar"] [data-testid="stElementContainer"] { margin: 0 !important; }
[data-testid="stSidebar"] .sb-h { display: block; font-size: 14.5px; font-weight: 800; line-height: 1.4; margin: 8px 0 4px 0; letter-spacing: .3px; }
[data-testid="stSidebar"] .sb-cloud { display: block; font-size: 10.5px; font-weight: 600; line-height: 1.3; margin: 6px 0 2px 0; opacity: .85; white-space: nowrap; }
[data-testid="stSidebar"] hr { margin: 8px 0 !important; }
[data-testid="stSidebar"] .stButton button p { white-space: nowrap !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-btn_arsip_"] button { min-height: 36px !important; padding: 2px 4px !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-btn_arsip_"] button p { font-size: 12.5px !important; font-weight: 800 !important; }
[data-testid="stSidebar"] .azura-logo-box { margin: 0 !important; padding: 5px 10px !important; }
[data-testid="stSidebar"] .azura-logo-img { max-height: 44px !important; width: auto !important; max-width: 100% !important; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { font-size: 11px !important; margin: 0 !important; line-height: 1.2 !important; }
[data-testid="stSidebar"] div[role="radiogroup"] { gap: 2px !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label { padding: 4px 6px !important; min-height: 32px !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label p { font-size: 14.5px !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_"] button { min-height: 42px !important; border-radius: 10px !important; padding: 4px 8px !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_"] button p { font-size: 14.5px !important; font-weight: 800 !important; white-space: nowrap !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_off_"] button { background-color: rgba(255,255,255,0.16) !important; border: 1.5px solid rgba(255,255,255,0.55) !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_off_"] button, [data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_off_"] button * { color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_on_"] button { background-color: #FFFFFF !important; border: 2px solid #FFFFFF !important; box-shadow: 0 2px 8px rgba(0,0,0,0.25) !important; }
[data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_on_"] button, [data-testid="stSidebar"][data-testid="stSidebar"] [class*="st-key-nav_on_"] button * { color: #1E1B8F !important; -webkit-text-fill-color: #1E1B8F !important; }
</style>""", unsafe_allow_html=True)

st.markdown("""<style>
html body .st-key-btn_go_create_ppt button, html body .st-key-btn_create_ppt button { background-color: #2563EB !important; background-image: none !important; border: 1.5px solid #2563EB !important; color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; }
html body .st-key-btn_go_create_ppt button *, html body .st-key-btn_create_ppt button * { color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; fill: #FFFFFF !important; }
html body .st-key-btn_go_create_ppt button:hover, html body .st-key-btn_create_ppt button:hover { background-color: #1D4ED8 !important; border-color: #1D4ED8 !important; }
</style>""", unsafe_allow_html=True)

# ====================================================================================================
# ===================== UI v2 — grafik interaktif, kartu progres, insight, leaderboard ==============
# (tanpa dependensi baru: grafik dibuat sebagai HTML/SVG ringan & dirender lewat components.html)
# ====================================================================================================
import html as _html

BSG_GRN, BSG_YEL, BSG_RED, BSG_CYN = '#12A150', '#F97316', '#DC2626', '#2563EB'   # hijau, orange, merah, biru
_bsg_fragment = getattr(st, 'fragment', None) or getattr(st, 'experimental_fragment', None) or (lambda f: f)

def _esc(x): return _html.escape(str(x), quote=True)

def bsg_num(x, default=0.0):
    try:
        if x is None: return default
        if isinstance(x, str):
            s = x.replace('%', '').replace(',', '').strip()
            return float(s) if s not in ('', 'nan', 'NaN', 'None') else default
        v = float(x)
        return default if v != v else v
    except Exception: return default

def bsg_stat_color(v, good, warn): return BSG_GRN if v >= good else (BSG_YEL if v >= warn else BSG_RED)


def bsg_safe(fn, *a, label='Visual', **kw):
    try: return fn(*a, **kw)
    except Exception as e:
        try: st.caption(f'⚠️ {label} tidak dapat ditampilkan ({type(e).__name__}: {str(e)[:90]}).')
        except Exception: pass
        return None

def bsg_toast(msg, icon='✅'):
    try: st.toast(msg, icon=icon)
    except Exception: pass

def bsg_toast_once(key, msg, icon='✅'):
    flag = f'_toast_{key}'
    if not st.session_state.get(flag):
        st.session_state[flag] = True
        bsg_toast(msg, icon)


# ---------------------------------------------------------------- kartu dengan progress bar ----
def bsg_prog_bar(prog, color, ref=None):
    try: p = max(0.0, min(100.0, float(prog)))
    except Exception: return ''
    mk = ''
    if ref is not None:
        try: mk = f'<div title="Acuan ideal" style="position:absolute;left:{max(0.0, min(100.0, float(ref))):.1f}%;top:-3px;bottom:-3px;width:2px;background:#FFFFFF;opacity:.9;border-radius:1px;"></div>'
        except Exception: mk = ''
    return (f'<div style="position:relative;height:6px;border-radius:4px;background:#EAF0FF;margin-top:8px;">'
            f'<div style="width:{p:.1f}%;height:100%;border-radius:4px;background:{color};"></div>{mk}</div>')

def bsg_card(icon, label, value, sub, color, prog=None, ref=None):
    bar = bsg_prog_bar(prog, color, ref) if prog is not None else ''
    return (f'<div style="background:linear-gradient(160deg,#FFFFFF 0%,#FFFFFF 100%);border:1px solid #8FA8F0;border-top:3px solid {color};border-radius:12px;padding:12px 14px;min-height:98px;box-sizing:border-box;">'
            f'<div style="font-size:11.5px;font-weight:700;letter-spacing:0.6px;color:#3B5BC8;text-transform:uppercase;white-space:nowrap;">{icon} {label}</div>'
            f'<div style="font-size:27px;font-weight:800;color:{color};line-height:1.2;margin:4px 0 2px 0;">{value}</div>'
            f'<div style="font-size:12px;font-weight:500;color:#1E3A8A;line-height:1.45;">{sub}</div>{bar}</div>')






def _bmk_render(cards, ttl=None):
    """Render deretan kartu benchmark (7 kolom). cards: (ikon, label, nama_parameter, [(nilai, warna), ...], warna_garis, prog, ref). Nilai > 1 dipisah tanda '|'."""
    css = ('<style>.bmk-wrap{margin:4px 0 10px 0}.bmk-ttl{font-size:14px;font-weight:800;color:#1E3A8A;margin:0 0 7px 2px;letter-spacing:.3px}'
           '.bmk-grid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:9px}'
           '@media (max-width:1250px){.bmk-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}@media (max-width:700px){.bmk-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}'
           '.bmk-c{background:#FFFFFF;border:1px solid #8FA8F0;border-radius:11px;padding:9px 10px 8px 10px;box-sizing:border-box;min-width:0}'
           '.bmk-l{font-size:11.5px;font-weight:800;letter-spacing:.3px;color:#3B5BC8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
           '.bmk-p{font-size:10px;font-weight:600;color:#64748B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:2px}'
           '.bmk-v{display:flex;align-items:baseline;gap:5px;font-size:20px;font-weight:800;line-height:1.2;margin:2px 0 2px 0;white-space:nowrap}.bmk-v i{font-style:normal;color:#C0CAE8;font-weight:600;font-size:16px}</style>')
    body = ''
    for ic, lb, prm, vals, col, prog, ref in cards:
        bar = bsg_prog_bar(prog, col, ref) if prog is not None else ''
        v_html = '<i>|</i>'.join(f'<span style="color:{c_};">{t_}</span>' for t_, c_ in vals)
        body += (f'<div class="bmk-c" style="border-top:3px solid {col};"><div class="bmk-l">{ic} {lb}</div><div class="bmk-p">{prm}</div><div class="bmk-v">{v_html}</div>{bar}</div>')
    t_ = f'<div class="bmk-ttl">{ttl}</div>' if ttl else ''
    return f'{css}<div class="bmk-wrap">{t_}<div class="bmk-grid">{body}</div></div>'

def bsg_benchmark_kpi_html(title, r_tot, nm, ideal_pct, f_c, db_c, sp_c, sp_lm, nota_today):
    """Benchmark KPI (14 kartu, 2 baris × 7). Kartu berisi 2-3 parameter yang dibandingkan / di-forecast, dipisah '|': TARGET (Target | Ideal | Ideal%) · RESULT (STU | Nota) · ACHIEVEMENT (% | %LM) ·
    SPK (SPK | SPK LM | %) · ACC% (ACC% | ACC% LM) · AVG NOTA / AVG 7 / AVG 3 (rata-rata | FORC | % dari target). Warna perbandingan: di bawah pembanding = merah, di atas = hijau."""
    GRN, RED, CYN, BLU, GRY = '#12A150', '#E0115F', '#0891B2', '#2563EB', '#1E3A8A'
    tg, stu, nota, idl_u, stu_lm = safe_int(r_tot.get('TARGET')), safe_int(r_tot.get('STU')), safe_int(r_tot.get('NOTA')), safe_int(r_tot.get('IDEAL')), safe_int(r_tot.get('STU LM'))
    pct = bsg_num(r_tot.get('_pct')); idl = float(ideal_pct) if ideal_pct else 100.0
    def _gr(p_, ref=100.0): return GRN if p_ >= ref else RED   # naik / di atas pembanding = hijau, turun / di bawah = merah
    def _pc(a_, b_): return (a_ / b_ * 100.0) if b_ and b_ > 0 else None
    def _pt(p_, ref=100.0): return ('n/a', '#64748B') if p_ is None else (f'{p_:.0f}%', _gr(p_, ref))
    def _n(df_x): return 0 if df_x is None else len(df_x)
    def _has(df_x, c_): return df_x is not None and not df_x.empty and c_ in df_x.columns
    def _acc(sp_x):
        a_ = int((sp_x['Status_SPK_Clean'] == 'DISETUJUI').sum()) if _has(sp_x, 'Status_SPK_Clean') else 0
        r_ = int((sp_x['Status_SPK_Clean'] == 'DITOLAK').sum()) if _has(sp_x, 'Status_SPK_Clean') else 0
        return (a_ / (a_ + r_) * 100.0) if (a_ + r_) > 0 else 0.0
    db_n, sp_n, sp_lm_n = _n(db_c), _n(sp_c), _n(sp_lm)
    hot_n = int((db_c['Data_Type_Clean'] == 'DEAL PROSPECT').sum()) if _has(db_c, 'Data_Type_Clean') else 0
    open_n = int((sp_c['Status_SPK_Clean'] == 'TERBUKA').sum()) if _has(sp_c, 'Status_SPK_Clean') else 0
    accp, accp_lm = _acc(sp_c), _acc(sp_lm); dbq = (hot_n / db_n * 100.0) if db_n > 0 else 0.0
    def _tod(df_x): return df_x[df_x['hari'] == tanggal_akhir] if _has(df_x, 'hari') else pd.DataFrame()
    db_t, sp_t = _tod(db_c), _tod(sp_c)
    hot_t = int((db_t['Data_Type_Clean'] == 'DEAL PROSPECT').sum()) if _has(db_t, 'Data_Type_Clean') else 0
    stu_t = int((f_c['hari'] == tanggal_akhir).sum()) if _has(f_c, 'hari') else 0
    def _avg(lbl, ic, a_, f_):   # rata-rata | forecast akhir bulan | % forecast terhadap target
        return (ic, lbl, f'{lbl} | {lbl.replace("AVG", "FORC")} | %Target', [(f'{int(math.floor(a_ + 1e-9)):,}', GRY), (f'{safe_int(f_):,}', GRY), _pt(_pc(safe_int(f_), tg))], CYN, None, None)   # AVG dibulatkan ke bawah, tanpa koma
    p_id, p_lm, p_spk = _pc(stu, idl_u), _pc(stu, stu_lm), _pc(sp_n, sp_lm_n)
    def _fmt_pct_ideal():   # Ideal% = persen target ideal pada tanggal terpilih (Data Lookup kolom M-P: Tanggal → Target %), bukan STU/Ideal
        try: v_ = float(tabel_target_harian.get(int(tanggal_akhir), ideal_pct if ideal_pct is not None else 0.0))
        except Exception: v_ = 0.0
        return f'{v_:.0f}%' if abs(v_ - round(v_)) < 0.05 else f'{v_:.1f}%'
    cards = [   # Baris 1 (7 kartu): TARGET - RESULT - ACHIEVEMENT - DB QUALITY - SPK - APPROVAL SPK - TOTAL OPEN | Baris 2 (7 kartu): AVG NOTA - AVG 7 - AVG 3 - TODAY DB|HOT - TODAY WALK IN - TODAY SPK - TODAY STU|NOTA
        ('🎯', 'TARGET', 'Target | Ideal | Ideal%', [(f'{tg:,}', BLU), (f'{idl_u:,}', BLU), (_fmt_pct_ideal(), BLU)], BLU, None, None),
        ('🏍️', 'RESULT', 'STU | Nota | Last Month', [(f'{stu:,}', (GRN if stu >= idl_u else ('#F97316' if stu >= stu_lm else RED))), (f'{nota:,}', CYN), (f'{stu_lm:,}', GRY)], BLU, None, None),
        ('🏆', 'ACHIEVEMENT', 'Achievement | %LM', [(f'{pct:.1f}%', bsg_stat_color(pct, idl, 0.85 * idl)), _pt(p_lm)], bsg_stat_color(pct, idl, 0.85 * idl), min(pct, 100.0), idl),
        ('📥', 'DB QUALITY', f'HOT {hot_n:,} | DB {db_n:,}', [(f'{dbq:.1f}%', bsg_stat_color(dbq, 30.0, 20.0))], bsg_stat_color(dbq, 30.0, 20.0), min(dbq / 30.0 * 100.0, 100.0), None),
        ('📝', 'SPK', 'SPK | SPK LM | %LM', [(f'{sp_n:,}', GRY), (f'{sp_lm_n:,}', GRY), _pt(p_spk)], CYN, None, None),
        ('✅', 'APPROVAL SPK', 'ACC% | ACC% LM', [(f'{accp:.1f}%', _gr(accp, accp_lm)), (f'{accp_lm:.1f}%', GRY)], bsg_stat_color(accp, 50.0, 40.0), min(accp, 100.0), 50.0),
        ('📂', 'TOTAL OPEN', 'SPK terbuka', [(f'{open_n:,}', '#F97316')], '#F97316', None, None),
        _avg('AVG NOTA', '🧾', nm['avg'], nm['f_nota']), _avg('AVG 7', '📆', nm['avg7'], nm['f7']), _avg('AVG 3', '⏱️', nm['avg3'], nm['f3']),
        ('📥', 'TODAY DB | HOT', f'tgl {tanggal_akhir}', [(f'{_n(db_t):,}', CYN), (f'{hot_t:,}', CYN)], CYN, None, None),
        ('🚶', 'TODAY WALK IN', f'tgl {tanggal_akhir}', [(f'{count_walkin(db_t) if not db_t.empty else 0:,}', CYN)], CYN, None, None),
        ('📄', 'TODAY SPK', f'tgl {tanggal_akhir}', [(f'{_n(sp_t):,}', CYN)], CYN, None, None),
        ('🏁', 'TODAY STU | NOTA', f'tgl {tanggal_akhir}', [(f'{stu_t:,}', BLU), (f'{_n(nota_today):,}', CYN)], BLU, None, None),
    ]
    return _bmk_render(cards, f'📌 BENCHMARK KPI — {_esc(title)} (1 s.d {tanggal_akhir})')

# ---------------------------------------------------------------- kerangka iframe grafik ----
_BSG_FRAME = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:transparent;font-family:'Source Sans Pro','Segoe UI',Arial,sans-serif;color:#1E3A8A}
.card{background:linear-gradient(160deg,#FFFFFF 0%,#FFFFFF 100%);border:1px solid #8FA8F0;border-radius:12px;padding:12px 14px 10px 14px;width:100%}
.ttl{font-size:15px;font-weight:800;color:#1E3A8A;line-height:1.25}
.sub{font-size:12.5px;color:#3B5BC8;margin:2px 0 8px 0;line-height:1.4}
.lg{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;color:#3B5BC8;margin:0 12px 6px 0}
.dot{width:9px;height:9px;border-radius:50%;display:inline-block}
.mk{display:inline-block;width:3px;height:11px;background:#DC2626;opacity:1}
.ds{display:inline-block;width:16px;height:0;border-top:2px dashed #94A3B8}
.chip{display:inline-block;font-size:12.5px;font-weight:700;padding:2px 8px;border-radius:999px;background:#EAF0FF;border:1px solid #8FA8F0;margin:0 6px 6px 0;color:#1E3A8A}
#tip{position:fixed;left:0;top:0;pointer-events:none;background:#FFFFFF;border:1px solid #8FA8F0;border-radius:8px;padding:6px 9px;font-size:13px;line-height:1.5;opacity:0;transition:opacity .08s;z-index:99;max-width:280px;color:#1E3A8A}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
__CSS__
</style></head><body>__INNER__<div id="tip"></div>
<script>(function(){var t=document.getElementById('tip');if(!t)return;
document.querySelectorAll('[data-tip]').forEach(function(e){
e.addEventListener('mousemove',function(ev){t.innerHTML=e.getAttribute('data-tip');t.style.opacity=1;var x=ev.clientX+14,y=ev.clientY+14;
if(x+t.offsetWidth>window.innerWidth-6)x=Math.max(4,ev.clientX-t.offsetWidth-14);if(y+t.offsetHeight>window.innerHeight-4)y=Math.max(4,ev.clientY-t.offsetHeight-10);
t.style.left=x+'px';t.style.top=y+'px';});
e.addEventListener('mouseleave',function(){t.style.opacity=0;});});})();</script>
<script>(function(){function setFrameH(h){var fe=window.frameElement;if(!fe)return;var old=fe.getBoundingClientRect().height;if(Math.abs(old-h)<=2)return;var els=[],el=fe.parentElement,i=0;while(el&&el.children.length===1&&i<6){els.push(el);el=el.parentElement;i++;}els.forEach(function(e){e.style.height=h+'px';e.style.minHeight=h+'px';});fe.style.height=h+'px';fe.setAttribute('height',h);}
function fit(){try{var c=document.querySelector('.card');if(!c)return;setFrameH(Math.ceil(c.getBoundingClientRect().height)+4);}catch(e){}}
fit();window.addEventListener('resize',function(){setTimeout(fit,60);});setTimeout(fit,200);setTimeout(fit,800);})();</script>
__JS__</body></html>"""

def _bsg_frame(inner, css='', js=''):
    return _BSG_FRAME.replace('__CSS__', css).replace('__INNER__', inner).replace('__JS__', js)


def _ttl(t):
    """Hapus semua teks berkurung (...) dari judul grafik."""
    return re.sub(r'\s*\([^)]*\)', '', str(t)).strip()

def _hdr(title, subtitle=''):
    title = _ttl(title)
    return f'<div class="ttl">{_esc(title)}</div>' + (f'<div class="sub">{_esc(subtitle)}</div>' if subtitle else '<div style="height:8px"></div>')

# ---------------------------------------------------------------- 1. ranking bar horizontal ----
_RANK_CSS = """.rk{display:flex;align-items:center;gap:8px;height:28px}
.rk-n{flex:0 0 36%;max-width:215px;font-size:13px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#1E3A8A}
.rk-t{position:relative;flex:1;height:14px;border-radius:7px;background:#EAF0FF}
.rk-f{height:100%;border-radius:7px;transform-origin:left center;animation:grow .7s ease-out both}
.rk-m{position:absolute;top:-3px;bottom:-3px;width:3px;background:#DC2626;opacity:1;border-radius:1px;z-index:2}
.rk-v{flex:0 0 64px;text-align:right;font-size:13.5px;font-weight:800}
.sp-tt{font-size:14.5px;font-weight:900;color:#0B2A5B;text-align:center;margin:4px 0 5px;letter-spacing:.2px}
.sp{position:relative;display:flex;height:30px;border-radius:10px;overflow:hidden;font-size:12.5px;font-weight:800;color:#FFFFFF}
.sp>div{flex:1 1 50%;display:flex;align-items:center;padding:0 9px;white-space:nowrap;overflow:hidden;min-width:0}
.sp>div.l{justify-content:flex-start}.sp>div.e{justify-content:flex-end}
.sp .r{background:#F20000}.sp .b{background:#4472C4}
.sp .j{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);z-index:2;background:#FFFFFF;border:2px solid #64748B;border-radius:999px;padding:0 7px;font-size:11px;line-height:16px;font-weight:900;white-space:nowrap}
.sp-sum{margin:0 0 10px 0}
.sp-row{display:flex;align-items:center;gap:8px;margin:0 0 7px 0}
.sp-n{flex:0 0 92px;font-size:12.5px;font-weight:700;color:#1E3A8A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sp-g{flex:0 0 auto;min-width:36px;text-align:right;font-size:12px;font-weight:800;white-space:nowrap}
.sp-b{flex:1;min-width:0}.sp-b .sp{height:26px;font-size:11.5px;border-radius:8px}.sp-b .sp .j{font-size:10.5px;line-height:14px}
.sp-o{flex:0 0 auto;min-width:22px;text-align:center;font-size:12px;font-weight:800;color:#F97316;white-space:nowrap}
.sp-p{flex:0 0 54px;text-align:right;font-size:13.5px;font-weight:800}
.rk-note{font-size:11px;font-weight:600;color:#3B5BC8;background:#EAF0FF;border-radius:6px;padding:4px 7px;margin:0 0 6px 0;line-height:1.3}
.rk-x{flex:0 0 auto;min-width:26px;text-align:right;font-size:11.5px;font-weight:700;color:#475569;white-space:nowrap}
.rk-l{position:absolute;top:-3px;bottom:-3px;width:3px;background:#1E3A8A;opacity:1;border-radius:1px;z-index:1}
.ml{display:inline-block;width:3px;height:11px;background:#1E3A8A}
.rk:hover .rk-t{background:#EAF0FF}
.rk:hover .rk-n{color:#4318FF}
.ttl-r{display:flex;justify-content:space-between;align-items:baseline;gap:6px}
.ttl-tot{font-size:22px;font-weight:900;line-height:1.05;white-space:nowrap}\n.nm-h .sp-n{display:none}\n.narrow .nm-h .sp-n{display:block}
.ty-wrap{display:flex;flex-direction:column;gap:12px}
.ty-rw>.pn-sub{height:auto}
.rw-bar{display:flex;align-items:center;gap:10px;margin:6px 0 0 0}
.rw-st{font-size:12px;font-weight:700}
.cap .rw-bar{display:none}"""

def _split_bar(a, b, kind, p_=None, c_='#64748B', a_txt=None, b_txt=None):
    """Diagram batang terbelah 50 : 50. Segmen capaian (STU) berwarna MENGIKUTI PERSENTASE (hijau / kuning / merah; abu-abu bila n/a), segmen pembanding (Target / LM) biru.
    Angka capaian di KEDUA UJUNG batang; persentase di titik temu kedua warna. kind='target' & kind='lm': [STU | pembanding] — capaian selalu di kiri."""
    fa, fb = (a_txt if a_txt else f'{int(round(float(a or 0))):,}'), (b_txt if b_txt else f'{int(round(float(b or 0))):,}')
    ptxt = 'n/a' if p_ is None else f'{p_:.0f}%'
    ach = lambda v_, cls_: f'<div class="{cls_}" style="background:{c_}">{v_}</div>'
    blu = lambda v_, cls_: f'<div class="b {cls_}">{v_}</div>'
    body = ach(fa, 'l') + blu(fb, 'e')   # SEMUA batang 2 kategori (vs Target & vs Bulan Lalu): capaian / result di KIRI, pembanding (Target / LM) di KANAN
    return f'<div class="sp">{body}<span class="j" style="color:{c_};border-color:{c_}">{ptxt}</span></div>'

BSG_ONE_ROW = False   # True (Dashboard Dealer): tiap kelompok pie/grafik per Koordinator-Counter selalu 1 baris, berapapun jumlahnya

def bsg_chart_rank(title, subtitle, rows, ideal=None, ideal_label='Ideal', unit='%', max_rows=None, fixed_color=None, ascending=False, parts=False, scale_max=None, total=None, total_color=None, note=None, split=None, split_total=None, split_a_txt=None, keep_order=False, lm_label='Bulan lalu', split_b_txt=None, hide_names=False, foot_html=''):
    """rows: list dict(name, val, label=None, tip=None, lm=None → penanda nilai bulan lalu pada batang, extra_html=None → keterangan kanan berwarna). split='target'|'lm' → baris berupa diagram batang terbelah (butuh rows[...]['a'] = STU & ['b'] = Target / LM; split_total=(a, b) untuk batang ringkasan). note = teks rumus kecil di bawah judul. Warna otomatis terhadap ideal (hijau ≥ ideal, kuning ≥ 85%, merah di bawahnya).
    parts=True → kembalikan (inner_html, css, tinggi) untuk digabung ke panel; False → (dokumen_iframe, tinggi)."""
    subtitle = ''   # keterangan di bawah judul grafik dihapus
    rows = [r for r in rows if r is not None and not is_hidden_koor(r.get('name'))]   # koordinator Shop Manager tidak ditampilkan (tetap dihitung di total)
    if not rows: return None
    if not keep_order: rows = sorted(rows, key=lambda r: r['val'], reverse=not ascending)
    if max_rows: rows = rows[:max_rows]
    mx = float(scale_max) if scale_max else max([r['val'] for r in rows] + [r['lm'] for r in rows if r.get('lm') is not None] + ([ideal * 1.15] if ideal else []) + [1.0])
    def _c(v):
        if fixed_color: return fixed_color
        if ideal is None: return BSG_CYN
        return BSG_GRN if v >= ideal else (BSG_YEL if v >= 0.85 * ideal else BSG_RED)
    if split:
        sm = ''
        if split_total is not None:
            ta, tb = split_total; pt_ = (ta / tb * 100.0) if tb else None
            c_sum = '#64748B' if pt_ is None else (BSG_GRN if pt_ >= (ideal if (split == 'target' and ideal) else 100.0) else (BSG_YEL if (split == 'target' and ideal and pt_ >= 0.85 * ideal) else BSG_RED))
            sm = f'<div class="sp-sum"><div class="sp-tt">{"ACHIEV" if split == "target" else "VS LM"}</div>{_split_bar(ta, tb, split, pt_, c_sum, split_a_txt, split_b_txt)}</div>'
        sb = ''
        for r in rows:
            a_, b_ = r.get('a', 0), r.get('b', 0); p_ = (a_ / b_ * 100.0) if b_ else None
            c = ('#64748B' if p_ is None else (BSG_GRN if p_ >= (ideal if (split == 'target' and ideal) else 100.0) else (BSG_YEL if (split == 'target' and ideal and p_ >= 0.85 * ideal) else BSG_RED)))
            tip = r.get('tip') or f"<b>{_esc(r['name'])}</b>"
            open_h = ('<div class="sp-o" title="SPK terbuka">' + format(int(r['open']), ',') + '</div>') if r.get('open') is not None else ''   # angka SPK terbuka (setelah nama, sebelum grafik)
            gap_h = ''
            if r.get('gap') is not None: gap_h = '<div class="sp-g" style="color:' + (BSG_GRN if r['gap'] >= 0 else BSG_RED) + '">' + format(int(r['gap']), '+,') + '</div>'
            sb += (f'<div class="sp-row" data-tip="{_esc(tip)}"><div class="sp-n" title="{_esc(r["name"])}"{(' style="flex:0 0 %dpx"' % int(r["n_w"])) if r.get("n_w") else ""}>{_esc(r["name"])}</div>{gap_h}{open_h}<div class="sp-b">{_split_bar(a_, b_, split, p_, c, r.get("a_txt"), r.get("b_txt"))}</div></div>')
        hdr = _hdr(title, '')
        if total is not None:
            hdr = f'<div class="ttl-r"><div class="ttl">{_esc(_ttl(title))}</div><div class="ttl-tot" style="color:{total_color or "#1E3A8A"}">{_esc(total)}</div></div><div style="height:6px"></div>'
        _cc_ = ' nm-h' if hide_names is True else (' nm-1' if hide_names else '')   # nm-h = nama baris disembunyikan (ditulis sekali di kartu paling kiri); tampil kembali di layar sempit
        inner = f'<div class="card{_cc_}">{hdr}{sm}{sb}{foot_html}</div>'; h = 56 + (68 if sm else 0) + 34 * len(rows) + (34 if foot_html else 0)
        return (inner, _RANK_CSS, h) if parts else (_bsg_frame(inner, css=_RANK_CSS), h)
    body = ''; has_x = any((r.get('extra') is not None or r.get('extra_html')) for r in rows)
    for i, r in enumerate(rows):
        v = max(0.0, r['val']); c = _c(v)
        lab = r.get('label') or f'{v:.1f}{unit}'
        tip = r.get('tip') or f"<b>{_esc(r['name'])}</b><br>{lab}"
        mk = f'<div class="rk-m" style="left:{min(100.0, ideal / mx * 100.0):.2f}%"></div>' if ideal else ''
        if r.get('lm') is not None: mk += f'<div class="rk-l" style="left:{min(100.0, r["lm"] / mx * 100.0):.2f}%"></div>'   # penanda bulan lalu
        nst_ = ' style="flex:0 0 88px"' if r.get('extra_html') else ''   # baris dengan keterangan kanan berwarna: kolom nama dipersempit agar batang tidak terlalu pendek
        body += (f'<div class="rk" data-tip="{_esc(tip)}"><div class="rk-n"{nst_} title="{_esc(r["name"])}">{_esc(r["name"])}</div>'
                 f'<div class="rk-t"><div class="rk-f" style="width:{min(100.0, v / mx * 100.0):.2f}%;background:{c};animation-delay:{min(i, 12) * 40}ms"></div>{mk}</div>'
                 f'<div class="rk-v" style="color:{c}">{_esc(lab)}</div>' + (f'<div class="rk-x">{r["extra_html"] if r.get("extra_html") else (_esc(r["extra"]) if r.get("extra") is not None else "")}</div>' if has_x else '') + '</div>')
    leg = ''
    if ideal and not fixed_color:
        leg = f'<span class="lg"><span class="mk"></span>{_esc(ideal_label)} {ideal:.0f}{unit}</span>'   # hanya penanda garis ideal; warna hijau/kuning/merah sudah terlihat dari batang
    if any(r.get('lm') is not None for r in rows): leg += f'<span class="lg"><span class="ml"></span>{_esc(lm_label)}</span>'
    hdr = _hdr(title, subtitle)
    if total is not None:   # angka total (besar) di sisi kanan judul
        hdr = (f'<div class="ttl-r"><div class="ttl">{_esc(_ttl(title))}</div><div class="ttl-tot" style="color:{total_color or "#1E3A8A"}">{_esc(total)}</div></div>'
               + (f'<div class="sub">{_esc(subtitle)}</div>' if subtitle else '<div style="height:8px"></div>'))
    nt = f'<div class="rk-note">{_esc(note)}</div>' if note else ''
    inner = f'<div class="card">{hdr}{leg}{nt}{body}</div>'
    h = 62 + (24 if leg else 0) + (14 if subtitle else 0) + (34 if note else 0) + 28 * len(rows)
    if parts: return inner, _RANK_CSS, h
    return _bsg_frame(inner, css=_RANK_CSS), h

# ---------------------------------------------------------------- 2. funnel ----

# ---------------------------------------------------------------- 3. heatmap ----


# ---------------------------------------------------------------- 4. donut ----
BSG_PAL = ['#2563EB', '#12A150', '#DC2626', '#F97316'] * 3   # hanya 4 warna: biru, hijau, merah, orange

def bsg_chart_donut(title, subtitle, items, center_label='Total', parts=False, keep_zero=False, prev=None, prev_note='bulan lalu (periode sama)', legend_unit=None, center_cmp=None, share=None, foot_html='', foot_h=0):
    """items: list (label, value, color). center_cmp=(persen_sekarang, persen_bulan_lalu) → tengah donut menampilkan panah naik (hijau) / turun (merah). Donut tebal: label, nilai & persen berada DI DALAM potongan (tanpa legenda)."""
    import math
    subtitle = ''   # keterangan di bawah judul grafik dihapus
    all_its = [(l, float(v or 0), c) for l, v, c in items if not is_hidden_koor(l)]
    its = [t for t in all_its if t[1] > 0]
    total = sum(v for _, v, _ in its)
    if total <= 0 and not keep_zero: return None
    CX = CY = 100.0; RO, RI = 96.0, 44.0; RM = (RO + RI) / 2.0
    pt = lambda r, a: (CX + r * math.cos(a), CY + r * math.sin(a))
    ff = 'font-family="Source Sans Pro,Segoe UI,Arial,sans-serif"'
    segs, labs = '', ''
    a0 = -math.pi / 2.0
    for l, v, c in its:
        frac = v / total; a1 = a0 + frac * 2.0 * math.pi; pct = frac * 100.0
        tip = f'<b>{_esc(l)}</b><br>{int(v):,} ({pct:.1f}%)'
        if prev is not None:
            pv = float(prev.get(l, 0) or 0); d_ = v - pv
            tip += f'<br>{"▲" if d_ > 0 else ("▼" if d_ < 0 else "▬")} {abs(int(d_)):,} vs {int(pv):,} {_esc(prev_note)}'
            _tp_ = float(sum(float(x_ or 0) for x_ in prev.values()))
            if share is not None and _tp_ > 0:
                _dp_ = pct - pv / _tp_ * 100.0
                tip += f'<br>Kontribusi {pct:.1f}% vs {pv / _tp_ * 100.0:.1f}% ({"▲" if _dp_ > 0.049 else ("▼" if _dp_ < -0.049 else "▬")} {_dp_:+.1f} poin)'
        if len(its) == 1:
            segs += f'<circle class="sg" cx="{CX}" cy="{CY}" r="{RM}" fill="none" stroke="{c}" stroke-width="{RO - RI}" data-tip="{_esc(tip)}"/>'
            am = -math.pi / 2.0; arc = 2.0 * math.pi * RM
        else:
            x0, y0 = pt(RO, a0); x1, y1 = pt(RO, a1); x2, y2 = pt(RI, a1); x3, y3 = pt(RI, a0)
            lg = 1 if (a1 - a0) > math.pi else 0
            segs += (f'<path class="sg" d="M{x0:.2f} {y0:.2f} A{RO} {RO} 0 {lg} 1 {x1:.2f} {y1:.2f} L{x2:.2f} {y2:.2f} A{RI} {RI} 0 {lg} 0 {x3:.2f} {y3:.2f} Z" '
                     f'fill="{c}" stroke="#FFFFFF" stroke-width="1.4" data-tip="{_esc(tip)}"/>')
            am = (a0 + a1) / 2.0; arc = (a1 - a0) * RM
        mx, my = pt(RM, am)
        if pct >= 10.0 or len(its) == 1:
            maxc = max(4, min(13, int(arc / 6.6))); nm = l if len(l) <= maxc else l[:maxc - 1] + '…'
            labs += (f'<text {ff} x="{mx:.1f}" y="{my - 3.5:.1f}" text-anchor="middle" font-size="12.5" font-weight="800" fill="#FFFFFF" pointer-events="none">{_esc(nm)}</text>'
                     f'<text {ff} x="{mx:.1f}" y="{my + 10:.1f}" text-anchor="middle" font-size="12" font-weight="600" fill="#FFFFFF" pointer-events="none">{int(v):,} · {pct:.0f}%</text>')
        elif pct >= 4.5:
            labs += f'<text {ff} x="{mx:.1f}" y="{my + 4.2:.1f}" text-anchor="middle" font-size="12" font-weight="800" fill="#FFFFFF" pointer-events="none">{pct:.0f}%</text>'
        a0 = a1
    def _cmp_ic(d):
        return ('▲', '#12A150') if d > 0 else (('▼', '#DC2626') if d < 0 else ('▬', '#64748B'))
    cmp_html = ''
    if prev is not None and share is not None:   # kontribusi `share` (mis. MDS) terhadap total, dibanding kontribusi bulan lalu terhadap total bulan lalu
        _cur_pct = (sum(v for l, v, _ in its if l == share) / total * 100.0) if total > 0 else 0.0
        _tp = float(sum(float(x or 0) for x in prev.values()))
        if _tp > 0:
            _pv_pct = float(prev.get(share, 0) or 0) / _tp * 100.0; _dp = _cur_pct - _pv_pct
            _ic, _cl = ('▲', '#12A150') if _dp > 0.049 else (('▼', '#DC2626') if _dp < -0.049 else ('▬', '#64748B'))
            cmp_html = (f'<div class="dcmp"><span style="color:{_cl};font-weight:800">{_ic} {_dp:+.1f} poin</span> kontribusi {_esc(share)} vs bulan lalu'
                        f'<br><b>{_cur_pct:.1f}%</b> <span style="opacity:.85">(bulan lalu <b>{_pv_pct:.1f}%</b>, {_esc(prev_note.replace("bulan lalu ", "").strip("()"))})</span></div>')
        else: cmp_html = f'<div class="dcmp">Kontribusi {_esc(share)}: <b>{_cur_pct:.1f}%</b> · tidak ada pembanding bulan lalu</div>'
    elif prev is not None:
        tp = float(sum(float(x or 0) for x in prev.values())); dt = total - tp; ic, col = _cmp_ic(dt)
        pc_t = f' ({dt / tp * 100.0:+.1f}%)' if tp > 0 else ''
        cmp_html = f'<div class="dcmp"><span style="color:{col};font-weight:800">{ic} {dt:+,.0f}{pc_t}</span> dibanding {_esc(prev_note)}: {int(tp):,}</div>'
    zero = [l for l, v, _ in all_its if v <= 0] if keep_zero else []
    if zero: cmp_html += f'<div class="dcmp">Tidak ada: {_esc(", ".join(zero))}</div>'
    css = (".dw{display:block}.dc{display:block;width:100%;max-width:250px;height:auto;margin:2px auto 0 auto}.sg{transition:opacity .12s;cursor:default}.sg:hover{opacity:.82}"
           ".dcmp{margin-top:8px;padding-top:6px;border-top:1px solid #E3EAFF;font-size:12.5px;color:#3B5BC8;line-height:1.4}"
           ".dlgw{margin-top:8px;padding-top:6px;border-top:1px solid #E3EAFF}.dlg{display:flex;align-items:center;gap:7px;font-size:12.5px;color:#1E3A8A;line-height:1.75}"
           ".dlgd{width:11px;height:11px;border-radius:3px;flex:none}.dlgn{font-weight:700;flex:1;min-width:0}.dlgv{font-weight:800;white-space:nowrap}.dlgp{color:#3B5BC8;min-width:48px;text-align:right;white-space:nowrap}")
    lg_html = ''
    if legend_unit:   # legenda: jumlah per item (mis. STU per leasing) + persen dari total
        lg_html = '<div class="dlgw">' + ''.join(
            f'<div class="dlg"><span class="dlgd" style="background:{c}"></span><span class="dlgn">{_esc(l)}</span><span class="dlgv">{int(v):,} {_esc(legend_unit)}</span><span class="dlgp">{((v / total * 100.0) if total > 0 else 0.0):.1f}%</span></div>'
            for l, v, c in all_its) + '</div>'
    if center_cmp is not None:   # tengah: total STU + panah naik/turun kontribusi dibanding bulan lalu (periode sama)
        _dp = float(center_cmp[0]) - float(center_cmp[1])
        _ic, _cl = ('▲', '#12A150') if _dp > 0.049 else (('▼', '#DC2626') if _dp < -0.049 else ('▬', '#64748B'))
        ctr_svg = (f'<text {ff} x="{CX}" y="{CY - 7}" text-anchor="middle" font-size="23" font-weight="800" fill="#1E3A8A">{int(total):,}</text>'
                   f'<text {ff} x="{CX}" y="{CY + 11}" text-anchor="middle" font-size="14" font-weight="800" fill="{_cl}">{_ic} {_dp:+.1f} pt</text>'
                   f'<text {ff} x="{CX}" y="{CY + 25}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#3B5BC8">LM {float(center_cmp[1]):.1f}%</text>')
    else:
        ctr_svg = (f'<text {ff} x="{CX}" y="{CY + 6}" text-anchor="middle" font-size="28" font-weight="800" fill="#1E3A8A">{int(total):,}</text>'
                   f'<text {ff} x="{CX}" y="{CY + 23}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#3B5BC8">{_esc(center_label)}</text>')
    svg = (f'<svg class="dc" width="250" height="250" viewBox="0 0 200 200"><circle cx="{CX}" cy="{CY}" r="{RM}" fill="none" stroke="#E3EAFF" stroke-width="{RO - RI}"/>{segs}{labs}'
           f'{ctr_svg}</svg>')
    inner = f'<div class="card">{_hdr(title, subtitle)}<div class="dw">{svg}</div>{lg_html}{cmp_html}{foot_html}</div>'
    h = 48 + 250 + ((54 if share is not None else 30) if prev is not None else 0) + (22 if zero else 0) + ((len(all_its) * 23 + 16) if legend_unit else 0) + int(foot_h)
    if parts: return inner, css, h
    return _bsg_frame(inner, css=css), h

# ---------------------------------------------------------------- 5. kurva target ideal vs realisasi (JS, responsif) ----


_CURVE_JS = """<script>(function(){
var CFG=__CFG__, wrap=document.getElementById('cv'), H=CFG.h;
function nice(x){var p=Math.pow(10,Math.floor(Math.log10(x||1)));var f=x/p;return (f<=1?1:f<=2?2:f<=5?5:10)*p;}
function fmt(v){return (Math.round(v*10)/10).toLocaleString('id-ID');}
function draw(Wo,tgt){
 var W=Wo||wrap.clientWidth||600, m={l:54,r:18,t:14,b:32}, iw=W-m.l-m.r, ih=H-m.t-m.b, D=CFG.maxd;
 var vs=CFG.ideal.slice(); CFG.real.forEach(function(p){vs.push(p[1]);}); CFG.proj.forEach(function(p){vs.push(p[1]);}); vs.push(CFG.target); (CFG.ext||[]).forEach(function(e){vs.push(e.v);}); (CFG.lm||[]).forEach(function(q){vs.push(q[1]);});
 var mx=Math.max.apply(null,vs)*1.06; if(!(mx>0)) mx=1; var step=nice(mx/4), top=Math.ceil(mx/step)*step;
 function X(d){return m.l+(d-1)/Math.max(1,D-1)*iw;} function Y(v){return m.t+ih-v/top*ih;}
 if(!tgt)wrap.setAttribute('data-w',W); var s='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" style="display:block;width:100%;height:auto">';
 for(var v=0; v<=top+1e-9; v+=step){var y=Y(v); s+='<line x1="'+m.l+'" x2="'+(W-m.r)+'" y1="'+y+'" y2="'+y+'" stroke="#8FA8F0"/><text x="'+(m.l-7)+'" y="'+(y+4)+'" text-anchor="end" font-size="12.5" fill="#3B5BC8">'+fmt(v)+'</text>';}
 var xs=D>20?3:(D>10?2:1);
 for(var d=1; d<=D; d++){ if(d===1||(d%xs===0&&d<=D-2)||d===D){ s+='<text x="'+X(d)+'" y="'+(H-9)+'" text-anchor="middle" font-size="12.5" fill="#3B5BC8">'+d+'</text>'; } }
 if(CFG.target>0){ s+='<line x1="'+m.l+'" x2="'+(W-m.r)+'" y1="'+Y(CFG.target)+'" y2="'+Y(CFG.target)+'" stroke="#8FA8F0" stroke-dasharray="2 4"/><text x="'+(W-m.r)+'" y="'+(Y(CFG.target)-5)+'" text-anchor="end" font-size="12.5" font-weight="700" fill="#3B5BC8">Target '+fmt(CFG.target)+'</text>'; }
 var p=''; CFG.ideal.forEach(function(v,i){p+=(i?'L':'M')+X(i+1)+','+Y(v);});
 s+='<path d="'+p+'" fill="none" stroke="#8FA8F0" stroke-width="2" stroke-dasharray="6 4"/>';
 if(CFG.proj.length>1){ p=''; CFG.proj.forEach(function(q,i){p+=(i?'L':'M')+X(q[0])+','+Y(q[1]);}); s+='<path d="'+p+'" fill="none" stroke="#2563EB" stroke-width="2.2" stroke-dasharray="2 4" stroke-linecap="round"/>'; }
 (CFG.ext||[]).forEach(function(e){ p=''; e.p.forEach(function(q,i){p+=(i?'L':'M')+X(q[0])+','+Y(q[1]);}); s+='<path d="'+p+'" fill="none" stroke="'+e.c+'" stroke-width="2.2" stroke-dasharray="'+e.d+'" stroke-linecap="round"/>';  s+='<text x=\"'+(W-m.r)+'\" y=\"'+(Y(e.v)-8)+'\" text-anchor=\"end\" font-size=\"12.5\" font-weight=\"800\" fill=\"'+e.c+'\" stroke=\"#FFFFFF\" stroke-width=\"3\" paint-order=\"stroke\">'+e.n+' tgl '+D+': '+fmt(e.v)+'</text>'; });
 if((CFG.lm||[]).length){ p=''; CFG.lm.forEach(function(q,i){p+=(i?'L':'M')+X(q[0])+','+Y(q[1]);}); s+='<path d=\"'+p+'\" fill=\"none\" stroke=\"#475569\" stroke-width=\"2\" stroke-linejoin=\"round\" opacity=\".9\"/>'; }
 if(CFG.real.length){
  p=''; CFG.real.forEach(function(q,i){p+=(i?'L':'M')+X(q[0])+','+Y(q[1]);});
  var last=CFG.real[CFG.real.length-1], first=CFG.real[0];
  s+='<path d="'+p+'L'+X(last[0])+','+Y(0)+'L'+X(first[0])+','+Y(0)+'Z" fill="rgba(0,255,102,0.10)"/>';
  s+='<path d="'+p+'" fill="none" stroke="#12A150" stroke-width="2.8" stroke-linejoin="round"/>';
  s+='<circle cx="'+X(last[0])+'" cy="'+Y(last[1])+'" r="5" fill="#12A150" stroke="#FFFFFF" stroke-width="2"/>';
  s+='<text x=\"'+X(last[0])+'\" y=\"'+(Y(last[1])-11)+'\" text-anchor=\"'+(last[0]>D-6?'end':'middle')+'\" font-size=\"12.5\" font-weight=\"800\" fill=\"#12A150\" stroke=\"#FFFFFF\" stroke-width=\"3\" paint-order=\"stroke\">Hari ini: '+fmt(last[1])+'</text>';
 }
 s+='<line x1="'+X(CFG.today)+'" x2="'+X(CFG.today)+'" y1="'+m.t+'" y2="'+(m.t+ih)+'" stroke="#D68A00" stroke-dasharray="3 3" stroke-opacity=".7"/><text x="'+X(CFG.today)+'" y="'+(m.t+11)+'" text-anchor="middle" font-size="12" fill="#D68A00" font-weight="700" dx="'+(CFG.today>D-3?-16:16)+'">Tgl '+CFG.today+'</text>';
 s+='<line id="hl" y1="'+m.t+'" y2="'+(m.t+ih)+'" stroke="#3B5BC8" stroke-opacity=".5" style="display:none"/><circle id="h1" r="4.5" fill="#3B5BC8" style="display:none"/><circle id="h2" r="5" fill="#12A150" stroke="#FFFFFF" stroke-width="2" style="display:none"/>';
 s+='<rect id="ov" x="'+m.l+'" y="'+m.t+'" width="'+iw+'" height="'+ih+'" fill="transparent"/></svg>';
 if(tgt){tgt.innerHTML=s;return;}   /* mode tangkapan (Copy/JPG/PPT): gambar ulang pada lebar kloning, tanpa event */
 wrap.innerHTML=s;
 var ov=document.getElementById('ov'), hl=document.getElementById('hl'), h1=document.getElementById('h1'), h2=document.getElementById('h2');
 var rmap={}; CFG.real.forEach(function(q){rmap[q[0]]=q[1];}); var lmap={}; (CFG.lm||[]).forEach(function(q){lmap[q[0]]=q[1];});
 ov.addEventListener('mousemove',function(ev){
  var tip=document.getElementById('tip'), r=ov.getBoundingClientRect(), sc=(r.width/iw)||1, d=Math.round((ev.clientX-r.left)/sc/iw*(D-1))+1; d=Math.max(1,Math.min(D,d));
  var idv=CFG.ideal[d-1], rv=rmap[d], x=X(d);
  hl.setAttribute('x1',x); hl.setAttribute('x2',x); hl.style.display='';
  h1.setAttribute('cx',x); h1.setAttribute('cy',Y(idv)); h1.style.display='';
  var t='<b>Tgl '+d+'</b><br>Target ideal: <b>'+fmt(idv)+'</b>';
  if(rv!==undefined){ var g=rv-idv; h2.setAttribute('cx',x); h2.setAttribute('cy',Y(rv)); h2.style.display=''; t+='<br>Realisasi STU: <b style="color:#12A150">'+fmt(rv)+'</b><br>Gap: <b style="color:'+(g>=0?'#12A150':'#DC2626')+'">'+(g>=0?'+':'')+fmt(g)+'</b>'; } else { h2.style.display='none'; }
  if(lmap[d]!==undefined){ t+='<br>STU LM: <b style=\"color:#475569\">'+fmt(lmap[d])+'</b>'+(rv!==undefined?' · selisih <b style=\"color:'+(rv-lmap[d]>=0?'#12A150':'#DC2626')+'\">'+(rv-lmap[d]>=0?'+':'')+fmt(rv-lmap[d])+'</b>':''); }
  if(d>CFG.today){ var lt=CFG.real.length?CFG.real[CFG.real.length-1]:[CFG.today,0], fr=(d-CFG.today)/Math.max(1,D-CFG.today);
   if(CFG.proj.length>1){ t+='<br><span style="color:#0891B2">Forecast closing: <b>'+fmt(lt[1]+(CFG.proj[1][1]-lt[1])*fr)+'</b></span>'; }
   (CFG.ext||[]).forEach(function(e){ t+='<br><span style="color:'+e.c+'">'+e.n+': <b>'+fmt(lt[1]+(e.v-lt[1])*fr)+'</b></span>'; }); }
  tip.innerHTML=t; tip.style.opacity=1; var tx=ev.clientX+14, ty=ev.clientY+14; if(tx+tip.offsetWidth>window.innerWidth-6) tx=ev.clientX-tip.offsetWidth-14; tip.style.left=tx+'px'; tip.style.top=ty+'px';
 });
 ov.addEventListener('mouseleave',function(){var tip=document.getElementById('tip');hl.style.display='none';h1.style.display='none';h2.style.display='none';if(tip)tip.style.opacity=0;});
}
wrap._draw=draw; draw(); var rt; window.addEventListener('resize',function(){clearTimeout(rt); rt=setTimeout(draw,80);});
try{ if(window.ResizeObserver){ new ResizeObserver(function(){ if(String(wrap.clientWidth)!==wrap.getAttribute('data-w')){clearTimeout(rt); rt=setTimeout(draw,60);} }).observe(wrap); } }catch(e){}
})();</script>"""


def bsg_chart_curve(title, subtitle, df_stu, target, tgl_akhir, max_day, forc=None, h=280, extra=None, parts=False, df_lm=None):
    """Kurva kumulatif STU: target ideal harian (dari tabel_target_harian) vs realisasi + proyeksi (forecast closing)."""
    subtitle = ''   # keterangan di bawah judul grafik dihapus
    target = bsg_num(target)
    if target <= 0: return None
    days = list(range(1, int(max_day) + 1))
    ideal = [round(target * tabel_target_harian.get(d, 0.0) / 100.0, 2) for d in days]
    cnt = {}
    if df_stu is not None and not df_stu.empty and 'hari' in df_stu.columns:
        for hh, cc in df_stu['hari'].dropna().astype(int).value_counts().items(): cnt[int(hh)] = int(cc)
    real, run = [], 0
    for d in range(1, int(tgl_akhir) + 1):
        run += cnt.get(d, 0); real.append([d, run])
    lm_pts, lm_tot = [], 0   # STU bulan lalu (periode sama, kumulatif harian)
    if df_lm is not None:
        cnt_l = {}
        if hasattr(df_lm, 'empty') and not df_lm.empty and 'hari' in df_lm.columns:
            for hh, cc in df_lm['hari'].dropna().astype(int).value_counts().items(): cnt_l[int(hh)] = int(cc)
        _lm_last = min(int(max_day), max([int(tgl_akhir)] + list(cnt_l.keys())))   # kumulatif bulan lalu ditarik sampai akhir bulan (bila data tersedia)
        for d in range(1, _lm_last + 1):
            lm_tot += cnt_l.get(d, 0) + (sum(v_ for k_, v_ in cnt_l.items() if k_ > int(max_day)) if d == int(max_day) else 0)   # akhir bulan ini = akhir bulan lalu (mis. tgl 31 bulan lalu digabung ke titik tgl 30)
            lm_pts.append([d, lm_tot])
    lm_same = next((v_ for d_, v_ in lm_pts if d_ == int(tgl_akhir)), lm_tot)   # STU bulan lalu pada tanggal yang sama (pembanding realisasi)
    proj = [[int(tgl_akhir), run], [int(max_day), float(forc)]] if (forc is not None and bsg_num(forc) > 0 and int(tgl_akhir) < int(max_day)) else []
    ext = []
    if int(tgl_akhir) < int(max_day):
        for lb_, v_, c_, d_ in (extra or []):
            if v_ is not None and bsg_num(v_) > 0: ext.append({'n': lb_, 'v': float(bsg_num(v_)), 'c': c_, 'd': d_, 'p': [[int(tgl_akhir), run], [int(max_day), float(bsg_num(v_))]]})
    gap = run - ideal[int(tgl_akhir) - 1]
    gcol = BSG_GRN if gap >= 0 else BSG_RED
    chips = (f'<span class="chip">Realisasi <b style="color:{BSG_GRN}">{run:,}</b></span><span class="chip">Ideal tgl {int(tgl_akhir)} <b>{ideal[int(tgl_akhir) - 1]:,.0f}</b></span>'
             f'<span class="chip">Gap <b style="color:{gcol}">{gap:+,.0f}</b></span><span class="chip">Target <b>{int(target):,}</b></span>'
             + (f'<span class="chip">STU LM <b style="color:#475569">{lm_same:,}</b>' + (f' (closing <b>{lm_tot:,}</b>)' if lm_tot != lm_same else '') + f' · vs LM <b style="color:{BSG_GRN if run >= lm_same else BSG_RED}">{run - lm_same:+,}</b></span>' if lm_pts else '')
             + (f'<span class="chip">Forecast closing <b style="color:{BSG_CYN}">{int(bsg_num(forc)):,}</b></span>' if proj else ''))
    leg = (f'<span class="lg"><span class="ds"></span>Target ideal</span><span class="lg"><span class="dot" style="background:{BSG_GRN}"></span>Realisasi STU</span>'
           + (f'<span class="lg"><span class="dot" style="background:{BSG_CYN}"></span>Forecast {int(bsg_num(forc)):,}</span>' if proj else '')
           + (f'<span class="lg"><span class="dot" style="background:#475569"></span>STU Kumulatif Bulan Lalu {lm_tot:,}</span>' if lm_pts else '')
           + ''.join(f'<span class="lg"><span class="ds" style="border-top-color:{e["c"]}"></span><span style="color:{e["c"]};font-weight:700">{_esc(e["n"])} {int(e["v"]):,}' + (f' ({e["v"] / target * 100.0:.0f}%)' if target > 0 else '') + '</span></span>' for e in ext))
    cfg = json.dumps({'maxd': int(max_day), 'ideal': ideal, 'real': real, 'lm': lm_pts, 'proj': proj, 'ext': ext, 'today': int(tgl_akhir), 'target': target, 'h': int(h)})
    inner = f'<div class="card">{_hdr(title, subtitle)}<div>{chips}</div><div>{leg}</div><div id="cv" style="width:100%;height:{int(h)}px"></div></div>'
    tot_h = 104 + (14 if subtitle else 0) + int(h) + 6 + (22 if ext else 0)
    if parts: return inner + _CURVE_JS.replace('__CFG__', cfg), '', tot_h   # varian untuk panel (tabel + grafik)
    return _bsg_frame(inner, js=_CURVE_JS.replace('__CFG__', cfg)), tot_h


_RATIO_JS = r"""<script>(function(){
var CFG=__CFG__, wrap=document.getElementById(CFG.id), H=CFG.h;
function nice(x){var p=Math.pow(10,Math.floor(Math.log10(x||1)));var f=x/p;return (f<=1?1:f<=2?2:f<=5?5:10)*p;}
function fmt(v){return (Math.round(v*10)/10).toLocaleString('id-ID');}
function col(v){return v>=CFG.ideal?'#2563EB':(v>=0.85*CFG.ideal?'#D9480F':'#FF1F8E');}
function draw(Wo,tgt){
 var W=Wo||wrap.clientWidth||400, m={l:34,r:8,t:12,b:26}, iw=W-m.l-m.r, ih=H-m.t-m.b, D=CFG.maxd, slot=iw/D, bw=Math.max(2,slot*0.7);
 var mxv=CFG.ideal*1.25; CFG.day.forEach(function(v){if(v!==null&&v>mxv)mxv=v;}); CFG.cum.forEach(function(v){if(v!==null&&v>mxv)mxv=v;});
 var step=nice(mxv/4), top=Math.ceil(mxv*1.05/step)*step; function Y(v){return m.t+ih-Math.min(v,top)/top*ih;}
 var s='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" style="display:block;width:100%;height:auto">';
 for(var v=0; v<=top+1e-9; v+=step){var y=Y(v); s+='<line x1="'+m.l+'" x2="'+(W-m.r)+'" y1="'+y+'" y2="'+y+'" stroke="#8FA8F0" stroke-opacity=".5"/><text x="'+(m.l-5)+'" y="'+(y+4)+'" text-anchor="end" font-size="11" fill="#3B5BC8">'+fmt(v)+'%</text>';}
 for(var d=1; d<=D; d++){ var v=CFG.day[d-1], x=m.l+(d-1)*slot+(slot-bw)/2;
  if(v!==null){ s+='<rect x="'+x+'" y="'+Y(v)+'" width="'+bw+'" height="'+(Y(0)-Y(v))+'" fill="'+col(v)+'" fill-opacity=".85" rx="1.5"/>'; }
  if(d===1||d%3===0||d===D) s+='<text x="'+(m.l+(d-1)*slot+slot/2)+'" y="'+(H-8)+'" text-anchor="middle" font-size="11" fill="#3B5BC8">'+d+'</text>'; }
 s+='<line x1="'+m.l+'" x2="'+(W-m.r)+'" y1="'+Y(CFG.ideal)+'" y2="'+Y(CFG.ideal)+'" stroke="#334155" stroke-width="1.6" stroke-dasharray="5 3"/><text x="'+(W-m.r)+'" y="'+(Y(CFG.ideal)-4)+'" text-anchor="end" font-size="11" font-weight="700" fill="#334155">ideal '+fmt(CFG.ideal)+'%</text>';
 var p='', st=false; CFG.cum.forEach(function(v,i){ if(v===null) return; p+=(st?'L':'M')+(m.l+i*slot+slot/2)+','+Y(v); st=true; });
 if(p) s+='<path d="'+p+'" fill="none" stroke="#0F172A" stroke-width="2" stroke-linejoin="round"/>';
 s+='<rect id="ov_'+CFG.id+'" x="'+m.l+'" y="'+m.t+'" width="'+iw+'" height="'+ih+'" fill="transparent"/></svg>';
 if(tgt){tgt.innerHTML=s;return;}
 wrap.setAttribute('data-w',W); wrap.innerHTML=s;
 var ov=document.getElementById('ov_'+CFG.id);
 ov.addEventListener('mousemove',function(ev){
  var tip=document.getElementById('tip'), r=ov.getBoundingClientRect(), d=Math.floor((ev.clientX-r.left)/(r.width||1)*D)+1; d=Math.max(1,Math.min(D,d));
  var v=CFG.day[d-1], c=CFG.cum[d-1], t='<b>Tgl '+d+'</b><br>';
  t+= v===null ? 'Tidak ada data hari ini' : CFG.name+' harian: <b style="color:'+col(v)+'">'+fmt(v)+'%</b> ('+CFG.num[d-1]+' / '+CFG.den[d-1]+')';
  if(c!==null) t+='<br>Kumulatif s.d tgl '+d+': <b style="color:#0F172A">'+fmt(c)+'%</b>';
  tip.innerHTML=t; tip.style.opacity=1; var tx=ev.clientX+14, ty=ev.clientY+14; if(tx+tip.offsetWidth>window.innerWidth-6) tx=ev.clientX-tip.offsetWidth-14; tip.style.left=tx+'px'; tip.style.top=ty+'px';
 });
 ov.addEventListener('mouseleave',function(){var tip=document.getElementById('tip'); if(tip)tip.style.opacity=0;});
}
wrap._draw=draw; draw(); var _lw=0; setInterval(function(){var w=wrap.clientWidth; if(w&&w!==_lw){_lw=w; draw();}},400);
})();</script>"""

def bsg_chart_daily_ratio(title, name, num_by_day, den_by_day, ideal, tgl_akhir, max_day, uid, h=250, parts=True):
    """Grafik batang rasio HARIAN (num ÷ den per tanggal) + garis ideal + garis rasio kumulatif s.d tanggal berjalan."""
    D, T = int(max_day), int(tgl_akhir)
    day, cum, nums, dens, cn, cd = [], [], [], [], 0, 0
    for d in range(1, D + 1):
        n_, d_ = int(num_by_day.get(d, 0)), int(den_by_day.get(d, 0))
        nums.append(n_); dens.append(d_)
        if d <= T:
            cn += n_; cd += d_
            day.append(round(n_ / d_ * 100.0, 2) if d_ > 0 else None); cum.append(round(cn / cd * 100.0, 2) if cd > 0 else None)
        else: day.append(None); cum.append(None)
    tot = (cn / cd * 100.0) if cd > 0 else 0.0
    tcol = '#2563EB' if tot >= ideal else ('#D9480F' if tot >= 0.85 * ideal else '#FF1F8E')
    chips = (f'<span class="chip">Kumulatif <b style="color:{tcol}">{tot:.1f}%</b></span><span class="chip">Ideal <b>{ideal:.0f}%</b></span>'
             f'<span class="chip">{cn:,} / {cd:,}</span>')
    leg = ('<span class="lg"><span class="dot" style="background:#2563EB"></span>≥ ideal</span><span class="lg"><span class="dot" style="background:#D9480F"></span>≥ 85% ideal</span>'
           '<span class="lg"><span class="dot" style="background:#FF1F8E"></span>&lt; 85% ideal</span><span class="lg"><span class="dot" style="background:#0F172A"></span>Kumulatif</span>')
    bid = f'dr_{uid}'
    cfg = json.dumps({'id': bid, 'maxd': D, 'day': day, 'cum': cum, 'num': nums, 'den': dens, 'ideal': float(ideal), 'name': name, 'h': int(h)})
    inner = f'<div class="card">{_hdr(title, "")}<div>{chips}</div><div>{leg}</div><div id="{bid}" style="width:100%;height:{int(h)}px"></div></div>'
    tot_h = 104 + int(h) + 6
    if parts: return inner + _RATIO_JS.replace('__CFG__', cfg), '', tot_h
    return _bsg_frame(inner, js=_RATIO_JS.replace('__CFG__', cfg)), tot_h

# ---------------------------------------------------------------- 6. podium / leaderboard & insight otomatis ----


# ---------------------------------------------------------------- drill-down (fragment: tidak me-rerun seluruh halaman) ----
@_bsg_fragment

# ---------------------------------------------------------------- halaman "Ringkasan Visual" tab STU ----

# ---------------------------------------------------------------- grafik tambahan per tab ----


def bsg_render_master_kpi_cards(tot_d, ideal):
    """Kartu ringkas Master KPI dengan progress bar; warna status mengacu pada pace ideal tanggal berjalan."""
    g = lambda k: bsg_num(tot_d.get(k))
    pc = lambda r, t: (r / t * 100.0) if t > 0 else 0.0
    idl = float(ideal) if ideal else 100.0
    p_stu, p_max, p_mp, p_acc = pc(g('R. STU'), g('T. STU')), pc(g('R. MAXI'), g('T. MAXI')), pc(g('R. MP'), g('T. MP')), pc(g('R. ACC%'), g('T. ACC%'))
    pace = lambda p: bsg_stat_color(p, idl, 0.85 * idl)
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(bsg_card('🎯', 'KPI STU Dealer', f"{int(g('R. STU')):,} / {int(g('T. STU')):,}", f'<b>{p_stu:.1f}%</b> Tercapai · ideal {idl:.0f}%', pace(p_stu), min(p_stu, 100.0), idl), unsafe_allow_html=True)
    k2.markdown(bsg_card('🏍️', 'KPI MAXI & CLASSY', f"MAXI: {int(g('R. MAXI'))}/{int(g('T. MAXI'))}", f"<b>CLASSY: {int(g('R. CLASSY'))} / {int(g('T. CLASSY'))} Unit</b> · MAXI {p_max:.0f}%", pace(p_max), min(p_max, 100.0), idl), unsafe_allow_html=True)
    k3.markdown(bsg_card('👥', 'KPI MP & INCOMING', f"MP: {int(g('R. MP'))}/{int(g('T. MP'))}", f"<b>INC: {int(g('R. INC'))} / {int(g('T. INC'))} SPK</b> · MP {p_mp:.0f}%", pace(p_mp), min(p_mp, 100.0), idl), unsafe_allow_html=True)
    k4.markdown(bsg_card('✅', 'KPI ACC% & MYDR/GREV', f"ACC: {g('R. ACC%'):.1f}%", f"<b>Target ACC {g('T. ACC%'):.1f}% · MYDR: {int(g('R. MYDR'))}/{int(g('T. MYDR'))} | G.REV: {int(g('R. G REV'))}/{int(g('T. G REV'))}</b>", bsg_stat_color(p_acc, 100, 85), min(p_acc, 100.0), None), unsafe_allow_html=True)

# ====================================================================================================
# ============ PANEL GABUNGAN: tabel (kiri/atas) + grafik pendamping + tombol Copy/Download HD ========
# ====================================================================================================
_BSG_BASE_CSS = _BSG_FRAME.split('<style>')[1].split('__CSS__')[0]
_BSG_TIPJS = '<script>' + _BSG_FRAME.split('<div id="tip"></div>')[1].split('<script>')[1].split('</script>')[0] + '</script>'

_H2C_JS = """function h2cO(el){var r=el.getBoundingClientRect(),w=Math.ceil(r.width),h=Math.ceil(r.height);var k=Math.max(0.8,Math.min(2,Math.sqrt(14000000/Math.max(1,w*h))));return {backgroundColor:'#FFFFFF',scale:k,useCORS:true,logging:false,windowWidth:Math.max(w,1000),windowHeight:Math.max(h,600),scrollX:0,scrollY:0,onclone:h2cFix};}
function h2cFix(d){try{var v=d.defaultView||window,all=d.querySelectorAll('*');for(var i=0;i<all.length;i++){var e=all[i],cs=v.getComputedStyle(e);if(cs.backgroundImage&&cs.backgroundImage.indexOf('gradient')>-1){var r=e.getBoundingClientRect();if(r.width<1||r.height<1){e.style.setProperty('background-image','none','important');}}}}catch(x){}}"""   # HP: viewport tangkapan = lebar elemen (bukan lebar layar) + skala dibatasi agar canvas tidak melewati batas memori browser mobile

_PN_CSS = """
.pn-grid{display:grid;gap:12px;align-items:start}
.pn-charts{display:grid;gap:12px;min-width:0;grid-template-columns:minmax(0,1fr)}
.pn-table{min-width:0;overflow:hidden;border-radius:8px;border:1px solid #8FA8F0;background:#FFFFFF}
.pn-table div{margin:0;border:0;border-radius:0;overflow:visible}
.pn-table table{border-collapse:collapse;table-layout:auto;width:max-content;background:#FFFFFF;font-family:'Source Sans Pro','Segoe UI',Arial,sans-serif}
.pn-table th{background:#EAF0FF;color:#1E3A8A;font-weight:800;padding:5px 4px;border-bottom:1px solid #8FA8F0;border-right:1px solid #8FA8F0;text-align:right;white-space:normal;line-height:1.15;font-size:10.5px;width:auto}
.pn-table td{padding:4px 4px;border-bottom:1px solid #8FA8F0;border-right:1px solid #8FA8F0;text-align:right;white-space:nowrap;font-weight:700;font-size:12px;overflow:visible;width:auto}
.pn-table th:first-child,.pn-table td:first-child{text-align:left;white-space:normal;min-width:110px;max-width:135px;line-height:1.2;padding-left:7px;font-size:11.5px;width:auto;overflow:visible;text-overflow:clip}
.pn-table tr:hover td{background:rgba(67,24,255,0.07)}
.L-side .pn-grid{grid-template-columns:minmax(0,1.9fr) minmax(0,1fr)}
.L-side2 .pn-grid{grid-template-columns:minmax(0,1.7fr) minmax(0,1fr);align-items:stretch}
.L-side2 .pn-table td{font-size:13.5px;padding:5px 3px}
.L-side2 .pn-table th{font-size:11.5px;padding:6px 3px}
.L-side2 .pn-table th:first-child,.L-side2 .pn-table td:first-child{font-size:13px;max-width:150px;padding-left:7px}
.L-side2 .pn-table{align-self:stretch}
.L-stack .pn-grid{grid-template-columns:minmax(0,1fr)}
.L-stack .pn-charts{grid-template-columns:minmax(0,3fr) minmax(0,2fr)}
.L-eq .pn-charts{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.L-cmp .pn-table{width:fit-content;max-width:100%}
.L-mini .pn-charts .rk{height:22px;gap:6px}
.L-mini .pn-charts .rk-n{flex:0 0 44%;font-size:12.5px}
.L-mini .pn-charts .rk-t{height:8px;border-radius:4px}
.L-mini .pn-charts .rk-f{border-radius:4px}
.L-mini .pn-charts .rk-v{flex:0 0 46px;font-size:13px}
.L-mini .pn-charts .rk-m{top:-2px;bottom:-2px}
.L-mini .pn-charts>.card{padding:8px 9px 7px 9px}
.L-mini .pn-charts .ttl{font-size:13.5px}
.L-mini .pn-charts .sub{font-size:12px;margin:1px 0 4px 0}
.L-mini .pn-charts .lg{font-size:12px;margin:0 8px 3px 0}
.L-cmp .pn-table td{padding:3px 4px;font-size:12px}
.L-cmp .pn-table th{padding:4px 4px;font-size:10px;white-space:nowrap}
.L-cmp .pn-table th:first-child,.L-cmp .pn-table td:first-child{min-width:0;max-width:170px;white-space:nowrap;font-size:11.5px;padding-left:6px}
.L-tight .pn-table th{white-space:normal;padding:4px 3px;font-size:10.5px;line-height:1.1}
.L-tight .pn-table td{padding:3px 4px;font-size:11.5px}
.L-tight .pn-table th:first-child,.L-tight .pn-table td:first-child{min-width:0;max-width:112px;white-space:normal;font-size:10.5px;padding-left:5px}
.L-tight .pn-charts .rk-n{flex:0 0 40%;font-size:12.5px}
.L-tight .pn-charts .rk-v{flex:0 0 44px;font-size:13px}
.L-stretch .pn-grid{align-items:stretch}
.L-stretch .pn-charts{align-items:stretch}
.L-stretch .pn-charts>.card{display:flex;flex-direction:column;box-sizing:border-box}
.L-stretch .pn-charts>.card>.rk{height:auto;flex:1 1 22px;min-height:22px;max-height:46px}
.L-one .pn-charts{grid-template-columns:minmax(0,1fr)}
.L-one .pn-table td{font-size:13.5px;padding:6px 4px}
.L-one .pn-table th{font-size:11.5px;padding:7px 4px}
.L-one .pn-table th:first-child,.L-one .pn-table td:first-child{font-size:13px;max-width:300px;padding-left:8px}
.pn-charts:empty{display:none}
.L-stack3 .pn-grid{grid-template-columns:minmax(0,1fr)}
.L-stack3 .pn-charts{grid-template-columns:minmax(0,1.7fr) minmax(0,1fr) minmax(0,1fr)}
.L-stack3 .dw{flex-direction:column;align-items:center;gap:6px}
.L-stack3 .dlg{width:100%}
.L-stack3.L-leg .dw{flex-direction:row;align-items:center;gap:14px}
.L-stack3.L-leg .dlg{width:auto}
.pn-charts,.pn-bottom,.pn-sub{align-items:stretch}
.pn-bottom{display:grid;gap:12px;margin-top:12px;min-width:0}
.pn-left{min-width:0;display:flex;flex-direction:column;gap:0}
.pn-left .pn-bottom{margin-top:12px;flex:1}
.pn-sub{display:grid;gap:12px;min-width:0;height:100%;grid-auto-rows:1fr}
.pn-charts>.card,.pn-bottom>.card,.pn-sub>.card{display:flex;flex-direction:column;min-width:0;overflow:hidden}
.pn-charts .dw,.pn-bottom .dw,.pn-sub .dw{flex:1}
.L-leg .card>.rk{height:auto;flex:1 1 26px;max-height:56px}
.pn-bm{gap:12px}
.pn-bm .pn-sub{gap:8px}
.pn-bm .pn-sub>.card{padding:8px 9px 7px 9px}
.pn-bm .ttl{font-size:13.5px}
.pn-bm .rk{height:22px;gap:6px}
.pn-bm .rk-n{flex:0 0 44%;font-size:12.5px}
.pn-bm .rk-t{height:8px;border-radius:4px}
.pn-bm .rk-f{border-radius:4px}
.pn-bm .rk-v{flex:0 0 46px;font-size:13px}
.pn-bm .rk-m{top:-2px;bottom:-2px}
.pn-bm .lg{font-size:12px;margin:0 8px 3px 0}
.pn-b5{gap:8px}
.pn-b5>.card{padding:9px 9px 8px 9px}
.pn-b5 .ttl{font-size:13.5px}
.pn-b5 .sub{font-size:12px;margin:1px 0 6px 0}
.pn-b5 .lg{font-size:12px;margin:0 8px 4px 0}
.pn-b5 .rk{gap:5px}
.pn-b5 .rk-n{flex:0 0 33%;font-size:12.5px}
.pn-b5 .rk-v{flex:0 0 46px;font-size:13px}
.narrow .pn-bottom,.narrow .pn-sub{grid-template-columns:minmax(0,1fr) !important}
@media (max-width:1100px){.pn-b5{grid-template-columns:repeat(3,minmax(0,1fr)) !important}}
.L-charts .pn-grid{grid-template-columns:minmax(0,1fr)}
.L-charts .pn-charts{grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.narrow .pn-grid{grid-template-columns:minmax(0,1fr) !important}
.narrow .pn-charts{grid-template-columns:minmax(0,1fr) !important}
.cap-only{display:none}.cap .cap-only{display:block}.cap .nocap{display:none !important}.cap-btn .nocapb{display:none !important}
.cap *{animation:none !important;transition:none !important}
.pn-banner{background:linear-gradient(90deg, #4318FF 0%, #3B6BFF 100%);color:#fff;font-size:16px;font-weight:800;padding:10px 14px;border-radius:8px;margin-bottom:14px;letter-spacing:.3px}
.tb{display:flex;align-items:center;gap:8px;margin-top:8px;flex-wrap:wrap}
.btn{background:#EAF0FF;color:#1E3A8A;border:1px solid #8FA8F0;border-radius:6px;padding:6px 12px;font-size:12.5px;font-weight:600;cursor:pointer;font-family:inherit}
.btn:hover{background:#4318FF;border-color:#4318FF;color:#fff}
#st{font-size:12px;font-weight:600;margin-left:4px}
#hold{position:fixed;left:-99999px;top:0;width:__CAPW__px;background:#FFFFFF;padding:14px;z-index:-1}
"""

_PN_DOC = """<!DOCTYPE html><html><head><meta charset="utf-8">
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
<style>__BASE__
__PNCSS__
__CHARTCSS__</style></head><body>
<div id="fit"><div id="pn" class="pn __LAYOUT__">__CAPHDR__<div class="cap-only pn-banner">🐺 __TITLE__</div><div class="pn-grid"__GRIDSTYLE__>__TABLE__<div class="pn-charts"__CHSTYLE__>__CHARTS__</div></div>__BOTTOM__
__FOOTER__</div>
<div class="tb"><button class="btn" onclick="pnCap('copy')">📸 Copy (Tabel + Grafik · HD)</button><button class="btn" onclick="pnCap('jpg')">📥 Download JPG</button><span id="st"></span></div></div>
<div id="hold"></div><div id="tip"></div>__TIPJS__
<script>(function(){
__H2C__
var FN="__FNAME__";
function fitTables(root){root.querySelectorAll('.pn-table').forEach(function(w){var t=w.querySelector('table');if(!t)return;t.style.zoom=1;t.style.width='max-content';
 var nat=t.getBoundingClientRect().width,av=w.clientWidth;if(nat>av+1){t.style.zoom=(av/nat).toFixed(4);}else{t.style.width=av+'px';}});}
function fitCards(root){try{root.querySelectorAll('.pn-sub>.card,.pn-bottom>.card,.pn-charts>.card').forEach(function(c){c.style.zoom='';var w=c.getBoundingClientRect().width,B=270;if(w>0&&w<B-1){c.style.zoom=Math.max(0.92,w/B).toFixed(3);}});}catch(e){}
  try{var g={};root.querySelectorAll('.pn-sub>.card.nm-h,.pn-sub>.card.nm-1').forEach(function(c){var h=c.querySelector('.ttl-r');if(!h)return;h.style.minHeight='';});root.querySelectorAll('.pn-sub>.card.nm-h,.pn-sub>.card.nm-1').forEach(function(c){var h=c.querySelector('.ttl-r');if(!h)return;var k=c.offsetTop;(g[k]=g[k]||[]).push(h);});Object.keys(g).forEach(function(k){var m=0;g[k].forEach(function(h){m=Math.max(m,h.offsetHeight);});g[k].forEach(function(h){h.style.minHeight=m+'px';});});}catch(e){}}
function setFrameH(h){var fe=window.frameElement;if(!fe)return;var old=fe.getBoundingClientRect().height;if(Math.abs(old-h)<=2)return;var els=[],el=fe.parentElement,i=0;while(el&&el.children.length===1&&i<6){els.push(el);el=el.parentElement;i++;}els.forEach(function(e){e.style.height=h+'px';e.style.minHeight=h+'px';});fe.style.height=h+'px';fe.setAttribute('height',h);}
var _fh={n:0,last:0,max:0,t:Date.now()};
function fitHeight(){try{var c=document.getElementById('fit');var h=Math.ceil(c.getBoundingClientRect().height)+8;if(Math.abs(h-_fh.last)<=4)return;if(Date.now()-_fh.t>3000){_fh.t=Date.now();_fh.n=0;}_fh.max=Math.max(_fh.max,h);if(++_fh.n>6)h=_fh.max;_fh.last=h;setFrameH(h);}catch(e){}}
function stretch(root){try{if(!root.classList.contains('L-side2')||root.classList.contains('narrow'))return;var w=root.querySelector('.pn-table'),c=root.querySelector('.pn-charts'),t=w&&w.querySelector('table');if(!t||!c)return;
 var cells=t.querySelectorAll('td,th'),rows=t.querySelectorAll('tr');cells.forEach(function(x){x.style.paddingTop='';x.style.paddingBottom='';});
 var z=parseFloat(t.style.zoom)||1,th=t.getBoundingClientRect().height,ch=c.getBoundingClientRect().height,wb=w.offsetHeight-w.clientHeight;
 var ex=(ch-wb-th)/Math.max(1,rows.length)/z;if(!(ex>0.5))return;ex=Math.min(ex,28);
 cells.forEach(function(x){var cs=getComputedStyle(x);x.style.paddingTop=(parseFloat(cs.paddingTop)+ex/2)+'px';x.style.paddingBottom=(parseFloat(cs.paddingBottom)+ex/2)+'px';});}catch(e){}}
function layout(){var pn=document.getElementById('pn');var W=document.getElementById('fit').clientWidth;pn.classList.toggle('narrow',W<820);fitTables(pn);fitCards(pn);stretch(pn);fitHeight();}
var rt;window.addEventListener('resize',function(){clearTimeout(rt);rt=setTimeout(layout,80);});
layout();setTimeout(layout,250);setTimeout(layout,900);setTimeout(layout,2000);
try{if(window.ResizeObserver){var ro=new ResizeObserver(function(){clearTimeout(rt);rt=setTimeout(function(){fitCards(document.getElementById('pn'));stretch(document.getElementById('pn'));fitHeight();},60);});ro.observe(document.getElementById('fit'));}}catch(e){}
function redrawCharts(root){try{var o=document.getElementById('pn').querySelectorAll('[data-w]'),cl=root.querySelectorAll('[data-w]');for(var i=0;i<cl.length&&i<o.length;i++){if(typeof o[i]._draw==='function'){var W=Math.round(cl[i].getBoundingClientRect().width);if(W>40){o[i]._draw(W,cl[i]);cl[i].style.height='auto';cl[i].setAttribute('data-w',W);}}}}catch(e){}}   /* grafik digambar ulang sesuai lebar area tangkapan → tidak terpotong / membesar saat Copy dari HP */
async function svgFix(root){try{var list=Array.prototype.slice.call(root.querySelectorAll('svg.dc'));
 await Promise.all(list.map(function(sv){return new Promise(function(res){try{
  var vb=(sv.getAttribute('viewBox')||'0 0 200 200').split(/[ ,]+/),sz=Math.min(250,Math.max(120,Math.round(sv.getBoundingClientRect().width)||250));
  var c=sv.cloneNode(true);c.setAttribute('xmlns','http://www.w3.org/2000/svg');c.setAttribute('width',sz);c.setAttribute('height',sz);c.removeAttribute('class');c.removeAttribute('style');
  var xml=new XMLSerializer().serializeToString(c);
  var im=new Image();im.width=sz;im.height=sz;im.style.cssText='display:block;width:'+sz+'px;height:'+sz+'px;margin:0 auto;flex:none';
  im.onload=function(){sv.parentNode.replaceChild(im,sv);res();};im.onerror=function(){res();};
  im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(xml);
 }catch(e){res();}});}));}catch(e){}}
window.pnCap=async function(mode,sel){
 var st=document.getElementById(sel?'st2':'st');st.style.color='#F97316';st.textContent='Memproses gambar HD...';
 try{
  if(typeof html2canvas==='undefined')throw new Error('html2canvas belum termuat (cek koneksi internet)');
  var hold=document.getElementById('hold');hold.innerHTML='';
  var c=document.getElementById('pn').cloneNode(true);c.removeAttribute('id');c.classList.remove('narrow');c.classList.add('cap');c.classList.add('cap-btn');
  if(sel){var br=c.querySelector('.pn-btnrow');if(br){while(br.nextSibling)br.nextSibling.remove();br.remove();}}
  hold.appendChild(c);redrawCharts(c);fitTables(c);fitCards(c);c.querySelectorAll('.card').forEach(function(x){x.style.zoom='';});stretch(c);await svgFix(c);await new Promise(function(r){setTimeout(r,120);});
  var canvas=await html2canvas(hold,h2cO(hold));hold.innerHTML='';
  function dl(){var a=document.createElement('a');a.href=canvas.toDataURL('image/jpeg',0.95);a.download=FN+(sel?'_STU_SPK_ACC':'')+'.jpg';a.click();}
  if(mode==='copy'){canvas.toBlob(async function(blob){try{await navigator.clipboard.write([new ClipboardItem({'image/png':blob})]);
    st.style.color='#12A150';st.textContent='✅ Tabel + grafik disalin (HD). Siap Ctrl+V di WA/Word/Excel';}catch(e){dl();st.style.color='#12A150';st.textContent='📥 Browser membatasi clipboard, gambar diunduh sebagai JPG.';}
    setTimeout(function(){st.textContent='';},5000);},'image/png');}
  else{dl();st.style.color='#12A150';st.textContent='✅ '+FN+(sel?'_STU_SPK_ACC':'')+'.jpg berhasil diunduh!';setTimeout(function(){st.textContent='';},4500);}
 }catch(e){st.style.color='#DC2626';st.textContent='Gagal membuat gambar: '+e.message;}
};
window.pnCapRow=async function(mode,btn){
 var rw=btn.closest('.ty-rw'),idx=rw.getAttribute('data-rw'),nm=(rw.getAttribute('data-nm')||'baris').replace(/[^a-zA-Z0-9_-]/g,'_'),st=rw.querySelector('.rw-st');st.style.color='#F97316';st.textContent='Memproses gambar HD...';
 try{
  if(typeof html2canvas==='undefined')throw new Error('html2canvas belum termuat (cek koneksi internet)');
  var hold=document.getElementById('hold');hold.innerHTML='';
  var c=document.getElementById('pn').cloneNode(true);c.removeAttribute('id');c.classList.remove('narrow');c.classList.add('cap');
  var gr=c.querySelector('.pn-grid');if(gr)gr.remove();
  c.querySelectorAll('.ty-rw').forEach(function(x){if(x.getAttribute('data-rw')!==idx)x.remove();});
  hold.appendChild(c);fitCards(c);c.querySelectorAll('.card').forEach(function(x){x.style.zoom='';});await new Promise(function(r){setTimeout(r,120);});
  var canvas=await html2canvas(hold,h2cO(hold));hold.innerHTML='';
  function dl(){var a=document.createElement('a');a.href=canvas.toDataURL('image/jpeg',0.95);a.download=FN+'_'+nm+'.jpg';a.click();}
  if(mode==='copy'){canvas.toBlob(async function(blob){try{await navigator.clipboard.write([new ClipboardItem({'image/png':blob})]);
    st.style.color='#12A150';st.textContent='✅ Disalin (HD). Siap Ctrl+V';}catch(e){dl();st.style.color='#12A150';st.textContent='📥 Browser membatasi clipboard, gambar diunduh sebagai JPG.';}
    setTimeout(function(){st.textContent='';},5000);},'image/png');}
  else{dl();st.style.color='#12A150';st.textContent='✅ Diunduh';setTimeout(function(){st.textContent='';},4500);}
 }catch(e){st.style.color='#DC2626';st.textContent='Gagal membuat gambar: '+e.message;}
};
window.pnCapCard=async function(mode,btn){
 var card=btn.closest('.card'),st=card.querySelector('.rv-st');st.style.color='#F97316';st.textContent='Memproses gambar HD...';
 try{
  if(typeof html2canvas==='undefined')throw new Error('html2canvas belum termuat (cek koneksi internet)');
  var hold=document.getElementById('hold');hold.innerHTML='';
  var w=Math.max(1000,Math.round(card.getBoundingClientRect().width));hold.style.width=(w+28)+'px';
  var c=card.cloneNode(true);c.style.zoom='';c.style.width=w+'px';c.classList.add('cap');
  c.querySelectorAll('.nocap').forEach(function(x){x.remove();});
  hold.appendChild(c);await new Promise(function(r){setTimeout(r,120);});
  var canvas=await html2canvas(hold,h2cO(hold));hold.innerHTML='';hold.style.width='';
  function dl(){var a=document.createElement('a');a.href=canvas.toDataURL('image/jpeg',0.95);a.download=FN+'_Ulasan.jpg';a.click();}
  if(mode==='copy'){canvas.toBlob(async function(blob){try{await navigator.clipboard.write([new ClipboardItem({'image/png':blob})]);
    st.style.color='#12A150';st.textContent='✅ Tabel Ulasan disalin (HD). Siap Ctrl+V';}catch(e){dl();st.style.color='#12A150';st.textContent='📥 Browser membatasi clipboard, gambar diunduh sebagai JPG.';}
    setTimeout(function(){st.textContent='';},5000);},'image/png');}
  else{dl();st.style.color='#12A150';st.textContent='✅ '+FN+'_Ulasan.jpg berhasil diunduh!';setTimeout(function(){st.textContent='';},4500);}
 }catch(e){var h=document.getElementById('hold');h.innerHTML='';h.style.width='';st.style.color='#DC2626';st.textContent='Gagal membuat gambar: '+e.message;}
};
window.pnCapData=async function(sel,nocap){var hold=document.getElementById('hold');hold.innerHTML='';var c=document.getElementById('pn').cloneNode(true);c.removeAttribute('id');c.classList.remove('narrow');c.classList.add('cap');if(nocap)c.classList.add('cap-btn');   /* nocap=1: sembunyikan bagian bertanda nocapb (kurva) seperti tombol Copy HD */
  if(sel){var br=c.querySelector('.pn-btnrow');if(br){while(br.nextSibling)br.nextSibling.remove();br.remove();}}   /* sel=1: hanya bagian di atas tombol (mis. SPK & Leasing → kartu batang STU · SPK · ACC% saja) */
  hold.appendChild(c);redrawCharts(c);fitTables(c);fitCards(c);c.querySelectorAll('.card').forEach(function(x){x.style.zoom='';});stretch(c);await svgFix(c);await new Promise(function(r){setTimeout(r,150);});var canvas=await html2canvas(hold,h2cO(hold));hold.innerHTML='';return canvas.toDataURL('image/jpeg',0.95);};
})();</script></body></html>"""

def _pn_bottom_html(bottom, cols=None):
    """Baris grafik di BAWAH tabel+grafik utama. bottom: list item = chart (inner, css, tinggi) atau dict(group=[chart...], cols=n) untuk blok pie n kolom. Return (html, css, tinggi)."""
    htm, csl, hs = [], [], []
    for b in (bottom or []):
        if not b: continue
        if isinstance(b, dict):
            g = [c for c in b.get('group', []) if c]
            if not g: continue
            n = max(1, len(g)) if (BSG_ONE_ROW and not b.get('fixed')) else int(b.get('cols', 2)); rws = -(-len(g) // n)
            htm.append(f'<div class="pn-sub" style="grid-template-columns:{b.get("tpl") or f"repeat({n},minmax(0,1fr))"}">' + ''.join(c[0] for c in g) + '</div>')
            csl += [c[1] for c in g]
            if b.get('row_labels'):   # tiap baris type dibungkus sendiri + tombol Copy HD khusus baris itu
                _tp_ = b.get('tpl') or f'repeat({n},minmax(0,1fr))'; _rl_ = b['row_labels']; _rh_ = ''
                for _ri_ in range(rws):
                    _lb_ = str(_rl_[_ri_]) if _ri_ < len(_rl_) else f'Baris {_ri_ + 1}'
                    _rh_ += (f'<div class="ty-rw" data-rw="{_ri_}" data-nm="{_esc(_lb_)}">'
                             f'<div class="pn-sub" style="grid-template-columns:{_tp_}">' + ''.join(c[0] for c in g[_ri_ * n:(_ri_ + 1) * n]) + '</div></div>')
                htm[-1] = f'<div class="ty-wrap">{_rh_}</div>'
                hs.append(rws * max(c[2] for c in g) + (rws - 1) * 12)
            else: hs.append(rws * max(c[2] for c in g) + (rws - 1) * 12)
        else: htm.append(b[0]); csl.append(b[1]); hs.append(b[2])
    if not htm: return '', '', 0
    tpl = cols or f'repeat({len(htm)},minmax(0,1fr))'
    stacked = bool(cols) and cols.strip() == 'minmax(0,1fr)'   # beberapa blok disusun ke bawah (1 kolom)
    cls = ' pn-bm' if stacked else (' pn-b5' if len(htm) == 5 else '')
    return f'<div class="pn-bottom{cls}" style="grid-template-columns:{tpl}">' + ''.join(htm) + '</div>', '\n'.join(dict.fromkeys(csl)), (sum(hs) + 12 * (len(hs) - 1) if stacked else max(hs))

_PANEL_REG = {}   # nama_file → dokumen HTML panel yang dirender pada run ini

def bsg_panel(table_html, charts, layout, title, file_label, cap_header='', n_rows=0, cap_width=1480, footer_html='', bottom=None, bottom_cols=None, chart_cols=None, grid_cols=None, bottom_left=False, bottom_nocap=False):
    """charts: list (inner_html, css, tinggi). layout: 'side' (tabel kiri, grafik kanan) | 'stack' (tabel atas, grafik bawah) | 'charts' (hanya grafik)."""
    charts = [c for c in (charts or []) if c]
    bt_html, bt_css, bt_h = _pn_bottom_html(bottom, bottom_cols)
    if bottom_nocap and bt_html: bt_html = f'<div class="nocapb">{bt_html}</div>'   # bagian bawah (mis. kurva) tidak ikut gambar tombol Copy / Download HD
    css_all = '\n'.join(dict.fromkeys([c[1] for c in charts] + ([bt_css] if bt_css else [])))
    ch_html = ''.join(c[0] for c in charts)
    tbl = f'<div class="pn-table">{table_html}</div>' if table_html else ''
    th = 40 + 27 * max(1, n_rows) if table_html else 0
    if bottom_left and bt_html:   # grafik 'bottom' dipindah ke kolom kiri (di bawah tabel; bila tanpa tabel = satu-satunya isi kolom kiri)
        tbl = f'<div class="pn-left">{tbl}{bt_html}</div>'; th += bt_h + (12 if table_html else 0); bt_html, bt_h = '', 0
    if layout.startswith('side2'):   # grafik tersusun 2 kolom → tinggi = jumlah baris grafik, bukan jumlah semua grafik
        _gr = -(-len(charts) // 2) if charts else 0
        body_h = max(th, (_gr * max([c[2] for c in charts]) + (_gr - 1) * 12) if charts else 0)
    elif layout in ('sidecm', 'sidecmx'): body_h = max(th, max([c[2] for c in charts]) if charts else 0)   # grafik berjajar 1 baris di kanan tabel
    elif layout.startswith('side'): body_h = max(th, sum(c[2] + 12 for c in charts))
    elif layout.startswith('stack'): body_h = th + 12 + (max([c[2] for c in charts]) if charts else 0)
    else: body_h = max([c[2] for c in charts]) if charts else 0
    if bt_h: body_h += bt_h + 12
    doc = (_PN_DOC.replace('__BASE__', _BSG_BASE_CSS).replace('__PNCSS__', _PN_CSS.replace('__CAPW__', str(int(cap_width)))).replace('__CHARTCSS__', css_all)
           .replace('__LAYOUT__', {'side': 'L-side', 'side2': 'L-side L-side2', 'side2s': 'L-side L-side2 L-leg', 'stack': 'L-stack', 'stack_eq': 'L-stack L-eq', 'stack_c': 'L-stack L-cmp', 'side2c': 'L-side L-side2 L-cmp L-mini', 'side2d': 'L-side L-side2 L-cmp L-mini L-stretch', 'stackm': 'L-stack L-mini', 'stackmd': 'L-stack L-mini L-stretch', 'sidecm': 'L-side L-cmp L-mini L-tight', 'sidecmx': 'L-side L-cmp L-mini L-tight L-stretch', 'stack1': 'L-stack L-one', 'stack3': 'L-stack3', 'stack3s': 'L-stack3 L-leg', 'charts': 'L-charts'}.get(layout, 'L-stack')).replace('__CAPHDR__', f'<div class="cap-only" style="margin-bottom:12px">{cap_header}</div>' if cap_header else '')
           .replace('__TITLE__', _esc(title)).replace('__TABLE__', tbl).replace('__CHARTS__', ch_html).replace('__BOTTOM__', bt_html)
           .replace('__GRIDSTYLE__', (' style="' + (f'grid-template-columns:{grid_cols};' if grid_cols else '') + ('align-items:stretch' if bottom_left else '') + '"' if (grid_cols or bottom_left) else '')).replace('__CHSTYLE__', (f' style="grid-template-columns:{chart_cols}"' if chart_cols else '')).replace('__TIPJS__', _BSG_TIPJS)
           .replace('__H2C__', _H2C_JS).replace('__FNAME__', re.sub(r'[^a-zA-Z0-9_-]', '_', file_label)))
    doc = doc.replace('__FOOTER__', footer_html or '')
    _PANEL_REG[re.sub(r'[^a-zA-Z0-9_-]', '_', file_label)] = doc   # dipakai CREATE PPT untuk memotret panel
    return doc, int(body_h + 62 + (110 if footer_html else 0))


def bsg_panel_table(df_items, df_full, columns, name_col, metric_col, key_suffix, title_text, chart_fn=None, chart_args=(), layout='side', wrap_first=False, highlight_names=None, cap_header='', footer_html='', bottom_fn=None, bottom_args=(), bottom_cols=None, chart_cols=None, grid_cols=None, bottom_left=False, no_table=False, note_html='', bottom_nocap=False):
    """Tabel ringkas + grafik pendamping dalam SATU panel; tombol Copy/Download menangkap tabel dan semua grafik (HD)."""
    if df_full is None or df_full.empty: return
    if df_items is not None and name_col in df_items.columns: df_items = df_items[~df_items[name_col].map(is_hidden_koor)].reset_index(drop=True)   # Shop Manager: tetap dihitung, tidak ditampilkan
    if name_col in df_full.columns: df_full = df_full[~df_full[name_col].map(is_hidden_koor)].reset_index(drop=True)
    charts = []
    if chart_fn is not None:
        try: charts = [c for c in (chart_fn(*chart_args) or []) if c]
        except Exception as e: st.caption(f'⚠️ Grafik pendamping tidak dapat ditampilkan ({type(e).__name__}: {str(e)[:80]}).')
    bottom = []
    if bottom_fn is not None:
        try: bottom = [c for c in (bottom_fn(*bottom_args) or []) if c]
        except Exception as e: st.caption(f'⚠️ Grafik tambahan tidak dapat ditampilkan ({type(e).__name__}: {str(e)[:80]}).')
    dom_id = 'PN_' + re.sub(r'[^a-zA-Z0-9]', '_', key_suffix)
    tbl = '' if no_table else build_compact_html_string(df_items, df_full, columns, name_col, metric_col, dom_id, ultra_compact=True, title_text=None, highlight_names=highlight_names, wrap_first=wrap_first)
    if note_html and tbl: tbl += f'<div style="width:0;min-width:100%;box-sizing:border-box;margin-top:8px;">{note_html}</div>'   # catatan tepat di bawah tabel (lebar mengikuti tabel)
    doc, h = bsg_panel(tbl, charts, layout if (charts or layout.startswith('stack_c')) else 'stack', title_text, key_suffix, cap_header, n_rows=len(df_full) + (2 if (note_html and tbl) else 0), footer_html=footer_html, bottom=bottom, bottom_cols=bottom_cols, chart_cols=chart_cols, grid_cols=grid_cols, bottom_left=bottom_left, bottom_nocap=bottom_nocap)
    components.html(doc, height=h, scrolling=False)

def bsg_panel_charts(title, charts, file_label, chart_cols=None):
    charts = [c for c in charts if c]
    if not charts: return
    doc, h = bsg_panel('', charts, 'charts', title, file_label, chart_cols=chart_cols)
    components.html(doc, height=h, scrolling=False)

# ---------------------------------------------------------------- grafik pendamping tiap tabel ----


def bsg_render_reg_panel(sudah, belum, f_c, title, by_col='Koor', by_label='Koordinator', max_rows=10, grev=None, mydr=None, rt_c=None):
    """Pie sudah vs belum registrasi rating (KIRI) + grafik My Yamaha Dealer Rating (MYDR) di sebelah KANAN.
    by_col = 'Koor' → ranking per Koordinator/Counter; by_col = '_jb' (atau kolom dealer) → ranking per Dealer."""
    donut = bsg_chart_donut('Status Registrasi Rating (MYDR)', 'Persentase konsumen faktur yang sudah vs belum registrasi', [('Sudah Registrasi', sudah, '#12A150'), ('Belum Registrasi', belum, '#DC2626')], 'Konsumen', parts=True, keep_zero=True)
    rows = []
    if f_c is not None and not f_c.empty and by_col in f_c.columns and 'Status_Registrasi_Rating' in f_c.columns:
        for nm, g in f_c.groupby(by_col):
            n = clean_str(nm)
            if not n or n in ('NAN', 'NONE', 'LAIN-LAIN'): continue
            tot, sdh = len(g), int((g['Status_Registrasi_Rating'] == 'SUDAH REGISTRASI').sum())
            pc = sdh / tot * 100.0 if tot else 0.0
            rows.append({'name': n, 'val': pc, 'label': f'{pc:.1f}%', 'tip': f"<b>{_esc(n)}</b><br>Sudah registrasi <b>{sdh:,}</b> dari {tot:,} konsumen<br><b>{pc:.1f}%</b>"})
    rank = bsg_chart_rank('Y On Dealer Rating', f'Persentase konsumen yang sudah registrasi ({max_rows} teratas)', rows, ideal=None, fixed_color='#12A150', max_rows=max_rows, scale_max=100.0, parts=True)
    if by_col == 'Salesman_Clean' and f_c is not None and not f_c.empty and by_col in f_c.columns and 'Status_Registrasi_Rating' in f_c.columns:
        # dealer TANPA koordinator → per SALESMAN (yang punya faktur pada periode): capaian (sudah registrasi) di ujung KIRI batang, target di ujung KANAN.
        # Target MYDR = 40% dari STU salesman tsb (aturan yang sama dengan target MYDR di KPI); STU terlalu sedikit (target 0) → n/a.
        _sr_ = []
        for nm, g in f_c.groupby(by_col):
            n = clean_str(nm)
            if not n or n in ('NAN', 'NONE', 'LAIN-LAIN'): continue
            stu_, sdh_ = len(g), int((g['Status_Registrasi_Rating'] == 'SUDAH REGISTRASI').sum()); tg_ = int(round(stu_ * 0.40))
            pc_ = (sdh_ / tg_ * 100.0) if tg_ > 0 else None
            tip_ = (f"<b>{_esc(n)}</b><br>Sudah registrasi <b>{sdh_:,}</b> / Target {tg_:,} (40% x {stu_:,} STU)<br>Pencapaian <b>{pc_:.1f}%</b>" if pc_ is not None else f"<b>{_esc(n)}</b><br>Sudah registrasi {sdh_:,} dari {stu_:,} STU<br>Belum ada target (40% x {stu_:,} STU dibulatkan = 0)")
            _sr_.append({'name': n, 'val': pc_ if pc_ is not None else 0.0, 'a': sdh_, 'b': tg_, 'label': f'{pc_:.0f}%' if pc_ is not None else 'n/a', 'tip': tip_, 'n_w': 200, '_k': (pc_ if pc_ is not None else -1.0, sdh_)})
        if _sr_:
            _sr_.sort(key=lambda r_: r_['_k'], reverse=True)
            _ST_, _SA_ = sum(r_['b'] for r_ in _sr_), sum(r_['a'] for r_ in _sr_ if r_['b'] > 0); _SP_ = _SA_ / _ST_ * 100.0 if _ST_ else 0.0
            rank = bsg_chart_rank('Y On Dealer Rating', '', _sr_, keep_order=True, ideal=100.0, ideal_label='Target', parts=True, split='target', split_total=(_SA_, _ST_), total=f'{_SP_:.1f}%', total_color=bsg_stat_color(_SP_, 100.0, 85.0), max_rows=max_rows)
    if donut: donut = (donut[0].replace('<svg class="dc"', '<svg class="dc" style="max-width:150px"', 1), donut[1], max(200, donut[2] - 100))   # pie diperkecil
    if mydr:   # mydr: [(nama dealer, target MYDR, result MYDR)] → format sama dgn batang Google Review
        _gd_ = {n_: (t_, r_) for n_, t_, r_ in (grev or [])}
        _ord_ = sorted([n_ for n_, _t, _r in mydr], key=lambda n_: -((_gd_[n_][1] / _gd_[n_][0] * 100.0) if (n_ in _gd_ and _gd_[n_][0] > 0) else -1.0))
        _md_ = {n_: (t_, r_) for n_, t_, r_ in mydr}
        def _mrow(n_):
            t_, r_ = _md_[n_]
            if t_ > 0: return {'name': n_, 'val': r_ / t_ * 100.0, 'a': int(r_), 'b': int(t_), 'label': f'{r_ / t_ * 100.0:.0f}%', 'tip': f'<b>{_esc(n_)}</b><br>MYDR <b>{int(r_):,}</b> / Target {int(t_):,}<br>Pencapaian <b>{r_ / t_ * 100.0:.1f}%</b>'}
            return {'name': n_, 'val': 0.0, 'a': int(r_), 'b': 0, 'label': 'n/a', 'tip': f'<b>{_esc(n_)}</b><br>MYDR {int(r_):,} · belum ada target'}
        m_rows = [_mrow(n_) for n_ in _ord_]
        if m_rows:
            MT_, MR_ = sum(x_['b'] for x_ in m_rows), sum(x_['a'] for x_ in m_rows if x_['b'] > 0); MP_ = MR_ / MT_ * 100.0 if MT_ else 0.0
            rank = bsg_chart_rank('Y On Dealer Rating vs Target', '', m_rows, keep_order=True, ideal=100.0, ideal_label='Target', parts=True, split='target', split_total=(MR_, MT_), total=f'{MP_:.1f}%', total_color=bsg_stat_color(MP_, 100.0, 85.0))
    gr_c = None
    if grev:   # grev: [(nama dealer, target G REV, result G REV)] → batang pencapaian Google Review vs Target
        _gall_ = {n_: (t_, r_) for n_, t_, r_ in grev}
        _gord_ = sorted(_gall_, key=lambda n_: -((_gall_[n_][1] / _gall_[n_][0] * 100.0) if _gall_[n_][0] > 0 else -1.0))
        try: _sv_dl_ = (saved_kpi.get('dealer', {}) or {})
        except Exception: _sv_dl_ = {}
        def _gstart(n_):   # PATCH: START G REV dealer (isi manual di MASTER TARGET › KPI Dealer)
            e_ = _sv_dl_.get(n_)
            if e_ is None:
                try: e_ = next((v_ for k_, v_ in _sv_dl_.items() if _nrm_dlr(k_) == _nrm_dlr(n_)), None)
                except Exception: e_ = None
            return safe_int((e_ or {}).get(GREV_START_COL, 0))
        def _grow(n_):
            t_, r_ = _gall_[n_]; st_ = _gstart(n_)
            if t_ > 0:
                row_ = {'name': n_, 'val': r_ / t_ * 100.0, 'a': int(r_), 'b': int(t_), 'label': f'{r_ / t_ * 100.0:.0f}%', 'gap': int(r_) - int(t_), 'tip': f'<b>{_esc(n_)}</b><br>Google Review <b>{int(r_):,}</b> / Target {int(t_):,}<br>Gap <b>{int(r_) - int(t_):+,}</b><br>Pencapaian <b>{r_ / t_ * 100.0:.1f}%</b>'}
                if st_ > 0:   # kiri: START → total sekarang (START + result) · kanan: target = START + target tambahan
                    row_['a_txt'] = f'{st_:,} → {st_ + int(r_):,}'; row_['b_txt'] = f'{st_ + int(t_):,}'
                    row_['tip'] += f'<br>Start <b>{st_:,}</b> → total sekarang <b>{st_ + int(r_):,}</b><br>Target total <b>{st_ + int(t_):,}</b> (start + {int(t_):,})'
                return row_
            return {'name': n_, 'val': 0.0, 'a': int(r_), 'b': 0, 'label': 'n/a', 'tip': f'<b>{_esc(n_)}</b><br>Google Review {int(r_):,} · belum ada target'}
        g_rows = [_grow(n_) for n_ in _gord_]
        if g_rows and any(x_['b'] > 0 for x_ in g_rows):
            T_, R_ = sum(x_['b'] for x_ in g_rows), sum(x_['a'] for x_ in g_rows if x_['b'] > 0); P_ = R_ / T_ * 100.0 if T_ else 0.0
            gr_c = bsg_chart_rank('Google Review vs Target', '', g_rows, keep_order=True, ideal=100.0, ideal_label='Target', parts=True, split='target', split_total=(R_, T_), total=f'{P_:.1f}%', total_color=bsg_stat_color(P_, 100.0, 85.0))
    if gr_c:   # grafik batang Daily Google Review (tgl 1..31) tepat DI BAWAH Google Review vs Target, satu kolom kanan, selebar kolom
        try: dy_c = bsg_chart_grev_bars(_gord_)
        except Exception: dy_c = None
        if dy_c: gr_c = (f'<div style="display:flex;flex-direction:column;gap:12px;min-width:0;height:100%;box-sizing:border-box">{gr_c[0]}{dy_c[0]}</div>', '\n'.join(dict.fromkeys([gr_c[1], dy_c[1]])), gr_c[2] + 12 + dy_c[2])
    try: my_c = bsg_chart_mydr_bars(rt_c)   # Y On Daily Rating (tgl 1..31, dari file Rating kolom Tgl Input Rating) di bawah ranking, kolom kiri
    except Exception: my_c = None
    if my_c: rank = (f'<div style="display:flex;flex-direction:column;gap:12px;min-width:0;height:100%;box-sizing:border-box">{rank[0]}{my_c[0]}</div>', '\n'.join(dict.fromkeys([rank[1], my_c[1]])), rank[2] + 12 + my_c[2]) if rank else my_c
    if gr_c: bsg_panel_charts(f'Registrasi Rating MYDR — {title}', [rank, gr_c], 'Registrasi_MYDR_' + str(title), chart_cols='repeat(2,minmax(0,1fr))')   # tanpa pie: batang MYDR di kiri, Google Review di kanan
    else: bsg_panel_charts(f'Registrasi Rating MYDR — {title}', [rank], 'Registrasi_MYDR_' + str(title), chart_cols='minmax(0,720px)')


# ====================================================================================================
# ============ ARSIP DATA: EXPORT (semua data & pengaturan → 1 file .zip) & IMPORT (buka dashboard lama) ===
# ====================================================================================================
_ARSIP_JSON = ['dealer_targets_saved.json', 'koor_targets_saved.json', 'kpi_targets_saved.json', 'libur_nasional.json', 'kpi_dashboard_manual.json', 'md_targets_saved.json']

def _wib_now(): return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
def _closing_day(): return _wib_now().day == 1   # tgl 1 (WIB) = hari closing: data yang dibaca = closing bulan sebelumnya; tarikan & update data baru berhenti, normal lagi tgl 2
CLOSING_NOTE = '🔒 Tgl 1 = hari closing: dashboard menampilkan data closing bulan lalu, tarikan/update data baru dihentikan. Normal kembali mulai tgl 2.'

def bsg_build_export_zip(info):
    """Kemas seluruh file sumber (saved_raw_files) + pengaturan target/libur/KPI manual + manifest ke 1 file zip.
    API key (ai_config.json) SENGAJA tidak ikut diekspor."""
    import io, zipfile
    buf, n_files, now = io.BytesIO(), 0, _wib_now()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for root, _d, files in os.walk(UPLOAD_DIR):
            for fn in files:
                fp = os.path.join(root, fn)
                z.write(fp, 'saved_raw_files/' + os.path.relpath(fp, UPLOAD_DIR).replace(os.sep, '/')); n_files += 1
        for nm in _ARSIP_JSON:
            fp = _ABS(nm)
            if os.path.exists(fp): z.write(fp, nm); n_files += 1
        man = {'app': 'BUSHIDO ANALYSIS', 'format': 1, 'exported_at': now.strftime('%d %b %Y, %H:%M WIB'), 'jumlah_file': n_files}
        man.update(info or {})
        z.writestr('manifest.json', json.dumps(man, ensure_ascii=False, indent=2))
    name = f"BUSHIDO_Arsip_{re.sub(r'[^A-Za-z0-9]+', '_', str(man.get('periode', 'Data')))}_Tgl{man.get('tanggal_akhir', '')}_{now.strftime('%Y%m%d_%H%M')}.zip"
    return buf.getvalue(), name

def bsg_import_archive(upfile, max_bytes=1_500_000_000):
    """Ekstrak arsip ke folder sementara (aman dari zip-slip) lalu arahkan path metadata ke folder itu. Return (folder, manifest)."""
    import zipfile, tempfile, shutil
    with zipfile.ZipFile(upfile) as z:
        if 'manifest.json' not in z.namelist(): raise ValueError('bukan file arsip BUSHIDO (manifest.json tidak ditemukan)')
        man = json.loads(z.read('manifest.json').decode('utf-8'))
        if sum(m.file_size for m in z.infolist()) > max_bytes: raise ValueError('ukuran arsip terlalu besar')
        dest = tempfile.mkdtemp(prefix='bushido_arsip_'); root = os.path.normpath(dest) + os.sep
        for m in z.infolist():
            if m.is_dir(): continue
            target = os.path.normpath(os.path.join(dest, m.filename))
            if not target.startswith(root): continue
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(m) as src, open(target, 'wb') as out: shutil.copyfileobj(src, out)
    mp = os.path.join(dest, 'saved_raw_files', 'metadata.json')
    if os.path.exists(mp):
        try:
            with open(mp, 'r') as fp: meta = json.load(fp)
            for k, v in meta.items():
                if not isinstance(v, dict): continue
                if v.get('saved_path'): v['saved_path'] = os.path.join(dest, 'saved_raw_files', os.path.basename(str(v['saved_path']).replace('\\', '/')))
                if isinstance(v.get('saved_paths'), list):
                    sub = 'database_files' if k == 'database_multi' else ('database_lm_files' if k == 'database_lm_multi' else ('rating_files' if k == 'rating_multi' else ''))
                    v['saved_paths'] = [os.path.join(dest, 'saved_raw_files', sub, os.path.basename(str(p).replace('\\', '/'))) for p in v['saved_paths']]
            with open(mp, 'w') as fp: json.dump(meta, fp)
        except Exception: pass
    return dest, man

def bsg_arsip_reset():
    import shutil
    old = st.session_state.get('arsip_dir')
    if old and os.path.isdir(old): shutil.rmtree(old, ignore_errors=True)
    for k in ('arsip_dir', 'arsip_meta', 'arsip_sig', 'arsip_name'): st.session_state.pop(k, None)

def bsg_arsip_activate(upfile):
    import shutil
    dest, man = bsg_import_archive(upfile)
    old = st.session_state.get('arsip_dir')
    if old and old != dest and os.path.isdir(old): shutil.rmtree(old, ignore_errors=True)
    st.session_state.update({'arsip_dir': dest, 'arsip_meta': man, 'arsip_sig': f'{upfile.name}_{upfile.size}', 'arsip_name': upfile.name, 'arsip_show_import': False})
    bsg_toast('Arsip dibuka: ' + str(man.get('periode', '')), '📦')


# ====================================================================================================
# ============ CREATE PPT: isi OTOMATIS kolom CONDITION pada TEMPLATE_PPT_DEALER_DENGAN_KOORDINATOR.pptx / TEMPLATE_PPT_DEALER_NON_KOORDINATOR.pptx ===============
# Hanya kolom CONDITION (+ nama dealer / koordinator / counter pada cover & slide pembatas, ).
# Tabel RECRUITMENT dibiarkan kosong sesuai template (tidak diolah app / AI). Gambar dashboard, PROBLEM, PERBAIKAN, TARGET PERBAIKAN & TIME LINE diisi manual.
# Butuh library `python-pptx` (requirements.txt). Fungsi di blok ini tidak memakai Streamlit.
# ====================================================================================================
_TPL_KOOR, _TPL_NON = 'TEMPLATE_PPT_DEALER_DENGAN_KOORDINATOR.pptx', 'TEMPLATE_PPT_DEALER_NON_KOORDINATOR.pptx'   # dealer yang punya Koordinator vs dealer tanpa Koordinator (hanya Counter)
_TPL_SAMPLE_DEALERS = ('SIP PANJI', 'SIP A. YANI', 'SIP SRONO')   # nama dealer contoh pada cover / slide pembatas kedua template (nama di cover template juga otomatis dikenali)
_KN = 'KOOR / COUNTER / DEALER'

def _act_vals(d_x):   # (DB, HOT, DB Q, STU, STU%) -- level modul, dipakai _ppt_scope & tabel Analisa/Action Plan
    n_db = len(d_x); n_hot = int(d_x['Data_Type_Clean'].isin(['DEAL PROSPECT', 'SEAL PROSPECT']).sum()) if (n_db and 'Data_Type_Clean' in d_x.columns) else 0
    n_stu = int((d_x['STU'] == 'STU').sum()) if (n_db and 'STU' in d_x.columns) else 0
    return n_db, n_hot, (n_hot / n_db * 100.0 if n_db else 0.0), n_stu, (n_stu / n_db * 100.0 if n_db else 0.0)

def _ppt_san(x): return re.sub(r'[^A-Za-z0-9]+', '_', str(x)).strip('_')

def _ppt_find_template(tpl_name):
    """Cari template di folder app.py (repo GitHub), folder kerja, atau ./templates. Return path / None."""
    cands = []
    try: cands.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), tpl_name))
    except NameError: pass
    cands += [os.path.join(os.getcwd(), tpl_name), os.path.join(os.getcwd(), 'templates', tpl_name)]
    return next((p_ for p_ in cands if os.path.isfile(p_)), None)

# ---------------------------------------------------------------------------------------------------
# Data: hitung ulang angka dealer (atau satu koordinator / counter) — rumus & data sama dengan Dashboard Dealer
# ---------------------------------------------------------------------------------------------------
def _ppt_ent_target(e, saved_tk):
    """Target STU koordinator / counter untuk CREATE PPT = SAMA PERSIS dengan Dashboard Dealer & notif Ringkasan Perform: kolom T. STU di MASTER KPI (tersimpan → target koor → default 25 koor / 20 counter). Semua target bergantung pada Master Target KPI."""
    try: return safe_int(master_kpi_stu_target(e))
    except Exception: return get_koor_or_counter_target(e, saved_tk)

def _ppt_notif_frames(dealer):
    """Data pembanding Fokus yang SAMA dengan notif Ringkasan Perform Dealer (Dashboard Dealer): Faktur apa adanya, Database semua dealer MDS, Nota dari file asli, SPK apa adanya (tidak difilter Database). Return (F, F_lm, N, D, S, S_lm)."""
    g = globals(); dl_ = str(dealer).strip().upper()
    def _cur(df_x, dcol, lm=False):
        if df_x is None or not hasattr(df_x, 'empty') or df_x.empty or dcol not in df_x.columns or 'hari' not in df_x.columns or 'bulan' not in df_x.columns: return pd.DataFrame()
        d_ = df_x[df_x[dcol].astype(str).str.strip().str.upper() == dl_]
        m_, y_ = (g['last_month'], g['last_month_year']) if lm else (g['current_month'], g['current_year'])
        d_ = d_[(d_['bulan'] == m_) & (d_['tahun'] == y_)]
        return d_[d_['hari'] <= (g.get('tanggal_akhir_lm', g['tanggal_akhir']) if lm else g['tanggal_akhir'])]
    try: N_ = _cur(_jb_read_nota(g['path_nota'], get_file_mtime(g['path_nota']), get_file_mtime(g['path_lookup'])), '_jb') if g.get('path_nota') else pd.DataFrame()
    except Exception: N_ = pd.DataFrame()
    F_all = g.get('df_faktur_all')
    return (_cur(F_all, 'Nama Dealer'), _cur(F_all, 'Nama Dealer', True), N_, _cur(g.get('df_database_alldlr'), 'Nama_Dealer_Clean'),
            _cur(g.get('df_spk_alldlr'), 'Nama_Dealer_SPK'), _cur(g.get('df_spk_alldlr'), 'Nama_Dealer_SPK', True))

def _ppt_scope(dealer, koor=None):
    g = globals(); saved_td, saved_tk = load_json(TARGET_DEALER_FILE), load_json(TARGET_KOOR_FILE)
    cdn = 'Nama Dealer' if (g.get('df_nota') is not None and 'Nama Dealer' in g['df_nota'].columns) else 'Dealer'
    label = koor or dealer
    def _sel(df, dcol, kcol='Koor'):
        if df is None or not hasattr(df, 'empty') or df.empty or dcol not in df.columns: return pd.DataFrame()
        d_ = df[df[dcol] == dealer]
        if koor and kcol in d_.columns: d_ = d_[d_[kcol] == koor]
        return d_
    f_c, f_l = _sel(g.get('df_fak_curr_g'), 'Nama Dealer'), _sel(g.get('df_fak_lm_g'), 'Nama Dealer')
    n_c, n_t = _sel(g.get('df_nota_curr_g'), cdn), _sel(g.get('df_nota_tod_g'), cdn)
    db_c = _sel(g.get('df_db_curr_g'), 'Nama_Dealer_Clean')
    s_c, s_l = _sel(g.get('df_spk_curr_g'), 'Nama_Dealer_SPK', 'Koor_SPK'), _sel(g.get('df_spk_lm_g'), 'Nama_Dealer_SPK', 'Koor_SPK')
    def _ek(df, e, col='Koor'): return df[df[col] == e] if (df is not None and not df.empty and col in df.columns) else pd.DataFrame()
    def _cnt(df, col, val): return int((df[col] == val).sum()) if (df is not None and not df.empty and col in df.columns) else 0
    if koor: tgt = _ppt_ent_target(koor, saved_tk)
    else: tgt = master_kpi_dealer_target(dealer) or (safe_int(saved_td.get(dealer, 0)) if dealer in daftar_dealer else safe_int(_tj_nonkor().get(_nrm_dlr(dealer), 0)))
    r_p = calc_sales_row(label, _KN, tgt, f_c, f_l, n_c, n_t); r_pr = calc_proses_row(label, _KN, db_c, len(f_c), n_c); r_s = calc_leasing_row(label, s_c, s_l, _KN)

    ents = set()   # koordinator & counter milik dealer ini
    for ds, dc, kc in [(g.get('df_faktur'), 'Nama Dealer', 'Koor'), (g.get('df_nota'), cdn, 'Koor'), (g.get('df_database'), 'Nama_Dealer_Clean', 'Koor'), (g.get('df_spk'), 'Nama_Dealer_SPK', 'Koor_SPK')]:
        d_ = _sel(ds, dc, kc)
        if not d_.empty and kc in d_.columns: ents.update(clean_str(v) for v in d_[kc].dropna().unique() if clean_str(v) and clean_str(v) not in ['NAN', 'NONE', 'LAIN-LAIN'])
    nfr_ = None
    notif_k, notif_c, notif_all = [], [], None   # urutan Fokus PERSIS seperti notif Ringkasan Perform Dealer (Fokus Koordinator / Perform Counter) — hanya level dealer
    if not koor:
        try:
            Fn_, Fnl_, Nn_, Dn_, Sn_, Snl_ = nfr_ = _ppt_notif_frames(dealer)
            nn_ = sorted({clean_str(k_) for d_x in (Fn_, Dn_) if (d_x is not None and not d_x.empty and 'Koor' in d_x.columns) for k_ in d_x['Koor'].dropna().unique()} - set(_FOK_BAD))
            nn_ = [k_ for k_ in nn_ if not is_hidden_koor(k_)]
            rk_ = bsg_focus_rows('Koor', nn_, master_kpi_stu_target, Fn_, Fnl_, Nn_, Dn_, Sn_, Snl_, persen_desimal)
            notif_k = [x_['n'] for x_ in rk_ if not x_['n'].startswith('COUNTER')]; notif_c = [x_['n'] for x_ in rk_ if x_['n'].startswith('COUNTER')]
            notif_all = set(nn_)
        except Exception: notif_k, notif_c, notif_all = [], [], None
    ent_p = []
    for e in sorted(ents):
        rp_ = calc_sales_row(e, _KN, _ppt_ent_target(e, saved_tk), _ek(f_c, e), _ek(f_l, e), _ek(n_c, e), _ek(n_t, e))
        if rp_['STU'] == 0 and rp_['NOTA'] == 0 and rp_['STU LM'] == 0 and (notif_all is None or e not in notif_all): continue   # tanpa aktivitas & tidak ada di daftar Fokus notif → tidak ditampilkan
        ent_p.append(rp_)
    ent_p = [r_ for r_ in ent_p if not is_hidden_koor(r_[_KN])]   # Shop Manager tidak ditampilkan
    try:   # terlemah di depan: urutan screening Fokus (sama dgn Dashboard Dealer) — STU vs Target → NOTA vs Target → NOTA vs STU LM → SPK vs SPK LM → ACC% vs ACC% LM → DB Quality → Jumlah DB → Jumlah Salesman
        _fo_k = {x_['n']: i_ for i_, x_ in enumerate(bsg_focus_rows('Koor', [r_[_KN] for r_ in ent_p], lambda e_: _ppt_ent_target(e_, saved_tk), f_c, f_l, n_c, db_c, s_c, s_l, persen_desimal))}
        ent_p.sort(key=lambda r_: _fo_k.get(r_[_KN], 10 ** 6))
    except Exception: ent_p.sort(key=lambda r_: (r_['_pct'], r_['STU']))   # cadangan: urutan lama (pencapaian terendah)

    sm_set = set()   # salesman (hanya yang masih ada di Database)
    for ds in [f_c, n_c, db_c, s_c]:
        if not ds.empty and 'Salesman_Clean' in ds.columns: sm_set.update(clean_str(v) for v in ds['Salesman_Clean'].dropna().unique() if clean_str(v) and clean_str(v) not in ['NAN', 'NONE', 'TOTAL'])
    dbg = g.get('df_database'); act_sm = set(clean_str(v) for v in dbg['Salesman_Clean'].dropna().unique() if clean_str(v)) if (dbg is not None and not dbg.empty and 'Salesman_Clean' in dbg.columns) else set()
    if act_sm: sm_set = {m for m in sm_set if m in act_sm}
    sm_rows = []
    for sm in sorted(sm_set):
        tg_ = get_auto_sales_target(sm); stu = _cnt(f_c, 'Salesman_Clean', sm); sdb = _ek(db_c, sm, 'Salesman_Clean'); sspk = _ek(s_c, sm, 'Salesman_Clean')
        db_v, hot_v = len(sdb), _cnt(sdb, 'Data_Type_Clean', 'DEAL PROSPECT'); acc_v, rej_v = _cnt(sspk, 'Status_SPK_Clean', 'DISETUJUI'), _cnt(sspk, 'Status_SPK_Clean', 'DITOLAK')
        sm_rows.append(dict(name=sm, target=tg_, stu=stu, pct=(stu / tg_ * 100.0 if tg_ > 0 else 0.0), avg_db=db_v / hari_aktif, db=db_v, hot=hot_v, dbq=(hot_v / db_v * 100.0 if db_v else 0.0),
                            spk=len(sspk), acc=(acc_v / (acc_v + rej_v) * 100.0 if (acc_v + rej_v) else 0.0), stup=(stu / db_v * 100.0 if db_v else 0.0)))
    try:   # salesman terlemah di depan: urutan screening Fokus yang sama
        _fo_s = {x_['n']: i_ for i_, x_ in enumerate(bsg_focus_rows('Salesman_Clean', [r_['name'] for r_ in sm_rows], lambda n_: get_auto_sales_target(n_), f_c, f_l, n_c, db_c, s_c, s_l, persen_desimal))}
        sm_rows.sort(key=lambda r_: _fo_s.get(r_['name'], 10 ** 6))
    except Exception: sm_rows.sort(key=lambda r_: (0 if r_['target'] > 0 else 1, r_['pct'], r_['stu'], r_['db']))
    if nfr_ is not None:   # level dealer: salesman terlemah = SAMA dengan notif Fokus Salesman (DB >= 2, bukan counter, data Nota/SPK sama dgn Dashboard Dealer)
        try:
            Fn_, Fnl_, Nn_, Dn_, Sn_, Snl_ = nfr_
            cnt_s = Dn_['Salesman_Clean'].map(clean_str).value_counts().to_dict() if (Dn_ is not None and not Dn_.empty and 'Salesman_Clean' in Dn_.columns) else {}
            sn_ = sorted(n_ for n_, v_ in cnt_s.items() if n_ not in _FOK_BAD and v_ >= 2 and not is_counter_personnel(n_))
            pos_s = {x_['n']: i_ for i_, x_ in enumerate(bsg_focus_rows('Salesman_Clean', sn_, lambda n_: get_auto_sales_target(n_), Fn_, Fnl_, Nn_, Dn_, Sn_, Snl_, persen_desimal))}
            sm_rows.sort(key=lambda r_: pos_s.get(r_['name'], 10 ** 6))   # sort stabil: yang di luar daftar notif tetap urutan semula
        except Exception: pass

    is_counter = bool(koor) and str(koor).upper().startswith('COUNTER')   # COUNTER: Walk In 60% | Media Sosial 30% | Event 7% | Service 3%
    ACT = {'WALKIN': 60, 'MEDIASOSIAL': 30, 'EVENT': 7, 'SERVICE': 3} if is_counter else {'EVENT': 30, 'WALKIN': 20, 'MEDIASOSIAL': 25, 'EVENTNONNACS': 10, 'KUNJUNGANRUMAH': 10, 'SERVICE': 5}
    def _pct_of(nm):
        a_n = alnum_str(nm)
        if a_n in ACT: return ACT[a_n]
        if 'SOSMED' in a_n or 'MEDIASOSIAL' in a_n: return 30 if is_counter else 25
        return None if is_counter else (10 if 'NONNACS' in a_n else None)
    def _act_rows(db_df, grp, with_target):
        out = []
        for gv in grp.unique():
            v = _act_vals(db_df[grp == gv]); r_ = dict(name=str(gv), db=v[0], hot=v[1], dbq=v[2], stu=v[3], stup=v[4], target=None, ach=None)
            pc = _pct_of(gv) if with_target else None
            if pc is not None: r_['target'] = int(round(safe_int(r_p['TARGET']) * pc / 100.0)); r_['ach'] = (v[3] / r_['target'] * 100.0 if r_['target'] > 0 else 0.0)
            out.append(r_)
        return sorted(out, key=lambda r_: -r_['db'])
    pt_rows, sub_rows, sub_pt = [], [], ''
    if db_c is not None and not db_c.empty and db_c.shape[1] >= 8:
        pt_g = db_c.iloc[:, 6].apply(lambda v: clean_str(v) or '(KOSONG)'); st_g = db_c.iloc[:, 7].apply(lambda v: strip_sub_code(v) or '(KOSONG)')
        pt_rows = _act_rows(db_c, pt_g, True)
        if pt_rows:
            sub_pt = next((r_['name'] for r_ in pt_rows if alnum_str(r_['name']) == 'EVENT'), pt_rows[0]['name'])
            sub_rows = _act_rows(db_c[pt_g == sub_pt], st_g[pt_g == sub_pt], False)

    TYPE_TGT = {'AT PREMIUM': 60, 'AT CLASSY': 25, 'AT LPM': 10, 'MOPED': 3, 'OTHERS': 2}
    def _grp(d_x):
        if d_x is None or d_x.empty or 'Type_Clean' not in d_x.columns: return d_x
        d_x = d_x.copy(); _tc_ = merge_classy(d_x['Type_Clean']); d_x['Type_Grp'] = _tc_.where(_tc_.isin(['AT PREMIUM', 'AT CLASSY', 'AT LPM', 'MOPED']), 'OTHERS'); return d_x
    typ_rows = []
    try:
        _, df_tf, _t = build_type_table(_grp(f_c), _grp(f_l), _grp(db_c), _grp(s_c), [(k, 'Type_Grp', 'Type_Grp', 'Type_Grp') for k in TYPE_TGT], 'TYPE', tot_label='TOTAL', sort_by_growth=True)
        if df_tf is not None and not df_tf.empty:
            for r_ in df_tf.to_dict('records'):
                if r_['TYPE'] == 'TOTAL': continue
                tg_ = int(round(safe_int(r_p['TARGET']) * TYPE_TGT.get(r_['TYPE'], 0) / 100.0)); r_['TARGET'] = tg_; r_['ACHIEV'] = (safe_int(r_['STU']) / tg_ * 100.0 if tg_ > 0 else 0.0); typ_rows.append(r_)
    except Exception: pass
    lsg_stu = {l_: _cnt(f_c, 'Leasing_Faktur_Clean', l_) for l_ in ['BAF', 'ADIRA', 'SOF', 'IMFI', 'CASH']}
    return dict(label=label, koor=koor, dealer=dealer, r_p=r_p, r_pr=r_pr, r_s=r_s, ent_p=ent_p, notif_k=notif_k, notif_c=notif_c, sm=sm_rows, pt=pt_rows, sub=sub_rows, sub_pt=sub_pt, typ=typ_rows, lsg_stu=lsg_stu)

# ---------------------------------------------------------------------------------------------------
# Teks kolom CONDITION — tiap fungsi mengembalikan list (label, isi condition) sesuai urutan baris tabel template
# ---------------------------------------------------------------------------------------------------
_NO_DATA = 'Tidak ada data pada periode ini.'

def _cx_dbq(S):
    pr = S['r_pr']; db, hot, stu, mp = int(pr['DB']), int(pr['HOT']), int(pr['STU']), int(pr['JML MP'])
    return [('DB QUALITY:', f"DB {db:,} dengan HOT {hot:,} → DB Q {bsg_num(pr['DB Q']):.1f}% (ideal 30%); STU {stu:,} → STU% {bsg_num(pr['STU%']):.1f}% (ideal 10%); input {bsg_num(pr['AVG DB']):.1f} DB/MP/hari oleh {mp} MP.")]

def _cx_gap(r_): return -max(0, math.ceil(r_['db'] * 0.1 - 1e-9) - r_['stu'])   # urut: potensi STU yang belum terkonversi terbesar dulu

def _cx_sub(S, n=3, with_media=False, lbl='SUB PROSPECT', media_lbl='MEDIA SOSIAL:'):
    rows_ = sorted([r_ for r_ in S['sub'] if r_['db'] > 0], key=lambda r_: (_cx_gap(r_), -r_['db']))[:n]
    out = [(f'{lbl} {i}:', f"{S['sub_pt']} › {r_['name']}: DB {r_['db']}, HOT {r_['hot']} (DB Q {r_['dbq']:.1f}%), STU {r_['stu']} (STU% {r_['stup']:.1f}%).") for i, r_ in enumerate(rows_, 1)]
    out += [(f'{lbl} {i}:', _NO_DATA) for i in range(len(out) + 1, n + 1)]
    if with_media:
        mr = next((r_ for r_ in S['pt'] if 'SOSMED' in alnum_str(r_['name']) or 'MEDIASOSIAL' in alnum_str(r_['name'])), None)
        tg = (f" target {mr['target']} STU, realisasi {mr['stu']} ({mr['ach']:.1f}%)" if mr and mr['target'] else '')
        out.append((media_lbl, f"Media Sosial:{tg} DB {mr['db']}, HOT {mr['hot']} (DB Q {mr['dbq']:.1f}%), STU {mr['stu']} (STU% {mr['stup']:.1f}%)." if mr else _NO_DATA))
    return out

def _cx_salesman(S, n=3):
    cand = [r_ for r_ in S['sm'] if r_['target'] > 0 and not is_counter_personnel(r_['name'])] or [r_ for r_ in S['sm'] if r_['target'] > 0]
    out = [(f'SALESMAN TERBURUK {i}:', f"{r_['name']}: STU {r_['stu']}/{r_['target']} ({r_['pct']:.1f}%), DB {r_['db']}, HOT {r_['hot']} (DB Q {r_['dbq']:.1f}%), SPK {r_['spk']}, ACC {r_['acc']:.0f}%, STU% {r_['stup']:.1f}%.") for i, r_ in enumerate(cand[:n], 1)]
    return out + [(f'SALESMAN TERBURUK {i}:', _NO_DATA) for i in range(len(out) + 1, n + 1)]

def _cx_counter(S):   # template baru: baris DB QUALITY | WALK IN | MEDIA SOSIAL
    out = _cx_dbq(S)
    def _line(key, lbl):
        r_ = next((x for x in S['pt'] if alnum_str(x['name']) == key or (key == 'MEDIASOSIAL' and 'SOSMED' in alnum_str(x['name']))), None)
        if not r_: return (lbl, _NO_DATA)
        tg = f"target {r_['target']} STU, realisasi {r_['stu']} ({r_['ach']:.0f}%); " if r_['target'] else ''
        return (lbl, f"{tg}DB {r_['db']}, HOT {r_['hot']} (DB Q {r_['dbq']:.1f}%), STU {r_['stu']} (STU% {r_['stup']:.1f}%).")
    return out + [_line('WALKIN', 'WALK IN:'), _line('MEDIASOSIAL', 'MEDIA SOSIAL:')]

def _cx_leasing(S):
    rs = S['r_s']; tot_stu = max(1, sum(S['lsg_stu'].get(l_, 0) for l_ in ['BAF', 'ADIRA', 'SOF', 'IMFI']))
    return [(f'LEASING {l_}:', f"SPK {int(rs.get(l_, 0))}, ACC% {bsg_num(rs.get(f'%{l_}')):.1f}% (ideal 50%), STU kredit cair {S['lsg_stu'].get(l_, 0)} unit ({S['lsg_stu'].get(l_, 0) / tot_stu * 100:.0f}% dari STU kredit); total SPK dealer {int(rs['SPK'])} (LM {int(rs['SPK LM'])}), SPK terbuka {int(rs['TERBUKA'])}.") for l_ in ['BAF', 'ADIRA', 'SOF']]

def _cx_type(S):
    out = []
    for t_ in ['AT PREMIUM', 'AT CLASSY', 'AT LPM']:
        r_ = next((x for x in S['typ'] if x['TYPE'] == t_), None)
        out.append((f'{t_}:', _NO_DATA if not r_ else f"STU {int(r_['STU'])}/{int(r_['TARGET'])} ({float(r_['ACHIEV']):.1f}%), LM {int(r_['STU LM'])} (growth {bsg_num(r_['GROWTH']):.0f}%), DB {int(r_['DB'])}, HOT {int(r_['HOT'])} (DB Q {bsg_num(r_['DB Q']):.1f}%), SPK {int(r_['SPK'])}, ACC {bsg_num(r_['ACC%']):.0f}%."))
    return out

# jenis tabel (nama shape tabel di template: BSGT|<jenis>) → (perlu koordinator/counter?, pembuat baris)
_CX_TABLES = {'dbq': (None, _cx_dbq), 'sub_d': (None, lambda S: _cx_sub(S, 3, True)), 'sales_d': (None, _cx_salesman), 'sales_k': ('k', _cx_salesman), 'sub_k': ('k', lambda S: _cx_sub(S, 2, True, 'SUB PROSPECT EVENT', 'MEDIA SOSIAL KOORDINATOR:')),
              'counter': ('c', _cx_counter), 'leasing': (None, _cx_leasing), 'type': (None, _cx_type)}

# ---------------------------------------------------------------------------------------------------
# Pengisi template
# ---------------------------------------------------------------------------------------------------
def _ppt_shapes(shapes):
    for sh in shapes:
        if sh.shape_type == 6: yield from _ppt_shapes(sh.shapes)
        else: yield sh

def _ppt_set_text(sh, text, size=None, para=0):
    """Ganti teks satu paragraf TANPA mengubah format run pertamanya."""
    p = sh.text_frame.paragraphs[para]; rs = p.runs
    if not rs: p.add_run(); rs = p.runs
    rs[0].text = text
    for r_ in rs[1:]: r_._r.getparent().remove(r_._r)
    if size: rs[0].font.size = size

def _ppt_title_size(text, max_pt, max_w_in, floor=30):
    """Ukuran huruf judul besar (font condensed bold ≈ 0,40 em/huruf kapital) agar nama panjang tetap muat."""
    from pptx.util import Pt
    return Pt(max(floor, min(max_pt, int(max_w_in * 72 / (0.40 * max(1, len(text)))))))

def _ppt_fit_size(rows, col_w, avail_h, sizes=(14, 13, 12, 11, 10, 9, 8)):
    for sz in sizes:
        cw, tot = sz * 0.0072, 0.0
        for lb, cd in rows: tot += (math.ceil(max(1, len(lb) + len(cd) + 1) * cw / max(0.3, col_w - 0.15)) * sz * 1.22 / 72) + 0.08
        if tot <= avail_h: return sz
    return sizes[-1]

def _ppt_fill_condition(shape, rows):
    """Isi HANYA kolom CONDITION (kolom 1) tabel template. PROBLEM / PERBAIKAN / TARGET PERBAIKAN / TIME LINE tidak disentuh."""
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    tbl = shape.table; nb = len(tbl.rows) - 1
    rows = list(rows)[:nb] + [('', _NO_DATA)] * max(0, nb - len(rows))
    top_in, hdr_in, col0 = shape.top / 914400, tbl.rows[0].height / 914400, tbl.columns[0].width / 914400
    sz = _ppt_fit_size(rows, col0, 7.3 - top_in - hdr_in)
    for i, (lb, cd) in enumerate(rows, 1):
        cell = tbl.cell(i, 0); tf = cell.text_frame; tf.clear(); tf.word_wrap = True
        cell.margin_left = cell.margin_right = Inches(0.06); cell.margin_top = cell.margin_bottom = Inches(0.03)
        p = tf.paragraphs[0]
        for txt, bold, col in ((lb + ' ' if lb else '', True, '1B1B6B'), (cd, False, '1F2937')):
            if not txt: continue
            r = p.add_run(); r.text = txt; r.font.size = Pt(sz); r.font.bold = bold; r.font.name = 'Calibri'; r.font.color.rgb = RGBColor.from_string(col)

# ---------------------------------------------------------------------------------------------------
# Gambar slide: dipotret di BROWSER dari panel Dashboard Dealer (dealer → koordinator terlemah → counter terlemah)
# ---------------------------------------------------------------------------------------------------
# nomor slide → (jenis, label panel | 'kpi', sumber) — sesuai masing-masing template. Slide Recruitment (tabel dibiarkan kosong) & Documentation memang diisi manual.
_PPT_SLOTS_KOOR = {2: ('panel', 'Jember_Penjualan_SIP_SENTRAL', 'dealer'), 3: ('panel', 'Jember_Man_Power_MDS', 'dealer'), 5: ('panel', 'Jember_Proses_Kerja_Dealer', 'dealer'), 7: ('panel', 'Jember_Activity', 'dealer'),   # TEMPLATE_PPT_DEALER_DENGAN_KOORDINATOR.pptx (33 slide)
                   10: ('panel', 'Jember_Penjualan_SIP_SENTRAL', 'koor'), 11: ('panel', 'Jember_Man_Power_MDS', 'koor'), 13: ('panel', 'Jember_Proses_Kerja_Dealer', 'koor'), 15: ('panel', 'Jember_Activity', 'koor'), 17: ('kpi', 'kpi', 'koor'),
                   19: ('panel', 'Jember_Penjualan_SIP_SENTRAL', 'counter'), 20: ('panel', 'Jember_Proses_Kerja_Dealer', 'counter'), 21: ('panel', 'Jember_Activity', 'counter'), 23: ('kpi', 'kpi', 'counter'),
                   25: ('panel', 'Jember_Analisa_SPK_Leasing', 'dealer'), 28: ('panel', 'Jember_Penjualan_By_Type', 'dealer'), 30: ('panel', 'Registrasi_MYDR_', 'dealer'), 31: ('kpi', 'kpi', 'dealer')}
_PPT_SLOTS_NON = {2: ('panel', 'Jember_Penjualan_SIP_SENTRAL', 'dealer'), 3: ('panel', 'Jember_Man_Power_MDS', 'dealer'), 5: ('panel', 'Jember_Proses_Kerja_Dealer', 'dealer'), 8: ('panel', 'Jember_Activity', 'dealer'),   # TEMPLATE_PPT_DEALER_NON_KOORDINATOR.pptx (25 slide; slide 6 = tabel Salesman Terburuk dealer)
                  11: ('panel', 'Jember_Penjualan_SIP_SENTRAL', 'counter'), 12: ('panel', 'Jember_Proses_Kerja_Dealer', 'counter'), 13: ('panel', 'Jember_Activity', 'counter'), 15: ('kpi', 'kpi', 'counter'),
                  17: ('panel', 'Jember_Analisa_SPK_Leasing', 'dealer'), 20: ('panel', 'Jember_Penjualan_By_Type', 'dealer'), 22: ('panel', 'Registrasi_MYDR_', 'dealer'), 23: ('kpi', 'kpi', 'dealer')}
_PPT_STAGE_LBL = {'dealer': 'dealer', 'koor': 'koordinator terlemah', 'counter': 'counter terlemah'}
_PPT_PANEL_SEL = {'Jember_Analisa_SPK_Leasing'}   # panel yang di PPT hanya dipotret bagian atasnya (grafik batang STU · SPK · ACC%, tanpa donut & ACC% per leasing) — sama dengan tombol "Copy STU · SPK · ACC%"

def _ppt_jpeg_stub(n):
    """JPEG putih kecil yang UNIK per slide (agar tidak digabung python-pptx) — pengganti gambar sampel; isinya ditimpa di browser."""
    import io
    from PIL import Image
    b = io.BytesIO(); Image.new('RGB', (n + 1, 1), (255, 255, 255)).save(b, 'JPEG'); return b.getvalue()

def _ppt_slot_pic(sl):
    """Gambar dashboard pada slide = gambar teratas (paling akhir) yang BUKAN latar kiri (≈8,82 x 7,5 in di pojok kiri atas) dan BUKAN logo kecil."""
    def _in(v): return (v or 0) / 914400
    def _skip(p_):
        w_, h_, l_, t_ = _in(p_.width), _in(p_.height), _in(p_.left), _in(p_.top)
        return (abs(l_) < 0.05 and abs(t_) < 0.05 and abs(w_ - 8.82) < 0.3 and h_ > 7.3) or (w_ < 2.6 and h_ < 0.9)
    cand = [p_ for p_ in sl.shapes if p_.shape_type == 13 and not _skip(p_)]
    return cand[-1] if cand else None

def _ppt_stub_slots(prs, S_by, warn, slots_map):
    """Ganti gambar sampel (screenshot dealer lain) pada tiap slot dengan stub; return daftar slot {slide, kind, label, who, media, aspect}."""
    import io
    from pptx.oxml.ns import qn
    slots = []
    for n_, (kind, lab, who) in slots_map.items():
        if n_ > len(prs.slides): continue
        if S_by[who] is None: warn.append(f'Slide {n_}: tidak ada {_PPT_STAGE_LBL[who]} pada dealer / periode ini — gambar template dibiarkan.'); continue
        sl = prs.slides[n_ - 1]; pic = _ppt_slot_pic(sl)
        if pic is None: warn.append(f'Slide {n_}: kotak gambar tidak ditemukan di template.'); continue
        try:
            _, rid = sl.part.get_or_add_image_part(io.BytesIO(_ppt_jpeg_stub(n_)))
            blip = pic._element.xpath('.//a:blip')[0]; old = blip.get(qn('r:embed')); blip.set(qn('r:embed'), rid)
            if old and old != rid:
                try: sl.part.drop_rel(old)
                except Exception: pass
            pic.crop_left = pic.crop_right = pic.crop_top = pic.crop_bottom = 0.0
            slots.append(dict(slide=n_, kind=kind, label=lab, who=who, media=str(sl.part.related_part(rid).partname), aspect=pic.width / pic.height))
        except Exception as e_: warn.append(f'Slide {n_} (gambar): {type(e_).__name__}: {e_}')
    return slots

def _ppt_is_recruit(sh, slide_texts):
    """True bila tabel ini tabel RECRUITMENT (judul kolom ITEM / SENIN..JUMAT, atau slide berjudul ...RECRUITMENT). Tabel Recruitment TIDAK diolah app / AI — dibiarkan kosong sesuai template."""
    try:
        hdr = [c.text.strip().upper() for c in sh.table.rows[0].cells]
        if 'SENIN' in hdr or (hdr and hdr[0] == 'ITEM'): return True
    except Exception: pass
    return any('RECRUITMENT' in str(t_).upper() for t_ in slide_texts)

def _ppt_build(src, S_d, S_k, S_c, slots_map, koor_tpl=True):
    """src = path / bytes template. koor_tpl=False → TEMPLATE_PPT_DEALER_NON_KOORDINATOR (tabel BSGT|sales_k = Salesman Terburuk level dealer). Return (bytes_pptx, daftar_pesan, daftar_slot_gambar)."""
    import io
    from pptx import Presentation
    prs = Presentation(io.BytesIO(src) if isinstance(src, (bytes, bytearray)) else src)
    warn, dealer = [], S_d['dealer']
    k_name, c_name = (S_k['koor'] if S_k else None), (S_c['koor'] if S_c else None)
    samples = set(_TPL_SAMPLE_DEALERS)   # + nama dealer contoh yang tertulis di cover template (agar template baru dengan dealer contoh lain tetap terganti)
    try: samples |= {s_.text_frame.text.strip() for s_ in _ppt_shapes(prs.slides[0].shapes) if s_.has_text_frame and s_.text_frame.text.strip() and s_.text_frame.paragraphs[0].runs and (s_.text_frame.paragraphs[0].runs[0].font.size or 0) >= 600000}
    except Exception: pass
    seen = set()
    for i, sl in enumerate(prs.slides, 1):
        shapes = list(_ppt_shapes(sl.shapes)); texts = {id(s_): s_.text_frame.text.strip() for s_ in shapes if s_.has_text_frame}
        try:
            for sh in shapes:   # cover & slide pembatas
                t_ = texts.get(id(sh), '')
                if i == 1 and sh.has_text_frame and sh.text_frame.paragraphs[0].runs and (sh.text_frame.paragraphs[0].runs[0].font.size or 0) >= 600000: _ppt_set_text(sh, dealer, _ppt_title_size(dealer, 66, 6.4))
                elif sh.has_text_frame and t_ and 'LOW PERFORM COORDINATOR' in texts.values() and t_ != 'LOW PERFORM COORDINATOR': _ppt_set_text(sh, k_name or '-', _ppt_title_size(k_name or '-', 66, 8.0))   # slide pembatas koordinator: teks selain judul = nama koordinator
                elif sh.has_text_frame and t_.startswith('COUNTER') and not t_.startswith('COUNTER DEALER') and any(v.startswith('COUNTER DEALER') for v in texts.values()): _ppt_set_text(sh, c_name or '-', _ppt_title_size(c_name or '-', 66, 8.0))   # slide pembatas counter
                elif t_ in samples: _ppt_set_text(sh, dealer)   # nama dealer contoh pada slide pembatas (SPK & Leasing, STU by Type)
                elif t_.startswith('COUNTER DEALER'): _ppt_set_text(sh, f'COUNTER DEALER {dealer}')
        except Exception as e_: warn.append(f'Slide {i}: {type(e_).__name__}: {e_}')
        for sh in shapes:   # tabel Condition (dikenali dari nama shape BSGT|<jenis>)
            if not (sh.has_table and (sh.name or '').startswith('BSGT|')): continue
            if _ppt_is_recruit(sh, texts.values()): continue   # tabel Recruitment dibiarkan kosong sesuai template (diisi manual)
            kind = sh.name.split('|', 1)[1]
            if kind not in _CX_TABLES: warn.append(f'Slide {i}: jenis tabel "{kind}" tidak dikenal (nama shape {sh.name}).'); continue
            if kind in seen: warn.append(f'Slide {i}: nama tabel "{sh.name}" dipakai dua kali di template — ganti nama shape salah satunya agar isinya sesuai.')
            seen.add(kind)
            needs, fn = _CX_TABLES[kind]
            if needs == 'k' and not koor_tpl: needs = None   # template NON KOORDINATOR: tabel Salesman Terburuk / Sub Prospect diisi level dealer
            S_ = {None: S_d, 'k': S_k, 'c': S_c}[needs]
            try: _ppt_fill_condition(sh, fn(S_) if S_ is not None else [('', 'Tidak ada ' + ('koordinator' if needs == 'k' else 'counter') + ' pada dealer / periode ini.')])
            except Exception as e_: warn.append(f'Slide {i} (kolom Condition {kind}): {type(e_).__name__}: {e_}')
    if k_name or c_name: warn.insert(0, 'ℹ️ Slide koordinator / counter memakai ' + (f'koordinator terlemah: {k_name}' if k_name else '') + (' · ' if (k_name and c_name) else '') + (f'counter terlemah: {c_name}' if c_name else '') + '.')
    slots = _ppt_stub_slots(prs, {'dealer': S_d, 'koor': S_k, 'counter': S_c}, warn, slots_map)
    buf = io.BytesIO(); prs.save(buf)
    return buf.getvalue(), warn, slots

def bsg_ppt_for_dealer(dealer, tpl_bytes=None):
    """Bangun PPT (teks, tabel CONDITION, kotak gambar kosong) dari template untuk satu dealer. Dealer yang punya Koordinator memakai TEMPLATE_PPT_DEALER_DENGAN_KOORDINATOR, dealer tanpa Koordinator (hanya Counter) memakai TEMPLATE_PPT_DEALER_NON_KOORDINATOR. Return dict(data, name, warn, slots, koor, counter)."""
    S_d = _ppt_scope(dealer)
    has_koor = any(not str(r_[_KN]).upper().startswith('COUNTER') for r_ in S_d['ent_p'])
    tpl_name, slots_map = (_TPL_KOOR, _PPT_SLOTS_KOOR) if has_koor else (_TPL_NON, _PPT_SLOTS_NON)
    src = tpl_bytes or _ppt_find_template(tpl_name)
    if src is None: raise FileNotFoundError(f'File template {tpl_name} tidak ditemukan. Letakkan di folder yang sama dengan app.py (root repo GitHub).')
    def _weakest(counter):   # koordinator / counter terlemah menurut urutan screening Fokus (ent_p sudah terurut; yang punya target didahulukan)
        nl_ = S_d.get('notif_c' if counter else 'notif_k') or []
        if nl_: return nl_[0]   # SAMA dengan notif Ringkasan Perform Dealer (Fokus Koordinator / Perform Counter baris pertama)
        c_ = [r_ for r_ in S_d['ent_p'] if str(r_[_KN]).upper().startswith('COUNTER') == counter]   # cadangan bila daftar notif tidak dapat dibuat
        return next(iter([r_ for r_ in c_ if r_['TARGET'] > 0] or c_), {}).get(_KN)
    S_k, S_c = [(_ppt_scope(dealer, e_) if e_ else None) for e_ in ((_weakest(False) if has_koor else None), _weakest(True))]
    data, warn, slots = _ppt_build(src, S_d, S_k, S_c, slots_map, koor_tpl=has_koor)
    return dict(data=data, name=f"Review_{_ppt_san(dealer)}_Tgl{int(tanggal_akhir)}_{_ppt_san(periode_bulan_tahun)}.pptx", warn=warn, slots=slots, koor=(S_k['koor'] if S_k else None), counter=(S_c['koor'] if S_c else None))

# ============ CREATE PPT 2: template JUMAT (JUMAT_TEMPLATE_PPT_DEALER_DENGAN_KOORDINATOR.pptx · 7 slide) ===============
# Slide 1 cover (nama dealer) · 2 Dealer Condition (gambar panel Penjualan, tanpa kurva) · 3 Dealer Problem Review (kolom CONDITION koordinator & counter terlemah) ·
# 4 Dealer Recruitment (kosong, diisi manual) · 5 Y-On Rating & Google Review (gambar panel rating; tabel manual) · 6 Dealer KPI (gambar Dashboard KPI dealer) · 7 Thank You.
_TPL2_KOOR, _TPL2_NON = 'JUMAT_TEMPLATE_PPT_DEALER_DENGAN_KOORDINATOR.pptx', 'JUMAT_TEMPLATE_PPT_DEALER_NON_KOORDINATOR.pptx'   # NON bersifat opsional: bila tidak ada, template DENGAN_KOORDINATOR dipakai (baris koordinator diberi keterangan tidak ada)
_PPT2_SLOTS = {2: ('panel', 'Jember_Penjualan_SIP_SENTRAL', 'dealer'), 5: ('panel', 'Registrasi_MYDR_', 'dealer'), 6: ('kpi', 'kpi', 'dealer')}

def _ppt2_lines(r_):   # isi baris template: STU · IDEAL · LM | DB · HOT · DB QUALITY | SPK · ACC%   (r_ = baris bsg_focus_rows, angka SAMA dengan notif Ringkasan Perform Dealer)
    _p = lambda lb, v: lb.replace(' ', '\u00a0') + '\u00a0:\u00a0' + v   # spasi tak terputus di dalam pasangan "label : nilai" → baris hanya putus di antara pasangan
    return [' '.join([_p('STU', f"{int(r_['stu']):,}"), _p('IDEAL', f"{int(r_['idl']):,}"), _p('LM', f"{int(r_['stulm']):,}")]),
            ' '.join([_p('DB', f"{int(r_['db']):,}"), _p('HOT', f"{int(r_['hot']):,}"), _p('DB QUALITY', f"{float(r_['dbq']):.1f}%")]),
            ' '.join([_p('SPK', f"{int(r_['spk']):,}"), _p('ACC%', f"{float(r_['accp']):.1f}%")])]

def _ppt2_fill_cell(cell, name, lines, empty_msg=None):
    """Ganti teks placeholder (…SIAPA? dan baris berisi ??) TANPA mengubah format run / baris baru template."""
    runs = [r_ for p_ in cell.text_frame.paragraphs for r_ in p_.runs]
    name_r = next((r_ for r_ in runs if 'SIAPA' in r_.text.upper()), None); val_rs = [r_ for r_ in runs if '??' in r_.text]
    if name_r is None: return False
    name_r.text = empty_msg if empty_msg else (name or '-')
    for k_, r_ in enumerate(val_rs): r_.text = '' if (empty_msg or k_ >= len(lines)) else lines[k_]
    return True

def _ppt2_fill_problem(shape, k_row, c_row, has_koor):
    tbl = shape.table
    for ri in range(1, len(tbl.rows)):
        cell = tbl.cell(ri, 0); t_ = cell.text_frame.text.upper()
        if 'KOORDINATOR' in t_: row_, msg_ = k_row, ('Tidak ada koordinator pada dealer / periode ini.' if not has_koor else _NO_DATA)
        elif 'COUNTER' in t_: row_, msg_ = c_row, 'Tidak ada counter pada dealer / periode ini.'
        else: continue
        _ppt2_fill_cell(cell, (row_ or {}).get('n'), _ppt2_lines(row_) if row_ else [], None if row_ else msg_)

def _ppt2_build(src, S_d, k_row, c_row, has_koor):
    import io
    from pptx import Presentation
    prs = Presentation(io.BytesIO(src) if isinstance(src, (bytes, bytearray)) else src)
    warn, dealer = [], S_d['dealer']
    for i, sl in enumerate(prs.slides, 1):
        shapes = list(_ppt_shapes(sl.shapes)); texts = [s_.text_frame.text.strip() for s_ in shapes if s_.has_text_frame]
        try:
            if i == 1:   # cover: teks besar (>= 47 pt) = nama dealer
                for sh in shapes:
                    if sh.has_text_frame and sh.text_frame.paragraphs[0].runs and (sh.text_frame.paragraphs[0].runs[0].font.size or 0) >= 600000: _ppt_set_text(sh, dealer, _ppt_title_size(dealer, 66, 5.0))
        except Exception as e_: warn.append(f'Slide {i}: {type(e_).__name__}: {e_}')
        for sh in shapes:
            if not sh.has_table or _ppt_is_recruit(sh, texts): continue   # tabel Recruitment & tabel manual lain dibiarkan
            try:
                if sh.table.cell(0, 0).text_frame.text.strip().upper() != 'CONDITION': continue
                _ppt2_fill_problem(sh, k_row, c_row, has_koor)
            except Exception as e_: warn.append(f'Slide {i} (kolom Condition): {type(e_).__name__}: {e_}')
    if k_row or c_row: warn.insert(0, 'ℹ️ Slide 3 memakai ' + (f"koordinator terlemah: {k_row['n']}" if k_row else '') + (' · ' if (k_row and c_row) else '') + (f"counter terlemah: {c_row['n']}" if c_row else '') + '.')
    slots = _ppt_stub_slots(prs, {'dealer': S_d, 'koor': None, 'counter': None}, warn, _PPT2_SLOTS)
    buf = io.BytesIO(); prs.save(buf)
    return buf.getvalue(), warn, slots

def bsg_ppt2_for_dealer(dealer, tpl_bytes=None):
    """Bangun PPT 2 (template JUMAT) untuk satu dealer: cover, kolom CONDITION koordinator & counter terlemah, kotak gambar kosong (diisi di browser). Return dict(data, name, warn, slots, koor, counter)."""
    S_d = _ppt_scope(dealer)
    has_koor = any(not str(r_[_KN]).upper().startswith('COUNTER') for r_ in S_d['ent_p'])
    src = tpl_bytes
    if src is None:
        for nm_ in ((_TPL2_KOOR,) if has_koor else (_TPL2_NON, _TPL2_KOOR)):
            src = _ppt_find_template(nm_)
            if src: break
    if src is None: raise FileNotFoundError(f'File template {_TPL2_KOOR} tidak ditemukan. Letakkan di folder yang sama dengan app.py (root repo GitHub).')
    def _weakest(counter):   # sama dengan CREATE PPT: baris pertama notif Ringkasan Perform Dealer (Fokus Koordinator / Perform Counter)
        nl_ = S_d.get('notif_c' if counter else 'notif_k') or []
        if nl_: return nl_[0]
        c_ = [r_ for r_ in S_d['ent_p'] if str(r_[_KN]).upper().startswith('COUNTER') == counter]
        return next(iter([r_ for r_ in c_ if r_['TARGET'] > 0] or c_), {}).get(_KN)
    k_n, c_n = (_weakest(False) if has_koor else None), _weakest(True); k_row = c_row = None; w_ = []
    try:
        Fn_, Fnl_, Nn_, Dn_, Sn_, Snl_ = _ppt_notif_frames(dealer)
        _fr = lambda n_: ((bsg_focus_rows('Koor', [n_], master_kpi_stu_target, Fn_, Fnl_, Nn_, Dn_, Sn_, Snl_, persen_desimal) or [None])[0] if n_ else None)
        k_row, c_row = _fr(k_n), _fr(c_n)
    except Exception as e_: w_.append(f'Angka CONDITION tidak dapat dihitung ({type(e_).__name__}: {str(e_)[:80]}) — isi manual.')
    data, warn, slots = _ppt2_build(src, S_d, k_row, c_row, has_koor)
    return dict(data=data, name=f"Jumat_Review_{_ppt_san(dealer)}_Tgl{int(tanggal_akhir)}_{_ppt_san(periode_bulan_tahun)}.pptx", warn=w_ + warn, slots=slots, koor=None, counter=None)

def bsg_ppt2_job_start(dealer):
    """CREATE PPT 2: susun PPT (Python), lalu satu tahap (dealer) agar panel Penjualan & Rating dirender dan dipotret; gambar KPI dibuat di tahap unduh."""
    r_ = bsg_ppt2_for_dealer(dealer)
    st.session_state.pop('ppt_final', None)
    st.session_state['ppt_job'] = dict(dealer=dealer, name=r_['name'], pptx=base64.b64encode(r_['data']).decode(), warn=list(r_['warn']), slots=r_['slots'], koor=None, counter=None,
                                       stages=['dealer'], idx=0, panels={}, orig_koor=st.session_state.get(f'dd_sel_koor_{dealer}_None'), v2=True)


def bsg_kpi_capture_html(sel_dash):
    """HTML Dashboard KPI (tanpa tabel ranking) — sama dengan isi tombol Download JPG di menu DASHBOARD KPI."""
    scheme = 'MDS' if sel_dash in (KPI_TOT_BS, KPI_TOT_JB) else 'DEALER'
    inputs = get_dashboard_kpi_inputs((sel_dash,) if scheme == 'MDS' else ()); rows_s, s_s, p_s, t_s = kpi_score_entity(inputs[sel_dash], scheme); d_tbl = []
    for d_k in _kpi_dealers():
        r_k, s_k, p_k, t_k = kpi_score_entity(inputs[d_k], scheme)
        d_tbl.append({'name': d_k, 'code': KPI_DEALER_CODES.get(d_k, '-'), 'point': t_k, 'grade': kpi_grade(t_k), 'sales': s_k, 'process': p_k, 'achv': {c: r_k[c]['achv'] for c in KPI_CODES}, 'note': kpi_note(p_k)})
    d_tbl.sort(key=lambda x_d: (-x_d['point'], -x_d['process']))
    date_lbl = f'{tanggal_akhir} {DASH_ABBR.get(current_month, "")} {current_year}'; date_short = f'{tanggal_akhir:02d}/{current_month:02d}/{current_year}'
    note = ('Bobot skema MDS (sesuai gambar): OPS level supervisor, nilainya sama untuk semua dealer.' if scheme == 'MDS' else 'Bobot skema Dealer (Excel R-MDS): OPR 15 & OPS 0; STU/MAX/CLS memakai 75% poin dasar.') + ' Kolom NOTE: PROCESS ≥45 tanpa potongan, 30–44 = CUT 30%, <30 = CUT 50%. CONCLUTION tampil mulai tgl 27.'
    h_ = build_dashboard_kpi_html(sel_dash, date_lbl, date_short, rows_s, s_s, p_s, t_s, d_tbl, sel_dash, tanggal_akhir >= 27, note, with_rank=False)
    return f'<div style="width:1320px;background-color:#FFFFFF;padding:18px 20px;box-sizing:border-box;">{h_}</div>'

def bsg_entity_kpi_capture_html(ent):
    """HTML Dashboard KPI satu koordinator / counter (tanpa tabel ranking) — sama dengan isi tombol Download JPG di menu DASHBOARD KPI. Return (kind, html)."""
    kind = 'counter' if str(ent).upper().startswith('COUNTER') else 'koor'
    entities = get_focus_entities()[1 if kind == 'counter' else 0]
    ctype = detect_counter_type(ent) if kind == 'counter' else 'ADMIN'
    rows_e, s_e, p_e, t_e = kpi_score_entity_sim(get_entity_kpi_inputs(kind, ent), kind, ctype)
    if kind == 'koor':
        note_e = (f'Dealer: {kpi_entity_dealer(ent)}. Bobot & rumus poin sesuai file MASTER_KPI_KOOR (Result 40 + Process 60 = 100). Target & Result dari tabel MASTER KPI Koordinator; MYDR & Google Review mengikuti dealer induk. '
                  f'Promosi Achiev dikunci 100%. Productivity = STU ÷ QTY Salesman, target {KPI_ENT_PROD_TARGET}.')
    else:
        note_e = (f'Dealer: {kpi_entity_dealer(ent)} | Tipe: COUNTER {ctype}. Bobot & rumus poin sesuai file MASTER_KPI_COUNTER (Result 40 + Process 60 = 100); poin STU / Classy / PRM dari tabel lookup Sheet5. '
                  'Target & Result dari tabel MASTER KPI Counter; MYDR & Google Review mengikuti dealer induk; Walk In dari kolom Prospect Type (Walk In). Promosi & Member Point Achiev dikunci 100%.')
    rank_tbl = []
    for e_k in entities:
        ct_k = detect_counter_type(e_k) if kind == 'counter' else 'ADMIN'
        r_k, s_k, p_k, t_k = kpi_score_entity_sim(get_entity_kpi_inputs(kind, e_k), kind, ct_k)
        rank_tbl.append({'name': e_k, 'code': (kpi_entity_dealer(e_k) or '-').replace('SIP ', ''), 'point': t_k, 'grade': kpi_grade(t_k), 'sales': s_k, 'process': p_k,
                         'achv': {c: r_k[c]['achv'] for c in KPI_ENT_CODES[kind]}, 'note': kpi_note(p_k)})
    rank_tbl.sort(key=lambda x_d: (-x_d['point'], -x_d['process'], x_d['name']))
    date_lbl = f'{tanggal_akhir} {DASH_ABBR.get(current_month, "")} {current_year}'; date_short = f'{tanggal_akhir:02d}/{current_month:02d}/{current_year}'
    h_ = build_dashboard_kpi_html(ent, date_lbl, date_short, rows_e, s_e, p_e, t_e, rank_tbl, ent, False, note_e, codes=KPI_ENT_CODES[kind], rank_kind=kind, with_rank=False)
    return kind, f'<div style="width:1320px;background-color:#FFFFFF;padding:18px 20px;box-sizing:border-box;">{h_}</div>'


def bsg_ppt_job_start(dealer):
    """Mulai proses CREATE PPT: susun PPT dasar (Python), lalu jalankan tahap dealer → koordinator → counter agar panel dashboard-nya dirender & dipotret."""
    r_ = bsg_ppt_for_dealer(dealer)
    st.session_state.pop('ppt_final', None)
    st.session_state['ppt_job'] = dict(dealer=dealer, name=r_['name'], pptx=base64.b64encode(r_['data']).decode(), warn=list(r_['warn']), slots=r_['slots'], koor=r_['koor'], counter=r_['counter'],
                                       stages=['dealer'] + (['koor'] if r_['koor'] else []) + (['counter'] if r_['counter'] else []), idx=0, panels={}, orig_koor=st.session_state.get(f'dd_sel_koor_{dealer}_None'))

def bsg_ppt_job_apply_selection(all_k, ents):
    """Dipanggil sebelum dropdown Koordinator dibuat: paksa pilihan sesuai tahap proses. Return True bila proses sedang berjalan."""
    job = st.session_state.get('ppt_job')
    rest = st.session_state.pop('ppt_restore', None)
    if rest: st.session_state[rest[0]] = rest[1]   # kembalikan pilihan koordinator semula (setelah proses selesai)
    if not job or job['idx'] >= len(job['stages']): return False
    stage = job['stages'][job['idx']]; tgt = {'dealer': None, 'koor': job['koor'], 'counter': job['counter']}[stage]
    key = f"dd_sel_koor_{job['dealer']}_None"
    if tgt and tgt not in ents: job['warn'].append(f"{_PPT_STAGE_LBL[stage].capitalize()} {tgt} tidak ada di dropdown — gambar slide tahap ini kosong (tempel manual)."); tgt = None
    st.session_state[key] = tgt or all_k
    return True

def bsg_ppt_job_step():
    """Dipanggil SETELAH dashboard dirender: simpan panel tahap ini, lalu lanjut tahap berikut / siapkan tombol UNDUH."""
    job = st.session_state.get('ppt_job')
    if not job: return
    if menu_pilihan != DEALER_TAB or job['idx'] >= len(job['stages']): st.session_state.pop('ppt_job', None); return
    stage = job['stages'][job['idx']]
    for sl_ in job['slots']:
        if sl_['kind'] == 'panel' and sl_['who'] == stage:
            lab = sl_['label']; doc = _PANEL_REG.get(lab) or (next((v_ for k_, v_ in _PANEL_REG.items() if k_.startswith(lab)), None) if lab.endswith('_') else None)
            if doc: job['panels'][str(sl_['slide'])] = doc
            else: job['warn'].append(f"Slide {sl_['slide']}: panel {lab} tidak tersedia pada tahap {_PPT_STAGE_LBL[stage]} — gambar kosong (tempel manual).")
    job['idx'] += 1
    if job['idx'] < len(job['stages']): st.rerun()
    items = []
    for sl_ in job['slots']:
        html, kind = job['panels'].get(str(sl_['slide'])), 'panel'
        if sl_['kind'] == 'kpi':
            kind = 'frag'
            try: html = bsg_kpi_capture_html(job['dealer']) if sl_['who'] == 'dealer' else bsg_entity_kpi_capture_html(job['koor'] if sl_['who'] == 'koor' else job['counter'])[1]
            except Exception as e_: html = None; job['warn'].append(f"Slide {sl_['slide']}: Dashboard KPI tidak dapat dibuat ({type(e_).__name__}: {str(e_)[:80]}) — gambar kosong.")
        if html: items.append(dict(tag=f"slide {sl_['slide']}", media=sl_['media'], aspect=sl_['aspect'], kind=kind, html=html, sel=(1 if (kind == 'panel' and sl_['label'] in _PPT_PANEL_SEL) else 0), nocap=(1 if (job.get('v2') and kind == 'panel' and sl_['label'] == 'Jember_Penjualan_SIP_SENTRAL') else 0)))
    payload = json.dumps(dict(pptx=job['pptx'], name=job['name'], items=items), ensure_ascii=False).replace('</', '<\\/')
    st.session_state['ppt_final'] = dict(dealer=job['dealer'], payload=payload, warn=job['warn'])
    if job.get('orig_koor') is not None: st.session_state['ppt_restore'] = (f"dd_sel_koor_{job['dealer']}_None", job['orig_koor'])
    st.session_state.pop('ppt_job', None)
    st.rerun()

_PPT_JS = """<html><head><script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script><script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
<style>body{margin:0;font-family:'Source Sans Pro',sans-serif}.b{width:100%;background:#2563EB;color:#fff;border:0;border-radius:8px;padding:9px 6px;font-size:14px;font-weight:800;cursor:pointer}.b:hover{background:#1D4ED8}.b:disabled{opacity:.6;cursor:wait}
#st{font-size:11.5px;font-weight:600;color:#3B5BC8;margin-top:5px;line-height:1.3}</style></head><body>
<button class="b" id="go" onclick="run()">⬇️ UNDUH PPT</button><div id="st"></div><div id="hold" style="position:fixed;left:-20000px;top:0;"></div>
<script>
__H2C__
const P=__PAYLOAD__;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function waitFor(fn,ms){const t0=Date.now();while(Date.now()-t0<ms){try{if(fn())return true;}catch(e){}await sleep(150);}return false;}
function fit(url,aspect){return new Promise((res,rej)=>{const im=new Image();im.onload=()=>{const W=2400,H=Math.round(W/aspect),c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');x.fillStyle='#FFFFFF';x.fillRect(0,0,W,H);
 const k=Math.min(W/im.width,H/im.height),w=im.width*k,h=im.height*k;x.drawImage(im,(W-w)/2,(H-h)/2,w,h);res(c.toDataURL('image/jpeg',0.92));};im.onerror=()=>rej(new Error('gambar rusak'));im.src=url;});}
async function run(){
 const st=document.getElementById('st'),btn=document.getElementById('go');btn.disabled=true;st.style.color='#3B5BC8';
 try{
  if(typeof html2canvas==='undefined'||typeof JSZip==='undefined')throw new Error('library belum termuat (cek internet)');
  const zip=await JSZip.loadAsync(P.pptx,{base64:true});const fail=[];let ok=0;
  for(let i=0;i<P.items.length;i++){const it=P.items[i];st.textContent='Memproses gambar '+(i+1)+'/'+P.items.length+'…';
   try{let url;
    if(it.kind==='panel'){const f=document.createElement('iframe');f.style.cssText='position:fixed;left:-20000px;top:0;width:1500px;height:1400px;border:0;';f.srcdoc=it.html;document.body.appendChild(f);
     const good=await waitFor(()=>f.contentWindow&&f.contentWindow.pnCapData&&typeof f.contentWindow.html2canvas!=='undefined',25000);if(!good)throw new Error('panel tidak termuat');
     await sleep(600);url=await f.contentWindow.pnCapData(it.sel||0,it.nocap||0);f.remove();}
    else{const h=document.getElementById('hold');h.innerHTML=it.html;await sleep(300);const c=await html2canvas(h.firstElementChild,h2cO(h.firstElementChild));h.innerHTML='';url=c.toDataURL('image/jpeg',0.95);}
    const out=await fit(url,it.aspect);zip.file(it.media.replace(/^\\//,''),out.split(',')[1],{base64:true});ok++;
   }catch(e){fail.push(it.tag+' ('+e.message+')');}}
  if(!ok)throw new Error('tidak ada gambar yang berhasil dibuat');
  st.textContent='Menyusun file…';
  const blob=await zip.generateAsync({type:'blob',compression:'DEFLATE'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=P.name;document.body.appendChild(a);a.click();a.remove();
  st.style.color=fail.length?'#D68A00':'#12A150';st.textContent=(fail.length?'⚠️ '+ok+' dari '+P.items.length+' gambar berhasil · gagal: '+fail.join('; '):'✅ Selesai — '+ok+' gambar terpasang.');
  if(!fail.length)setTimeout(function(){try{var rb=window.parent.document.querySelector('.st-key-ppt_reset_btn button');if(rb)rb.click();}catch(e){}},2500);
 }catch(e){st.style.color='#E0115F';st.textContent='Gagal: '+e.message;}
 btn.disabled=false;}
</script></body></html>"""


DEFAULT_SHARED_API_KEY = ""   # JANGAN isi key di kode. Pakai st.secrets["GEMINI_API_KEY"] / env GEMINI_API_KEY / kolom API Key di menu Analisa.
IDEAL_STU_PCT, IDEAL_ACC_PCT, MAX_NARRATIVE_WORDS = 10.0, 50.0, 35
SUBTOTAL_ROW_LABELS = {'SUB SITUBONDO', 'SUB BANYUWANGI', 'JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI', 'SUB DEALER / LAINNYA'}
tabel_target_harian = {1:0.0, 2:1.0, 3:2.0, 4:5.0, 5:8.0, 6:12.0, 7:18.0, 8:21.0, 9:24.0, 10:29.0, 11:34.0, 12:36.0, 13:40.0, 14:44.0, 15:48.0, 16:51.0, 17:54.0, 18:57.0, 19:60.0, 20:63.0, 21:67.0, 22:70.0, 23:73.0, 24:77.0, 25:79.0, 26:82.0, 27:84.0, 28:88.0, 29:92.0, 30:100.0, 31:100.0}
FIXED_COUNTER_TARGETS = {'IIN BARIROH': 25, 'SITI NURJANAH': 25, 'TRIA DAMAYANTI': 25, 'MUHAMMAD HAMDAN WAHDI': 15, 'DESVIN NURUL PRISTANTINI': 15, 'RIKA DWI ASTUTI': 15, 'NURUL FADILAH': 15}
FOKUS_KATEGORI_TYPE = ['AT PREMIUM', 'AT CLASSY', 'AT LPM']   # analisa & PPT: CLASSY ENTRY + MID digabung kembali menjadi 'AT CLASSY'
FOKUS_TYPE_4 = [('AT PREMIUM', 'AT PREM'), ('AT CLASSY ENTRY', 'CLASSY ENTRY'), ('AT CLASSY MID', 'CLASSY MID'), ('AT LPM', 'AT LPM')]   # Penjualan by Type: 4 fokus (AT CLASSY dipecah jadi ENTRY & MID di Data Lookup)
CLASSY_ALL = ('AT CLASSY', 'AT CLASSY ENTRY', 'AT CLASSY MID')
def merge_classy(ser_):
    """Gabungkan AT CLASSY ENTRY & AT CLASSY MID menjadi 'AT CLASSY' (untuk tabel yang masih memakai 1 kelompok Classy: PPT, analisa)."""
    return ser_.replace({'AT CLASSY ENTRY': 'AT CLASSY', 'AT CLASSY MID': 'AT CLASSY'})
daftar_dealer = ['SIP PANJI', 'SIP BESUKI', 'SIP A. YANI', 'SIP SRONO', 'SIP SIAGA', 'SIP SOBO', 'SIP GIRI']   # hanya daftar tampilan menu KPI lama; TIDAK lagi dipakai menyaring data
LOOKUP_DEALERS = set()   # seluruh nama dealer yang terbaca dari Data Lookup (diisi saat Data Lookup dibaca)
def is_dealer_name(n_):
    """Satu aturan untuk semua file (Database, Faktur, Nota, SPK, Rating): nama dealer valid = ada di Data Lookup, atau berawalan SIP / SENTRAL YAMAHA."""
    s_ = ' '.join(str(n_).split()).upper() if n_ is not None else ''
    if not s_ or s_ in ('NAN', 'NONE', 'TIDAK DIKETAHUI', 'LAIN-LAIN', 'TOTAL', 'JUMLAH'): return False
    return s_ in daftar_dealer or s_ in LOOKUP_DEALERS or s_.startswith('SIP') or s_.startswith('SENTRAL YAMAHA')
ARCHIVE_DIR = st.session_state.get('arsip_dir') if (st.session_state.get('arsip_dir') and os.path.isdir(st.session_state.get('arsip_dir'))) else None   # MODE ARSIP: baca data dari folder arsip hasil IMPORT
ARCHIVE_MODE, ARCHIVE_META = bool(ARCHIVE_DIR), (st.session_state.get('arsip_meta') or {})
_ABS = (lambda f_: os.path.join(ARCHIVE_DIR, f_)) if ARCHIVE_DIR else (lambda f_: f_)
KPI_RESIGNED_FILE = _ABS('koor_resigned.json')
TARGET_DEALER_FILE, TARGET_KOOR_FILE, KPI_SAVED_FILE, AI_CONFIG_FILE, UPLOAD_DIR = _ABS('dealer_targets_saved.json'), _ABS('koor_targets_saved.json'), _ABS('kpi_targets_saved.json'), 'ai_config.json', _ABS('saved_raw_files')
DB_Multi_DIR, RATING_Multi_DIR, RAW_META_FILE = os.path.join(UPLOAD_DIR, 'database_files'), os.path.join(UPLOAD_DIR, 'rating_files'), os.path.join(UPLOAD_DIR, 'metadata.json')
DB_LM_DIR = os.path.join(UPLOAD_DIR, 'database_lm_files')   # Database BULAN LALU (diperlakukan sama dengan Database bulan ini, hanya folder & metadata terpisah)
os.makedirs(DB_Multi_DIR, exist_ok=True)
os.makedirs(DB_LM_DIR, exist_ok=True)
os.makedirs(RATING_Multi_DIR, exist_ok=True)

# ====================================================================================================
# ============ CLOUD: data mentah tersimpan di GitHub privat (atau Google Cloud Storage) =========
# Upload → otomatis ke cloud. Saat aplikasi dibuka & ONLINE → data diambil dari cloud (yang lebih baru menang).
# Butuh: st.secrets['gcp_service_account'] (JSON service account) + st.secrets['GCS_BUCKET'] (nama bucket) + library google-cloud-storage.
# Bila belum diatur / offline → aplikasi tetap jalan memakai file lokal.
# ====================================================================================================
_GCS_PREFIX = 'bushido_raw/'
_GCS_PENDING_DEL = []   # nama file (relatif terhadap UPLOAD_DIR) yang dihapus lokal & perlu dihapus juga di cloud

# ---- File PENGATURAN (Master Target, KPI, running text, libur, hasil Hot Prospect, dll.) ----
# Disimpan di folder aplikasi (DI LUAR saved_raw_files) → dulu TIDAK ikut ke cloud sehingga hilang saat server restart.
# Sekarang ikut disinkron ke cloud di 'bushido_raw/_app_state/<nama file>'. API key (ai_config / apify_config) sengaja TIDAK ikut → simpan di Secrets.
_STATE_SUB = '_app_state/'
_STATE_FILES = ['dealer_targets_saved.json', 'koor_targets_saved.json', 'kpi_targets_saved.json', 'koor_resigned.json', 'jember_targets_saved.json',
                'md_targets_saved.json', 'libur_nasional.json', 'kpi_dashboard_manual.json', 'running_text.json', 'hot_prospect_hasil.json',
                'lokal_intel_saved.json', 'tiktok_trend_saved.json', 'rssm_jadwal.json']

def _cloud_local_path(rel):
    """Nama file di cloud (relatif setelah prefix) → path lokal. None = bukan file yang dikenal (diabaikan)."""
    if rel.startswith(_STATE_SUB):
        n_ = rel[len(_STATE_SUB):]
        return n_ if n_ in _STATE_FILES else None
    return os.path.join(UPLOAD_DIR, *rel.split('/'))

def _cloud_local_items():
    """Semua file lokal yang wajib ada di cloud: isi saved_raw_files + file pengaturan. Yield (path lokal, nama relatif cloud)."""
    for root, _d, files in os.walk(UPLOAD_DIR):
        for fn in files:
            lp = os.path.join(root, fn); yield lp, os.path.relpath(lp, UPLOAD_DIR).replace(os.sep, '/')
    for n_ in _STATE_FILES:
        if os.path.isfile(n_): yield n_, _STATE_SUB + n_

def _cloud_rel_of(f):
    """Path lokal → nama relatif cloud (None bila file ini tidak disinkron)."""
    try:
        a_ = os.path.abspath(f)
        for n_ in _STATE_FILES:
            if os.path.abspath(n_) == a_: return _STATE_SUB + n_
        up_ = os.path.abspath(UPLOAD_DIR)
        if a_.startswith(up_ + os.sep): return os.path.relpath(a_, up_).replace(os.sep, '/')
    except Exception: pass
    return None

def _md5_b64(p_):
    with open(p_, 'rb') as f_: return base64.b64encode(hashlib.md5(f_.read()).digest()).decode('ascii')

def _mkparent(p_):
    d_ = os.path.dirname(p_)
    if d_: os.makedirs(d_, exist_ok=True)

@st.cache_resource(ttl=300, show_spinner=False)
def _gcs_bucket():
    try:
        info = st.secrets.get('gcp_service_account'); name = st.secrets.get('GCS_BUCKET') or os.environ.get('BSG_GCS_BUCKET')
        if not info or not name: return None
        from google.cloud import storage
        from google.oauth2 import service_account
        cli = storage.Client(project=dict(info).get('project_id'), credentials=service_account.Credentials.from_service_account_info(dict(info)))
        b = cli.bucket(name); b.reload(timeout=8)   # uji koneksi: gagal / offline → None
        return b
    except Exception: return None

def _gcs_down(force=False):
    """Ambil file data mentah dari cloud ke folder lokal bila di cloud lebih baru / belum ada lokal. Sekali per sesi (force=True = paksa)."""
    if ARCHIVE_MODE or (st.session_state.get('gcs_down_done') and not force): return
    b = _gcs_bucket()
    if b is None: st.session_state['gcs_msg'] = '☁️ Cloud nonaktif'; st.session_state['gcs_down_done'] = True; return
    n = 0
    try:
        for bl in b.client.list_blobs(b, prefix=_GCS_PREFIX, timeout=30):
            rel = bl.name[len(_GCS_PREFIX):]
            if not rel or rel.endswith('/'): continue
            lp = _cloud_local_path(rel)
            if lp is None: continue
            rm = float((bl.metadata or {}).get('mtime') or (bl.updated.timestamp() if bl.updated else 0))
            if os.path.exists(lp):
                if rel.startswith(_STATE_SUB):   # file pengaturan: isi beda → versi cloud yang dipakai (kecuali lokal belum sempat terkirim)
                    if rel in _gh_dirty() or _md5_b64(lp) == bl.md5_hash: continue
                elif os.path.getmtime(lp) >= rm - 1: continue   # lokal sama / lebih baru
            _mkparent(lp); bl.download_to_filename(lp, timeout=300); os.utime(lp, (rm, rm)); n += 1
        for n_ in _STATE_FILES:   # file pengaturan lokal yang belum pernah ada di cloud → kirim sekali (migrasi otomatis)
            if os.path.isfile(n_) and not b.blob(_GCS_PREFIX + _STATE_SUB + n_).exists(timeout=15): cloud_push_file(n_)
        st.session_state['gcs_msg'] = f'☁️ Tersinkron dengan cloud ({n} file diperbarui dari cloud).'
    except Exception as e_: st.session_state['gcs_msg'] = f'☁️ Gagal membaca cloud ({type(e_).__name__}) — memakai data lokal.'
    st.session_state['gcs_down_done'] = True

def _gcs_up():
    """Kirim file data mentah yang baru / berubah ke Google Cloud Storage."""
    if ARCHIVE_MODE: return
    b = _gcs_bucket()
    if b is None: st.session_state['gcs_msg'] = '☁️ Cloud nonaktif'; return
    try:
        remote = {bl.name: bl for bl in b.client.list_blobs(b, prefix=_GCS_PREFIX, timeout=30)}; n = 0
        for lp, rel in _cloud_local_items():
            name = _GCS_PREFIX + rel; lm = os.path.getmtime(lp); bl = remote.get(name)
            if bl is not None and bl.size == os.path.getsize(lp):
                if bl.md5_hash == _md5_b64(lp) or (not rel.startswith(_STATE_SUB) and float((bl.metadata or {}).get('mtime') or 0) >= lm - 1): _gh_dirty().discard(rel); continue
            nb = b.blob(name); nb.metadata = {'mtime': str(lm)}; nb.upload_from_filename(lp, timeout=600); _gh_dirty().discard(rel); n += 1
        for rel in _GCS_PENDING_DEL:
            bl = remote.get(_GCS_PREFIX + rel)
            if bl is not None: bl.delete()
        _GCS_PENDING_DEL.clear()
        st.session_state['gcs_msg'] = f'☁️ Tersimpan ke cloud ({n} file dikirim).'
    except Exception as e_: st.session_state['gcs_msg'] = f'☁️ Gagal mengirim ke cloud ({type(e_).__name__}) — file tetap tersimpan lokal.'

# ---------------- GitHub (repo privat) sebagai penyimpanan cloud ----------------
# Butuh st.secrets: GITHUB_TOKEN (Fine-grained token, izin Contents: Read & Write pada repo ini), GITHUB_REPO ("akun/nama-repo"), opsional GITHUB_DATA_BRANCH (default "data").
# Data disimpan di branch TERPISAH ("data") agar commit-nya tidak memicu deploy ulang aplikasi (yang membaca branch utama).
def _gh_cfg():
    try:
        tok = st.secrets.get('GITHUB_TOKEN') or os.environ.get('BSG_GITHUB_TOKEN'); repo = st.secrets.get('GITHUB_REPO') or os.environ.get('BSG_GITHUB_REPO')
        br = st.secrets.get('GITHUB_DATA_BRANCH') or os.environ.get('BSG_GITHUB_DATA_BRANCH') or 'data'
    except Exception: return None
    return (str(tok).strip(), str(repo).strip().strip('/'), str(br).strip()) if (tok and repo) else None

def _gh_req(method, path, body=None, timeout=60):
    cfg = _gh_cfg()
    req = urllib.request.Request('https://api.github.com' + path, method=method, data=(json.dumps(body).encode('utf-8') if body is not None else None),
                                 headers={'Authorization': f'Bearer {cfg[0]}', 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'bushido-dashboard', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r_: raw_ = r_.read(); return r_.status, (json.loads(raw_) if raw_ else {})
    except urllib.error.HTTPError as e_:
        try: return e_.code, json.loads(e_.read() or b'{}')
        except Exception: return e_.code, {}

@st.cache_resource(show_spinner=False)
def _gh_neg(): return {'t': 0.0}   # waktu cek GitHub terakhir yang GAGAL (dicek ulang paling cepat tiap 30 detik)

@st.cache_resource(ttl=300, show_spinner=False)
def _gh_ready_ok():   # hanya hasil SUKSES yang di-cache (exception tidak di-cache) → begitu Secrets diperbaiki, langsung tersambung
    if not _gh_ready_check(): raise RuntimeError('GitHub belum siap')
    return True

def _gh_ready():
    if time.time() - _gh_neg()['t'] < 30: return False
    try: return _gh_ready_ok()
    except Exception: _gh_neg()['t'] = time.time(); return False

def _gh_ready_check():
    """True bila token & repo valid dan branch data tersedia (dibuat otomatis dari branch utama bila belum ada)."""
    try:
        cfg = _gh_cfg()
        if not cfg: return False
        _, repo, br = cfg
        s_, rp = _gh_req('GET', f'/repos/{repo}', timeout=10)
        if s_ != 200: return False
        s_, _r = _gh_req('GET', f'/repos/{repo}/git/ref/heads/{br}', timeout=10)
        if s_ == 404:
            s2, r2 = _gh_req('GET', f"/repos/{repo}/git/ref/heads/{rp.get('default_branch', 'main')}", timeout=10)
            if s2 != 200: return False
            s3, _x = _gh_req('POST', f'/repos/{repo}/git/refs', {'ref': f'refs/heads/{br}', 'sha': r2['object']['sha']}, timeout=20)
            return s3 in (200, 201)
        return s_ == 200
    except Exception: return False

@st.cache_resource(show_spinner=False)
def _gh_dirty(): return set()   # file lokal yang gagal terkirim → jangan ditimpa oleh isi cloud

@st.cache_resource(show_spinner=False)
def _gh_sync_state(): return {'t': 0.0}   # waktu sinkron-turun terakhir (dibagi semua sesi di server yang sama)

def _gh_blob_sha(data): return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()

def _gh_remote_files():
    _, repo, br = _gh_cfg(); s_, tr = _gh_req('GET', f'/repos/{repo}/git/trees/{br}?recursive=1', timeout=60)
    if s_ != 200: raise RuntimeError(f'daftar file cloud gagal (HTTP {s_})')
    return {t_['path']: t_ for t_ in tr.get('tree', []) if t_.get('type') == 'blob' and t_['path'].startswith(_GCS_PREFIX)}

def _gh_blob_to_file(repo, sha, lp, timeout=300):
    """Unduh isi blob langsung ke file (stream per 1 MB, format raw) — hemat memori dibanding JSON base64. Mengembalikan kode HTTP."""
    import tempfile, shutil
    cfg = _gh_cfg()
    req = urllib.request.Request(f'https://api.github.com/repos/{repo}/git/blobs/{sha}', headers={'Authorization': f'Bearer {cfg[0]}', 'Accept': 'application/vnd.github.raw+json', 'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'bushido-dashboard'})
    fd_, tmp_ = tempfile.mkstemp(suffix='.dl'); os.close(fd_)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r_, open(tmp_, 'wb') as f_:
            while True:
                ch_ = r_.read(1024 * 1024)
                if not ch_: break
                f_.write(ch_)
        _mkparent(lp); shutil.move(tmp_, lp); return 200
    except urllib.error.HTTPError as e_: return e_.code
    finally:
        try:
            if os.path.exists(tmp_): os.remove(tmp_)
        except Exception: pass

def _gh_down():
    _, repo, br = _gh_cfg(); n = 0; remote = _gh_remote_files()
    for path, t_ in remote.items():
        rel = path[len(_GCS_PREFIX):]; lp = _cloud_local_path(rel)
        if lp is None or rel in _gh_dirty(): continue
        if os.path.exists(lp):
            with open(lp, 'rb') as f_: same = _gh_blob_sha(f_.read()) == t_['sha']
            if same: continue
        s_ = _gh_blob_to_file(repo, t_['sha'], lp)
        if s_ != 200: raise RuntimeError(f'unduh {rel} gagal (HTTP {s_})')
        n += 1
    for n_ in _STATE_FILES:   # file pengaturan yang ada di lokal tapi belum pernah ada di cloud → kirim sekali (migrasi otomatis)
        if os.path.isfile(n_) and (_GCS_PREFIX + _STATE_SUB + n_) not in remote: cloud_push_file(n_)
    return n

def _gh_up():
    _, repo, br = _gh_cfg(); remote = _gh_remote_files(); n = 0; skipped = []
    for lp, rel in _cloud_local_items():
            path = _GCS_PREFIX + rel
            with open(lp, 'rb') as f_: data = f_.read()
            if path in remote and remote[path]['sha'] == _gh_blob_sha(data): _gh_dirty().discard(rel); continue
            if len(data) > 95 * 1024 * 1024: skipped.append(rel); continue   # batas GitHub 100 MB per file
            body = {'message': f'upload {rel}', 'content': base64.b64encode(data).decode('ascii'), 'branch': br}
            if path in remote: body['sha'] = remote[path]['sha']
            s_, _r = _gh_req('PUT', f'/repos/{repo}/contents/{urllib.parse.quote(path)}', body, timeout=600)
            if s_ not in (200, 201): _gh_dirty().add(rel); raise RuntimeError(f'kirim {rel} gagal (HTTP {s_})')
            _gh_dirty().discard(rel); n += 1
    for rel in list(_GCS_PENDING_DEL):
        if _GCS_PREFIX + rel in remote:
            _gh_req('DELETE', f'/repos/{repo}/contents/{urllib.parse.quote(_GCS_PREFIX + rel)}', {'message': f'hapus {rel}', 'sha': remote[_GCS_PREFIX + rel]['sha'], 'branch': br}, timeout=60)
    _GCS_PENDING_DEL.clear()
    return n, skipped

def _cloud_kind():
    if ARCHIVE_MODE: return None
    if _gh_cfg(): return 'github' if _gh_ready() else 'off'
    return 'gcs' if _gcs_bucket() is not None else 'off'

def _cloud_ready(): return _cloud_kind() in ('github', 'gcs')

def _gh_diag():
    """Alasan cloud GitHub tidak aktif (ditampilkan di sidebar agar mudah diperbaiki)."""
    cfg = _gh_cfg()
    if not cfg: return 'GITHUB_TOKEN / GITHUB_REPO tidak ada di Secrets'
    _, repo, br = cfg
    if repo.lower().startswith('http') or repo.count('/') != 1: return f'GITHUB_REPO harus berbentuk "akun/nama-repo" (sekarang: {repo[:45]})'
    try:
        s_, _r = _gh_req('GET', f'/repos/{repo}', timeout=10)
        if s_ == 401: return 'token ditolak GitHub (401) — token salah, sudah di-Regenerate, atau kedaluwarsa. Tempel token terbaru di Secrets.'
        if s_ in (403, 404): return f'repo {repo} tidak bisa diakses token ini (HTTP {s_}) — cek nama repo & Repository access token'
        if s_ != 200: return f'GitHub menjawab HTTP {s_}'
        s_, _r = _gh_req('GET', f'/repos/{repo}/git/ref/heads/{br}', timeout=10)
        if s_ != 200: return f'branch {br} tidak terbaca (HTTP {s_}) — token butuh izin Contents: Read and write'
    except Exception as e_: return f'GitHub tidak bisa dihubungi ({type(e_).__name__})'
    return 'koneksi sekarang OK — klik Sambung ulang cloud'

def gcs_sync_down(force=False):
    """Ambil data mentah dari cloud (GitHub privat atau Google Cloud Storage) bila ONLINE. Sekali per sesi (force=True = paksa)."""
    if st.session_state.get('gcs_down_done') and not force and st.session_state.get('gcs_down_off') and _cloud_ready(): force = True   # tadi cloud mati, sekarang hidup → ambil data
    if ARCHIVE_MODE or (st.session_state.get('gcs_down_done') and not force): return
    kind = _cloud_kind(); st.session_state['gcs_down_off'] = kind not in ('github', 'gcs')
    if kind == 'github':
        _stt = _gh_sync_state()
        if time.time() - _stt.get('busy', 0.0) < 900:   # sesi lain sedang mengunduh → jangan unduh dobel (penyebab memori penuh); pakai data lokal dulu
            st.session_state['gcs_msg'] = '☁️ GitHub sedang disinkronkan oleh sesi lain — memakai data lokal'; return
        if not force and (time.time() - _stt['t']) < 600:   # sesi lain baru saja sinkron → lewati; tombol 'Muat ulang dari cloud' tetap memaksa
            st.session_state['gcs_msg'] = '☁️ GitHub tersinkron (sinkron terakhir < 10 menit lalu)'; st.session_state['gcs_down_done'] = True; return
        _stt['busy'] = time.time()
        try: st.session_state['gcs_msg'] = f'☁️ GitHub tersinkron ({_gh_down()} file diperbarui)'; _stt['t'] = time.time()
        except Exception as e_: st.session_state['gcs_msg'] = f'☁️ GitHub gagal dibaca: {str(e_)[:60]}'; _stt['t'] = time.time() - 540   # gagal → coba lagi ±1 menit kemudian, bukan oleh semua sesi sekaligus
        finally: _stt['busy'] = 0.0
        st.session_state['gcs_down_done'] = True
    elif kind == 'gcs': _gcs_down(force)
    else: st.session_state['gcs_msg'] = '☁️ Cloud nonaktif — ' + _gh_diag(); st.session_state['gcs_down_done'] = True

def gcs_sync_up():
    """Kirim data mentah yang baru / berubah ke cloud (dipanggil setelah setiap upload)."""
    kind = _cloud_kind()
    if kind == 'github':
        try:
            n_, sk_ = _gh_up(); st.session_state['gcs_msg'] = f'☁️ Tersimpan ke GitHub ({n_} file)' + (f' · terlalu besar: {", ".join(sk_)}' if sk_ else '')
        except Exception as e_: st.session_state['gcs_msg'] = f'☁️ GitHub gagal: {str(e_)[:60]} — file tetap lokal'
    elif kind == 'gcs': _gcs_up()
    else: st.session_state['gcs_msg'] = '☁️ Cloud nonaktif'

def gh_squash_history():
    """BERSIHKAN RIWAYAT CLOUD: branch data di-reset jadi 1 commit berisi versi TERAKHIR semua file (isi file tidak berubah).
    Riwayat versi lama dibuang → ukuran repo tidak terus membengkak. Return (ok, pesan)."""
    if _cloud_kind() != 'github': return False, 'Cloud GitHub belum aktif.'
    try:
        gcs_sync_up()   # pastikan perubahan lokal terakhir sudah terkirim dulu
        _, repo, br = _gh_cfg()
        s_, ref_ = _gh_req('GET', f'/repos/{repo}/git/ref/heads/{br}', timeout=20)
        if s_ != 200: return False, f'Branch {br} tidak terbaca (HTTP {s_}).'
        s_, cm_ = _gh_req('GET', f"/repos/{repo}/git/commits/{ref_['object']['sha']}", timeout=20)
        if s_ != 200: return False, f'Commit terakhir tidak terbaca (HTTP {s_}).'
        msg_ = 'Bersihkan riwayat data — snapshot ' + _wib_now().strftime('%d %b %Y %H:%M WIB')
        s_, new_ = _gh_req('POST', f'/repos/{repo}/git/commits', {'message': msg_, 'tree': cm_['tree']['sha'], 'parents': []}, timeout=60)
        if s_ not in (200, 201): return False, f'Gagal membuat snapshot (HTTP {s_}).'
        s_, _r = _gh_req('PATCH', f'/repos/{repo}/git/refs/heads/{br}', {'sha': new_['sha'], 'force': True}, timeout=30)
        if s_ != 200: return False, f'Gagal mengganti branch {br} (HTTP {s_}).'
        return True, 'Riwayat cloud dibersihkan. Semua file versi terakhir tetap tersimpan.'
    except Exception as e_: return False, f'Gagal: {str(e_)[:80]}'

def cloud_push_file(f):
    """Kirim SATU file (pengaturan JSON / metadata) ke cloud tepat setelah disimpan — dipanggil otomatis oleh save_json()."""
    if ARCHIVE_MODE: return
    rel = _cloud_rel_of(f)
    if not rel or not os.path.isfile(f): return
    kind = _cloud_kind()
    if kind not in ('github', 'gcs'): return
    try:
        with open(f, 'rb') as f_: data = f_.read()
        if kind == 'github':
            _, repo, br = _gh_cfg(); path = urllib.parse.quote(_GCS_PREFIX + rel)
            for _try in range(3):   # 409/422 = sha berubah (commit lain barusan) → ambil sha terbaru & ulangi
                s_, cur = _gh_req('GET', f'/repos/{repo}/contents/{path}?ref={urllib.parse.quote(br)}', timeout=30)
                body = {'message': f'simpan {rel}', 'content': base64.b64encode(data).decode('ascii'), 'branch': br}
                if s_ == 200 and isinstance(cur, dict) and cur.get('sha'):
                    if cur['sha'] == _gh_blob_sha(data): break   # isi cloud sudah sama
                    body['sha'] = cur['sha']
                s_, _r = _gh_req('PUT', f'/repos/{repo}/contents/{path}', body, timeout=120)
                if s_ in (200, 201): break
                if s_ not in (409, 422) or _try == 2: raise RuntimeError(f'HTTP {s_}')
                time.sleep(1.0)
        else:
            nb = _gcs_bucket().blob(_GCS_PREFIX + rel); nb.metadata = {'mtime': str(os.path.getmtime(f))}; nb.upload_from_filename(f, timeout=120)
        _gh_dirty().discard(rel)
    except Exception as e_:
        _gh_dirty().add(rel)   # jangan ditimpa versi cloud yang lama; dikirim ulang saat sinkron berikutnya
        try: st.session_state['gcs_msg'] = f'☁️ Gagal menyimpan {rel} ke cloud: {str(e_)[:60]} — tersimpan lokal'
        except Exception: pass   # dipanggil dari penjadwal (tanpa sesi browser)

gcs_sync_down()   # ONLINE: ambil data mentah terbaru dari cloud sebelum file dibaca
_tick('sinkron cloud')

DEFAULT_KPI_DEALER = {
    'SIP PANJI':   {'T. STU': 85, 'T. MAXI': 35, 'T. CLASSY': 7,  'T. MP': 24, 'T. INC': 85, 'T. ACC%': 50.0, 'T. MYDR': 0, 'T. G REV': 0},
    'SIP BESUKI':  {'T. STU': 40, 'T. MAXI': 20, 'T. CLASSY': 8,  'T. MP': 7,  'T. INC': 48, 'T. ACC%': 54.0, 'T. MYDR': 0, 'T. G REV': 0},
    'SIP A. YANI': {'T. STU': 35, 'T. MAXI': 22, 'T. CLASSY': 4,  'T. MP': 6,  'T. INC': 13, 'T. ACC%': 55.0, 'T. MYDR': 0, 'T. G REV': 0},
    'SIP SRONO':   {'T. STU': 90, 'T. MAXI': 50, 'T. CLASSY': 12, 'T. MP': 26, 'T. INC': 70, 'T. ACC%': 50.0, 'T. MYDR': 0, 'T. G REV': 0},
    'SIP SIAGA':   {'T. STU': 60, 'T. MAXI': 36, 'T. CLASSY': 9,  'T. MP': 11, 'T. INC': 30, 'T. ACC%': 50.0, 'T. MYDR': 0, 'T. G REV': 0},
    'SIP SOBO':    {'T. STU': 50, 'T. MAXI': 34, 'T. CLASSY': 9,  'T. MP': 10, 'T. INC': 30, 'T. ACC%': 50.0, 'T. MYDR': 0, 'T. G REV': 0},
    'SIP GIRI':    {'T. STU': 35, 'T. MAXI': 7,  'T. CLASSY': 3,  'T. MP': 5,  'T. INC': 15, 'T. ACC%': 50.0, 'T. MYDR': 0, 'T. G REV': 0},
}

def clean_str(val): return '' if pd.isna(val) else ' '.join(str(val).split()).upper()
def nospace_str(val): return '' if pd.isna(val) else ''.join(str(val).split()).upper()
def alnum_str(val): return '' if pd.isna(val) else ''.join(c for c in str(val).upper() if c.isalnum())
FIXED_COUNTER_TARGETS_NS = {alnum_str(k): v for k, v in FIXED_COUNTER_TARGETS.items()}

def normalize_dealer_name(val):
    s = clean_str(val)
    if not s or s in ['NAN', 'NONE'] or s in daftar_dealer: return s
    if any(k in s for k in ['A YANI', 'A. YANI', 'AYANI', 'A.YANI', 'AHMAD YANI']): return 'SIP A. YANI'
    for k, v in [('BESUKI', 'SIP BESUKI'), ('PANJI', 'SIP PANJI'), ('SRONO', 'SIP SRONO'), ('SIAGA', 'SIP SIAGA'), ('SOBO', 'SIP SOBO'), ('GIRI', 'SIP GIRI')]:
        if k in s: return v
    return s

JEMBER_FILE_KEYS = [('GAJAH', 'SIP GAJAH MADA'), ('KEBONSARI', 'SIP KEBONSARI'), ('SUMBERSARI', 'SIP SUMBERSARI'), ('NANGKAAN', 'SIP NANGKAAN'), ('BONDOWOSO', 'SIP BONDOWOSO'), ('RAMBIPUJI', 'SIP RAMBIPUJI'),
                    ('AMBULU', 'SIP AMBULU'), ('TRUNOJOYO', 'SIP TRUNOJOYO'), ('BALUNG', 'SIP BALUNG')]
def jb_file_dealer(name):
    """Nama dealer dari nama file Database: 7 dealer inti seperti biasa; dealer Jember lain (Gajah Mada, Ambulu, dst) dikenali dari kata kunci nama file."""
    s_ = normalize_dealer_name(name)
    if s_ in daftar_dealer: return s_
    u_ = re.sub(r'[^A-Z0-9]', '', str(name).upper())
    if 'SENTRAL' in u_: return 'SENTRAL YAMAHA JEMBER'   # file Sentral memuat beberapa dealer; dipecah per Point Code (lookup kolom V & X)
    for k_, v_ in JEMBER_FILE_KEYS:
        if k_ in u_: return v_
    return s_

def safe_int(val, default=0):
    try: return default if pd.isna(val) else int(float(str(val).replace(',', '').replace('%', '').strip()))
    except Exception: return default

def safe_float(val, default=0.0):
    try: return default if pd.isna(val) else float(str(val).replace(',', '').replace('%', '').strip())
    except Exception: return default

def strip_formatting_tags(text):
    return ' '.join(re.sub(r'<[^>]+>', '', str(text).replace('<br>', ' ').replace('<br/>', ' ').replace('</p>', ' ')).split()) if text else ''

def limit_words(text, max_words=MAX_NARRATIVE_WORDS):
    clean_txt = strip_formatting_tags(text)
    if not clean_txt: return ''
    words = clean_txt.split()
    if len(words) <= max_words: return clean_txt
    truncated = ' '.join(words[:max_words]).rstrip(',;:-')
    return truncated if truncated.endswith('.') else truncated + '.'

MAX_PLAN_WORDS = 40   # Action Plan + How To digabung dalam satu kolom

def format_paragraphs_html(text, max_words=MAX_NARRATIVE_WORDS):
    clean_txt = limit_words(text, max_words)
    return f'<p class="nar-p">{clean_txt}</p>' if clean_txt else ''

def format_full_html(text):
    """Seperti format_paragraphs_html tetapi TANPA batas kata; baris baru menjadi paragraf terpisah (dipakai baris Market Overview)."""
    parts_ = [_html.escape(' '.join(re.sub(r'<[^>]+>', '', l_).split())) for l_ in str(text or '').split('\n')]
    return ''.join(f'<p class="nar-p">{l_}</p>' for l_ in parts_ if l_)

def calc_rational_7d_addition(curr_stu, monthly_targ, curr_day, next_day, pct_curr_dec, pct_next_dec, active_mp=1, avg3=None, workdays=None):
    sisa_hr, hr_jalan, delta_pct = max(1, next_day - curr_day), max(1, curr_day), max(0.12, pct_next_dec - pct_curr_dec)
    normal_period_quota = monthly_targ * delta_pct if monthly_targ > 0 else max(2.0, active_mp * 1.5)
    stretch_from_rate = ((curr_stu / hr_jalan) * sisa_hr * 1.8) + max(1.0, active_mp * 0.6)
    ideal_now = monthly_targ * pct_curr_dec
    if ideal_now > 0 and curr_stu < (ideal_now * 0.5):
        add_stu = min(round((normal_period_quota * 0.65) + (stretch_from_rate * 0.35)), max(curr_stu + 4, round(normal_period_quota * 1.15), round(active_mp * 1.5)))
    else: add_stu = round(normal_period_quota + (max(0.0, ideal_now - curr_stu) * 0.30))
    add_stu = max(max(2, round(active_mp * 0.8)) if monthly_targ >= 10 else 1, add_stu)
    if avg3 is not None and workdays and avg3 > 0:   # target perbaikan disesuaikan forecast AVG 3 (pace 3 hari kerja terakhir × sisa hari kerja) → achievable, tidak lebih muluk dari hitungan lama
        add_stu = max(1, min(add_stu, int(math.ceil(avg3 * workdays))))
    return int(add_stu), int(curr_stu + add_stu)

def calc_table_height(df, row_h=35, head_h=38): return 150 if (df is None or df.empty) else (len(df) * row_h) + head_h + 3

def get_neon_gradient_hex(ratio):
    return '#1D3FD8'   # tema putih-biru: seluruh teks & angka tabel berwarna biru

def build_compact_html_string(df_items, df_full, columns, name_col, metric_col, table_dom_id, header_labels=None, ultra_compact=False, title_text=None, highlight_names=None, wrap_first=False):
    if df_full is None or df_full.empty: return ''
    hdrs = header_labels if (header_labels is not None and len(header_labels) == len(columns)) else columns
    min_v = float(df_items[metric_col].min()) if (df_items is not None and not df_items.empty and metric_col in df_items.columns) else 0.0
    max_v = float(df_items[metric_col].max()) if (df_items is not None and not df_items.empty and metric_col in df_items.columns) else 0.0
    n_items = len(df_items) if df_items is not None else 0
    wrap_cls, tbl_cls = ('ultra-compact-wrap', 'ultra-compact-tbl') if ultra_compact else ('compact-table-wrap', 'compact-tbl')
    banner_html = f'<div class="cap-title-banner">🐺 {title_text}</div>' if title_text else ''
    html = [f'<div id="{table_dom_id}" class="{wrap_cls}">{banner_html}<table class="{tbl_cls}"><thead><tr>'] + [(f'<th style="white-space:normal;font-size:11px;padding:5px 4px;text-align:left;line-height:1.2;">{h}</th>' if wrap_first == 'all' else f'<th>{h}</th>') for h in hdrs] + ['</tr></thead><tbody>']
    for _, row in df_full.iterrows():
        nm = str(row[name_col])
        style = 'background-color: #4318FF; color: #FFFFFF; font-weight: 800;' if (nm.startswith('TOTAL') or nm.startswith('CREDIT SHARE')) else ('background-color: #EAF0FF; color: #1E3A8A; font-weight: 800;' if (nm in SUBTOTAL_ROW_LABELS or nm.startswith('SUB ') or (highlight_names is not None and nm in highlight_names)) else '')
        if not style and '_row_ratio' in df_full.columns and pd.notna(row['_row_ratio']):
            style = f'color: {get_neon_gradient_hex(float(row["_row_ratio"]))};'
        if not style and df_items is not None and not df_items.empty and metric_col in df_items.columns:
            m_idx = df_items.index[df_items[name_col] == nm].tolist()
            if m_idx:
                v = float(df_items.loc[m_idx[0], metric_col])
                style = f'color: {get_neon_gradient_hex(((v - min_v) / (max_v - min_v)) if max_v > min_v else (m_idx[0] / max(1, n_items - 1)))};'
        if wrap_first == 'all' and nm.startswith('TOTAL') and '_summary' in df_full.columns and pd.notna(row['_summary']):   # baris total: 1 sel gabungan selebar tabel agar terbaca
            html.append(f'<tr style="{style}"><td colspan="{len(columns)}" style="white-space:normal;text-align:center;font-size:12.5px;padding:9px 8px;line-height:1.4;letter-spacing:0.3px;">{row["_summary"]}</td></tr>')
            continue
        html.append(f'<tr style="{style}">' + ''.join((f'<td style="white-space:normal;word-break:break-word;font-size:11.5px;padding:4px 5px;text-align:left;line-height:1.25;{"width:30px;" if ci_c == 0 else ""}">{row[c]}</td>' if wrap_first == 'all' else (f'<td style="white-space:normal;word-break:break-word;min-width:150px;max-width:260px;line-height:1.25;">{row[c]}</td>' if (wrap_first and ci_c == 0) else f'<td>{row[c]}</td>')) for ci_c, c in enumerate(columns)) + '</tr>')
    return ''.join(html + ['</tbody></table></div>'])

def render_table_image_buttons(table_dom_id, file_label, standalone_html=None):
    safe_fname, hidden_payload = re.sub(r'[^a-zA-Z0-9_-]', '_', file_label), json.dumps(standalone_html or '')
    components.html(f"""<html><head><script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script><style>
        body {{ margin: 0; padding: 2px 0; background: transparent; font-family: 'Source Sans Pro', sans-serif; display: flex; align-items: center; gap: 8px; }}
        .act-btn {{ background-color: #EAF0FF; color: #1E3A8A; border: 1px solid #8FA8F0; border-radius: 6px; padding: 5px 11px; font-size: 12px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; transition: all 0.15s; }}
        .act-btn:hover {{ background-color: #4318FF; color: #FFFFFF; border-color: #4318FF; }}
        #status_msg {{ font-size: 12px; color: #12A150; font-weight: 600; margin-left: 6px; }}
        #offscreen_holder {{ position: fixed; left: -9999px; top: 0; background: #FFFFFF; padding: 10px; z-index: -1; }}
        .compact-table-wrap, .ultra-compact-wrap {{ border-radius: 8px; border: 1px solid #8FA8F0; background-color: #FFFFFF; overflow: hidden; }}
        .cap-title-banner {{ background: linear-gradient(90deg, #4318FF 0%, #3B6BFF 100%); color: #FFFFFF !important; font-family: 'Source Sans Pro', sans-serif; font-size: 15px; font-weight: 800; padding: 9px 14px; border-bottom: 2px solid #3B18FF; letter-spacing: 0.4px; text-align: left; }}
        table.compact-tbl, table.ultra-compact-tbl {{ border-collapse: collapse; font-family: 'Source Sans Pro', sans-serif; font-size: 13.5px; background-color: #FFFFFF; width: 100%; }}
        table.compact-tbl th, table.ultra-compact-tbl th {{ background-color: #EAF0FF; color: #1E3A8A; font-weight: 800; padding: 6px 6px; border: 1px solid #8FA8F0; text-align: right; white-space: nowrap; }}
        table.compact-tbl th:first-child, table.compact-tbl td:first-child, table.ultra-compact-tbl th:first-child, table.ultra-compact-tbl td:first-child {{ text-align: left; padding-left: 8px; }}
        table.compact-tbl td, table.ultra-compact-tbl td {{ padding: 5px 6px; border: 1px solid #8FA8F0; text-align: right; white-space: nowrap; font-weight: 700; }}
    </style></head><body>
    <button class="act-btn" onclick="captureTbl('copy')">📸 Copy Tabel (Gambar)</button>
    <button class="act-btn" onclick="captureTbl('jpg')">📥 Download JPG</button>
    <span id="status_msg"></span><div id="offscreen_holder"></div>
    <script>
    {_H2C_JS}
    const fallbackHtml = {hidden_payload};
    async function captureTbl(mode) {{
        const msg = document.getElementById('status_msg'); msg.style.color = '#D68A00'; msg.innerText = 'Memproses gambar...';
        try {{
            const holder = document.getElementById('offscreen_holder');
            let targetEl = fallbackHtml ? (holder.innerHTML = fallbackHtml, holder.firstElementChild) : window.parent.document.getElementById('{table_dom_id}');
            if (!targetEl) {{ msg.style.color = '#E0115F'; msg.innerText = 'Tabel tidak ditemukan.'; return; }}
            const canvas = await html2canvas(targetEl,h2cO(targetEl));
            if (mode === 'copy') {{
                canvas.toBlob(async (blob) => {{
                    try {{
                        await navigator.clipboard.write([new ClipboardItem({{ 'image/png': blob }})]);
                        msg.style.color = '#12A150'; msg.innerText = '✅ Gambar berhasil disalin ke Clipboard! (Siap Ctrl+V di WA/Excel)';
                    }} catch (err) {{
                        const a = document.createElement('a'); a.href = canvas.toDataURL('image/jpeg', 0.95); a.download = '{safe_fname}.jpg'; a.click();
                        msg.style.color = '#0891B2'; msg.innerText = '📥 Browser membatasi clipboard, gambar otomatis diunduh sebagai JPG.';
                    }}
                    setTimeout(() => msg.innerText = '', 4500);
                }}, 'image/png');
            }} else {{
                const a = document.createElement('a'); a.href = canvas.toDataURL('image/jpeg', 0.95); a.download = '{safe_fname}.jpg'; a.click();
                msg.style.color = '#12A150'; msg.innerText = '✅ File {safe_fname}.jpg berhasil diunduh!';
                setTimeout(() => msg.innerText = '', 4000);
            }}
            holder.innerHTML = '';
        }} catch (e) {{ msg.style.color = '#E0115F'; msg.innerText = 'Gagal membuat gambar: ' + e.message; }}
    }}
    </script></body></html>""", height=36)

def render_compact_html_table(df_items, df_full, columns, name_col, metric_col, key_suffix='tbl', header_labels=None, ultra_compact=False, title_text=None, custom_capture_html=None, highlight_names=None, wrap_first=False):
    if df_full is None or df_full.empty: return
    dom_id = f"Capture_{re.sub(r'[^a-zA-Z0-9]', '_', key_suffix)}"
    html_display_str = build_compact_html_string(df_items, df_full, columns, name_col, metric_col, dom_id, header_labels=header_labels, ultra_compact=ultra_compact, title_text=None, highlight_names=highlight_names, wrap_first=wrap_first)
    cap_title = title_text if title_text else key_suffix.replace('_', ' ')
    html_capture_str = custom_capture_html if custom_capture_html is not None else build_compact_html_string(df_items, df_full, columns, name_col, metric_col, f"{dom_id}_cap", header_labels=header_labels, ultra_compact=ultra_compact, title_text=cap_title, highlight_names=highlight_names, wrap_first=wrap_first)
    if ultra_compact:
        safe_fname, comp_height, hidden_uc_payload = re.sub(r'[^a-zA-Z0-9_-]', '_', key_suffix), (len(df_full) * 29) + 100, json.dumps(html_capture_str)
        components.html(f"""<html><head><script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script><style>
            body {{ margin: 0; padding: 0; background: transparent; font-family: 'Source Sans Pro', sans-serif; color: #1E3A8A; }}
            .ultra-compact-wrap {{ width: 100%; overflow-x: hidden; margin-bottom: 6px; border-radius: 8px; border: 1px solid #8FA8F0; background-color: #FFFFFF; }}
            .cap-title-banner {{ background: linear-gradient(90deg, #4318FF 0%, #3B6BFF 100%); color: #FFFFFF !important; font-family: 'Source Sans Pro', sans-serif; font-size: 15px; font-weight: 800; padding: 9px 14px; border-bottom: 2px solid #3B18FF; letter-spacing: 0.4px; text-align: left; }}
            table.ultra-compact-tbl {{ width: 100%; table-layout: fixed; border-collapse: collapse; font-family: 'Source Sans Pro', sans-serif; font-size: 13.5px; background-color: #FFFFFF; }}
            table.ultra-compact-tbl th {{ background-color: #EAF0FF; color: #1E3A8A; font-weight: 800; padding: 6px 3px; border-bottom: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; text-align: center; white-space: normal; line-height: 1.15; font-size: 11.5px; word-break: break-word; }}
            table.ultra-compact-tbl th:first-child, table.ultra-compact-tbl td:first-child {{ width: 17.5%; text-align: left; padding-left: 8px; font-size: 12px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
            table.ultra-compact-tbl td {{ padding: 5px 5px; border-bottom: 1px solid #8FA8F0; border-right: 1px solid #8FA8F0; text-align: right; white-space: nowrap; font-weight: 700; font-size: 13.5px; overflow: hidden; }}
            table.ultra-compact-tbl tr:hover td {{ background-color: rgba(67,24,255,0.07); }}
            .toolbar {{ display: flex; align-items: center; gap: 8px; padding-top: 2px; }}
            .act-btn {{ background-color: #EAF0FF; color: #1E3A8A; border: 1px solid #8FA8F0; border-radius: 6px; padding: 5px 11px; font-size: 12px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; transition: all 0.15s; }}
            .act-btn:hover {{ background-color: #4318FF; color: #FFFFFF; border-color: #4318FF; }}
            #status_msg {{ font-size: 12px; color: #12A150; font-weight: 600; margin-left: 6px; }}
            #offscreen_uc {{ position: fixed; left: -9999px; top: 0; width: 1350px; background: #FFFFFF; padding: 10px; z-index: -1; }}
        </style></head><body>{html_display_str}
        <div class="toolbar"><button class="act-btn" onclick="captureUC('copy')">📸 Copy Tabel (Gambar)</button><button class="act-btn" onclick="captureUC('jpg')">📥 Download JPG</button><span id="status_msg"></span></div>
        <div id="offscreen_uc"></div>
        <script>
        {_H2C_JS}
    const ucCaptureHtml = {hidden_uc_payload};
        async function captureUC(mode) {{
            const msg = document.getElementById('status_msg'); msg.style.color = '#D68A00'; msg.innerText = 'Memproses gambar...';
            try {{
                const holder = document.getElementById('offscreen_uc'); holder.innerHTML = ucCaptureHtml;
                const canvas = await html2canvas(holder.firstElementChild,h2cO(holder.firstElementChild));
                holder.innerHTML = '';
                if (mode === 'copy') {{
                    canvas.toBlob(async (blob) => {{
                        try {{
                            await navigator.clipboard.write([new ClipboardItem({{ 'image/png': blob }})]);
                            msg.style.color = '#12A150'; msg.innerText = '✅ Gambar tabel + Judul disalin ke Clipboard! (Siap Ctrl+V di WA/Excel)';
                        }} catch (err) {{
                            const a = document.createElement('a'); a.href = canvas.toDataURL('image/jpeg', 0.95); a.download = '{safe_fname}.jpg'; a.click();
                            msg.style.color = '#0891B2'; msg.innerText = '📥 Gambar otomatis diunduh sebagai JPG.';
                        }}
                        setTimeout(() => msg.innerText = '', 4500);
                    }}, 'image/png');
                }} else {{
                    const a = document.createElement('a'); a.href = canvas.toDataURL('image/jpeg', 0.95); a.download = '{safe_fname}.jpg'; a.click();
                    msg.style.color = '#12A150'; msg.innerText = '✅ File {safe_fname}.jpg berhasil diunduh!';
                    setTimeout(() => msg.innerText = '', 4000);
                }}
            }} catch (e) {{ msg.style.color = '#E0115F'; msg.innerText = 'Gagal membuat gambar: ' + e.message; }}
        }}
        </script></body></html>""", height=comp_height, scrolling=False)
    else:
        st.markdown(html_display_str, unsafe_allow_html=True)
        render_table_image_buttons(dom_id, key_suffix, standalone_html=html_capture_str)

# ---------------------------------------------------------------- LOKASI DEALER (TERKUNCI) & INTEL LOKAL RING 1 ----
# Ubah di sini bila ada dealer baru / pindah lokasi. Kunci = nama dealer persis seperti di data (huruf besar).
DEALER_LOKASI = {
    'SIP BESUKI':  ('Besuki',          'Situbondo'),
    'SIP PANJI':   ('Panji',           'Situbondo'),
    'SIP SIAGA':   ('Genteng',         'Banyuwangi'),
    'SIP SRONO':   ('Srono',           'Banyuwangi'),
    'SIP SOBO':    ('Sobo',            'Banyuwangi'),
    'SIP A. YANI': ('Banyuwangi Kota', 'Banyuwangi'),
    'SIP GIRI':    ('Giri',            'Banyuwangi'),
}
LOKAL_INTEL_FILE = _ABS('lokal_intel_saved.json')

def _lokasi_dealer(nama):
    """(kecamatan, kabupaten) dealer, atau None bila nama bukan salah satu dealer terdaftar (mis. TOTAL)."""
    n = ' '.join(str(nama).upper().split())
    if n in DEALER_LOKASI: return DEALER_LOKASI[n]
    n_ = re.sub(r'[^A-Z0-9]', '', n)   # toleran titik/spasi: 'SIP A YANI' == 'SIP A. YANI'
    for k_, v_ in DEALER_LOKASI.items():
        kk_ = re.sub(r'[^A-Z0-9]', '', k_)
        if k_ in n or (n_ and kk_ in n_): return v_
    return None

LOKAL_ALL_KEY = '__SEMUA_DEALER__'

def _norm_dealer(n):
    return ' '.join(re.sub(r'[*#_`]', ' ', str(n)).upper().split())

def lokal_intel_all_get():
    return load_json(LOKAL_INTEL_FILE).get(LOKAL_ALL_KEY, {}) or {}

def lokal_intel_all_set(text):
    d_ = load_json(LOKAL_INTEL_FILE)
    if text and text.strip(): d_[LOKAL_ALL_KEY] = {'text': text.strip()[:60000], 'ts': _wib_now().strftime('%Y-%m-%d %H:%M')}
    else: d_.pop(LOKAL_ALL_KEY, None)
    save_json(d_, LOKAL_INTEL_FILE)

_DLR_HDR = re.compile(r'^[#*\s>-]*DEALER\s*:\s*(.+?)[*\s]*$', re.I | re.M)

def _dlr_known_hdr():
    """Pola header 'DEALER: SIP XXX' berdasarkan nama dealer terdaftar. TIDAK bergantung pada baris baru,
    sehingga tetap terbaca walau hasil paste menyatu 1 baris (mis. 'DEALER: SIP BESUKIRing 1: ...')."""
    alts_ = []
    for k_ in sorted(DEALER_LOKASI, key=len, reverse=True):
        alts_.append(r'[\s.]*'.join(re.escape(w_) for w_ in re.split(r'[\s.]+', k_.strip()) if w_))
    return re.compile(r'DEALER\s*:\s*[*_`#\s]*(' + '|'.join(alts_) + r')', re.I)

def _dlr_canon(raw):
    a_ = re.sub(r'[^A-Z0-9]', '', str(raw).upper())
    for k_ in DEALER_LOKASI:
        if re.sub(r'[^A-Z0-9]', '', k_) == a_: return k_
    return _norm_dealer(raw)

def lokal_intel_split(text):
    """Pecah laporan Deep Research (header 'DEALER: NAMA') menjadi {NAMA DEALER: isi bagian}."""
    text = text or ''
    out, ms = {}, list(_dlr_known_hdr().finditer(text))
    if ms:
        for i_, m_ in enumerate(ms):
            end_ = ms[i_ + 1].start() if i_ + 1 < len(ms) else len(text)
            out[_dlr_canon(m_.group(1))] = text[m_.end():end_].strip()
        return out
    for i_, m_ in enumerate(list(_DLR_HDR.finditer(text))):   # cadangan: format baris-per-baris untuk nama dealer di luar daftar
        ms.append(m_)
    for i_, m_ in enumerate(ms):
        end_ = ms[i_ + 1].start() if i_ + 1 < len(ms) else len(text)
        out[_norm_dealer(m_.group(1))] = text[m_.end():end_].strip()
    return out

def lokal_intel_get(dealer):
    """Intel lokal untuk 1 dealer: ambil bagiannya dari laporan SEMUA dealer; cadangan: data per-dealer lama."""
    d_ = _norm_dealer(dealer); da_ = re.sub(r'[^A-Z0-9]', '', d_); allv = lokal_intel_all_get()
    if allv.get('text'):
        for k_, v_ in lokal_intel_split(allv['text']).items():
            ka_ = re.sub(r'[^A-Z0-9]', '', k_)
            if v_ and ka_ and (ka_ == da_ or ka_ in da_ or da_ in ka_):
                return {'text': v_, 'ts': allv.get('ts', ''), 'src': 'semua'}
    old = load_json(LOKAL_INTEL_FILE).get(' '.join(str(dealer).upper().split()), {}) or {}
    return old


_KONTEN_KEYS = [('profil', r'Profil\s*pembeli'), ('model', r'Model\s*(?:Yamaha\s*)?populer'), ('format', r'Format\s*(?:konten\s*)?viral'),
                ('fyp', r'FYP\s*(?:medsos|media\s*sosial)'), ('hook', r'Hook\s*(?:lokal|3\s*detik)'), ('cari', r'(?:Keyword\s*(?:&|dan)?\s*tagar|Tren\s*pencarian)'),
                ('live', r'Strategi\s*live'), ('kalender', r'Kalender\s*(?:konten\s*)?7\s*hari'), ('ide', r'Ide\s*(?:konten(?:\s*dealer)?|tiru[-\s]*modifikasi)')]
_FYP_SPLIT = re.compile('(?:' + '|'.join(rx_ for _, rx_ in _KONTEN_KEYS) + r')\s*:?', re.I)

def _intel_rapikan(t_):
    """Bersihkan teks hasil Deep Research: buang URL & tag, pisahkan poin ke baris baru, pipa jadi koma."""
    t_ = re.sub(r'https?://\S+', '', str(t_ or ''))
    t_ = re.sub(r'\b(?:FAKTA)(?=\s*(?:Waktu|Peluang|Market|FYP|Ide))', ' ', t_)
    t_ = re.sub(r'(FAKTA|PERKIRAAN)\s*\[([^\]]+)\]', lambda m_: f"\n• {m_.group(1).capitalize()} {m_.group(2).strip()}: ", t_)
    t_ = re.sub(r'\[([^\]]+)\]', lambda m_: f"\n• {m_.group(1).strip().capitalize()}: ", t_)
    t_ = re.sub(r'\s*(Market\s*overview|Peluang|Waktu\s*terbaik)[ \t]*:[ \t]*', lambda m_: f"\n{m_.group(1).strip().capitalize()}: ", t_, flags=re.I)
    t_ = re.sub(r'[ \t]*\|[ \t]*', ', ', t_); t_ = re.sub(r'(?m)^[ \t]*#{1,6}[ \t]+', '', re.sub(r'[*`]+', '', t_))
    t_ = re.sub(r',(?:\s*,)+', ',', t_)
    t_ = re.sub(r'([a-z0-9\)])\.(?=[A-Z])', r'\1. ', t_)
    lines_ = [' '.join(l_.split()).strip(' ,') for l_ in t_.split('\n')]
    return '\n'.join(l_ for l_ in lines_ if l_)

def lokal_intel_konten(intel_text):
    """Pecah bagian konten pada intel dealer -> {profil, model, format, fyp, hook, cari, live, kalender, ide} (sudah dirapikan); None bila tidak ada satu pun."""
    t_ = re.sub(r'https?://\S+', '', str(intel_text or ''))
    pos_ = []
    for k_, rx_ in _KONTEN_KEYS:
        m_ = re.search(rx_ + r'\s*:?', t_, re.I)
        if m_: pos_.append((m_.start(), m_.end(), k_))
    if not pos_: return None
    pos_.sort(); out_ = {}
    def cl_(k_, x_):
        x_ = re.sub(r'(?m)^[ \t]*#{1,6}[ \t]+', '', re.sub(r'[*`]+|(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])', '', str(x_)))   # buang markdown, tagar #xxx tetap utuh
        if k_ == 'kalender': x_ = re.sub(r'\s*(?=Hari\s*(?:ke-?\s*)?[1-7]\b)', '\n', x_)      # satu baris per hari
        elif k_ == 'hook': x_ = re.sub(r'\s+(?=\d{1,2}[.)]\s)', '\n', x_)                      # satu baris per hook bernomor
        x_ = re.sub(r'[ \t]*\|[ \t]*', ' | ' if k_ == 'kalender' else ', ', x_)
        return '\n'.join(' '.join(l_.split()).strip(' ,') for l_ in x_.split('\n') if l_.strip())
    for i_, (st_, en_, k_) in enumerate(pos_):
        out_[k_] = cl_(k_, t_[en_:(pos_[i_ + 1][0] if i_ + 1 < len(pos_) else len(t_))])
    return out_ if any(out_.values()) else None

def lokal_intel_konten_narasi(dealer, intel_text):
    """(Kondisi, Action Plan) baris 'Konten & Live' dari intel, tanpa AI dan tanpa batas kata."""
    lok_ = _lokasi_dealer(dealer); k_ = lokal_intel_konten(intel_text)
    kec_ = lok_[0] if lok_ else 'dealer'
    cond_, plan_ = [], []
    if k_:
        for lb_, key_ in [('Profil pembeli', 'profil'), ('Model Yamaha populer', 'model'), ('Format konten viral', 'format'), ('FYP audio & tagar', 'fyp'), ('Keyword, tagar & pencarian lokal', 'cari')]:
            if k_.get(key_): cond_.append(f"{lb_}: {k_[key_]}")
        for lb_, key_ in [('Hook 3 detik lokal', 'hook'), ('Kalender konten 7 hari', 'kalender'), ('Ide konten dealer', 'ide'), ('Strategi live', 'live')]:
            if k_.get(key_): plan_.append(f"{lb_}:\n{k_[key_]}" if key_ in ('hook', 'kalender') else f"{lb_}: {k_[key_]}")
    plan_.append(f"Standar eksekusi: video spill harga/walkaround 15-30 detik dengan DP dan cicilan tampil di layar, pakai audio viral & logat lokal. Live TikTok/IG pukul 12.00-13.30 atau 19.30-21.30 dengan interaksi cepat; Facebook Live untuk rincian kredit, syarat berkas, lokasi. Pasang tulisan \"Tanya Simulasi Kredit Area {kec_} Langsung Dijawab\", lalu pindahkan komentator ke WhatsApp dan catat sebagai DB.")
    return '\n'.join(cond_), '\n'.join(plan_)

def lokal_intel_narasi(dealer, intel_text):
    """(Market Overview, Action Plan) Ring 1 langsung dari teks intel (tanpa AI) — merangkum seluruh temuan Deep Research, TANPA batas kata."""
    lok_ = _lokasi_dealer(dealer); t_ = str(intel_text or '')
    if not lok_ or not t_.strip(): return None
    mf_ = _FYP_SPLIT.search(t_)
    body_ = t_[:mf_.start()] if mf_ else t_      # bagian Profil/FYP/Tren/Live/Ide dipakai di baris Konten & Live, bukan di sini
    mr_ = re.search(r'Ring\s*1\s*:\s*(.+?)(?=Market|Peluang|Waktu\s*terbaik|FAKTA|PERKIRAAN|\n|$)', body_, re.I)
    ring_ = [x_.strip(' .*') for x_ in (mr_.group(1).split(',') if mr_ else []) if x_.strip(' .*')]
    ring_ = [x_ for x_ in ring_ if len(x_) <= 30]
    if lok_[0] not in ring_: ring_.insert(0, lok_[0])
    if mr_: body_ = body_[:mr_.start()] + body_[mr_.end():]
    ov_ = _intel_rapikan(body_)
    if not ov_.strip(' \n'): ov_ = 'Deep Research belum menemukan peluang spesifik di Ring 1 (TIDAK DITEMUKAN).'
    cond_ = f"Ring 1 {lok_[0]} mencakup: {', '.join(ring_)}.\n{ov_}"
    mw_ = re.search(r'Waktu\s*terbaik\s*:?(.*)$', body_, re.I | re.S)
    scan_ = (mw_.group(1) if mw_ else body_).upper()
    found_ = sorted([(scan_.find(k_.upper()), k_) for k_ in ring_ if scan_.find(k_.upper()) >= 0])
    kec_ = [k_ for _, k_ in found_][:3] or ring_[:2]
    plan_ = (f"Fokuskan mobile test ride dan canvassing ke kecamatan {', '.join(kec_)} sesuai jadwal peluang pada Market Overview (panen/pencairan/event). "
             f"Catat setiap prospek sebagai DB, follow-up HOT maksimal H+1, dan ajukan SPK di hari yang sama.")
    return cond_, plan_


# ---------------------------------------------------------------- SUB MENU DASHBOARD DEALER: MARKET OVERVIEW & DIGITAL CONTENT ----
_GEM_MODEL_CACHE = {}
_GEM_MODEL_FALLBACK = ['gemini-3.8-flash', 'gemini-3.5-flash', 'gemini-3.0-flash', 'gemini-flash-latest', 'gemini-2.5-flash', 'gemini-2.0-flash']

def _gem_models(clean_key):
    """Daftar model Flash yang BENAR-BENAR tersedia untuk key ini (ListModels), terbaru dulu. Cadangan: daftar tetap bila ListModels gagal."""
    ck_ = hashlib.sha256(clean_key.encode()).hexdigest()[:16]; hit_ = _GEM_MODEL_CACHE.get(ck_)
    if hit_ and time.time() - hit_[0] < 3600: return hit_[1]
    found_ = []
    try:
        req_ = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models?pageSize=200', headers={'x-goog-api-key': clean_key})
        with urllib.request.urlopen(req_, timeout=20) as r_:
            for m_ in json.loads(r_.read().decode('utf-8')).get('models', []):
                nm_ = str(m_.get('name', '')).replace('models/', '')
                if 'generateContent' not in (m_.get('supportedGenerationMethods') or []): continue
                if 'flash' not in nm_ or any(x_ in nm_ for x_ in ('image', 'tts', 'live', 'embed', 'audio', 'robotics', 'computer', 'lite', 'preview-0', 'exp')): continue
                v_ = re.search(r'gemini-(\d+(?:\.\d+)?)', nm_)
                found_.append((float(v_.group(1)) if v_ else 0.0, nm_))
    except Exception: pass
    names_ = [n_ for _, n_ in sorted(found_, key=lambda x_: (-x_[0], len(x_[1])))][:4]
    names_ += [n_ for n_ in _GEM_MODEL_FALLBACK if n_ not in names_]
    out_ = [('v1beta', n_) for n_ in names_[:6]]
    _GEM_MODEL_CACHE[ck_] = (time.time(), out_)
    return out_

def _gem_clean_key(k):
    """Bersihkan API key hasil copy-paste: buang spasi/enter, tanda kutip, awalan 'key=' atau 'Bearer '."""
    k = str(k or '').strip().strip('"\'`').strip()
    k = re.sub(r'^(?:key\s*[=:]\s*|bearer\s+|GEMINI_API_KEY\s*=\s*)', '', k, flags=re.I).strip().strip('"\'`').strip()
    return ''.join(k.split())

def _gem_auth_variants(clean_key):
    """Key AI Studio selalu dikirim sebagai API key (header x-goog-api-key / ?key=). Bearer OAuth hanya cadangan terakhir."""
    q_ = urllib.parse.quote(clean_key)
    return [({'Content-Type': 'application/json', 'x-goog-api-key': clean_key}, ""),
            ({'Content-Type': 'application/json'}, f"?key={q_}"),
            ({'Content-Type': 'application/json', 'Authorization': f'Bearer {clean_key}'}, "")]

def call_gemini_text(api_key, prompt):
    """Panggil Gemini untuk teks bebas (narasi markdown). Memakai urutan model & autentikasi yang sama dengan call_gemini_ai_table."""
    clean_key = _gem_clean_key(api_key)
    if not clean_key:
        raise RuntimeError('API Key Gemini belum diisi. Isi di menu Analisa (🤖 Pengaturan / Generate API Key) lalu klik Terapkan & Simpan, atau set GEMINI_API_KEY di .streamlit/secrets.toml.')
    auth_variants = _gem_auth_variants(clean_key)
    errs_ = []
    for api_ver, model_name in _gem_models(clean_key):
        for hdrs, q_str in auth_variants:
            url = f"https://generativelanguage.googleapis.com/{api_ver}/models/{model_name}:generateContent{q_str}"
            try:
                req = urllib.request.Request(url, data=json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.5}}).encode('utf-8'), headers=hdrs)
                with urllib.request.urlopen(req, timeout=90) as resp:
                    return json.loads(resp.read().decode('utf-8'))['candidates'][0]['content']['parts'][0]['text'].strip()
            except urllib.error.HTTPError as he:
                body_ = ''
                try: body_ = he.read().decode('utf-8')
                except Exception: pass
                m_ = re.search(r'"message"\s*:\s*"([^"]+)"', body_)
                errs_.append(f"HTTP {he.code} {model_name}: {(m_.group(1) if m_ else he.reason)[:200]}"); continue
            except Exception as e:
                errs_.append(f"{model_name}: {e}"); continue
    pri_ = [e_ for e_ in errs_ if 'HTTP 401' not in e_] or errs_   # error Bearer cadangan (401) tidak dijadikan alasan utama
    first_ = (pri_[0] if pri_ else 'Gagal menghubungi Gemini API.') + f" [key terbaca: {clean_key[:4]}…{clean_key[-3:]}, {len(clean_key)} karakter]"
    hint_ = ''
    if all(('HTTP 401' in e_ or 'HTTP 403' in e_ or ('HTTP 400' in e_ and 'key' in e_.lower())) for e_ in errs_) and errs_: hint_ = ' → API Key ditolak Google. Pastikan key dibuat di aistudio.google.com/app/apikey dan disalin utuh tanpa tanda kutip.'
    elif any('HTTP 404' in e_ for e_ in errs_): hint_ = ' → Model Gemini tidak tersedia untuk akun ini; perbarui daftar _GEM_MODEL_FALLBACK di app.py dengan nama model terbaru dari ai.google.dev/gemini-api/docs/models.'
    elif any('urlopen error' in e_ or 'timed out' in e_ for e_ in errs_): hint_ = ' → koneksi internet ke Google bermasalah.'
    raise RuntimeError(first_ + hint_)

_MKT_GRP = [('panen', '🌾 Panen & Komoditas'), ('cair', '💰 Pencairan Dana & Bansos'), ('event', '🎪 Event & Keramaian'), ('ekon', '🏭 Aktivitas Ekonomi'), ('risiko', '⚠️ Risiko & Tekanan Daya Beli'), ('lain', '📌 Temuan Lain')]

def _mkt_group(tag):
    t_ = str(tag).lower()
    for g_, ks_ in [('risiko', ('risiko', 'negatif', 'gagal', 'banjir', 'kering', 'phk', 'anjlok', 'tekan')),
                    ('panen', ('panen', 'tani', 'komoditas', 'tembakau', 'padi', 'jagung', 'tebu', 'kopi', 'cabai', 'bawang')),
                    ('cair', ('cair', 'bansos', 'gaji', 'thr', 'pkh', 'dana', 'kredit', 'bonus')),
                    ('event', ('event', 'expo', 'festival', 'pasar', 'pameran', 'hajatan', 'wisata', 'keramaian', 'pilkades')),
                    ('ekon', ('pabrik', 'pelabuhan', 'proyek', 'infrastruktur', 'dagang', 'ekonomi', 'umkm'))]:
        if any(k_ in t_ for k_ in ks_): return g_
    return 'lain'

def lokal_market_struct(dealer, intel_text):
    """Struktur Market Overview dealer: kecamatan Ring 1, temuan per kategori, waktu terbaik, catatan lain."""
    lok_ = _lokasi_dealer(dealer); t_ = str(intel_text or '')
    mf_ = _FYP_SPLIT.search(t_); body_ = t_[:mf_.start()] if mf_ else t_
    mr_ = re.search(r'Ring\s*1\s*:\s*(.+?)(?=Market|Peluang|Waktu\s*terbaik|FAKTA|PERKIRAAN|\n|$)', body_, re.I)
    ring_ = [x_.strip(' .*') for x_ in (mr_.group(1).split(',') if mr_ else []) if x_.strip(' .*') and len(x_.strip(' .*')) <= 30]
    if lok_ and lok_[0] not in ring_: ring_.insert(0, lok_[0])
    if mr_: body_ = body_[:mr_.start()] + body_[mr_.end():]
    items_, best_, other_ = [], '', []
    for ln_ in _intel_rapikan(body_).split('\n'):
        m_ = re.match(r'•\s*([^:]{1,40}):\s*(.*)$', ln_)
        if m_: items_.append((m_.group(1).strip(), m_.group(2).strip())); continue
        m_ = re.match(r'(?i)(waktu\s*terbaik|market\s*overview|peluang)\s*:\s*(.*)$', ln_)
        if m_:
            if m_.group(1).lower().startswith('waktu'): best_ = m_.group(2).strip()
            elif m_.group(2).strip(): other_.append(m_.group(2).strip())
        elif ln_.strip(): other_.append(ln_.strip())
    return {'ring': ring_, 'items': items_, 'best': best_, 'other': other_, 'lok': lok_}

def _sent_split(t_):
    return [x_.strip() for x_ in re.split(r'(?<=[a-z0-9\)])\.\s+(?=[A-Z])', str(t_ or '')) if x_.strip()]

def _list_split(t_):
    t_ = str(t_ or '').strip()
    if '\n' in t_: parts_ = t_.split('\n')
    elif re.search(r'(?:^|\s)1[.)]\s', t_): parts_ = re.split(r'\s*(?:^|(?<=\s))\d{1,2}[.)]\s+', t_)
    elif ';' in t_: parts_ = t_.split(';')
    else: parts_ = [t_]
    return [re.sub(r'^\d{1,2}[.)]\s*', '', x_).strip(' ;') for x_ in parts_ if x_.strip(' ;')]

_DC_CSS = """<style>
.mk-head{background:linear-gradient(135deg,#EAF0FF,#F6F9FF);border:1.5px solid #8FA8F0;border-radius:12px;padding:14px 18px;margin:4px 0 12px 0;}
.mk-head .t{font-size:22px;font-weight:800;color:#1E1B8F;margin-bottom:4px;} .mk-head .s{font-size:13.5px;color:#334E9B;line-height:1.55;}
.mk-chip{display:inline-block;background:#FFFFFF;border:1px solid #8FA8F0;color:#1E3A8A;border-radius:14px;padding:2px 10px;margin:3px 4px 0 0;font-size:12.5px;font-weight:700;}
.mk-card{background:#FFFFFF;border:1px solid #C9D6F7;border-left:5px solid #4318FF;border-radius:10px;padding:10px 16px;margin:0 0 10px 0;}
.mk-card h4{margin:0 0 6px 0;font-size:16px;color:#1E1B8F;} .mk-card p,.mk-card li{color:#1E3A8A;font-size:14.5px;line-height:1.65;margin:0 0 4px 0;} .mk-card ul,.mk-card ol{margin:0;padding-left:20px;}
.mk-red,.mk-card .mk-red,[data-testid="stMarkdownContainer"] .mk-red,[data-testid="stMarkdownContainer"] p .mk-red,[data-testid="stMarkdownContainer"] li .mk-red{color:#D32F2F !important;-webkit-text-fill-color:#D32F2F !important;font-weight:800 !important;}
.mk-note{background:#FFF8E1;border:1px solid #F2D98B;border-radius:8px;padding:8px 12px;font-size:13px;color:#7A5B00;margin-bottom:10px;}
.mk-tbl{width:100%;border-collapse:collapse;font-size:13.5px;} .mk-tbl th{background:#EAF0FF;color:#1E1B8F;text-align:left;padding:7px 9px;border:1px solid #C9D6F7;} .mk-tbl td{padding:7px 9px;border:1px solid #C9D6F7;color:#1E3A8A;vertical-align:top;line-height:1.5;}
</style>"""

def _mk_card(title, body_html): return f'<div class="mk-card"><h4>{title}</h4>{body_html}</div>' if body_html else ''
def _mk_ul(lst, ordered=False):
    tag_ = 'ol' if ordered else 'ul'
    return f'<{tag_}>' + ''.join(f'<li>{_html.escape(x_)}</li>' for x_ in lst) + f'</{tag_}>' if lst else ''
_MK_BLN = r'(?:Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|September|Oktober|November|Desember|Jan|Feb|Mar|Apr|Jun|Jul|Agu|Agt|Ags|Sep|Sept|Okt|Nov|Des)\.?(?![a-z])'
_MK_DASH = r'(?:[–—―‐‑‒−\-&,/]|â€“|â€”|dan|s\.?\s?d\.?|sampai|hingga)'   # termasuk variasi tanda pisah dari teks tempelan / encoding berbeda
_MK_TGL = re.compile(r'(?:\d{1,2}(?:\s*' + _MK_DASH + r'\s*\d{1,2})*\s+' + _MK_BLN + r'(?:\s+\d{4})?|' + _MK_BLN + r'\s+\d{4}|\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4})', re.I)   # tanggal harus punya angka hari atau tahun (bulan saja tidak diwarnai)
_MK_RED_STYLE = 'color:#D32F2F !important;-webkit-text-fill-color:#D32F2F !important;font-weight:800 !important;'
def _mk_red_dates(t_):
    """Escape teks lalu bungkus tanggal (mis. '13–27 November 2026', 'November 2026', '14/11/2026') jadi merah + bold.
    Warna merah dipasang lewat class .mk-red (CSS !important di _DC_CSS) DAN style inline → tetap merah walau tema / versi Streamlit di server online berbeda."""
    t_ = str(t_ or ''); out_, pos_ = '', 0
    for m_ in _MK_TGL.finditer(t_):
        out_ += _html.escape(t_[pos_:m_.start()]) + f'<span class="mk-red" style="{_MK_RED_STYLE}">{_html.escape(m_.group(0))}</span>'; pos_ = m_.end()
    return out_ + _html.escape(t_[pos_:])
def _mk_ul_dates(lst): return '<ul>' + ''.join(f'<li>{_mk_red_dates(x_)}</li>' for x_ in lst) + '</ul>' if lst else ''
_LIVE_SPLIT = re.compile(r'(?<=[.!?"”])\s+(?=[A-Z][\w/&\- ]{0,30}(?:\s*\([^)]*\))?\s*:)')
def _mk_lines(t_):
    """Setiap poin di baris baru tepat di bawahnya (tanpa jarak paragraf)."""
    t_ = str(t_ or '').strip()
    if not t_: return ''
    pts_ = _list_split(t_) if ('\n' in t_ or re.search(r'(?:^|\s)1[.)]\s', t_)) else [x_.strip() for x_ in _LIVE_SPLIT.split(t_) if x_.strip()]
    return '<p>' + '<br>'.join(_html.escape(x_) for x_ in pts_) + '</p>'
def _mk_p_dates(t_): return f'<p>{_mk_red_dates(t_)}</p>' if str(t_ or '').strip() else ''
def _mk_p(t_): return f'<p>{_html.escape(str(t_))}</p>' if str(t_ or '').strip() else ''

def _intel_age_note(ts_):
    try:
        age_ = (_wib_now().replace(tzinfo=None) - datetime.datetime.strptime(ts_, '%Y-%m-%d %H:%M')).days
        return f"Deep Research tersimpan {ts_} WIB" + (f" — sudah {age_} hari, sebaiknya jalankan ulang." if age_ >= 7 else " — masih berlaku (maks 7 hari).")
    except Exception: return f"Deep Research tersimpan {ts_}" if ts_ else ''

def render_market_overview(dealer):
    lok_ = _lokasi_dealer(dealer); intel_ = lokal_intel_get(dealer); ts_ = intel_.get('ts', '') or lokal_intel_all_get().get('ts', '')
    st.markdown(_DC_CSS, unsafe_allow_html=True)
    if not intel_.get('text'):
        st.info(f'ℹ️ Belum ada hasil Deep Research untuk {dealer}. Jalankan prompt Deep Research (tab 🧠 ANALISA PROBLEM & PERBAIKAN › panel Intel Lokal Ring 1), tempel hasilnya, lalu simpan.'); return
    m_ = lokal_market_struct(dealer, intel_['text'])
    kat_ = [n_ for g_, n_ in _MKT_GRP if any(_mkt_group(t_) == g_ for t_, _ in m_['items'])]
    intro_ = f"Ring 1 {dealer} berpusat di Kecamatan {lok_[0]}, Kabupaten {lok_[1]}" + (f" dan mencakup {len(m_['ring'])} kecamatan: {', '.join(m_['ring'])}." if m_['ring'] else '.')
    if m_['items']: intro_ += f" Deep Research mencatat {len(m_['items'])} temuan yang memengaruhi perputaran uang warga, yaitu " + ', '.join(n_.split(' ', 1)[1] for n_ in kat_) + '.'
    if m_['best']: intro_ += ' Rangkuman waktu terbaik untuk menggenjot penjualan ada di bagian bawah.'
    chips_ = ''.join(f'<span class="mk-chip">📍 {_html.escape(r_)}</span>' for r_ in m_['ring'])
    st.markdown(f'<div class="mk-head"><div class="t">🌾 Market Overview — {_html.escape(dealer)}</div><div class="s">{_html.escape(intro_)}</div><div>{chips_}</div></div>', unsafe_allow_html=True)
    st.caption('🕒 ' + _intel_age_note(ts_))
    cards_ = ''
    for g_, nm_ in _MKT_GRP:
        its_ = [f"{t_}: {x_}" if g_ == 'lain' else x_ for t_, x_ in m_['items'] if _mkt_group(t_) == g_]
        cards_ += _mk_card(nm_, _mk_ul(its_))
    if m_['other']: cards_ += _mk_card('📝 Catatan Peluang', ''.join(_mk_p_dates(x_) for x_ in m_['other']))
    if m_['best']: cards_ += _mk_card('📅 Waktu Terbaik Menjual', _mk_ul_dates(_sent_split(m_['best'])))
    nar_ = lokal_intel_narasi(dealer, intel_['text'])
    if nar_: cards_ += _mk_card('🎯 Rekomendasi Aksi', _mk_p(nar_[1]))
    st.markdown(cards_ or '<div class="mk-note">Deep Research belum menemukan peluang spesifik di Ring 1 (TIDAK DITEMUKAN). Lakukan survei ringan ke kecamatan Ring 1.</div>', unsafe_allow_html=True)
    st.markdown('<div class="mk-note">ℹ️ Seluruh isi bersumber dari hasil Deep Research. Verifikasi lapangan sebelum dipakai sebagai dasar target.</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------- TREND TIKTOK (Creative Center via Apify) ----
APIFY_CONFIG_FILE = _ABS('apify_config.json')
TIKTOK_TREND_FILE = _ABS('tiktok_trend_saved.json')
TIKTOK_VIDEO_TAG = ('11013', 'Lifestyle & Leisure')   # kategori Top Videos (pilihan TikTok: 11002 Beauty & Care, 11003 Fashion, 11010 Food & Beverage, 11013 Lifestyle & Leisure, 11015 Technology & Finance)
APIFY_ACTOR = 'data_xplorer~tiktok-trends'   # Apify actor: TikTok Creative Center (Trending Hashtags & Top Videos), negara Indonesia

def _apify_ssl_ctx():
    """Konteks SSL untuk Apify: pakai bundel sertifikat certifi (mengatasi CERTIFICATE_VERIFY_FAILED di Windows/Mac/Python tanpa CA).
    Bila jaringan kantor memakai proxy ber-sertifikat sendiri, set SSL_CERT_FILE ke file CA kantor, atau (pilihan terakhir) APIFY_SSL_VERIFY = false di secrets/environment."""
    import ssl
    try: flag_ = st.secrets.get('APIFY_SSL_VERIFY', None)
    except Exception: flag_ = None
    flag_ = str(flag_ if flag_ is not None else os.environ.get('APIFY_SSL_VERIFY', 'true')).strip().lower()
    if flag_ in ('false', '0', 'no', 'off'): return ssl._create_unverified_context()
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception: return ssl.create_default_context()

def resolve_apify_token(): return apify_token()   # satu token Apify dipakai bersama (Trend TikTok & Google Review)

def _apify_run(token_, body_, timeout_=150):
    req_ = urllib.request.Request(f'https://api.apify.com/v2/acts/{APIFY_ACTOR}/run-sync-get-dataset-items', data=json.dumps(body_).encode('utf-8'),
                                  headers={'Authorization': f'Bearer {token_}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req_, timeout=timeout_, context=_apify_ssl_ctx()) as r_: return json.loads(r_.read().decode('utf-8'))
    except urllib.error.HTTPError as he_:
        try: msg_ = json.loads(he_.read().decode('utf-8')).get('error', {}).get('message', '')
        except Exception: msg_ = ''
        raise RuntimeError(f'Apify HTTP {he_.code}: {msg_ or he_.reason}')

def tiktok_trend_fetch(token_):
    """Ambil Trending Hashtags & Top Videos Indonesia (7 hari terakhir) dari TikTok Creative Center lewat Apify, simpan sebagai cache."""
    tags_ = _apify_run(token_, {'trendType': 'hashtags', 'countryCode': 'ID', 'hashtagPeriod': '7', 'industryId': '', 'maxItems': 20})
    vids_ = _apify_run(token_, {'trendType': 'videos', 'videoCountry': 'ID', 'videoPeriod': '7', 'videoContentTag': TIKTOK_VIDEO_TAG[0], 'videoOrderBy': '2', 'maxItems': 10})
    def _g(d_, k_, df_=None): return d_.get(k_, df_) if isinstance(d_, dict) else df_
    out_ = {'ts': _wib_now().strftime('%Y-%m-%d %H:%M'),
            'tags': [{'tag': _g(x_, 'Hashtag', ''), 'posts': _g(x_, 'Posts'), 'views': _g(x_, 'Video Views'), 'dir': _g(x_, 'Trend Direction', ''), 'ind': ', '.join(_g(x_, 'Industries', []) or [])}
                     for x_ in (tags_ if isinstance(tags_, list) else []) if _g(x_, 'Hashtag')],
            'vcat': TIKTOK_VIDEO_TAG[1], 'vids': []}
    for x_ in (vids_ if isinstance(vids_, list) else []):
        mt_ = {m_.get('metric'): m_.get('value') for m_ in (_g(x_, 'Metrics', []) or []) if isinstance(m_, dict)}
        if _g(x_, 'Title'): out_['vids'].append({'title': _g(x_, 'Title', ''), 'author': _g(x_, 'Author Handle') or _g(x_, 'Author', ''), 'views': _g(x_, 'Views'), 'eng': mt_.get('Engagement Rate'), 'url': _g(x_, 'Video TikTok URL', '')})
    if not out_['tags'] and not out_['vids']: raise RuntimeError('Apify tidak mengembalikan data (hasil kosong).')
    d_ = load_json(TIKTOK_TREND_FILE); d_['ID'] = out_; save_json(d_, TIKTOK_TREND_FILE)
    return out_

def tiktok_trend_get(): return load_json(TIKTOK_TREND_FILE).get('ID') or {}

def _fmt_id_num(n_):
    try: n_ = float(n_)
    except Exception: return '-'
    if n_ >= 1e9: return f'{n_ / 1e9:.1f} M'.replace('.', ',')
    if n_ >= 1e6: return f'{n_ / 1e6:.1f} jt'.replace('.', ',')
    if n_ >= 1e3: return f'{n_ / 1e3:.1f} rb'.replace('.', ',')
    return f'{int(n_)}'

def tiktok_trend_card_html(tt_):
    """Isi kartu Audio & Tagar FYP dari data Creative Center (Apify)."""
    if not tt_: return ''
    arrow_ = {'up': '🔺', 'down': '🔻', 'stable': '▬'}
    h_ = f'<p><b>📡 Sumber: TikTok Creative Center (Trend Intelligence) Indonesia, 7 hari terakhir — diambil {_html.escape(tt_.get("ts", ""))} WIB</b></p>'
    if tt_.get('tags'):
        li_ = ''.join(f'<li><b>{_html.escape(x_["tag"] if str(x_["tag"]).startswith("#") else "#" + str(x_["tag"]))}</b> — {_fmt_id_num(x_.get("posts"))} post, {_fmt_id_num(x_.get("views"))} views {arrow_.get(str(x_.get("dir", "")).lower(), "")}'
                      + (f' <span style="opacity:.75;">({_html.escape(x_["ind"])})</span>' if x_.get('ind') else '') + '</li>' for x_ in tt_['tags'][:15])
        h_ += f'<p style="margin-top:6px;"><b>🏷️ Hashtag Trending</b></p><ol>{li_}</ol>'
    if tt_.get('vids'):
        li_ = ''.join(f'<li>{_html.escape(str(x_["title"])[:140])} — <i>{_html.escape(str(x_.get("author", "")))}</i>, {_fmt_id_num(x_.get("views"))} views'
                      + (f', engagement {float(x_["eng"]) * 100:.1f}%'.replace('.', ',') if isinstance(x_.get('eng'), (int, float)) else '') + '</li>' for x_ in tt_['vids'][:8])
        h_ += f'<p style="margin-top:6px;"><b>🎬 Video Teratas — kategori {_html.escape(tt_.get("vcat") or "Semua kategori")} (urut engagement)</b></p><ol>{li_}</ol>'
    h_ += '<p style="opacity:.8;font-size:13px;">ℹ️ Daftar lagu/audio trending sudah tidak ditampilkan TikTok di Creative Center (sejak redesign 2026), jadi bagian audio belum bisa diisi otomatis; gunakan hashtag & video di atas sebagai acuan format dan audio.</p>'
    return h_

def _tt_ts_fmt(ts_):
    try: return datetime.datetime.strptime(ts_, '%Y-%m-%d %H:%M').strftime('%d/%m/%Y %H:%M')
    except Exception: return str(ts_)

def tiktok_trend_pull_ui():
    """Tombol ambil Trend TikTok (Apify) — dipasang di menu UPLOAD FILE, di bawah tombol Google Review."""
    if _closing_day(): st.caption('🔒 Ambil Trend TikTok dihentikan tgl 1 (closing). Normal tgl 2.'); return
    if st.button('🔄 Ambil Trend TikTok (Apify)', key='btn_tt_apify', type='primary', use_container_width=True):
        with st.spinner('📡 Mengambil data TikTok Creative Center via Apify (±30-60 detik)...'):
            try: tiktok_trend_fetch(apify_token()); st.session_state['tt_msg'] = ''
            except Exception as e_:
                st.session_state['tt_msg'] = f'⚠️ Trend TikTok gagal: {e_}' + (' — sertifikat SSL komputer/jaringan tidak dikenali. Jalankan `pip install --upgrade certifi`, atau set SSL_CERT_FILE ke sertifikat CA jaringan Anda.' if 'CERTIFICATE_VERIFY_FAILED' in str(e_) else '')
        st.rerun()
    _tt = tiktok_trend_get()
    if st.session_state.get('tt_msg'): st.warning(st.session_state['tt_msg'])
    elif _tt.get('ts'): st.caption(f"✅ SELESAI UPDATE {_tt_ts_fmt(_tt['ts'])}")

def tiktok_trend_note():
    """Catatan di menu Digital Content: data TikTok diambil dari menu UPLOAD FILE."""
    _tt = tiktok_trend_get()
    st.caption(f"🕒 Trend TikTok (Creative Center) diambil {_tt_ts_fmt(_tt['ts'])} WIB · ambil data terbaru lewat tombol di menu 🗃️ UPLOAD BY MD." if _tt.get('ts') else "ℹ️ Trend TikTok (Audio & Tagar FYP) belum diambil — klik **Ambil Trend TikTok (Apify)** di menu 📁 UPLOAD FILE.")

def render_digital_content(dealer):
    lok_ = _lokasi_dealer(dealer); intel_ = lokal_intel_get(dealer); ts_ = intel_.get('ts', '') or lokal_intel_all_get().get('ts', '')
    st.markdown(_DC_CSS, unsafe_allow_html=True)
    k_ = lokal_intel_konten(intel_.get('text', '')) if intel_.get('text') else None
    if not k_:
        st.info(f'ℹ️ Belum ada hasil Deep Research konten digital untuk {dealer}. Salin prompt Deep Research terbaru (tab 🧠 ANALISA PROBLEM & PERBAIKAN › panel Intel Lokal Ring 1), jalankan di Gemini, tempel hasilnya, lalu simpan.'); return
    kec_ = lok_[0]
    st.markdown(f'<div class="mk-head"><div class="t">🎬 Digital Content — {_html.escape(dealer)}</div><div class="s">Panduan konten video pendek (TikTok, Reels, Shorts) dan live jualan untuk warga Ring 1 Kecamatan {_html.escape(kec_)}, Kab. {_html.escape(lok_[1])}: siapa calon pembelinya, motor apa yang sedang dicari, format dan audio yang sedang naik, hook lokal, tagar, sampai kalender 7 hari siap eksekusi.</div></div>', unsafe_allow_html=True)
    st.caption('🕒 ' + _intel_age_note(ts_))
    tiktok_trend_note()
    cards_ = ''
    cards_ += _mk_card('👥 Calon Pembeli di Sekitar Dealer', _mk_ul(_list_split(k_.get('profil'))) if '\n' in str(k_.get('profil', '')) else _mk_p(k_.get('profil', '')))
    cards_ += _mk_card('🏍️ Motor Yamaha yang Sedang Dicari', _mk_ul(_list_split(k_.get('model'))) if (';' in str(k_.get('model', '')) or '\n' in str(k_.get('model', ''))) else _mk_p(k_.get('model', '')))
    cards_ += _mk_card('🔥 Format Video yang Sedang Naik', _mk_ul(_list_split(k_.get('format'))) if (';' in str(k_.get('format', '')) or '\n' in str(k_.get('format', ''))) else _mk_p(k_.get('format', '')))
    _fyp_txt = str(k_.get('fyp', '') or '').strip(); _tt_html = tiktok_trend_card_html(tiktok_trend_get())
    if _tt_html: cards_ += _mk_card('🎵 Audio & Tagar FYP', _tt_html + (_mk_p(_fyp_txt) if _fyp_txt and not _fyp_txt.upper().startswith('TIDAK DITEMUKAN') else ''))
    else: cards_ += _mk_card('🎵 Audio & Tagar FYP', _mk_p(_fyp_txt))
    cards_ += _mk_card('🪝 Hook 3 Detik Bernuansa Lokal', _mk_ul(_list_split(k_.get('hook')), ordered=True))
    cards_ += _mk_card('🔎 Keyword & Tagar Berkinerja Tinggi', _mk_p(k_.get('cari', '')))
    st.markdown(cards_, unsafe_allow_html=True)
    if k_.get('kalender'):
        rows_ = ''
        for ln_ in [x_ for x_ in str(k_['kalender']).split('\n') if x_.strip()]:
            parts_ = [x_.strip() for x_ in ln_.split(' | ')]
            m_ = re.match(r'^(Hari\s*(?:ke-?\s*)?\d)\s*[:.\-]*\s*(.*)$', parts_[0], re.I)
            if m_: parts_ = [m_.group(1)] + ([m_.group(2)] if m_.group(2) else []) + parts_[1:]
            parts_ = (parts_[:3] + [' | '.join(parts_[3:])] if len(parts_) > 4 else parts_) + [''] * (4 - len(parts_))
            rows_ += '<tr>' + ''.join(f'<td>{_html.escape(c_)}</td>' for c_ in parts_[:4]) + '</tr>'
        st.markdown('<div class="mk-card"><h4>📅 Kalender Konten 7 Hari</h4><table class="mk-tbl"><tr><th>Hari</th><th>Ide Visual</th><th>Konsep Audio</th><th>Ajakan Bertindak (CTA)</th></tr>' + rows_ + '</table></div>', unsafe_allow_html=True)
    tail_ = _mk_card('📡 Strategi Live Streaming', _mk_lines(k_.get('live', ''))) + _mk_card('✅ Standar Eksekusi Konten & Live',
        _mk_ul(['Video spill harga atau walkaround 15-30 detik, DP dan cicilan tampil di layar.', 'Pakai audio yang sedang naik dan logat setempat agar terasa akrab.',
                'Live TikTok/IG pukul 12.00-13.30 atau 19.30-21.30 dengan interaksi cepat; Facebook Live untuk rincian kredit, syarat berkas, dan lokasi dealer.',
                f'Tulisan layar: "Tanya Simulasi Kredit Area {kec_} Langsung Dijawab"; pindahkan komentator ke WhatsApp dan catat sebagai DB.']))
    if k_.get('ide'): tail_ = _mk_card('💡 Ide Konten Dealer', _mk_p(k_['ide'])) + tail_
    st.markdown(tail_, unsafe_allow_html=True)


def build_deep_research_prompt_all(tgl, bln_thn):
    """SATU prompt untuk SEMUA dealer terdaftar di DEALER_LOKASI (cukup dijalankan seminggu sekali)."""
    daftar = '\n'.join(f'- {n_} | Kecamatan {kec_} | Kab. {kab_}' for n_, (kec_, kab_) in DEALER_LOKASI.items())
    return f"""Lakukan Deep Research tentang peluang perputaran uang masyarakat di wilayah RING 1 setiap dealer sepeda motor Yamaha berikut (nama dealer | kecamatan lokasi | kabupaten, Jawa Timur):
{daftar}

RING 1 = kecamatan lokasi dealer + semua kecamatan yang berbatasan langsung dengannya.
PERIODE FOKUS: tanggal {tgl} {bln_thn} sampai 14 hari ke depan (laporan dipakai untuk 1 minggu).

CARI informasi terbaru (3 bulan terakhir + jadwal ke depan) untuk SETIAP dealer tentang:
1. Panen & komoditas unggulan yang sedang/akan panen (padi, jagung, tembakau, tebu, cabai, bawang, kopi, perikanan, dll), perkiraan waktu panen, dan tren harga di tingkat petani.
2. Pencairan dana ke masyarakat: gaji/THR ASN, PKH/bansos, dana desa, kredit usaha, bonus pabrik/perkebunan.
3. Event & keramaian: pasar rakyat, festival, hajatan massal, pilkades, pameran, hari besar, wisata musiman.
4. Aktivitas ekonomi besar: pabrik, pelabuhan, proyek infrastruktur, sentra dagang.
5. Kejadian negatif yang menekan daya beli: gagal panen, banjir, kekeringan, PHK, harga komoditas anjlok.
6. PROFIL CALON PEMBELI di Ring 1: segmen dominan (mahasiswa/anak muda, keluarga, pekerja harian, petani/pedagang); sensitivitas harga (DP ringan, cicilan, tenor, syarat kredit seperti KTP daerah/rumah kontrak); 3-5 pertanyaan yang paling sering muncul (BBM per liter, bagasi, Y-Connect, warna tanpa inden).
7. MODEL YAMAHA PALING POPULER (3 bulan terakhir) di Jawa Timur/wilayah dealer: tipe yang paling banyak dicari, dibicarakan, dan diminati (mis. NMAX Turbo, Aerox, Fazzio, Filano, Grand Filano, Gear 125, Mio M3, R15, WR155) beserta ALASAN kenapa ramai dibahas (fitur, harga, promo, isu, ulasan).
8. FORMAT & KONSEP KONTEN OTOMOTIF VIRAL: 5-7 format video pendek otomotif roda dua yang paling sering masuk FYP di Indonesia SAAT INI di TikTok, Instagram Reels, Facebook Reels, dan YouTube Shorts (mis. POV berkendara, sketsa komedi tipe pengendara, review jujur konsumsi BBM, modifikasi tipis-tipis, edukasi perawatan mesin, info promo/simulasi kredit, spill harga, walkaround 15-30 detik) disertai AUDIO/lagu/sound yang sedang viral (gunakan TikTok Creative Center wilayah Indonesia, 7 hari terakhir, bila dapat diakses).
9. HOOK 3 DETIK & SUDUT PANDANG LOKAL: 10 kalimat hook pembuka (3 detik pertama) yang memancing penasaran dan relevan dengan gaya hidup/kondisi jalan di Ring 1 dealer: nama jalur, arah perjalanan, pasar, kampus, pabrik, wisata, atau kebiasaan warga yang BENAR-BENAR ADA di wilayah itu (mis. jalur kota Genteng, arah Glenmore/Kalibaru untuk dealer di Genteng), serta logat/bahasa daerah setempat. DILARANG mengarang nama lokasi.
10. KEYWORD & TAGAR berkinerja tinggi: kata kunci pencarian media sosial (autocomplete TikTok/YouTube/Google, mis. "harga NMAX [kota]", "kredit motor Yamaha [kota]") dan kombinasi tagar (tagar nasional otomotif + tagar lokal kecamatan/kabupaten) yang efektif untuk jangkauan; tambahkan tipe motor yang paling dicari/dikeluhkan di grup jual-beli/forum PUBLIK setempat.
11. STRATEGI LIVE STREAMING: perbedaan penonton per platform (TikTok/IG Live cepat & santai; Facebook Live fokus simulasi kredit, berkas, lokasi), jam santai warga setempat (acuan 12.00-13.30 dan 19.30-21.30), dan hook tulisan layar.
12. KALENDER KONTEN 7 HARI siap eksekusi untuk akun promosi dealer di wilayah itu: tiap hari memuat ide visual, konsep audio (dari hasil nomor 8), dan Call to Action yang memancing komentar warga lokal.

ATURAN:
- Tulis HANYA hal yang ada sumbernya. Setiap temuan wajib memuat NAMA KECAMATAN spesifik, tanggal/periode, serta nama dan URL sumber.
- Jika tidak ada info atau sumbernya tidak bisa diakses publik (mis. grup Facebook tertutup), tulis "TIDAK DITEMUKAN". Jangan menebak atau mengarang audio, hashtag, harga, atau angka.
- Bedakan FAKTA (ada sumber) dan PERKIRAAN (beri label PERKIRAAN).
- Bahasa Indonesia, maksimal 600 kata per dealer (bagian Hook lokal dan Kalender 7 hari boleh ringkas, satu baris per hook/hari), tanpa kalimat pembuka. Setiap label di FORMAT KELUARAN WAJIB diawali di BARIS BARU (jangan digabung dalam satu baris).

FORMAT KELUARAN (WAJIB, satu blok per dealer, urut sesuai daftar, nama dealer ditulis PERSIS seperti di daftar; tiap label di baris baru):
DEALER: <NAMA DEALER>
Ring 1: (daftar kecamatan)
Market overview: (ringkasan 4-6 kalimat kondisi perputaran uang Ring 1: panen/komoditas, pencairan dana, event, aktivitas ekonomi, risiko; sebut kecamatan, periode, sumber URL)
Peluang: (poin 1-5 yang ditemukan: kecamatan | komoditas/event | periode | sumber URL)
Waktu terbaik: (3 peluang terbesar untuk sales motor beserta kecamatan dan tanggalnya)
Profil pembeli: (segmen, sensitivitas DP/cicilan/tenor/syarat kredit, 3-5 pertanyaan yang sering muncul)
Model populer: (3-5 tipe Yamaha paling dicari 3 bulan terakhir + alasan ramai dibahas, sumber URL)
Format viral: (5-7 format video pendek otomotif yang sedang FYP + platform)
FYP medsos: (audio/lagu/sound viral + hashtag yang sedang naik + periode + sumber URL; TIDAK DITEMUKAN bila tidak ada)
Hook lokal: (10 hook 3 detik, dinomori 1-10, satu baris per hook, sebut jalur/lokasi/kebiasaan lokal yang nyata)
Keyword & tagar: (kata kunci pencarian + kombinasi tagar nasional & lokal + tipe motor yang paling dicari/dikeluhkan di grup lokal publik)
Strategi live: (platform, jam terbaik, gaya interaksi per platform, hook tulisan layar)
Kalender 7 hari: (Hari 1 sampai Hari 7, satu baris per hari: ide visual | konsep audio | Call to Action)"""


def load_json(f):
    if os.path.exists(f):
        try:
            with open(f, 'r') as fp: return json.load(fp)
        except Exception: return {}
    return {}

def save_json(data, f):
    try:
        with open(f, 'w') as fp: json.dump(data, fp)
    except Exception: return
    try: cloud_push_file(f)   # pengaturan & metadata langsung ikut tersimpan ke cloud → tidak hilang saat server restart
    except Exception: pass

def resolve_gemini_api_key():
    if st.session_state.get('shared_gemini_api_key'): return st.session_state['shared_gemini_api_key'].strip()
    cfg_k = load_json(AI_CONFIG_FILE).get('gemini_api_key', '').strip()
    if cfg_k: return cfg_k
    try:
        for k_sec in ['GEMINI_API_KEY', 'gemini_api_key', 'GOOGLE_API_KEY']:
            if k_sec in st.secrets and str(st.secrets[k_sec]).strip(): return str(st.secrets[k_sec]).strip()
    except Exception: pass
    return os.environ.get('GEMINI_API_KEY', DEFAULT_SHARED_API_KEY).strip()

def save_raw_file(up_file, prefix):
    ext = os.path.splitext(up_file.name)[1].lower()
    fpath = os.path.join(UPLOAD_DIR, f"{prefix}_latest{ext}")
    for old in glob.glob(os.path.join(UPLOAD_DIR, f"{prefix}_*")):
        try:
            os.remove(old)
            if os.path.abspath(old) != os.path.abspath(fpath): _GCS_PENDING_DEL.append(os.path.relpath(old, UPLOAD_DIR).replace(os.sep, '/'))
        except Exception: pass
    with open(fpath, 'wb') as f: f.write(up_file.getbuffer())
    meta = load_json(RAW_META_FILE)
    meta[prefix] = {'original_name': up_file.name, 'saved_path': fpath, 'updated_at': _wib_now().strftime('%d %b %Y, %H:%M WIB'), 'ver': _wib_now().strftime('%Y%m%d%H%M%S')}   # ver = penanda versi (dipakai Data Lookup: deteksi file hasil unduhan versi lama)
    save_json(meta, RAW_META_FILE)
    gcs_sync_up()

# ---------------- DATA LOOKUP: diunduh & diperbarui dealer dari menu UPLOAD FILE ----------------
LOOKUP_BAK_DIR = os.path.join(UPLOAD_DIR, 'bak_lookup')   # versi lama Data Lookup (maks. 5) — folder terpisah agar tidak tersapu save_raw_file
LOOKUP_BAK_KEEP = 5

def lookup_validate(data_bytes):
    """Cek ringan sebelum file baru menimpa Data Lookup aktif (menu ini terbuka untuk dealer). Return (ok, pesan)."""
    try:
        import io as _io_
        sh_ = pd.read_excel(_io_.BytesIO(data_bytes), sheet_name=None, header=None)
    except Exception as e_:
        return False, f'File tidak dapat dibaca ({type(e_).__name__}). Pastikan format .xls / .xlsx, tidak rusak, dan tidak diberi password.'
    if not sh_: return False, 'File tidak memiliki sheet.'
    nm_ = next((n_ for n_ in sh_ if 'LOOKUP' in str(n_).strip().upper()), next(iter(sh_)))
    d_ = sh_[nm_]
    has_hdr_ = bool(d_.astype(str).apply(lambda c_: c_.str.strip().str.upper().eq('NAMA DEALER')).values.any()) if not d_.empty else False
    if d_.shape[1] < 32 or d_.shape[0] < 10 or not (has_hdr_ or 'LOOKUP' in str(nm_).upper()):
        return False, f'Struktur tidak seperti Data Lookup (sheet "{nm_}": {d_.shape[0]} baris × {d_.shape[1]} kolom). Jangan menghapus / menyisipkan kolom — gunakan file yang diunduh dari menu ini.'
    return True, f'Sheet "{nm_}" terbaca ({d_.shape[0]:,} baris × {d_.shape[1]} kolom).'

def lookup_list_backups():
    return sorted(glob.glob(os.path.join(LOOKUP_BAK_DIR, '*')), reverse=True)

def lookup_save_with_backup(up_file):
    """Simpan Data Lookup baru; versi aktif sebelumnya disalin ke folder backup (maks. LOOKUP_BAK_KEEP versi) agar bisa dikembalikan admin."""
    import shutil as _sh
    prev_ = get_saved_file_path('lookup')
    if prev_ and os.path.exists(prev_):
        try:
            os.makedirs(LOOKUP_BAK_DIR, exist_ok=True)
            orig_ = (load_json(RAW_META_FILE).get('lookup', {}) or {}).get('original_name') or os.path.basename(prev_)
            _sh.copy2(prev_, os.path.join(LOOKUP_BAK_DIR, f"{_wib_now().strftime('%Y%m%d_%H%M%S')}__{re.sub(r'[^A-Za-z0-9._-]+', '_', orig_)}"))
            for old_ in lookup_list_backups()[LOOKUP_BAK_KEEP:]:
                try: os.remove(old_); _GCS_PENDING_DEL.append(os.path.relpath(old_, UPLOAD_DIR).replace(os.sep, '/'))
                except Exception: pass
        except Exception: pass
    save_raw_file(up_file, 'lookup')

class _PathUpload:
    """Pembungkus file di disk agar bisa dipakai save_raw_file (menyerupai UploadedFile)."""
    def __init__(self, p_, name_): self.name = name_; self._b = open(p_, 'rb').read()
    def getbuffer(self): return self._b
    def getvalue(self): return self._b

def render_lookup_card():
    """Kartu Data Lookup di menu UPLOAD FILE: unduh versi terbaru → tambah salesman / koordinator baru → unggah kembali."""
    meta_ = load_json(RAW_META_FILE).get('lookup') or {}; path_ = get_saved_file_path('lookup'); cur_ver_ = str(meta_.get('ver', '') or '')
    with st.container(border=True):
        st.markdown('#### 📚 Data Lookup — Salesman, Koordinator, Type & Dealer')
        st.caption('Dealer dapat mengunduh Data Lookup terbaru, menambahkan salesman baru beserta koordinatornya, lalu mengunggahnya kembali agar sistem selalu mutakhir.')
        c_dl, c_up = st.columns(2)
        with c_dl:
            st.markdown('**1. Unduh versi terbaru**')
            if path_ and os.path.exists(path_):
                ext_ = os.path.splitext(path_)[1].lower()
                with open(path_, 'rb') as f_: data_ = f_.read()
                st.download_button('⬇️ Unduh Data Lookup terbaru', data=data_, file_name=f"DATA_LOOKUP_v{cur_ver_ or _wib_now().strftime('%Y%m%d%H%M%S')}{ext_}", key='dl_lookup', use_container_width=True,
                                   mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' if ext_ == '.xlsx' else 'application/vnd.ms-excel')
                st.markdown(f"<div style='font-size:12px;color:#3B5BC8;line-height:1.5;word-break:break-all;'>📌 <b>Aktif:</b> <code style='font-size:11px;'>{meta_.get('original_name', os.path.basename(path_))}</code><br>🕒 {meta_.get('updated_at', '-')}</div>", unsafe_allow_html=True)
            else: st.warning('⚠️ Belum ada file Data Lookup. Hubungi admin MD.')
        with c_up:
            st.markdown('**2. Unggah file yang sudah diperbarui**')
            uf_ = st.file_uploader('Data Lookup (.xls / .xlsx)', type=['xls', 'xlsx'], key='lookup_up', label_visibility='collapsed')
            if uf_ is not None:
                sig_ = f'{uf_.name}|{uf_.size}'
                if st.session_state.get('lookup_done') == sig_: st.success(f'✅ Data Lookup diperbarui: **{uf_.name}**')
                else:
                    ok_, msg_ = lookup_validate(uf_.getvalue())
                    if not ok_: st.error('❌ ' + msg_)
                    else:
                        st.caption('✔️ ' + msg_)
                        m_v_ = re.search(r'_v(\d{14})', uf_.name); stale_ = bool(m_v_ and cur_ver_ and m_v_.group(1) != cur_ver_)
                        force_ = True
                        if stale_:
                            st.warning('⚠️ File ini berasal dari versi yang LEBIH LAMA dari Data Lookup aktif — ada perubahan (mis. salesman baru dari dealer lain) setelah file ini diunduh. Menimpa akan menghilangkan perubahan tersebut. Disarankan unduh versi terbaru, lalu masukkan ulang perubahan Anda.')
                            force_ = st.checkbox('Tetap timpa dengan file ini', key='lookup_force')
                        if st.button('✅ Terapkan Data Lookup', type='primary', key='lookup_apply', disabled=not force_, use_container_width=True):
                            lookup_save_with_backup(uf_); st.session_state['lookup_done'] = sig_
                            bsg_toast_once(f'up_lookup_{uf_.name}_{uf_.size}', f'Data Lookup diperbarui: {uf_.name}'); st.rerun()
        with st.expander('ℹ️ Petunjuk pengisian', expanded=False):
            st.markdown('- Tambahkan **salesman baru + koordinatornya** pada tabel Salesman / Koordinator yang sudah ada (ikuti baris contoh di atasnya).\n'
                        '- **Jangan menghapus, menyisipkan, atau memindahkan KOLOM** — sistem membaca Data Lookup berdasarkan posisi kolom. Kolom yang **disembunyikan (hidden) tetap terbaca** dan tidak masalah.\n'
                        '- Nama salesman ditulis sama seperti di file Database / Faktur.\n'
                        '- Unduh versi terbaru **tepat sebelum** mengedit, agar tidak menimpa perubahan dealer lain.\n'
                        f'- Setiap unggahan menyimpan versi sebelumnya (maks. {LOOKUP_BAK_KEEP}) sehingga admin dapat mengembalikannya bila ada kesalahan.')
        if IS_ADMIN:
            baks_ = lookup_list_backups()
            if baks_:
                with st.expander(f'↩️ Kembalikan versi sebelumnya (admin) · {len(baks_)} backup', expanded=False):
                    def _bak_lbl(p_):
                        b_ = os.path.basename(p_); st_, _, on_ = b_.partition('__')
                        try: st_ = datetime.datetime.strptime(st_, '%Y%m%d_%H%M%S').strftime('%d %b %Y %H:%M')
                        except Exception: pass
                        return f'{st_} — {on_ or b_}'
                    pick_ = st.selectbox('Versi', baks_, format_func=_bak_lbl, key='lookup_bak_pick')
                    if st.button('↩️ Kembalikan versi ini', key='lookup_restore'):
                        lookup_save_with_backup(_PathUpload(pick_, os.path.basename(pick_).partition('__')[2] or os.path.basename(pick_)))
                        st.session_state.pop('lookup_done', None); st.success('✅ Data Lookup dikembalikan.'); st.rerun()

# ====================================================================================================
# ============ GENERATE FAKTUR / NOTA / SPK / STOK: tarik langsung dari Online Report RSSM / RM ======
# Secrets: RSSM_USER, RSSM_PASS (wajib, sama untuk semua laporan). Alamat/kode area default ada di rssm_faktur.LAPORAN.
# ====================================================================================================
try:
    import rssm_faktur as _rssm
except Exception:
    _rssm = None

def _rssm_cfg(jenis):
    """User/password sama untuk Faktur (RSSM) & Nota (RM). Opsional per laporan: RSSM_<JENIS>_BASE_URL / _AREA_KODE / _AREA_NAMA."""
    def _g(k_, d_=''):
        try: v_ = st.secrets.get(k_, None)
        except Exception: v_ = None
        return str(v_ if v_ not in (None, '') else os.environ.get(k_, d_) or '').strip()
    u_, p_ = _g('RSSM_USER'), _g('RSSM_PASS')
    if not (u_ and p_): return None
    J_ = jenis.upper()
    return dict(user=u_, pwd=p_, base_url=_g(f'RSSM_{J_}_BASE_URL') or (_g('RSSM_BASE_URL') if jenis == 'faktur' else ''),
                area_kode=_g(f'RSSM_{J_}_AREA_KODE'), area_nama=_g(f'RSSM_{J_}_AREA_NAMA'))

@st.cache_resource(show_spinner=False)
def _rssm_lock(jenis): return {'busy': False, 't': 0.0}   # dibagi semua pengguna di server yang sama: cegah tarikan dobel

class _BytesUpload:   # meniru objek file_uploader agar bisa disimpan lewat save_raw_file()
    def __init__(self, name, data): self.name, self._d, self.size = name, data, len(data)
    def getbuffer(self): return memoryview(self._d)

def _rssm_xls_ok(data, jenis):
    """Pastikan file hasil tarikan memang laporan yang benar & ada baris datanya (file lama tidak tertimpa file rusak)."""
    import io
    cfg_ = _rssm.LAPORAN[jenis]
    try: df_ = pd.read_excel(io.BytesIO(data), header=None, nrows=14)
    except Exception as e_: return False, f'file tidak terbaca ({type(e_).__name__})'
    txt_ = ' '.join(str(v_) for v_ in df_.values.ravel() if str(v_) != 'nan').upper()
    if cfg_['judul_file'] not in txt_: return False, f"isinya bukan laporan {cfg_['judul_file']}"
    if len(df_) < cfg_['min_baris']: return False, 'laporan kosong (tidak ada baris data pada periode ini)'
    return True, ''

def rssm_generate_ui(jenis):
    """Tombol ⚡ Generate Faktur / Nota di bawah kotak upload masing-masing."""
    if _closing_day(): st.caption('🔒 Generate dihentikan tgl 1 (closing). Normal tgl 2.'); return
    msg_ = st.session_state.pop(f'rssm_msg_{jenis}', None)
    if msg_: (st.success if msg_[0] else st.error)(('✅ ' if msg_[0] else '⚠️ ') + msg_[1])
    if _rssm is None or not hasattr(_rssm, 'LAPORAN'): st.caption('⚡ Generate: file rssm_faktur.py (versi terbaru) belum ada di repo — letakkan di samping app.py.'); return
    judul_ = _rssm.LAPORAN[jenis]['judul']
    cfg_ = _rssm_cfg(jenis)
    if not cfg_: st.caption(f'⚡ Generate {judul_}: isi RSSM_USER & RSSM_PASS di Secrets untuk mengaktifkan.'); return
    a0_, b0_ = _rssm.periode_default(jenis); lap_ = _rssm.LAPORAN[jenis]
    with st.expander('📅 Periode tarik', expanded=False):
        if lap_.get('tanpa_tgl_awal'):   # STOK: posisi per tanggal (tanpa tanggal awal)
            d_ = st.date_input('Per tanggal', value=b0_, key=f'rssm_periode_{jenis}', format='DD/MM/YYYY', label_visibility='collapsed')
            rng_ = (d_, d_); st.caption('Default: posisi stok per hari ini.')
        else:
            rng_ = st.date_input('Periode', value=(a0_, b0_), key=f'rssm_periode_{jenis}', format='DD/MM/YYYY', label_visibility='collapsed')
            st.caption('Default: tgl 1 bulan ' + ('lalu' if lap_['periode'] == 'bulan_lalu' else 'ini') + ' s/d hari ini.')
    a_, b_ = (rng_[0], rng_[1]) if isinstance(rng_, (list, tuple)) and len(rng_) == 2 else (a0_, b0_)
    per_txt_ = f'per {b_:%d/%m/%Y}' if lap_.get('tanpa_tgl_awal') else f'periode {a_:%d/%m/%Y} s/d {b_:%d/%m/%Y}'
    lk_ = _rssm_lock(jenis); sisa_ = int(120 - (time.time() - lk_['t']))
    if lk_['busy'] and sisa_ > -600: st.info(f'⏳ {judul_} sedang ditarik oleh pengguna lain… tunggu sebentar lalu muat ulang.'); return
    if not st.button(f'⚡ Generate {judul_}', key=f'btn_rssm_{jenis}', type='primary', use_container_width=True): return
    if sisa_ > 0: st.session_state[f'rssm_msg_{jenis}'] = (False, f'Baru saja ditarik — coba lagi {sisa_} detik lagi.'); st.rerun()
    lk_['busy'], lk_['t'] = True, time.time(); res_ = None
    try:
        with st.status(f'Menarik {judul_} dari server…', expanded=True) as stt_:
            data_ = _rssm.tarik(jenis, cfg_['user'], cfg_['pwd'], a_, b_, log=stt_.write,
                                base_url=cfg_['base_url'], area_kode=cfg_['area_kode'], area_nama=cfg_['area_nama'])
            ok_, why_ = _rssm_xls_ok(data_, jenis)
            if not ok_: raise _rssm.RSSMError('File hasil tarikan ditolak: ' + why_ + f'. File {judul_} lama tetap dipakai.')
            now_ = _wib_now()
            save_raw_file(_BytesUpload(f'{jenis.upper()}_RSSM_{now_:%d%m%Y_%H%M}.xls', data_), jenis)
            stt_.update(label=f'{judul_} diperbarui', state='complete')
        res_ = (True, f'{judul_} diperbarui — {per_txt_} · ditarik {now_:%H:%M} WIB')
    except Exception as e_:
        res_ = (False, str(e_) if isinstance(e_, _rssm.RSSMError) else f'Gagal menarik {judul_}: {type(e_).__name__}: {str(e_)[:150]}')
    finally:
        lk_['busy'] = False
    st.session_state[f'rssm_msg_{jenis}'] = res_; st.rerun()

# ---------------- ⏰ GENERATE OTOMATIS (jadwal harian) ----------------
# Jadwal (aktif, jam WIB, laporan) disimpan di rssm_jadwal.json (ikut sinkron cloud).
# Penjalan jadwal HANYA hidup di komputer/server yang Secrets-nya berisi RSSM_AUTO = true (mis. PC kantor yang menyala terus),
# berjalan di latar selama `streamlit run app.py` hidup — browser tidak perlu dibuka (cukup dibuka sekali setelah server dinyalakan).
RSSM_JADWAL_FILE = _ABS('rssm_jadwal.json')
RSSM_AUTO_LOG_FILE = _ABS('rssm_auto_log.json')   # riwayat jalan otomatis di komputer ini (lokal, tidak dikirim ke cloud)
RSSM_AUTO_WINDOW_MIN = 60   # jadwal yang terlewat lebih dari 60 menit (mis. komputer mati) dilewati

def _rssm_auto_enabled_here():
    try: v_ = st.secrets.get('RSSM_AUTO', None)
    except Exception: v_ = None
    v_ = v_ if v_ is not None else os.environ.get('RSSM_AUTO', '')
    return str(v_).strip().lower() in ('1', 'true', 'ya', 'yes', 'on')

def _parse_jam(txt):
    out = []
    for t_ in re.split(r'[\s,;]+', str(txt or '')):
        m_ = re.fullmatch(r'(\d{1,2})[:.](\d{2})', t_.strip())
        if m_ and int(m_.group(1)) < 24 and int(m_.group(2)) < 60: out.append(f'{int(m_.group(1)):02d}:{m_.group(2)}')
    return sorted(set(out))

def _save_raw_bytes_headless(prefix, name, data):
    """Sama dengan save_raw_file tetapi tanpa st.* (dipakai penjadwal di latar). Return (file yang berubah, file cloud yang dihapus)."""
    ext = os.path.splitext(name)[1].lower(); fpath = os.path.join(UPLOAD_DIR, f'{prefix}_latest{ext}'); dels = []
    for old in glob.glob(os.path.join(UPLOAD_DIR, f'{prefix}_*')):
        if os.path.abspath(old) != os.path.abspath(fpath):
            try: os.remove(old); dels.append(os.path.relpath(old, UPLOAD_DIR).replace(os.sep, '/'))
            except Exception: pass
    with open(fpath, 'wb') as f_: f_.write(data)
    meta = load_json(RAW_META_FILE)
    meta[prefix] = {'original_name': name, 'saved_path': fpath, 'updated_at': _wib_now().strftime('%d %b %Y, %H:%M WIB')}
    with open(RAW_META_FILE, 'w') as fp_: json.dump(meta, fp_)
    return [fpath, RAW_META_FILE], dels

def _cloud_delete(rel):
    try:
        kind_ = _cloud_kind()
        if kind_ == 'github':
            _, repo, br = _gh_cfg(); path = urllib.parse.quote(_GCS_PREFIX + rel)
            s_, cur = _gh_req('GET', f'/repos/{repo}/contents/{path}?ref={urllib.parse.quote(br)}', timeout=30)
            if s_ == 200 and isinstance(cur, dict) and cur.get('sha'):
                _gh_req('DELETE', f'/repos/{repo}/contents/{path}', {'message': f'hapus {rel}', 'sha': cur['sha'], 'branch': br}, timeout=60)
        elif kind_ == 'gcs':
            bl_ = _gcs_bucket().blob(_GCS_PREFIX + rel)
            if bl_.exists(): bl_.delete()
    except Exception: pass

def _rssm_run_job(jenis, lock_):
    """Tarik + cek + simpan + kirim ke cloud untuk 1 laporan, tanpa st.* . Return (ok, pesan)."""
    if lock_['busy']: return False, 'sedang ditarik (manual)'
    cfg_ = _rssm_cfg(jenis)
    if not cfg_: return False, 'RSSM_USER / RSSM_PASS belum diisi'
    lock_['busy'], lock_['t'] = True, time.time()
    try:
        a_, b_ = _rssm.periode_default(jenis)
        data_ = _rssm.tarik(jenis, cfg_['user'], cfg_['pwd'], a_, b_, base_url=cfg_['base_url'], area_kode=cfg_['area_kode'], area_nama=cfg_['area_nama'])
        ok_, why_ = _rssm_xls_ok(data_, jenis)
        if not ok_: return False, why_ + ' (file lama tetap dipakai)'
        files_, dels_ = _save_raw_bytes_headless(jenis, f'{jenis.upper()}_RSSM_{_wib_now():%d%m%Y_%H%M}.xls', data_)
        for f_ in files_: cloud_push_file(f_)
        for r_ in dels_: _cloud_delete(r_)
        return True, f'{len(data_) // 1024:,} KB'
    except Exception as e_: return False, str(e_)[:200]
    finally: lock_['busy'] = False

@st.cache_resource(show_spinner=False)
def _rssm_auto_runner():
    """Thread latar (1 per proses server): cek jadwal tiap 30 detik, jalankan Generate pada jam yang ditentukan."""
    import threading
    state_ = {'mulai': _wib_now().strftime('%d/%m/%Y %H:%M'), 'locks': {j_: _rssm_lock(j_) for j_ in _rssm.LAPORAN}}
    def _loop():
        while True:
            try:
                jd_ = load_json(RSSM_JADWAL_FILE)
                if jd_.get('aktif') and not _closing_day():
                    now_ = _wib_now(); today_ = now_.strftime('%Y-%m-%d'); mnow_ = now_.hour * 60 + now_.minute
                    for jam_ in _parse_jam(' '.join(jd_.get('jam', []))):
                        slot_ = f'{today_} {jam_}'; selisih_ = mnow_ - (int(jam_[:2]) * 60 + int(jam_[3:]))
                        if selisih_ < 0 or selisih_ > RSSM_AUTO_WINDOW_MIN or slot_ in load_json(RSSM_AUTO_LOG_FILE).get('slots_done', []): continue
                        hasil_ = {}
                        for j_ in [x_ for x_ in _rssm.LAPORAN if x_ in (jd_.get('jenis') or list(_rssm.LAPORAN))]:
                            ok_, m_ = _rssm_run_job(j_, state_['locks'][j_]); hasil_[_rssm.LAPORAN[j_]['judul']] = ('✅ ' if ok_ else '⚠️ ') + m_
                        lg_ = load_json(RSSM_AUTO_LOG_FILE)
                        lg_['slots_done'] = (lg_.get('slots_done', []) + [slot_])[-60:]
                        lg_['last'] = {'slot': slot_, 'selesai': _wib_now().strftime('%d/%m/%Y %H:%M'), 'hasil': hasil_}
                        with open(RSSM_AUTO_LOG_FILE, 'w') as fp_: json.dump(lg_, fp_)
            except Exception: pass
            time.sleep(30)
    th_ = threading.Thread(target=_loop, name='rssm-auto', daemon=True); th_.start(); state_['thread'] = th_
    return state_

def _gh_actions_jam():
    """Jam jadwal GitHub Actions (WIB) dibaca dari .github/workflows/generate_rssm.yml di repo (cron UTC + 7 jam)."""
    cands = []
    try: cands.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.github', 'workflows', 'generate_rssm.yml'))
    except Exception: pass
    cands.append(os.path.join(os.getcwd(), '.github', 'workflows', 'generate_rssm.yml'))
    for p_ in cands:
        try:
            with open(p_, encoding='utf-8') as f_: txt_ = f_.read()
        except Exception: continue
        out_ = []
        for ms_, hs_ in re.findall(r"^\s*-\s*cron:\s*['\"]([\d,]+)\s+([\d,]+)\s+\*\s+\*\s+\*['\"]", txt_, flags=re.M):
            for h_ in hs_.split(','):
                for m_ in ms_.split(','):
                    if h_.isdigit() and m_.isdigit(): out_.append(f'{(int(h_) + 7) % 24:02d}:{int(m_):02d}')
        return sorted(set(out_))
    return []

def rssm_jadwal_ui():
    """Kotak pengaturan ⏰ Generate otomatis (di menu Upload File, baris ke-2)."""
    if _rssm is None or not hasattr(_rssm, 'LAPORAN') or not _rssm_cfg('faktur'): return
    jd_ = load_json(RSSM_JADWAL_FILE); here_ = _rssm_auto_enabled_here()
    jam_now_ = jd_.get('jam') or []; jen_now_ = [j_ for j_ in (jd_.get('jenis') or list(_rssm.LAPORAN)) if j_ in _rssm.LAPORAN]
    gh_jam_ = _gh_actions_jam()
    ttl_ = ('⏰ Generate otomatis — Online (GitHub): ' + (', '.join(gh_jam_) if gh_jam_ else 'belum diatur') +
            ' · Laptop: ' + (', '.join(jam_now_) if jd_.get('aktif') and jam_now_ else 'nonaktif'))
    with st.expander(ttl_, expanded=False):
        if here_: st.caption('🖥️ Penjalan jadwal hidup di komputer ini (RSSM_AUTO = true). Selama aplikasi ini berjalan, Generate dijalankan otomatis pada jam di bawah — browser boleh ditutup.')
        else: st.caption('ℹ️ Jadwal di kotak ini dijalankan oleh komputer yang Secrets-nya berisi RSSM_AUTO = true. Jadwal online (tanpa laptop) diatur di GitHub: .github/workflows/generate_rssm.yml.')
        if IS_ADMIN:
            akt_ = st.toggle('Aktifkan jadwal', value=bool(jd_.get('aktif')), key='rssm_auto_aktif')
            jam_txt_ = st.text_input('Jam WIB (pisahkan koma)', value=', '.join(jam_now_) or '07:30, 12:00, 16:30', key='rssm_auto_jam', help='Contoh: 07:30, 12:00, 16:30')
            jen_ = st.multiselect('Laporan', options=list(_rssm.LAPORAN), default=jen_now_, format_func=lambda j_: _rssm.LAPORAN[j_]['judul'], key='rssm_auto_jenis')
            if st.button('💾 Simpan jadwal', key='btn_rssm_jadwal', use_container_width=True):
                jam_ = _parse_jam(jam_txt_)
                if akt_ and not jam_: st.error('Format jam tidak terbaca. Contoh: 07:30, 12:00, 16:30')
                elif akt_ and not jen_: st.error('Pilih minimal 1 laporan.')
                else: save_json({'aktif': bool(akt_), 'jam': jam_, 'jenis': jen_}, RSSM_JADWAL_FILE); st.rerun()
        else:
            st.caption('Laporan: ' + ', '.join(_rssm.LAPORAN[j_]['judul'] for j_ in jen_now_) + ' · masukkan Kode Akses untuk mengubah jadwal.')
        gh_ = load_json(os.path.join(UPLOAD_DIR, 'rssm_auto_gh.json'))   # hasil jadwal online (GitHub Actions: .github/workflows/generate_rssm.yml)
        if gh_.get('selesai'):
            st.markdown(f"<div style='font-size:12px;line-height:1.5;padding-bottom:16px;'><b>Terakhir jalan via GitHub (online):</b> {gh_['selesai']} WIB<br>" +
                        '<br>'.join(f'{k_}: {_html.escape(str(v_))}' for k_, v_ in (gh_.get('hasil') or {}).items()) + '</div>', unsafe_allow_html=True)
        lg_ = load_json(RSSM_AUTO_LOG_FILE).get('last') if here_ else None
        if lg_:
            st.markdown(f"<div style='font-size:12px;line-height:1.5;padding-bottom:16px;'><b>Terakhir jalan:</b> jadwal {lg_['slot'][-5:]} · selesai {lg_['selesai']} WIB<br>" +
                        '<br>'.join(f'{k_}: {_html.escape(str(v_))}' for k_, v_ in (lg_.get('hasil') or {}).items()) + '</div>', unsafe_allow_html=True)

if _rssm is not None and hasattr(_rssm, 'LAPORAN') and not ARCHIVE_MODE and _rssm_auto_enabled_here():
    try: _rssm_auto_runner()   # mulai sekali per proses server
    except Exception: pass

AWARD_PHOTO_DIR = os.path.join(UPLOAD_DIR, 'award_photos')   # foto awarding (ikut tersinkron ke cloud bersama file upload lain)

def save_award_photos(up_files):
    """Simpan foto awarding. Nama file = nama orang (mis. SUGIANTO.jpg); foto dengan nama sama otomatis diganti."""
    os.makedirs(AWARD_PHOTO_DIR, exist_ok=True); names = []
    for uf in up_files:
        stem, ext = os.path.splitext(os.path.basename(uf.name))
        for old in glob.glob(os.path.join(glob.escape(AWARD_PHOTO_DIR), glob.escape(stem) + '.*')):
            try:
                os.remove(old); _GCS_PENDING_DEL.append(os.path.relpath(old, UPLOAD_DIR).replace(os.sep, '/'))
            except Exception: pass
        with open(os.path.join(AWARD_PHOTO_DIR, stem + ext.lower()), 'wb') as f: f.write(uf.getbuffer())
        names.append(stem)
    gcs_sync_up()
    return names

def _real_files(dir_x):
    """Daftar file data di folder; abaikan file kunci/sementara Excel (~$nama.xlsx) dan file tersembunyi."""
    return [p_ for p_ in glob.glob(os.path.join(dir_x, '*.*')) if not os.path.basename(p_).startswith(('~$', '.'))]

def save_database_files(up_files, target_dir=None, meta_key='database_multi'):
    """Simpan file Database. Default = Database bulan ini; target_dir=DB_LM_DIR & meta_key='database_lm_multi' = Database bulan lalu (perlakuan sama)."""
    target_dir = target_dir or DB_Multi_DIR
    os.makedirs(target_dir, exist_ok=True)
    meta = load_json(RAW_META_FILE)
    now_str = _wib_now().strftime('%d %b %Y, %H:%M WIB')
    file_times = meta.get(meta_key, {}).get('file_times', {})
    updated_dealers = []
    for uf in up_files:
        new_dlr = normalize_dealer_name(os.path.splitext(uf.name)[0])
        for old_p in _real_files(target_dir):
            old_bname = os.path.basename(old_p)
            old_dlr = normalize_dealer_name(os.path.splitext(old_bname)[0])
            if (new_dlr in daftar_dealer and old_dlr == new_dlr) or (old_bname.upper() == uf.name.upper()):
                try:
                    os.remove(old_p); _GCS_PENDING_DEL.append(os.path.relpath(old_p, UPLOAD_DIR).replace(os.sep, '/'))
                except Exception: pass
        p = os.path.join(target_dir, uf.name)
        with open(p, 'wb') as f: f.write(uf.getbuffer())
        file_times[uf.name] = now_str
        updated_dealers.append(f"{uf.name} ({new_dlr})")
    all_saved_paths = sorted(_real_files(target_dir))
    all_names = [os.path.basename(p) for p in all_saved_paths]
    file_times = {k: file_times.get(k, now_str) for k in all_names}
    meta[meta_key] = {'file_names': all_names, 'saved_paths': all_saved_paths, 'file_times': file_times, 'count': len(all_names), 'updated_at': now_str}
    save_json(meta, RAW_META_FILE)
    gcs_sync_up()
    return updated_dealers, len(all_names)

def get_saved_file_path(prefix):
    meta = load_json(RAW_META_FILE)
    if prefix in meta and os.path.exists(meta[prefix].get('saved_path', '')): return meta[prefix]['saved_path']
    m = glob.glob(os.path.join(UPLOAD_DIR, f"{prefix}_latest.*"))
    return m[0] if m else None

def data_update_html():
    """Baris kecil di bawah judul Dashboard Dealer: kapan file Faktur & Nota terakhir diupdate (jam WIB, dicatat sistem saat file masuk).
    '(otomatis)' = ditarik terjadwal dari RSSM oleh sistem; '(upload manual)' = diupload admin."""
    meta_ = load_json(RAW_META_FILE); parts_ = []
    for kp_, lbl_ in (('faktur', 'Faktur'), ('nota', 'Nota')):
        m_ = meta_.get(kp_) or {}
        if m_.get('updated_at') and os.path.exists(m_.get('saved_path', '')):
            src_ = 'otomatis' if '_RSSM_' in str(m_.get('original_name', '')).upper() else 'upload manual'
            parts_.append(f"<b>{lbl_}</b> {m_['updated_at']} <span style='opacity:.65'>({src_})</span>")
    if not parts_: return ''
    return "<div style='font-size:12.5px;color:#3B5BC8;margin:-6px 0 8px 2px;line-height:1.5'>🕒 Data terakhir diupdate: " + ' &nbsp;·&nbsp; '.join(parts_) + "</div>"

# ======================= STOCK CONDITION (file Stok Detail dari admin MD) =======================
STOCK_SERIES = ['NMAX SERIES', 'FILLANO SERIES', 'FAZZIO SERIES', 'GEAR SERIES', 'AEROX SERIES', 'OTHERS']   # isi drop box 1 (urutan tampil)
def stock_series_of(nama_barang):
    """Nama Barang (kolom 'Nama Barang' di file stok) → series. Selain 5 series utama = OTHERS (XSR, LEXI, FREE GO, MT 15, MIO, R15, X MAX, dst)."""
    n_ = str(nama_barang or '').upper()
    if n_.startswith('NMAX'): return 'NMAX SERIES'
    if 'FILANO' in n_ or 'FILLANO' in n_: return 'FILLANO SERIES'
    if 'FAZZIO' in n_: return 'FAZZIO SERIES'
    if re.search(r'\bGEAR\b', n_): return 'GEAR SERIES'
    if 'AEROX' in n_: return 'AEROX SERIES'
    return 'OTHERS'

def _stok_blank(v_):
    return v_ is None or (isinstance(v_, float) and math.isnan(v_)) or str(v_).strip() in ('', 'nan', 'NaT', 'None')

@st.cache_data(show_spinner=False, max_entries=3)
def load_stok_detail(fpath, mtime):
    """Baca file 'STOK DETAIL [ SEPEDA MOTOR ]' (.xls / .xlsx) → (DataFrame stok per unit, teks periode). `mtime` hanya kunci cache (file diunggah ulang = terbaca ulang).
    Kolom file: No · Kode Barang · Nama Barang · Warna (kode) · [nama warna] · No SJ · Tgl SJ · No Rangka · No Mesin · Thn · Usia · Lokasi.
    Dealer diambil dari kolom Lokasi; baris judul '00000 - SHOWROOM' / 'C-PAMRE - PAMERAN ...' menjadi POSISI unit."""
    raw, last_err = None, None
    for eng_ in (None, 'xlrd', 'openpyxl'):
        try:
            raw = pd.read_excel(fpath, header=None, engine=eng_) if eng_ else pd.read_excel(fpath, header=None); break
        except Exception as e_: last_err = e_
    if raw is None: raise ValueError(f'File stok tidak bisa dibaca: {last_err}')
    raw = raw.astype(object).where(raw.notna(), None)
    hdr_i = None
    for i_ in range(min(len(raw), 40)):
        cells_ = [str(c_).strip().upper() for c_ in raw.iloc[i_].tolist() if not _stok_blank(c_)]
        if 'NO' in cells_ and 'KODE BARANG' in cells_ and 'NAMA BARANG' in cells_: hdr_i = i_; break
    if hdr_i is None: raise ValueError('Baris judul kolom (No · Kode Barang · Nama Barang · Warna …) tidak ditemukan — pastikan ini file Stok Detail.')
    hdr_ = [str(c_).strip().upper() if not _stok_blank(c_) else '' for c_ in raw.iloc[hdr_i].tolist()]
    col_ = {h_: j_ for j_, h_ in enumerate(hdr_) if h_ and h_ not in ('',)}
    for need_ in ('NAMA BARANG', 'WARNA', 'USIA'):
        if need_ not in col_: raise ValueError(f'Kolom "{need_.title()}" tidak ada di file stok.')
    j_wk = col_['WARNA']; j_wn = j_wk + 1 if (j_wk + 1 < raw.shape[1] and not hdr_[j_wk + 1]) else j_wk   # kolom sesudah "Warna" (header kosong) = nama warna
    g_ = lambda r_, name_: (r_[col_[name_]] if name_ in col_ else None)
    periode_ = ''
    for i_ in range(hdr_i):
        if str(raw.iat[i_, 0]).strip().upper() == 'PERIODE': periode_ = ' '.join(str(c_) for c_ in raw.iloc[i_, 2:6].tolist() if not _stok_blank(c_) and str(c_).strip() != ':').strip()
    rows_, dealer_h, pos_ = [], '', ''
    for i_ in range(hdr_i + 1, len(raw)):
        r_ = raw.iloc[i_].tolist(); c0_ = r_[0]
        if _stok_blank(c0_): continue
        try: float(str(c0_).replace(',', '.')); is_num_ = True
        except Exception: is_num_ = False
        if not is_num_:   # baris judul kelompok: nama dealer, atau "kode - posisi stok"
            t_ = str(c0_).strip()
            if ' - ' in t_: pos_ = t_.split(' - ', 1)[1].strip()
            else: dealer_h, pos_ = t_, ''
            continue
        nama_ = str(g_(r_, 'NAMA BARANG') or '').strip()
        if not nama_: continue
        dealer_ = str(g_(r_, 'LOKASI') or '').strip() or dealer_h
        usia_ = pd.to_numeric(g_(r_, 'USIA'), errors='coerce')
        warna_ = str(r_[j_wn] if not _stok_blank(r_[j_wn]) else (r_[j_wk] or '')).strip().upper()
        rows_.append({'DEALER': dealer_.upper(), 'POSISI': pos_, 'SERIES': stock_series_of(nama_), 'MODEL': nama_, 'WARNA': warna_,
                      'NO RANGKA': str(g_(r_, 'NO RANGKA') or '').strip(), 'NO MESIN': str(g_(r_, 'NO MESIN') or '').strip(),
                      'TAHUN': str(g_(r_, 'THN') or '').strip().replace('.0', ''), 'UMUR': (None if pd.isna(usia_) else int(usia_))})
    df_ = pd.DataFrame(rows_, columns=['DEALER', 'POSISI', 'SERIES', 'MODEL', 'WARNA', 'NO RANGKA', 'NO MESIN', 'TAHUN', 'UMUR'])
    df_['UMUR'] = pd.to_numeric(df_['UMUR'], errors='coerce')
    return df_, periode_

_STOK_WARNA_HEX = {'HITAM': '#1F2937', 'PUTIH': '#F8FAFC', 'BIRU': '#2563EB', 'MERAH': '#DC2626', 'HIJAU': '#16A34A', 'ABU-ABU': '#9CA3AF', 'ABU-ABU TUA': '#4B5563',
                   'PERAK': '#CBD5E1', 'PERAK MUDA': '#E2E8F0', 'UNGU': '#7C3AED', 'UNGU MUDA': '#C4B5FD', 'ORANGE': '#F97316', 'COKLAT': '#92400E', 'HIJAU MUDA': '#86EFAC',
                   'ABU PINK': '#F9A8D4', 'BIRU PUTIH': '#93C5FD', 'BIRU ORANGE': '#38BDF8', 'PUTIH MERAH': '#FCA5A5', 'HITAM MERAH': '#7F1D1D', 'PUTIH KUNING': '#FDE68A'}
def _stok_warna_hex(nm_):
    n_ = str(nm_).upper().strip()
    if n_ in _STOK_WARNA_HEX: return _STOK_WARNA_HEX[n_]
    return _STOK_WARNA_HEX.get(n_.split()[0] if n_ else '', '#94A3B8')   # warna baru yang belum terdaftar → abu-abu kebiruan (tambahkan di kamus di atas bila perlu)

def stok_pie_html(cnt_, sel_, judul_):
    """Diagram pie kontribusi warna (jumlah unit per warna untuk type terpilih, semua dealer). Warna terpilih 'ditarik' keluar. SVG murni, tanpa library tambahan."""
    cnt_ = cnt_[cnt_ > 0].sort_values(ascending=False); tot_ = int(cnt_.sum())
    if tot_ <= 0: return ''
    cx_, cy_, r_, ang_, svg_, leg_ = 100.0, 100.0, 76.0, -math.pi / 2, [], []
    for nm_, v_ in cnt_.items():
        v_ = int(v_); fr_ = v_ / tot_; hx_ = _stok_warna_hex(nm_); is_sel_ = (nm_ == sel_)
        a2_ = ang_ + fr_ * 2 * math.pi; mid_ = (ang_ + a2_) / 2
        ox_, oy_ = (math.cos(mid_) * 8, math.sin(mid_) * 8) if (is_sel_ and len(cnt_) > 1) else (0.0, 0.0)
        stk_ = 'stroke="#4318FF" stroke-width="2.2"' if is_sel_ else 'stroke="#8FA8F0" stroke-width="0.8"'
        if fr_ >= 0.9999: svg_.append(f'<circle cx="{cx_ + ox_:.1f}" cy="{cy_ + oy_:.1f}" r="{r_}" fill="{hx_}" {stk_}/>')
        else:
            x1_, y1_ = cx_ + ox_ + r_ * math.cos(ang_), cy_ + oy_ + r_ * math.sin(ang_); x2_, y2_ = cx_ + ox_ + r_ * math.cos(a2_), cy_ + oy_ + r_ * math.sin(a2_)
            svg_.append(f'<path d="M{cx_ + ox_:.1f},{cy_ + oy_:.1f} L{x1_:.1f},{y1_:.1f} A{r_:.0f},{r_:.0f} 0 {1 if fr_ > 0.5 else 0} 1 {x2_:.1f},{y2_:.1f} Z" fill="{hx_}" {stk_}/>')
        if fr_ >= 0.07:
            rr_, gg_, bb_ = int(hx_[1:3], 16), int(hx_[3:5], 16), int(hx_[5:7], 16); tc_ = '#FFFFFF' if (0.299 * rr_ + 0.587 * gg_ + 0.114 * bb_) < 150 else '#1E3A8A'
            svg_.append(f'<text x="{cx_ + ox_ + r_ * 0.6 * math.cos(mid_):.1f}" y="{cy_ + oy_ + r_ * 0.6 * math.sin(mid_) + 3.5:.1f}" text-anchor="middle" font-size="11" font-weight="800" fill="{tc_}">{fr_ * 100:.0f}%</text>')
        trs_ = ' style="background-color:#EAF0FF;font-weight:800;"' if is_sel_ else ''
        leg_.append(f'<tr{trs_}><td style="text-align:left;"><span style="display:inline-block;width:11px;height:11px;border-radius:2px;background:{hx_};border:1px solid #8FA8F0;vertical-align:middle;margin-right:6px;"></span>{_html.escape(str(nm_))}</td><td style="text-align:center;">{v_}</td><td style="text-align:center;">{fr_ * 100:.1f}%</td></tr>')
        ang_ = a2_
    return (f'<div class="compact-table-wrap"><div class="cap-title-banner" style="font-size:13px;padding:6px 12px;">🎨 KONTRIBUSI WARNA</div>'
            f'<div style="padding:6px 10px 8px 10px;text-align:center;"><div style="font-size:12px;font-weight:700;color:#1E3A8A;">{_html.escape(str(judul_))} · {tot_} unit</div>'
            f'<svg viewBox="0 0 200 200" style="width:100%;max-width:210px;height:auto;">{"".join(svg_)}</svg>'
            f'<table class="compact-tbl stk-tbl" style="margin-top:2px;"><thead><tr><th style="text-align:left;">WARNA</th><th style="text-align:center;">UNIT</th><th style="text-align:center;">%</th></tr></thead><tbody>{"".join(leg_)}</tbody></table></div></div>')

def stok_umur_cell(u_):
    """Sel UMUR (hari) berwarna: ≤30 hijau · 31–60 oranye · >60 merah. Nilai 101 di laporan = batas atas ('>100 hari')."""
    if u_ is None or pd.isna(u_): return '<span style="color:#64748B;">-</span>'
    u_ = int(u_); col_ = '#0F8A4B' if u_ <= 30 else ('#D68A00' if u_ <= 60 else '#D6203A')
    return f'<span style="color:{col_};font-weight:800;">{"&gt;100" if u_ >= 101 else u_}</span>'

def get_saved_database_paths():
    return sorted(_real_files(DB_Multi_DIR))

def get_saved_database_lm_paths():
    return sorted(_real_files(DB_LM_DIR))

def save_rating_files(up_files):
    meta = load_json(RAW_META_FILE)
    now_str = _wib_now().strftime('%d %b %Y, %H:%M WIB')
    file_times = meta.get('rating_multi', {}).get('file_times', {})
    updated_dealers = []
    for uf in up_files:
        new_dlr = normalize_dealer_name(os.path.splitext(uf.name)[0])
        for old_p in _real_files(RATING_Multi_DIR):
            old_bname = os.path.basename(old_p)
            old_dlr = normalize_dealer_name(os.path.splitext(old_bname)[0])
            if (new_dlr in daftar_dealer and old_dlr == new_dlr) or (old_bname.upper() == uf.name.upper()):
                try:
                    os.remove(old_p); _GCS_PENDING_DEL.append(os.path.relpath(old_p, UPLOAD_DIR).replace(os.sep, '/'))
                except Exception: pass
        p = os.path.join(RATING_Multi_DIR, uf.name)
        with open(p, 'wb') as f: f.write(uf.getbuffer())
        file_times[uf.name] = now_str
        updated_dealers.append(f"{uf.name} ({new_dlr})")
    all_saved_paths = sorted(_real_files(RATING_Multi_DIR))
    all_names = [os.path.basename(p) for p in all_saved_paths]
    file_times = {k: file_times.get(k, now_str) for k in all_names}
    meta['rating_multi'] = {'file_names': all_names, 'saved_paths': all_saved_paths, 'file_times': file_times, 'count': len(all_names), 'updated_at': now_str}
    save_json(meta, RAW_META_FILE)
    gcs_sync_up()
    return updated_dealers, len(all_names)

def get_saved_rating_paths():
    return sorted(_real_files(RATING_Multi_DIR))

def get_azura_logo_path():
    saved_logo = get_saved_file_path('azura_logo')
    if saved_logo and os.path.exists(saved_logo): return saved_logo
    for cand in ['AZURA.jpg', 'AZURA.png', 'AZURA.jpeg', 'azura.jpg', 'azura.png', 'logo_azura.jpg', 'logo_azura.png']:
        if os.path.exists(cand): return cand
    for m in (glob.glob('*AZURA*.*') + glob.glob('*azura*.*')):
        if m.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')): return m
    return None

@st.cache_data(show_spinner=False, max_entries=2)
def _logo_b64_cached(path, mt):
    with open(path, 'rb') as f_: return base64.b64encode(f_.read()).decode('utf-8')
def _logo_b64(path):
    try: mt_ = os.path.getmtime(path)
    except Exception: mt_ = 0.0
    return _logo_b64_cached(path, mt_)

def render_sidebar_azura_logo():
    logo_p = get_azura_logo_path()
    if logo_p and os.path.exists(logo_p):
        try:
            b64_str = _logo_b64(logo_p)
            mime = 'image/png' if logo_p.lower().endswith('.png') else 'image/jpeg'
            st.sidebar.markdown(f'<div class="azura-logo-box"><img src="data:{mime};base64,{b64_str}" class="azura-logo-img" alt="AZURA"></div>', unsafe_allow_html=True)
            return
        except Exception: pass
    st.sidebar.markdown('<div class="azura-logo-box"><div class="azura-fallback-badge"><div style="font-size:22px; line-height:1;">🐺</div><div style="font-size:10px; font-weight:900; letter-spacing:1px; color:#0891B2; margin-top:2px;">AZURA</div></div></div>', unsafe_allow_html=True)

def call_gemini_ai_table(api_key, raw_context_str):
    clean_key = _gem_clean_key(api_key)
    prompt = f"""Anda adalah Senior Sales Manager & Data Analyst Dealer Motor Yamaha.
Berikut adalah DATA MENTAH LENGKAP dari Tabel 1 s.d 5, Data Alasan Reject SPK, serta TARGET RASIONAL 7 HARI KE DEPAN:
{raw_context_str}

TUGAS ANDA:
Lakukan analisa silang yang tajam (temukan akar masalah/bottleneck tersembunyi dari data di atas) dan susun Action Plan taktis terukur dalam format JSON murni dengan 20 key berikut.

ATURAN WAJIB (SANGAT KETAT):
1. MAKSIMAL 35 KATA UNTUK SETIAP KEY cond_* dan plan_* (KECUALI cond_lokal, plan_lokal, cond_konten, plan_konten yang diatur pada aturan 10 dan 11)! Buat kalimat yang super padat, to-the-point, langsung ke akar masalah dan angka sasaran (1 paragraf pendek saja per key). KHUSUS key berawalan plan_ : maksimal 40 kata (sudah mencakup target DAN cara mencapainya).
2. GUNAKAN PERSIS ANGKA TARGET yang sudah disediakan di dalam konteks data. Target tersebut sudah disesuaikan dengan forecast AVG 3 (pace 3 hari kerja terakhir) sehingga achievable: JANGAN menaikkannya dan JANGAN membuat target muluk. Setiap key plan_* WAJIB memuat target DAN HOW TO konkret (siapa melakukan apa, kapan, berapa DB/SPK per hari).
3. JANGAN gunakan tag HTML apa pun (teks polos murni).
4. Gunakan kata 'dealer' (bukan cabang) dan istilah 'zona kritis'.
5. Frasa TANPA MENURUNKAN KUALITAS DATABASE hanya wajib pada plan_dealer dan plan_md; pada plan lain sisipkan hanya bila muat dalam 40 kata.
6. Gunakan acuan standar ideal: DB Quality (HOT/DB) = 30%, STU% (STU/DB) = 10%, Approval Leasing ACC% = 50%.
7. Untuk Leasing: bedah masalah bottleneck konversi SPK ke Faktur Kredit (BAF/ADIRA/SOF), risiko SPK Terbuka, serta sebutkan alasan penolakan (Reject) tertinggi beserta solusinya.
8. Key plan_* = SATU narasi utuh yang menyatukan TARGET dan HOW TO (tanpa penomoran, tanpa daftar, tanpa kata 'Target:'/'How to:'). Mulai dari target angka rasional, lalu sambung dengan 'dengan cara/lewat/melalui' langkah operasional yang LANGSUNG menjawab target itu: SIAPA melakukan APA, KAPAN, BERAPA angkanya, di KECAMATAN/LOKASI mana, lewat sumber DB apa. Target dan caranya harus nyambung satu alur kalimat. Pakai nama salesman/koordinator/type/leasing/alasan reject yang ada di data. DILARANG saran generik tanpa angka.
9. KAITKAN HOW TO DENGAN AKTIVITAS LOKAL: bila bagian 'INTEL LOKAL RING 1' memuat panen/pencairan/event, plan_* (kecuali plan_leasing) WAJIB menyebut aksi di kecamatan tertentu beserta alasannya dari intel itu. Contoh gaya: 'Untuk capai +5 SPK, Koordinator Budi lakukan mobile test ride di Kecamatan X karena sedang panen tembakau, target 4 DB/hari.' Gunakan HANYA fakta yang tertulis di intel; DILARANG mengarang panen/event/kecamatan. Jika intel KOSONG atau TIDAK DITEMUKAN, jangan menyebut kejadian lokal, pakai cara berbasis data dealer.
10. Key cond_lokal = MARKET OVERVIEW Ring 1: rangkuman LENGKAP seluruh temuan Deep Research pada bagian INTEL LOKAL RING 1 (panen/komoditas, pencairan dana, event, aktivitas ekonomi, risiko, waktu terbaik; sebut kecamatan, periode, sumber), BOLEH PANJANG 80-150 kata dan boleh beberapa paragraf dipisah baris baru, akhiri '(verifikasi lapangan)'. Abaikan bagian FYP di sini. Jika intel kosong tulis intel belum ada dan sarankan survei ringan. Key plan_lokal = target + cara memanfaatkan peluang itu (kecamatan, waktu, sasaran DB/HOT, siapa yang turun) maks 80 kata.
11. KONTEN & LIVE: cond_konten (maks 160 kata, boleh beberapa baris) = rangkuman LENGKAP bagian intel 'Profil pembeli', 'Model populer', 'Format viral', 'FYP medsos', dan 'Keyword & tagar' (segmen, tipe Yamaha paling diminati + alasannya, sensitivitas DP/cicilan, pertanyaan sering, format/audio/tagar viral, kata pencarian). plan_konten (maks 230 kata, boleh beberapa baris) = rencana konten & live yang menyatu dengan data penjualan: 3 hook 3 detik terbaik dari 'Hook lokal', kalender 7 hari ringkas (Hari 1-7: visual | audio | CTA) dari intel, keyword & tagar yang dipakai, jadwal live (12.00-13.30 atau 19.30-21.30; TikTok/IG interaksi cepat & santai, Facebook rincian kredit/berkas/lokasi), hook layar 'Tanya Simulasi Kredit Area [kecamatan] Langsung Dijawab', siapa yang syuting/live, dan target DB/HOT dari konten (kaitkan dengan DB/HOT/STU% Media Sosial pada data). Gunakan HANYA fakta pada intel; DILARANG mengarang audio/tren/harga/hashtag/lokasi. Bagian yang TIDAK DITEMUKAN tulis 'belum ada data' dan sarankan riset (TikTok Creative Center, autocomplete, grup Facebook lokal). Jika intel kosong, nyatakan belum ada intel.

Format JSON:
{{
  "cond_dealer": "Maks 35 kata: diagnosa tajam akar masalah STU Dealer vs Ideal/LM & bottleneck konversi DB->HOT (ideal 30%) atau HOT->STU (ideal 10%).",
  "plan_dealer": "Maks 40 kata, target + cara menyatu: target rasional tambahan STU (sesuai konteks), STU/hari, & DB/MP/hari",
  "cond_type": "Maks 35 kata: bedah segmen type terburuk (AT PREMIUM/CLASSY/LPM), penyebab anjloknya dilihat dari DB Q, ACC%, atau STU%.",
  "plan_type": "Maks 40 kata, target + cara menyatu: target rasional tambahan STU, SPK, & DB harian fokus segmen terburuk",
  "cond_leasing": "Maks 35 kata: bedah gap SPK vs Faktur Kredit (BAF/ADIRA/SOF), bahaya SPK Terbuka, & alasan Reject tertinggi.",
  "plan_leasing": "Maks 40 kata, target + cara menyatu: target eksekusi SPK Terbuka 1x24 jam, alokasi aplikasi ke leasing terkuat, & solusi mengatasi alasan Reject utama.",
  "cond_koor": "Maks 35 kata: diagnosa kelemahan utama Koordinator terburuk (apakah kurang DB lapangan, rendah DB Q <30%, atau macet di ACC%/STU%).",
  "plan_koor": "Maks 40 kata, target + cara menyatu: target rasional tambahan STU, SPK, & DB/MP/hari tim koordinator tersebut",
  "cond_counter": "Maks 35 kata: diagnosa kelemahan Counter terburuk dari sisi konversi walk-in/leads digital (DB Q vs 30%, STU% vs 10%, ACC% vs 50%).",
  "plan_counter": "Maks 40 kata, target + cara menyatu: target rasional tambahan STU, follow-up SPK terbuka, & input DB harian counter",
  "cond_mp": "Maks 35 kata: diagnosa pola masalah Salesman lapangan di zona kritis (target besar tapi STU/DB Q/ACC% rendah).",
  "plan_mp": "Maks 40 kata, target + cara menyatu: kuota rasional +1 s.d +2 STU, SPK, & 4-5 DB/hari per salesman kritis",
  "cond_md": "Maks 35 kata: analisa aktifitas MD KHUSUS prospect type Event; sebutkan sub prospect Event yang TERLEMAH (DB, HOT/DB Q, STU/STU%) dan penyebabnya.",
  "plan_md": "Maks 40 kata, target + cara menyatu: target rasional STU & follow-up HOT untuk sub Event terlemah",
  "cond_sosmed": "Maks 35 kata: analisa prospect dari Media Sosial (DB, HOT/DB Q, STU/STU%) vs standar 30% dan 10%.",
  "plan_sosmed": "Maks 40 kata: target rasional STU + cara (waktu respon, pindah ke WhatsApp, test ride) dalam satu narasi.",
  "cond_lokal": "Market Overview 80-150 kata: rangkuman lengkap temuan Deep Research Ring 1 HANYA dari INTEL LOKAL RING 1 (panen/pencairan/event/risiko, kecamatan, periode). Jika kosong, nyatakan belum ada intel.",
  "plan_lokal": "Maks 80 kata, target + cara menyatu: aksi pemanfaatan peluang lokal (kecamatan sasaran, waktu, target DB/HOT)",
  "cond_konten": "Maks 160 kata: rangkuman profil pembeli, model populer, format viral, FYP audio, keyword & tagar Ring 1 dari INTEL LOKAL RING 1.",
  "plan_konten": "Maks 230 kata: 3 hook lokal terbaik, kalender konten 7 hari ringkas, keyword & tagar, jadwal & gaya live, siapa yang eksekusi, target DB/HOT."
}}"""
    auth_variants = _gem_auth_variants(clean_key)
    candidate_models = _gem_models(clean_key)
    last_err = None
    for api_ver, model_name in candidate_models:
        for hdrs, q_str in auth_variants:
            url = f"https://generativelanguage.googleapis.com/{api_ver}/models/{model_name}:generateContent{q_str}"
            gen_cfg = {"temperature": 0.45, "responseMimeType": "application/json"} if api_ver == 'v1beta' else {"temperature": 0.45}
            try:
                req = urllib.request.Request(url, data=json.dumps({"contents": [{"parts": [{"text": prompt}]}], "generationConfig": gen_cfg}).encode('utf-8'), headers=hdrs)
                with urllib.request.urlopen(req, timeout=60) as resp:
                    txt = json.loads(resp.read().decode('utf-8'))['candidates'][0]['content']['parts'][0]['text'].strip()
                    if txt.startswith("```"): txt = txt.strip("`").replace("json", "", 1).strip()
                    s_i, e_i = txt.find('{'), txt.rfind('}')
                    if s_i != -1 and e_i != -1: txt = txt[s_i:e_i+1]
                    return {k: limit_words(v, MAX_PLAN_WORDS if str(k).startswith('plan_') else MAX_NARRATIVE_WORDS) for k, v in json.loads(txt).items()}
            except urllib.error.HTTPError as he:
                err_body = ""
                try: err_body = he.read().decode('utf-8')
                except Exception: pass
                last_err = f"HTTP {he.code} ({api_ver}/{model_name}): {err_body[:160] or he.reason}"
                continue
            except Exception as e:
                last_err = f"{model_name}: {str(e)}"
                continue
    raise RuntimeError(last_err or "Gagal menghubungi Gemini API.")

KPI_URL_COL = 'URL GOOGLE'   # hanya tabel Dealer: link Google Maps dealer (teks, bisa diisi lewat Excel)
GREV_TARGET_ADD = 40   # target TAMBAHAN review Google per bulan (tetap, semua dealer yang memakai Google Review)
GREV_START_COL, GREV_TOTAL_COL = 'START G REV', 'TOTAL G REV'   # START = jumlah review di awal bulan (isi manual) · TOTAL = jumlah review hasil tarikan terakhir (tersimpan di kunci 'R. G REV')

def apify_token():   # SATU token Apify untuk semua fitur (Trend TikTok & Google Review): input di aplikasi › st.secrets['APIFY_TOKEN'] › environment APIFY_TOKEN (JANGAN ditulis di kode)
    if st.session_state.get('apify_token_input'): return str(st.session_state['apify_token_input']).strip()
    cfg_ = str(load_json(APIFY_CONFIG_FILE).get('apify_token', '') or '').strip()
    if cfg_: return cfg_
    try:
        for k_sec in ['APIFY_TOKEN', 'APIFY_API_TOKEN', 'apify_token']:
            v_ = st.secrets.get(k_sec, None)
            if v_ and str(v_).strip(): return str(v_).strip()
    except Exception: pass
    return str(os.environ.get('APIFY_TOKEN') or '').strip()

def apify_token_settings(kp_):
    """Kotak isian token Apify (dipakai di Digital Content & Upload File; token yang sama untuk semua actor Apify)."""
    tok_ = apify_token()
    with st.expander('⚙️ Token Apify (dipakai bersama: Trend TikTok & Google Review)' + ('' if tok_ else ' — belum diisi'), expanded=not tok_):
        v_ = st.text_input('Apify API Token', type='password', key=f'apify_token_field_{kp_}', placeholder='apify_api_...', help='Apify Console › Settings › Integrations. Bisa juga lewat secrets APIFY_TOKEN.')
        if st.button('💾 Simpan Token', key=f'btn_save_apify_{kp_}') and v_.strip():
            save_json({'apify_token': v_.strip()}, APIFY_CONFIG_FILE); st.session_state['apify_token_input'] = v_.strip(); st.rerun()

def apify_google_reviews(url_g, token_g, timeout_s=170):
    """Jumlah review Google (angka yang tampil di Google Maps SAAT INI) + rating untuk 1 URL dealer, lewat actor Apify Google Maps Scraper (compass/crawler-google-places)."""
    try: actor_ = str(st.secrets.get('APIFY_ACTOR', '') or '').strip() or 'compass~crawler-google-places'
    except Exception: actor_ = 'compass~crawler-google-places'
    body_ = {'startUrls': [{'url': url_g}], 'maxCrawledPlacesPerSearch': 1, 'maxReviews': 0, 'maxImages': 0, 'language': 'id'}
    ep_ = f'https://api.apify.com/v2/acts/{actor_}/run-sync-get-dataset-items?token={urllib.parse.quote(token_g)}&timeout={int(timeout_s)}'
    req_ = urllib.request.Request(ep_, data=json.dumps(body_).encode('utf-8'), headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req_, timeout=timeout_s + 30, context=_apify_ssl_ctx()) as r_: items_ = json.loads(r_.read().decode('utf-8') or '[]')
    except urllib.error.HTTPError as he_: raise ValueError(f'Apify HTTP {he_.code} (cek token / saldo / URL)')
    if not isinstance(items_, list) or not items_ or not isinstance(items_[0], dict): raise ValueError('Apify tidak mengembalikan data tempat (cek URL Google Maps)')
    it_ = items_[0]
    if it_.get('reviewsCount') is None: raise ValueError('data Apify tidak memuat jumlah review')
    return safe_int(it_.get('reviewsCount')), safe_float(it_.get('totalScore')), str(it_.get('title') or '')

# ---- Riwayat harian Google Review: {NAMA DEALER: {'YYYY-MM-DD' (WIB): jumlah review}} — disimpan di folder saved_raw_files agar ikut tersinkron ke cloud (GitHub) ----
GREV_HIST_FILE = os.path.join(UPLOAD_DIR, 'google_review_history.json')

def grev_hist_record(vals, day=None, only_missing=False):
    """vals: {nama dealer: jumlah review}. Catat ke riwayat harian pada tanggal `day` (default hari ini WIB). Return True bila ada perubahan."""
    if day is None and _closing_day(): return False   # tgl 1: tidak mencatat riwayat baru (data closing bulan lalu)
    day = day or _wib_now().strftime('%Y-%m-%d'); h_ = load_json(GREV_HIST_FILE); ch_ = False
    for d_, v_ in (vals or {}).items():
        if v_ is None or safe_int(v_) <= 0: continue
        k_ = str(d_).strip().upper(); e_ = dict(h_.get(k_, {}) or {})
        if only_missing and day in e_: continue
        if e_.get(day) != safe_int(v_): e_[day] = safe_int(v_); ch_ = True
        if len(e_) > 120: e_ = dict(sorted(e_.items())[-120:])   # simpan ±4 bulan terakhir
        h_[k_] = e_
    if ch_:
        try: os.makedirs(UPLOAD_DIR, exist_ok=True)
        except Exception: pass
        save_json(h_, GREV_HIST_FILE)
    return ch_

def _grev_dm(d_):
    try: return datetime.datetime.strptime(d_, '%Y-%m-%d').strftime('%d/%m')
    except Exception: return str(d_ or '-')


_ID_BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']

GREV_JUMP_MAX = 50   # PATCH: tambahan review > 50 per dealer per tarikan dianggap lonjakan tidak wajar (listing digabung / URL berubah) → tidak ikut dijumlah di grafik harian & rata-rata

def grev_daily_month(names, year=None, month=None, hist=None, upto=None):
    """Review Google PER TANGGAL (1 s.d akhir bulan) per dealer = review pada tanggal itu − review pada tarikan sebelumnya.
    Return (ndays, year, month, {nama: [None | (selisih, jarak_hari, review_hari_itu, tgl_pembanding) per tanggal]}). None = tidak ada tarikan / belum terjadi.
    Jarak > 1 hari = tidak ada tarikan di antaranya → selisih adalah akumulasi beberapa hari (ditandai *). Jarak > 7 hari tidak dihitung."""
    import calendar as _cal
    h_ = hist if hist is not None else load_json(GREV_HIST_FILE); now_ = _wib_now()
    year, month = year or now_.year, month or now_.month
    nd_ = _cal.monthrange(year, month)[1]; today_ = upto or now_.strftime('%Y-%m-%d'); out = {}   # upto = tanggal akhir periode pilihan sidebar (YYYY-MM-DD); kosong = hari ini
    for n_ in names or []:
        k_ = str(n_).strip().upper(); e_ = h_.get(k_)
        if not e_:
            try: e_ = next((v_ for kk_, v_ in h_.items() if _nrm_dlr(kk_) == _nrm_dlr(k_)), None)
            except Exception: e_ = None
        e_ = e_ or {}; ds_all = sorted(e_); col_ = []
        for d_ in range(1, nd_ + 1):
            ds_ = f'{year:04d}-{month:02d}-{d_:02d}'
            if ds_ > today_ or ds_ not in e_: col_.append(None); continue
            pv_ = [x_ for x_ in ds_all if x_ < ds_]
            if not pv_: col_.append(None); continue
            p_ = pv_[-1]; gap_ = (datetime.datetime.strptime(ds_, '%Y-%m-%d') - datetime.datetime.strptime(p_, '%Y-%m-%d')).days
            if gap_ > 7: col_.append(None); continue
            _df_ = safe_int(e_[ds_]) - safe_int(e_[p_])
            col_.append((_df_, gap_, safe_int(e_[ds_]), p_, abs(_df_) > GREV_JUMP_MAX * max(gap_, 1)))   # elemen ke-5 = lonjakan tidak wajar
        out[n_] = col_
    return nd_, year, month, out

_GV_CSS = """.gv-card{display:flex;flex-direction:column;flex:1 1 auto;box-sizing:border-box}
.gv{position:relative;padding:14px 0 0 26px;flex:1 1 auto;display:flex;flex-direction:column;min-height:calc(var(--gvp,230px) + 34px)}
.gv-g{position:absolute;left:26px;right:0;top:14px;bottom:20px;pointer-events:none}
.gv-gl{position:absolute;left:0;right:0;border-top:1px dashed #D5DEF7}
.gv-gl.z{border-top:1.5px solid #AFC0EE}
.gv-gl span{position:absolute;left:-26px;top:-8px;width:22px;text-align:right;font-size:10.5px;font-weight:700;color:#64748B}
.gv-cs{position:relative;display:flex;gap:3px;z-index:1;flex:1 1 auto}
.gv-c{flex:1 1 0;min-width:0;display:flex;flex-direction:column;align-items:stretch}
.gv-c:hover .gv-pl{background:rgba(37,99,235,.07);border-radius:6px 6px 0 0}
.gv-pl{position:relative;flex:1 1 var(--gvp,230px);min-height:var(--gvp,230px)}
.gv-b{position:absolute;bottom:0;left:0;right:0;margin:0 auto;width:72%;max-width:22px;border-radius:5px 5px 0 0;background:linear-gradient(180deg,#60A5FA 0%,#2563EB 100%);box-shadow:0 2px 6px rgba(37,99,235,.28);transform-origin:bottom;animation:gvup .6s ease-out both}
.gv-b.g{background:linear-gradient(180deg,#4ADE80 0%,#16A34A 100%);box-shadow:0 2px 6px rgba(22,163,74,.28)}
.gv-b.t{background:linear-gradient(180deg,#FDBA74 0%,#F97316 100%);box-shadow:0 2px 6px rgba(249,115,22,.35)}
.gv-b.a{background:repeating-linear-gradient(135deg,#93C5FD 0 4px,#DBEAFE 4px 8px);box-shadow:none}
.gv-b.z{height:3px!important;background:#CBD5E1;box-shadow:none;border-radius:2px;animation:none}
.gv-b.n{height:3px!important;background:#F87171;box-shadow:none;border-radius:2px;animation:none}
.gv-v{position:absolute;left:-2px;right:-2px;text-align:center;font-size:10.5px;font-weight:800;color:#1E3A8A;line-height:1;white-space:nowrap}
.gv-d{flex:0 0 20px;height:20px;line-height:20px;text-align:center;font-size:10.5px;font-weight:700;color:#475569}
.gv-d.s{color:#DC2626}.gv-d.t{color:#F97316;font-weight:900}
.gv-av{position:absolute;left:26px;right:0;border-top:2px dashed #DC2626;z-index:2;pointer-events:none}
.gv-av span{position:absolute;right:0;top:-17px;background:#FFFFFF;color:#DC2626;font-size:10.5px;font-weight:800;padding:0 5px;border-radius:5px;border:1px solid #FCA5A5}
.gv-tg{position:absolute;left:26px;right:0;border-top:2px dashed #7C3AED;z-index:2;pointer-events:none}
.gv-tg span{position:absolute;left:0;top:-17px;background:#FFFFFF;color:#7C3AED;font-size:10.5px;font-weight:800;padding:0 5px;border-radius:5px;border:1px solid #C4B5FD}
.gv-lg{display:flex;flex-wrap:wrap;gap:4px 12px;margin:8px 0 0 26px;font-size:11px;font-weight:600;color:#475569}
.gv-lg i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:4px;vertical-align:-1px}
@keyframes gvup{from{transform:scaleY(0)}to{transform:scaleY(1)}}
"""

def _bsg_daily_bars(title, yr_, mo_, nd_, days_, note_, today_, none_tip, bar_cls='', leg_main='Review harian', leg_grad='linear-gradient(180deg,#60A5FA,#2563EB)', plus=True, leg_today='Hari ini', leg_acc=True, basis=230, target_=None, target_lbl='target'):
    """Renderer grafik batang harian (tgl 1..akhir bulan) — dipakai Google Review & MYDR. days_ = per tanggal: None | (nilai, akumulasi?, tip_html).
    Lebar mengikuti kolom induk (flex), tinggi tetap. Return (inner, css, tinggi)."""
    vals_ = [d_[0] for d_ in days_ if d_ is not None]; has_ = bool(vals_)
    mx_ = max([v_ for v_ in vals_ if v_ > 0] or [0]); mxe_ = int(-(-max(mx_, (target_ or 0), 1) // 1))   # skala memuat target harian bila ada
    stp_ = next((x_ for x_ in (1, 2, 5, 10, 20, 25, 50, 100, 200, 500, 1000) if -(-mxe_ // x_) <= 5), 1000)
    top_ = stp_ * (-(-mxe_ // stp_))
    grid_ = ''.join(f'<div class="gv-gl{" z" if k_ == 0 else ""}" style="bottom:{k_ * stp_ / top_ * 100.0:.2f}%"><span>{k_ * stp_}</span></div>' for k_ in range(0, top_ // stp_ + 1))
    cols_ = []
    for i_ in range(nd_):
        dn_ = i_ + 1; wd_ = datetime.date(yr_, mo_, dn_).weekday(); is_today_ = (yr_, mo_, dn_) == tuple(today_)
        cls_d_ = ' t' if is_today_ else (' s' if wd_ == 6 else '')
        d_ = days_[i_]
        if d_ is None:
            tip_ = f'<b>Tgl {dn_} {_ID_BULAN[mo_ - 1]}</b><br>{none_tip}'
            cols_.append(f'<div class="gv-c" data-tip="{_esc(tip_)}"><div class="gv-pl"></div><div class="gv-d{cls_d_}">{dn_}</div></div>'); continue
        tot_, acc_, tip_ = d_
        cls_b_ = 'n' if tot_ < 0 else ('z' if tot_ == 0 else ('t' if is_today_ else ('a' if acc_ else bar_cls)))
        pct_ = max(0.0, tot_) / top_ * 100.0
        lab_ = '' if tot_ == 0 else (f'<div class="gv-v" style="bottom:calc({pct_:.2f}% + 3px)' + (';color:#DC2626' if tot_ < 0 else '') + f'">{tot_:,}' + ('*' if acc_ else '') + '</div>')
        cols_.append(f'<div class="gv-c" data-tip="{_esc(tip_)}"><div class="gv-pl"><div class="gv-b {cls_b_}" style="height:{pct_:.2f}%;animation-delay:{min(i_, 31) * 14}ms"></div>{lab_}</div><div class="gv-d{cls_d_}">{dn_}</div></div>')
    n_days_ = len(vals_); grand_ = sum(vals_); avg_ = (grand_ / n_days_) if n_days_ else 0.0
    av_ = f'<div class="gv-av" style="bottom:calc(20px + (100% - 34px) * {min(max(avg_, 0.0), top_) / top_:.4f})"><span>rata-rata {avg_:.1f}</span></div>' if (has_ and avg_ > 0) else ''
    tg_ln_ = f'<div class="gv-tg" style="bottom:calc(20px + (100% - 34px) * {min(max(float(target_), 0.0), top_) / top_:.4f})"><span>{_esc(target_lbl)} {float(target_):.1f}</span></div>' if (target_ and target_ > 0) else ''
    tot_txt_ = (f'{grand_:+,}' if plus else f'{grand_:,}') if has_ else 'n/a'
    tot_col_ = BSG_GRN if grand_ > 0 else ('#64748B' if (not has_ or grand_ == 0) else BSG_RED)
    leg_ = (f'<div class="gv-lg"><span><i style="background:{leg_grad}"></i>{leg_main}</span><span><i style="background:linear-gradient(180deg,#FDBA74,#F97316)"></i>{leg_today}</span>'
            + ('<span><i style="background:repeating-linear-gradient(135deg,#93C5FD 0 3px,#DBEAFE 3px 6px)"></i>Akumulasi (*)</span>' if leg_acc else '')
            + ('<span><i style="display:inline-block;width:14px;height:0;border-top:2px dashed #7C3AED;background:none;border-radius:0;vertical-align:middle"></i>Target/hari</span>' if tg_ln_ else '')
            + '<span style="color:#DC2626">Tanggal merah = Minggu</span></div>')
    inner = (f'<div class="card gv-card"><div class="ttl-r"><div class="ttl">{_esc(title)}</div><div class="ttl-tot" style="color:{tot_col_}">{tot_txt_}</div></div>'
             f'<div class="rk-note">{_esc(note_)}</div><div class="gv" style="--gvp:{int(basis)}px"><div class="gv-g">{grid_}</div><div class="gv-cs">{"".join(cols_)}</div>{av_}{tg_ln_}</div>{leg_}</div>')
    return inner, _RANK_CSS + _GV_CSS, 56 + 34 + 14 + int(basis) + 20 + 34 + 16 + 12 + (16 if tg_ln_ else 0)

def bsg_chart_grev_bars(names):
    """Grafik batang 'Daily Google Review': tambahan review per tanggal (jumlah semua dealer pada panel). Sumber: riwayat tarikan Google Review."""
    try: _sy_, _sm_, _sd_ = int(current_year), int(current_month), int(tanggal_akhir)   # periode analisa yang dipilih di sidebar
    except Exception: _sy_ = _sm_ = _sd_ = None
    _upto_ = f'{_sy_:04d}-{_sm_:02d}-{_sd_:02d}' if _sy_ else None
    nd_, yr_, mo_, data_ = grev_daily_month(names, _sy_, _sm_, upto=_upto_)
    names = [n_ for n_ in (names or []) if n_ in data_]
    if not names: return None
    now_ = _wib_now(); days_ = []
    for i_ in range(nd_):
        parts_ = {n_: data_[n_][i_] for n_ in names if data_[n_][i_] is not None}
        if not parts_: days_.append(None); continue
        tot_ = sum(v_[0] for v_ in parts_.values() if not v_[4]); acc_ = any(v_[1] > 1 for v_ in parts_.values())
        _out_ = {n_: v_ for n_, v_ in parts_.items() if v_[4]}
        tip_ = f'<b>Tgl {i_ + 1} {_ID_BULAN[mo_ - 1]}</b><br>Tambahan review <b>{tot_:+,}</b>' + ('<br>' + '<br>'.join(f'{_esc(n_)}: <b>{v_[0]:+,}</b> (review {v_[2]:,})' + (' ⚠️ lonjakan, tidak dijumlah' if v_[4] else '') for n_, v_ in parts_.items()) if len(parts_) > 1 else f'<br>Review per tanggal itu: {list(parts_.values())[0][2]:,}')
        if _out_ and len(parts_) <= 1: tip_ += f'<br>⚠️ lonjakan {list(_out_.values())[0][0]:+,} dianggap tidak wajar, tidak dijumlah'
        if acc_: tip_ += '<br><i>* akumulasi beberapa hari — tidak ada tarikan di antaranya</i>'
        days_.append((tot_, acc_, tip_))
    n_ = sum(1 for d_ in days_ if d_ is not None)
    note_ = (f'{_ID_BULAN[mo_ - 1]} {yr_} · tambahan review per tanggal ({n_} hari tercatat)' if n_ else 'Riwayat harian belum ada — tarik Google Review (menu Upload File) setiap hari agar grafik terisi.')
    _mk_ = (yr_, mo_, _sd_) if _sy_ else (now_.year, now_.month, now_.day)   # penanda oranye = tanggal akhir periode pilihan
    return _bsg_daily_bars('Daily Google Review', yr_, mo_, nd_, days_, note_, _mk_, 'Belum ada tarikan Google Review', leg_today=('Hari ini' if _mk_ == (now_.year, now_.month, now_.day) else 'Tgl akhir periode'))

def bsg_chart_mydr_bars(rt_c):
    """Grafik batang 'Y On Daily Rating': jumlah rating yang BERHASIL diinput dealer per tanggal (kolom 'Tgl Input Rating' pada file Rating),
    bukan tanggal terbit faktur. rt_c = baris file Rating pada scope panel (dealer / koordinator / salesman terpilih)."""
    if rt_c is None: return None
    import calendar as _cal
    yr_, mo_, last_ = int(current_year), int(current_month), int(tanggal_akhir); nd_ = _cal.monthrange(yr_, mo_)[1]
    ok_col_ = (not rt_c.empty) and ('Tgl_Input_Rating' in rt_c.columns)
    cnt_, per_ = {}, {}
    if ok_col_:
        dt_ = pd.to_datetime(rt_c['Tgl_Input_Rating'], errors='coerce')
        m_ = (dt_.dt.year == yr_) & (dt_.dt.month == mo_)
        d0_ = pd.DataFrame({'d': dt_[m_].dt.day, 'dl': (rt_c.loc[m_, 'Nama_Dealer_Clean'].astype(str) if 'Nama_Dealer_Clean' in rt_c.columns else '-')})
        cnt_ = d0_.groupby('d').size().to_dict()
        for (d_, dl_), n_ in d0_.groupby(['d', 'dl']).size().items(): per_.setdefault(int(d_), {})[dl_] = int(n_)
    elif not rt_c.empty:
        return _bsg_daily_bars('Y On Daily Rating', yr_, mo_, nd_, [None] * nd_, 'Kolom "Tgl Input Rating" tidak ditemukan di file Rating.', (yr_, mo_, last_), 'Kolom Tgl Input Rating tidak ada', bar_cls='g', leg_main='Rating diinput', leg_grad='linear-gradient(180deg,#4ADE80,#16A34A)', plus=False, leg_today='Tgl akhir periode', leg_acc=False, basis=150)
    days_ = []
    for i_ in range(nd_):
        dn_ = i_ + 1
        if dn_ > last_: days_.append(None); continue
        n_ = int(cnt_.get(dn_, 0)); pr_ = per_.get(dn_, {})
        tip_ = f'<b>Tgl {dn_} {_ID_BULAN[mo_ - 1]}</b><br>Rating diinput <b>{n_:,}</b>' + (('<br>' + '<br>'.join(f'{_esc(k_)}: <b>{v_:,}</b>' for k_, v_ in sorted(pr_.items(), key=lambda x_: -x_[1])[:8])) if len(pr_) > 1 else '')
        days_.append((n_, False, tip_))
    tot_ = sum(cnt_.get(d_, 0) for d_ in range(1, last_ + 1))
    note_ = f'{_ID_BULAN[mo_ - 1]} {yr_} · rating diinput dealer per Tgl Input Rating · total {tot_:,}'
    return _bsg_daily_bars('Y On Daily Rating', yr_, mo_, nd_, days_, note_, (yr_, mo_, last_), 'Belum ada data pada tanggal ini', bar_cls='g', leg_main='Rating diinput', leg_grad='linear-gradient(180deg,#4ADE80,#16A34A)', plus=False, leg_today='Tgl akhir periode', leg_acc=False, basis=150)

def apify_pull_grev():
    """Tarik jumlah review Google tiap dealer yang kolom URL GOOGLE-nya terisi (MASTER TARGET › KPI Dealer) → simpan ke R. G REV, G RATING & G REV UPDATE (+ riwayat harian)."""
    if _closing_day(): return   # tgl 1: tidak ada tarikan baru
    _all_a = load_json(KPI_SAVED_FILE); _sd_a = _all_a.get('dealer', {}) or {}
    _urls = {str(n_): str((v_ or {}).get(KPI_URL_COL, '') or '').strip() for n_, v_ in _sd_a.items() if str((v_ or {}).get(KPI_URL_COL, '') or '').strip().lower().startswith('http')}
    for _dn0, _e0 in _sd_a.items():   # riwayat awal: angka tarikan sebelumnya dicatat pada tanggal tarikannya (bila belum tercatat) → angka harian langsung muncul di tarikan pertama
        try: grev_hist_record({_dn0: (_e0 or {}).get('R. G REV')}, datetime.datetime.strptime(str((_e0 or {}).get('G REV UPDATE', '')), '%d/%m/%Y %H:%M').strftime('%Y-%m-%d'), only_missing=True)
        except Exception: pass
    _tok = apify_token(); _okn, _errs, _new = 0, [], {}
    _pb = st.progress(0.0, text='Menarik data Google Maps…')
    _h_before = load_json(GREV_HIST_FILE)   # riwayat SEBELUM tarikan ini (untuk deteksi data basi)
    try:
        for _i, (_dn, _un) in enumerate(_urls.items()):
            _pb.progress(_i / len(_urls), text=f'{_dn} ({_i + 1}/{len(_urls)})')
            try:
                _rc, _sc, _ttl = apify_google_reviews(_un, _tok)
                _e_a = _sd_a.get(_dn, {}) or {}
                _e_a['R. G REV'] = int(_rc); _e_a['G RATING'] = round(float(_sc), 2); _e_a['G REV UPDATE'] = _wib_now().strftime('%d/%m/%Y %H:%M')   # jam WIB (server online memakai UTC)
                _sd_a[_dn] = _e_a; _okn += 1; _new[_dn] = int(_rc)
            except Exception as _ex: _errs.append(f'{_dn}: {str(_ex)[:90]}')
    finally:   # PATCH: hasil dealer yang SUDAH berhasil ditarik tetap disimpan walau proses terputus (rerun / tab ditutup / timeout) — Apify sudah menagih biayanya
        try: _pb.progress(1.0, text='Selesai')
        except Exception: pass
        if _new:
            _all_a['dealer'] = _sd_a; save_json(_all_a, KPI_SAVED_FILE)
            grev_hist_record(_new)
            try: gcs_sync_up()   # riwayat harian ikut tersimpan ke cloud
            except Exception: pass
    _msgs = []
    if _errs: _msgs.append('⚠️ ' + str(len(_errs)) + ' dealer gagal: ' + ' | '.join(_errs))
    if _new and len(_new) < len(_urls): _msgs.append(f'⚠️ Hanya {len(_new)} dari {len(_urls)} dealer yang tersimpan — tarik ulang untuk melengkapi.')
    try:   # PATCH: SEMUA dealer persis sama dengan tarikan sebelumnya → kemungkinan data Apify basi / tidak berubah
        _today_s = _wib_now().strftime('%Y-%m-%d'); _same, _cmp = 0, 0
        for _dn, _v in _new.items():
            _hh = _h_before.get(str(_dn).strip().upper(), {}) or {}; _pd = [d_ for d_ in sorted(_hh) if d_ < _today_s]
            if _pd: _cmp += 1; _same += int(safe_int(_hh[_pd[-1]]) == int(_v))
        if _cmp >= 5 and _same == _cmp: _msgs.append(f'⚠️ Semua {_cmp} dealer sama persis dengan tarikan sebelumnya — kemungkinan data Apify basi / belum berubah. Cek run di Apify Console.')
    except Exception: pass
    st.session_state['apify_grev_msg'] = ' '.join(_msgs)   # sukses penuh → cukup baris 'SELESAI UPDATE …'


DEALER_TAB = '🧑‍💼 DASHBOARD DEALER'
CEK_TAB = '🔎 CEK DATA'
TARGET_LAIN_FILE = _ABS('jember_targets_saved.json')
def dealer_sip_ok(n_x):
    u_x = str(n_x).strip().upper(); return u_x.startswith('SIP') or u_x.startswith('SENTRAL YAMAHA')
KPI_TAB, UPLOAD_TAB, MASTER_TAB = '📊 DASHBOARD KPI', '📁 UPLOAD FILE', '🎯 MASTER TARGET'
UPLOAD_MD_TAB = '🗃️ UPLOAD BY MD'   # khusus kode akses (BAMBURUNCING): Faktur, Nota, SPK, Stok, Master Employee + Generate RSSM
STOCK_TAB = '📦 STOCK CONDITION'   # menu baru tepat di bawah DASHBOARD DEALER (akses umum): cari stok unit per Series › Type › Warna
MD_TAB, MD_SUB_JUAL, MD_SUB_TYPE = '🏢 DASHBOARD MD', '💰 PENJUALAN', '📊 PENJUALAN BY TYPE'   # menu baru: DASHBOARD MD › sub menu Penjualan
MD_TARGET_FILE = _ABS('md_targets_saved.json')   # T. MD input manual per dealer: {NAMA DEALER (normal): target}
# ---- Hak akses menu: kode kosong = Dashboard Dealer · Dashboard KPI · Cek Data · Upload File | kode benar (BAMBURUNCING) = + Upload by MD + Dashboard MD + Master Target + Analisa ----
def _resolve_kode_spv():   # satu-satunya kode akses (SPV / admin); bisa diganti lewat st.secrets['KODE_AKSES_SPV'] atau environment BSG_KODE_AKSES_SPV
    try: v_ = st.secrets.get('KODE_AKSES_SPV', None)
    except Exception: v_ = None
    return str(v_ or os.environ.get('BSG_KODE_AKSES_SPV') or 'BAMBURUNCING').strip()
_kode_now = (st.session_state.get('kode_akses_input') or '').strip()   # nilai kolom Kode Akses dari run sebelumnya (kolomnya sendiri ada di bawah)
IS_ADMIN = bool(_kode_now) and hmac.compare_digest(_kode_now.encode('utf-8'), _resolve_kode_spv().encode('utf-8'))   # kode benar = semua menu + Analisa
NAV_DASH = [DEALER_TAB, STOCK_TAB, KPI_TAB] + ([MD_TAB] if IS_ADMIN else [])   # DASHBOARD KPI terbuka untuk akses umum · DASHBOARD MD, MASTER TARGET & Analisa hanya dengan kode akses (BAMBURUNCING)
NAV_DATA = [CEK_TAB, UPLOAD_TAB] + ([UPLOAD_MD_TAB, MASTER_TAB] if IS_ADMIN else [])
if st.session_state.get('active_menu_tab') not in NAV_DASH + NAV_DATA:
    st.session_state['active_menu_tab'] = DEALER_TAB   # default saat aplikasi dibuka / menu tidak lagi boleh diakses
render_sidebar_azura_logo()   # logo selalu paling atas
def _nav_go(tab): st.session_state['active_menu_tab'], st.session_state['nav_data_radio'] = tab, None
for _nv in NAV_DASH:   # menu dashboard berbentuk tombol (menu aktif = putih terang)
    st.sidebar.button(_nv, key=f"nav_{'on' if st.session_state['active_menu_tab'] == _nv else 'off'}_{NAV_DASH.index(_nv)}", on_click=_nav_go, args=(_nv,), use_container_width=True)
st.sidebar.markdown('<hr>', unsafe_allow_html=True)
def _nav_data_change():
    if st.session_state.get('nav_data_radio') is not None: st.session_state['active_menu_tab'] = st.session_state['nav_data_radio']
if st.session_state.get('nav_data_radio') not in NAV_DATA + [None]: del st.session_state['nav_data_radio']
st.sidebar.radio('Menu Data:', NAV_DATA, index=NAV_DATA.index(st.session_state['active_menu_tab']) if st.session_state['active_menu_tab'] in NAV_DATA else None, key='nav_data_radio', on_change=_nav_data_change, label_visibility='collapsed')
st.sidebar.markdown('<hr>', unsafe_allow_html=True)
if st.session_state.get('gcs_msg'): st.sidebar.markdown(f'<div class="sb-cloud">{st.session_state["gcs_msg"]}</div>', unsafe_allow_html=True)
if _cloud_ready():
    if st.sidebar.button('🔄 Muat ulang dari cloud', key='btn_gcs_refresh', use_container_width=True): gcs_sync_down(force=True); st.rerun()
elif not ARCHIVE_MODE and st.sidebar.button('🔌 Sambung ulang cloud', key='btn_gcs_reconnect', use_container_width=True, help='Coba lagi setelah Secrets GitHub diperbaiki'):
    _gh_ready_ok.clear(); _gh_neg()['t'] = 0.0; _gcs_bucket.clear(); gcs_sync_down(force=True); st.rerun()
# ---------------------------------------------------------------- KODE AKSES ----
# Kode SPV dapat diganti lewat st.secrets['KODE_AKSES_SPV'] atau environment variable BSG_KODE_AKSES_SPV (default: SPV).
st.sidebar.markdown('<div class="sb-h">🔑 Kode Akses</div>', unsafe_allow_html=True)
st.sidebar.text_input('Kode Akses:', type='password', key='kode_akses_input', label_visibility='collapsed', placeholder='Masukkan kode akses')   # nilainya dibaca di atas (IS_ADMIN) lewat session_state
IS_SPV = IS_ADMIN   # satu kode yang sama: BAMBURUNCING membuka semua menu (termasuk DASHBOARD MD) & Analisa
st.sidebar.markdown('<hr>', unsafe_allow_html=True)
st.sidebar.markdown('<div class="sb-h">🗄️ Arsip Data</div>', unsafe_allow_html=True)
_ac1, _ac2 = st.sidebar.columns(2, gap='small')
_arsip_do_export = _ac1.button('📤 Export', use_container_width=True, key='btn_arsip_export', help='Simpan seluruh data & pengaturan ke 1 file arsip (.zip) agar dashboard bulan ini bisa dibuka lagi kapan saja.')
if _ac2.button('📥 Import', use_container_width=True, key='btn_arsip_import', help='Buka kembali dashboard dari file arsip hasil EXPORT.'): st.session_state['arsip_show_import'] = not st.session_state.get('arsip_show_import', False)
_arsip_slot = st.sidebar.container()
with _arsip_slot:
    if ARCHIVE_MODE:
        st.markdown(f'<div style="font-size:12px;font-weight:700;color:#D68A00;line-height:1.5;">📦 MODE ARSIP aktif<br>{ARCHIVE_META.get("periode", "-")}</div>', unsafe_allow_html=True)
        if st.button('↩️ Kembali ke data terkini', use_container_width=True, key='btn_arsip_back'):
            bsg_arsip_reset(); st.rerun()
    if st.session_state.get('arsip_show_import'):
        _arsip_up = st.file_uploader('Pilih file arsip (.zip) hasil EXPORT', type=['zip'], key='arsip_uploader')
        if _arsip_up is not None and st.session_state.get('arsip_sig') != f'{_arsip_up.name}_{_arsip_up.size}':
            try:
                bsg_arsip_activate(_arsip_up); st.rerun()
            except Exception as _e_arsip: st.error(f'Gagal membuka arsip: {_e_arsip}')
st.sidebar.markdown('<hr>', unsafe_allow_html=True)
if ARCHIVE_MODE:
    st.markdown(f'<div style="margin:0 0 12px 0;padding:10px 14px;border:1px solid #8FA8F0;border-left:5px solid #D68A00;border-radius:8px;background:linear-gradient(90deg,rgba(255,234,0,0.12) 0%,#1E3A8A 100%);font-size:13.5px;line-height:1.6;color:#1E3A8A;">📦 <b>MODE ARSIP</b> — dashboard periode <b>{ARCHIVE_META.get("periode", "-")}</b> · diekspor {ARCHIVE_META.get("exported_at", "-")} · file <code>{st.session_state.get("arsip_name", "")}</code>. Data terkini Anda <b>tidak berubah</b>. Klik <b>↩️ Kembali ke data terkini</b> di sidebar untuk keluar dari mode ini.</div>', unsafe_allow_html=True)
menu_pilihan = st.session_state['active_menu_tab']

def smart_parse_datetime(s):
    if s is None or len(s) == 0 or pd.api.types.is_datetime64_any_dtype(s): return pd.to_datetime(s, errors='coerce')
    s_str = s.dropna().astype(str).str.strip()
    if s_str.empty: return pd.to_datetime(s, errors='coerce')
    return pd.to_datetime(s, errors='coerce', yearfirst=True) if s_str.str.match(r'^\d{4}[-/]\d{1,2}[-/]\d{1,2}').mean() > 0.5 else pd.to_datetime(s, errors='coerce', dayfirst=True)

def make_unique_columns(cols):
    seen, res = {}, []
    for i, c in enumerate(cols):
        cs = str(c).strip()
        if not cs or cs.upper() in ['NAN', 'NONE']: cs = f'UNNAMED_{i}'
        seen[cs] = seen.get(cs, -1) + 1
        res.append(f"{cs}_{seen[cs]}" if seen[cs] > 0 else cs)
    return res

def parse_date_cols(df):
    if df is None or df.empty: return df
    cu = [str(c).strip().upper() for c in df.columns]
    idx = next((i for i, x in enumerate(cu) if x in ['TANGGAL', 'TGL PENGAJUAN', 'TGL NOTA', 'TGL FAKTUR', 'TGL SPK', 'TANGGAL SPK', 'SPK DATE', 'DATE', 'TGL', 'PROSPECT DATE', 'TGL INPUT', 'TGL DATABASE', 'TANGGAL INPUT', 'TGL PROSPEK']), None)
    if idx is None: idx = next((i for i, c in enumerate(cu) if any(k in c for k in ['TGL', 'TANGGAL', 'DATE']) and 'LAHIR' not in c), 4 if df.shape[1] > 4 else None)
    if idx is not None:
        df['Tanggal_Parsed'] = smart_parse_datetime(df.iloc[:, idx])
        df['bulan'], df['hari'], df['tahun'] = df['Tanggal_Parsed'].dt.month, df['Tanggal_Parsed'].dt.day, df['Tanggal_Parsed'].dt.year
    return df

def normalize_leasing_val(val):
    s = clean_str(val)
    if not s or s in ['NAN', 'NONE', '-']: return ''
    if s in ['CASH', 'TUNAI', 'KSM MANDIRI', 'KSMBCA', 'MICROFINANCE INDO MOBILE FINANCE INDONESIA'] or s.startswith('KSM') or any(k in s for k in ['MICRO', 'KSM MANDIRI', 'KSMBCA', 'KSM BCA', 'KSMMDR', 'KSM MDR', 'CASH', 'TUNAI']): return 'CASH'   # KSM (Mandiri/BCA/singkatan KSMMDR) & Microfinance (termasuk MICROIMFI) = bukan kredit leasing → CASH; dicek SEBELUM IMFI/BAF agar MICROIMFI tidak terhitung IMFI
    if s in ['ADIRA', 'ADIRA FINANCE'] or 'ADIRA' in s: return 'ADIRA'
    if s in ['BAF', 'BUSSAN AUTO FINANCE'] or any(k in s for k in ['BAF', 'BUSSAN']): return 'BAF'
    if s in ['SOF', 'SUMMIT OTO FINANCE'] or any(k in s for k in ['SOF', 'SUMMIT', 'OTO MULTIARTHA']): return 'SOF'
    if s in ['IMFI', 'INDOMOBIL FINANCE INDONESIA'] or any(k in s for k in ['IMFI', 'INDOMOBIL']): return 'IMFI'
    return 'OTHERS'

def assign_leasing_faktur(df):
    if df is None or df.empty:
        if df is not None: df['Leasing_Faktur_Clean'] = ''
        return df
    cu = [str(c).strip().upper() for c in df.columns]
    best_c = df.columns[cu.index('LEASING')] if 'LEASING' in cu else (df.columns[20] if df.shape[1] > 20 else None)
    if best_c is None:
        ign = {'NAMA DEALER', 'TANGGAL_PARSED', 'BULAN', 'HARI', 'TAHUN', 'KOOR', 'TYPE_CLEAN', 'LEASING_FAKTUR_CLEAN', 'SALESMAN_CLEAN'}
        best_sc = 0
        for i, cn in enumerate(df.columns):
            if str(cn).strip().upper() in ign: continue
            sc = int(df.iloc[:, i].dropna().astype(str).apply(normalize_leasing_val).isin(['BAF', 'ADIRA', 'SOF', 'IMFI', 'OTHERS', 'CASH']).sum())
            if sc > best_sc: best_sc, best_c = sc, cn
    if best_c is None: best_c = next((df.columns[cu.index(c)] for c in ['LEASING', 'NAMA LEASING', 'FINCOY', 'FINANCE COMPANY', 'NAMA FINCOY', 'KREDITUR', 'PEMBIAYAAN', 'VIA'] if c in cu), None)
    if best_c is None: best_c = next((df.columns[i] for i, c in enumerate(cu) if any(k in c for k in ['LEASING', 'FINCOY', 'FINANCE', 'PEMBIAYAAN', 'KREDIT'])), None)
    s_t = df[best_c].iloc[:, 0] if (best_c is not None and isinstance(df[best_c], pd.DataFrame)) else (df[best_c] if best_c is not None else None)
    df['Leasing_Faktur_Clean'] = _memo_apply(s_t, normalize_leasing_val) if s_t is not None else ''
    return df

@st.cache_data(show_spinner=False, max_entries=3)
def _faktur_base(fpath, mtime):
    """Faktur mentah + tanggal + leasing (tidak bergantung Data Lookup) — dihitung sekali per versi file."""
    d_ = _xl_read(fpath, header=8)
    if 'Tanggal' not in d_.columns and 'Tgl Pengajuan' not in d_.columns: d_ = _xl_read(fpath, header=0)
    return assign_leasing_faktur(parse_date_cols(d_))

@st.cache_data(show_spinner=False, max_entries=3)
def _nota_base(fpath, mtime):
    """Nota mentah + tanggal — dihitung sekali per versi file."""
    d_t = _xl_read(fpath, header=5)
    return parse_date_cols(_xl_read(fpath, header=0) if not any(k in d_t.columns for k in ['Nama Dealer', 'Dealer', 'Tanggal']) else d_t)

@st.cache_data(show_spinner=False, max_entries=2)
def _spk_raw(fpath, mtime):
    if fpath.lower().endswith('.csv'): return pd.read_csv(fpath, header=None)
    with pd.ExcelFile(fpath) as xf_:
        return pd.read_excel(xf_, sheet_name=next((s for s in xf_.sheet_names if s.strip().upper() == 'SPK'), 0), header=None)

def detect_type_col(df, map_d, map_ns):
    if df is None or df.empty: return None
    ign = {'NAMA_DEALER_CLEAN', 'DATA_TYPE_CLEAN', 'TANGGAL_PARSED', 'BULAN', 'HARI', 'TAHUN', 'KOOR', 'KOOR_SPK', 'NAMA_DEALER_SPK', 'LEASING_SPK_CLEAN', 'STATUS_SPK_CLEAN', 'ALASAN_REJECT_CLEAN', 'SALESMAN_CLEAN', 'TYPE_CLEAN', 'DATA TYPE', 'LEASING_FAKTUR_CLEAN'}
    cu = [str(c).strip().upper() for c in df.columns]
    if map_d:
        ku, kns, best_c, best_sc = set(map_d.keys()), set(map_ns.keys()), None, 0
        for i, cn in enumerate(df.columns):
            if cu[i] in ign or 'DATA TYPE' in cu[i]: continue
            s = df.iloc[:, i].dropna().astype(str).drop_duplicates()   # cukup nilai unik (hasil sama, jauh lebih cepat)
            if s.empty: continue
            sc = max(len(set(s.str.split().str.join(' ').str.upper().unique()).intersection(ku)), len(set(s.str.split().str.join('').str.upper().unique()).intersection(kns)))
            if sc > best_sc: best_sc, best_c = sc, cn
        if best_sc > 0: return best_c
    for cand in ['TYPE', 'TIPE', 'NAMA TYPE', 'NAMA TIPE', 'TYPE MOTOR', 'TIPE MOTOR', 'MODEL', 'MODEL NAME', 'PRODUCT NAME', 'UNIT', 'NAMA UNIT', 'DESKRIPSI UNIT', 'DESKRIPSI', 'NAMA BARANG', 'TYPE UNIT', 'TIPE UNIT', 'INTERESTED MODEL', 'PRODUCT', 'MOTOR', 'SERIES']:
        if cand in cu: return df.columns[cu.index(cand)]
    return next((df.columns[i] for i, c in enumerate(cu) if c not in ign and not any(x in c for x in ['DATA TYPE', 'PAYMENT', 'BAYAR', 'TRANSAKSI']) and any(k in c for k in ['TYPE', 'TIPE', 'MODEL', 'PRODUK', 'PRODUCT', 'UNIT', 'MOTOR'])), None)

def assign_type_from_lookup(df, map_d, map_ns, unmapped=None, col_idx=None):
    """Type motor = nilai kolom type di file dicocokkan dengan Data Lookup kolom A (type) -> kolom B (kelompok type).
    col_idx: paksa kolom tertentu (mis. 11 = kolom L file Database). Bila kolom itu tidak ada yang cocok, dipakai deteksi otomatis."""
    if df is None or df.empty:
        if df is not None: df['Type_Clean'] = 'LAIN-LAIN'
        return df
    if not map_d:
        df['Type_Clean'] = 'LAIN-LAIN'
        return df
    map_an = {alnum_str(k_): v_ for k_, v_ in map_d.items() if alnum_str(k_)}
    def _mk_fn(track):
        def map_fn(val):
            k = clean_str(val)
            if not k or k in ['NAN', 'NONE', '', 'NA', '-', 'TOTAL', 'JUMLAH']: return 'LAIN-LAIN'
            if k in map_d: return map_d[k]
            k_ns = nospace_str(val)
            if k_ns in map_ns: return map_ns[k_ns]
            k_an = alnum_str(val)
            if k_an in map_an: return map_an[k_an]
            if track is not None: track.add(k)
            return 'LAIN-LAIN'
        return map_fn
    def _col(c_): return df[c_].iloc[:, 0] if isinstance(df[c_], pd.DataFrame) else df[c_]
    res = None
    if col_idx is not None and df.shape[1] > col_idx:   # kolom yang diminta (Database kolom L) lebih dulu
        tmp_un = set()
        r_ = _memo_apply(_col(df.columns[col_idx]), _mk_fn(tmp_un))
        if (r_ != 'LAIN-LAIN').any():
            res = r_
            if unmapped is not None: unmapped.update(tmp_un)
    if res is None:
        tc = detect_type_col(df, map_d, map_ns)
        res = _memo_apply(_col(tc), _mk_fn(unmapped)) if tc is not None else pd.Series('LAIN-LAIN', index=df.index)
    df['Type_Clean'] = res
    return df

def get_file_mtime(fpath):
    try: return os.path.getmtime(fpath) if fpath and os.path.exists(fpath) else 0.0
    except Exception: return 0.0

# ---- PERFORMA: baca Excel/CSV sekali saja (kunci cache = path + waktu ubah file + argumen) ----
# Mesin baca opsional lebih cepat: set secrets / env  BSG_XL_ENGINE=calamine  (butuh: pip install python-calamine). Default = bawaan pandas (perilaku sama seperti sebelumnya).
_XL_ENGINE = os.environ.get('BSG_XL_ENGINE', '')
try: _XL_ENGINE = str(st.secrets.get('BSG_XL_ENGINE', '') or _XL_ENGINE)
except Exception: pass
def _xl_read(fpath, **kw):
    """Baca TANPA cache (dipakai di dalam fungsi ber-cache lain agar data tidak tersimpan dobel)."""
    if fpath.lower().endswith(('.csv', '.txt')):
        kw.pop('sheet_name', None)
        return pd.read_csv(fpath, **kw)
    if _XL_ENGINE and 'engine' not in kw:
        try: return pd.read_excel(fpath, engine=_XL_ENGINE, **kw)
        except Exception: pass   # mesin cepat gagal → pakai mesin bawaan pandas
    return pd.read_excel(fpath, **kw)
@st.cache_data(show_spinner=False, max_entries=32)
def _xl_cached(fpath, mtime, kw_items): return _xl_read(fpath, **dict(kw_items))
def xl(fpath, **kw):
    """Pengganti pd.read_excel / pd.read_csv yang ter-cache. sheet_name=None → dict semua sheet."""
    return _xl_cached(fpath, get_file_mtime(fpath), tuple(sorted(kw.items())))
xl_any = xl   # CSV atau Excel menurut ekstensi

@st.cache_resource(show_spinner=False, max_entries=4)
def _clean_matrix(fpath, mtime, sheet, _df):
    """Matriks teks bersih (clean_str) seluruh sel satu sheet — dihitung sekali per versi file, hanya-baca."""
    return [[clean_str(v_) for v_ in row_] for row_ in _df.astype(object).values.tolist()]

def _memo_apply(ser, fn):
    """Series.apply(fn) yang hanya menghitung SEKALI per nilai unik (hasil identik, jauh lebih cepat untuk kolom berulang)."""
    cache, na_res = {}, fn(None)
    def _f(v):
        try:
            if v is None or v != v: return na_res
        except Exception: return fn(v)
        k_ = (v.__class__, v)
        try: return cache[k_]
        except KeyError:
            r_ = cache[k_] = fn(v); return r_
        except TypeError: return fn(v)
    return ser.map(_f)

@st.cache_data(show_spinner=False, max_entries=15)   # dibatasi: file Database ditarik/diganti terus → versi lama (kunci path+mtime) tidak boleh menumpuk di memori
def read_single_db_file_cached(fpath, mtime):
    df_raw = pd.read_csv(fpath, header=None) if fpath.lower().endswith('.csv') else pd.read_excel(fpath, header=None)
    df_raw = smart_text_to_columns(df_raw)
    if df_raw is None or df_raw.empty: return pd.DataFrame()
    h_idx = next((r for r in range(min(25, len(df_raw))) if any(m in [clean_str(v) for v in df_raw.iloc[r].values if pd.notna(v)] for m in ['CUSTOMER NAME', 'POINT NAME', 'PROSPECT DATE', 'DATA TYPE', 'KTP NO.', 'POINT CODE'])), 0)
    df = df_raw.iloc[h_idx + 1:].copy()
    df.columns = make_unique_columns([str(c).strip() for c in df_raw.iloc[h_idx].values])
    df = df.dropna(how='all').reset_index(drop=True)
    cu = [c.upper() for c in df.columns]
    s_chk = df.iloc[:, cu.index('CUSTOMER NAME')] if 'CUSTOMER NAME' in cu else df.iloc[:, 0]
    nm_up = s_chk.astype(str).str.strip().str.upper()
    _keep_hdr = ~nm_up.isin(['CUSTOMER NAME', 'NO', 'NO.', 'TOTAL', 'JUMLAH'])   # baris judul/total dibuang
    df = df[_keep_hdr.values].reset_index(drop=True)
    nm_up = nm_up[_keep_hdr.values].reset_index(drop=True)
    df['Nama_Dealer_Clean'] = jb_file_dealer(os.path.splitext(os.path.basename(fpath))[0]) or 'TIDAK DIKETAHUI'
    df['Dealer_File_Asal'] = df['Nama_Dealer_Clean']   # dealer menurut NAMA FILE, disimpan SEBELUM override Point Name (agar tabel cek pemecahan jujur)
    col_k = df.iloc[:, cu.index('POINT NAME')].astype(str).str.strip().str.upper() if 'POINT NAME' in cu else (df.iloc[:, 10].astype(str).str.strip().str.upper() if df.shape[1] > 10 else None)
    if col_k is not None: df.loc[col_k == 'SIP PANJI BESUKI', 'Nama_Dealer_Clean'] = 'SIP BESUKI'
    df['Data_Type_Clean'] = df.iloc[:, cu.index('DATA TYPE')].astype(str).str.strip().str.upper() if 'DATA TYPE' in cu else (df.iloc[:, 5].astype(str).str.strip().str.upper() if df.shape[1] > 5 else '')
    df = parse_date_cols(df)
    _nm_ok = ~nm_up.isin(['NAN', 'NONE', '']).values
    # baris tanpa Customer Name tetap dihitung bila tanggal prospek valid (sama seperti hitung manual dari file asli)
    df = df[_nm_ok | df['Tanggal_Parsed'].notna().values].reset_index(drop=True) if 'Tanggal_Parsed' in df.columns else df[_nm_ok].reset_index(drop=True)
    return df

def read_single_db_file(fpath):   # PERBAIKAN: tanpa @st.cache_data di sini (cache hanya di read_single_db_file_cached yang kuncinya fpath + mtime), agar file bernama sama yang di-upload ulang terbaca ulang
    try: return read_single_db_file_cached(fpath, get_file_mtime(fpath)).copy()
    except FileNotFoundError: return pd.DataFrame()   # file diganti/dihapus sesi lain saat dibaca → lewati (muncul lagi di refresh berikutnya)

def smart_text_to_columns(df):
    if df is not None and df.shape[1] == 1 and len(df) > 0:
        sample_str = str(df.iloc[0, 0])
        for delim in ['\t', ';', ',', '|']:
            if delim in sample_str:
                df_split = df.iloc[:, 0].str.split(delim, expand=True)
                if df_split.shape[1] > 1:
                    return df_split
    return df

def _read_table_safe(fpath):
    """Baca file Excel/CSV dengan beberapa cara; file kosong / rusak / bukan Excel (mis. file sementara ~$) -> DataFrame kosong, bukan membuat aplikasi error."""
    import os as _os
    try:
        if _os.path.basename(fpath).startswith('~$') or _os.path.getsize(fpath) == 0: return pd.DataFrame()
    except Exception: return pd.DataFrame()
    low = fpath.lower()
    attempts = ([lambda: pd.read_csv(fpath, header=None), lambda: pd.read_csv(fpath, header=None, sep=None, engine='python', encoding='latin-1')] if low.endswith(('.csv', '.txt'))
                else [lambda: pd.read_excel(fpath, header=None), lambda: pd.read_excel(fpath, header=None, engine='openpyxl'), lambda: pd.read_excel(fpath, header=None, engine='xlrd'),
                      lambda: pd.read_csv(fpath, header=None, sep=None, engine='python', encoding='latin-1'), lambda: pd.read_html(fpath, header=None)[0]])
    for fn_ in attempts:
        try:
            d_ = fn_()
            if d_ is not None and not d_.empty: return d_
        except Exception: continue
    return pd.DataFrame()

@st.cache_data(show_spinner=False, max_entries=15)   # idem (file Rating)
def read_single_rating_file_cached(fpath, mtime):
    df_raw = _read_table_safe(fpath)
    if df_raw is None or df_raw.empty: return pd.DataFrame()
    df_raw = smart_text_to_columns(df_raw)
    if df_raw is None or df_raw.empty: return pd.DataFrame()
    rating_markers = ['KODE DEALER', 'DEALER CODE', 'POINT CODE', 'POINT NAME', 'CUSTOMER NAME', 'NAMA CUSTOMER', 'NAMA KONSUMEN', 'RATING', 'REVIEW', 'STAR', 'BINTANG', 'SCORE', 'NILAI', 'SALESMAN', 'NAMA SALES', 'NAMA PEGAWAI', 'PRAMUNIAGA', 'TANGGAL', 'DATE', 'PROSPECT DATE']
    h_idx = next((r for r in range(min(25, len(df_raw))) if any(m in [clean_str(v) for v in df_raw.iloc[r].values if pd.notna(v)] for m in rating_markers)), 0)
    df = df_raw.iloc[h_idx + 1:].copy()
    df.columns = make_unique_columns([str(c).strip() for c in df_raw.iloc[h_idx].values])
    df = df.dropna(how='all').reset_index(drop=True)
    if df.empty: return pd.DataFrame()
    cu = [c.upper() for c in df.columns]
    chk_col = next((df.columns[cu.index(c)] for c in ['CUSTOMER NAME', 'NAMA CUSTOMER', 'NAMA KONSUMEN', 'NAMA PELANGGAN', 'NAMA SALES', 'SALESMAN', 'KODE DEALER', 'DEALER CODE', 'POINT CODE'] if c in cu), df.columns[0])
    s_chk = df[chk_col].iloc[:, 0] if isinstance(df[chk_col], pd.DataFrame) else df[chk_col]
    df = df[s_chk.notna() & ~s_chk.astype(str).str.strip().str.upper().isin(['CUSTOMER NAME', 'NAMA CUSTOMER', 'NAMA KONSUMEN', 'KODE DEALER', 'DEALER CODE', 'POINT CODE', 'NO', 'NO.', 'TOTAL', 'JUMLAH', 'NAN', 'NONE', ''])].reset_index(drop=True)
    fallback_dlr = normalize_dealer_name(os.path.splitext(os.path.basename(fpath))[0])
    df['Nama_Dealer_Clean'] = fallback_dlr if fallback_dlr in daftar_dealer else (fallback_dlr or 'TIDAK DIKETAHUI')
    df = parse_date_cols(df)
    _ci_ = next((c_ for c_ in df.columns if str(c_).strip().upper().startswith(('TGL', 'TANGGAL')) and 'INPUT' in str(c_).strip().upper() and 'RATING' in str(c_).strip().upper()), None)   # 'Tgl Input Rating' = kapan dealer berhasil merating-kan konsumen (bukan tgl faktur / transaksi)
    if _ci_ is not None:
        _s_ci_ = df[_ci_].iloc[:, 0] if isinstance(df[_ci_], pd.DataFrame) else df[_ci_]
        df['Tgl_Input_Rating'] = smart_parse_datetime(_s_ci_)
    return df

def read_single_rating_file(fpath):
    try: return read_single_rating_file_cached(fpath, get_file_mtime(fpath)).copy()
    except FileNotFoundError: return pd.DataFrame()   # file diganti/dihapus sesi lain saat dibaca → lewati

def assign_rating_dealer_and_koor(df, map_dlr_code):
    if df is None or df.empty:
        if df is not None:
            df['Kode_Dealer_Clean'] = ''
            df['Salesman_Clean'] = None
            df['Koor'] = 'LAIN-LAIN'
            df['Nama_Dealer_Clean'] = 'TIDAK DIKETAHUI'
        return df
    
    df.columns = make_unique_columns([str(c).strip() for c in df.columns])
    cu = [str(c).strip().upper() for c in df.columns]
    fallback_file_dlr = df['Nama_Dealer_Clean'].iloc[0] if ('Nama_Dealer_Clean' in df.columns and len(df) > 0) else 'TIDAK DIKETAHUI'
    
    # Deteksi cerdas kolom Salesman dengan mencocokkan isi kolom terhadap daftar nama Salesman di Data Lookup
    sm_col = next((df.columns[cu.index(c)] for c in ['SALESMAN/TEKNISI', 'NAMA SALESMAN', 'SALESMAN', 'NAMA SALES', 'NAMA PEGAWAI', 'PRAMUNIAGA', 'SALES NAME', 'PIC'] if c in cu), None)
    if sm_col is None and (mapping_salesman_koor or mapping_salesman_dealer):
        known_sm_set = set(mapping_salesman_koor.keys()) | set(mapping_salesman_dealer.keys())
        known_sm_ns = {alnum_str(k) for k in known_sm_set if alnum_str(k)}
        best_c, best_sc = None, 0
        for i, cn in enumerate(df.columns):
            if cu[i] in {'NAMA_DEALER_CLEAN', 'TANGGAL_PARSED', 'BULAN', 'HARI', 'TAHUN'}: continue
            s_vals = df.iloc[:, i].dropna().astype(str).apply(clean_str)
            if s_vals.empty: continue
            sc = int(s_vals.isin(known_sm_set).sum()) + int(s_vals.apply(alnum_str).isin(known_sm_ns).sum())
            if sc > best_sc:
                best_sc, best_c = sc, cn
        if best_sc > 0:
            sm_col = best_c
    if sm_col is None and df.shape[1] > 9: sm_col = df.columns[9]
    if sm_col is None:
        sm_col = next((df.columns[i] for i, c in enumerate(cu) if any(k in c for k in ['SALES', 'PEGAWAI', 'PRAMUNIAGA', 'TEKNISI'])), None)

    kd_col = next((df.columns[cu.index(c)] for c in ['KODE DEALER', 'DEALER CODE', 'POINT CODE', 'KODE CABANG', 'BRANCH CODE', 'KD DEALER', 'KODE_DEALER', 'DEALER ID', 'OUTLET CODE', 'KODE OUTLET'] if c in cu), None)
    if kd_col is None and df.shape[1] > 2: kd_col = df.columns[2]
    
    dn_col = next((df.columns[cu.index(c)] for c in ['NAMA DEALER', 'DEALER', 'POINT NAME', 'CABANG'] if c in cu), None)
    if dn_col is None and df.shape[1] > 3: dn_col = df.columns[3]

    map_sm_dlr_ns = {alnum_str(k): v for k, v in mapping_salesman_dealer.items() if alnum_str(k)} if mapping_salesman_dealer else {}
    map_sm_koor_ns = {alnum_str(k): v for k, v in mapping_salesman_koor.items() if alnum_str(k)} if mapping_salesman_koor else {}

    def resolve_koor_from_sm(sm_c):
        if not sm_c or sm_c in ['NAN', 'NONE', '', '-']: return 'LAIN-LAIN'
        if mapping_salesman_koor:
            if sm_c in mapping_salesman_koor: return clean_str(mapping_salesman_koor[sm_c])
            sm_ns = alnum_str(sm_c)
            if sm_ns and sm_ns in map_sm_koor_ns: return clean_str(map_sm_koor_ns[sm_ns])
            for k_s, v_k in mapping_salesman_koor.items():
                if len(k_s) >= 4 and (k_s in sm_c or sm_c in k_s): return clean_str(v_k)
        return 'LAIN-LAIN'

    def resolve_dlr_and_koor(kd_val, dn_val, sm_val, kr_resolved):
        sm_c = clean_str(sm_val)
        # 1. Prioritas Utama: Lookup Dealer langsung dari Nama Salesman
        if sm_c and mapping_salesman_dealer:
            if sm_c in mapping_salesman_dealer: return mapping_salesman_dealer[sm_c]
            sm_ns = alnum_str(sm_c)
            if sm_ns and sm_ns in map_sm_dlr_ns: return map_sm_dlr_ns[sm_ns]
            for sm_k, dlr_v in mapping_salesman_dealer.items():
                if len(sm_k) >= 4 and (sm_k in sm_c or sm_c in sm_k): return dlr_v

        # 2. Prioritas Kedua: Lookup Dealer dari Koordinator Salesman tersebut
        if kr_resolved and kr_resolved != 'LAIN-LAIN':
            if 'mapping_koor_dealer' in globals() and kr_resolved in mapping_koor_dealer:
                return mapping_koor_dealer[kr_resolved]
            norm_kr = normalize_dealer_name(kr_resolved)
            if is_dealer_name(norm_kr):
                return norm_kr

        # 3. Fallback: Kode Dealer atau Nama Dealer di baris file
        k_code = clean_str(kd_val)
        if k_code.endswith('.0'): k_code = k_code[:-2].strip()
        k_alnum = alnum_str(k_code)
        if k_code:
            if k_code in map_dlr_code: dl = map_dlr_code[k_code]
            elif k_alnum in map_dlr_code: dl = map_dlr_code[k_alnum]
            elif k_code == 'SIP PANJI BESUKI': dl = 'SIP BESUKI'
            else: dl = normalize_dealer_name(k_code)
            if is_dealer_name(dl): return dl
            
        d_name = clean_str(dn_val)
        if d_name:
            if d_name == 'SIP PANJI BESUKI': return 'SIP BESUKI'
            norm_dn = normalize_dealer_name(d_name)
            if is_dealer_name(norm_dn): return norm_dn
                
        return fallback_file_dlr if is_dealer_name(fallback_file_dlr) else (normalize_dealer_name(d_name) or 'TIDAK DIKETAHUI')

    dealers, sm_cleans, koors, kode_dealers = [], [], [], []
    for _, row in df.iterrows():
        kd_v = row[kd_col] if kd_col is not None and kd_col in df.columns else ''
        dn_v = row[dn_col] if dn_col is not None and dn_col in df.columns else ''
        sm_v = row[sm_col] if sm_col is not None and sm_col in df.columns else ''
        
        if isinstance(kd_v, pd.Series): kd_v = kd_v.iloc[0]
        if isinstance(dn_v, pd.Series): dn_v = dn_v.iloc[0]
        if isinstance(sm_v, pd.Series): sm_v = sm_v.iloc[0]
        
        sm_clean = clean_str(sm_v)
        sm_clean = sm_clean if (sm_clean and sm_clean not in ['NAN', 'NONE', '', '-']) else None
        kr_val = resolve_koor_from_sm(sm_clean)
        if not kr_val or kr_val in ['NAN', 'NONE', '-']: kr_val = 'LAIN-LAIN'
        dlr_res = resolve_dlr_and_koor(kd_v, dn_v, sm_clean, kr_val)
                
        dealers.append(dlr_res)
        sm_cleans.append(sm_clean)
        koors.append(kr_val)
        kode_dealers.append(clean_str(kd_v)[:-2].strip() if clean_str(kd_v).endswith('.0') else clean_str(kd_v))

    df['Nama_Dealer_Clean'] = dealers
    df['Salesman_Clean'] = sm_cleans
    df['Koor'] = koors
    df['Kode_Dealer_Clean'] = kode_dealers
    return df

def load_employee_targets(fpath):
    t_exact, t_ns = dict(FIXED_COUNTER_TARGETS), dict(FIXED_COUNTER_TARGETS_NS)
    if not fpath or not os.path.exists(fpath): return t_exact, t_ns
    try:
        df_e = xl_any(fpath, header=None)
        if df_e is not None and df_e.shape[1] >= 6:
            for nm, pos in zip((clean_str(v_) for v_ in df_e.iloc[:, 2].tolist()), (clean_str(v_) for v_ in df_e.iloc[:, 5].tolist())):
                if not nm or nm in ['NAMA', 'NAN', 'NONE'] or nm in FIXED_COUNTER_TARGETS or alnum_str(nm) in FIXED_COUNTER_TARGETS_NS: continue
                tv = 5 if 'PLATINUM' in pos else (3 if 'GOLD' in pos else (2 if 'TRAINING' in pos else None))
                if tv is not None: t_exact[nm], t_ns[alnum_str(nm)] = tv, tv
    except Exception as e: st.error(f'Error File Employee: {e}')
    return t_exact, t_ns

def bsg_cek_avg_db():
    """Diagnosa AVG DB (= baris Database ÷ jumlah salesman (MP) ÷ hari aktif) per dealer: baris kembar, asal file, Point Code, dan rincian per salesman."""
    _dbx = df_database_alldlr
    if _dbx is None or _dbx.empty or not {'bulan', 'tahun', 'hari', 'Nama_Dealer_Clean', 'Salesman_Clean'}.issubset(_dbx.columns):
        st.caption('Belum ada data Database.'); return
    _dbx = _dbx[(_dbx['bulan'] == current_month) & (_dbx['tahun'] == current_year) & (_dbx['hari'] <= tanggal_akhir)]
    if _dbx.empty: st.caption('Tidak ada data Database pada periode ini.'); return
    _cn = next((c_ for c_ in _dbx.columns if str(c_).strip().upper() == 'CUSTOMER NAME'), None)
    _pc = next((c_ for c_ in _dbx.columns if str(c_).strip().upper() == 'POINT CODE'), None)
    _dup_cols = [c_ for c_ in (_cn, 'Tanggal_Parsed', 'Salesman_Clean') if c_ and c_ in _dbx.columns]
    if 'File_Database' in _dbx.columns:
        st.markdown('**File Database yang sedang aktif** (periode berjalan)')
        _fl = _dbx.groupby('File_Database').agg(**{'BARIS': ('hari', 'size'), 'TGL AWAL': ('hari', 'min'), 'TGL AKHIR': ('hari', 'max'), 'DEALER HASIL LOOKUP': ('Nama_Dealer_Clean', lambda x_: ', '.join(f'{k_} ({v_})' for k_, v_ in x_.value_counts().head(4).items()))}).reset_index().rename(columns={'File_Database': 'FILE'})
        st.dataframe(_fl, use_container_width=True, hide_index=True)
        if DB_DEDUP_REMOVED: st.warning(f'⚠️ {DB_DEDUP_REMOVED:,} baris Database ganda antar file otomatis dibuang (hanya versi file terakhir yang dihitung). Hapus / ganti file lama di menu UPLOAD FILE agar daftar file bersih.')
    def _top(ser_, n_=4): return ', '.join(f'{k_} ({v_})' for k_, v_ in ser_.astype(str).value_counts().head(n_).items())
    rows_ = []
    for dl_, g_ in _dbx.groupby('Nama_Dealer_Clean'):
        n_, mp_ = len(g_), int(g_['Salesman_Clean'].dropna().nunique())
        per_sm_ = g_.groupby('Salesman_Clean').size() if mp_ else pd.Series(dtype=int)
        rows_.append({'DEALER': dl_, 'DB (BARIS)': n_, 'MP': mp_, 'HARI AKTIF': hari_aktif, 'AVG DB': round(n_ / mp_ / hari_aktif, 2) if mp_ else 0.0,
                      'DB TERBANYAK / SALESMAN': int(per_sm_.max()) if len(per_sm_) else 0,
                      'BARIS KEMBAR': int(g_.duplicated(subset=_dup_cols, keep='first').sum()) if _dup_cols else 0,
                      'ASAL FILE (baris)': _top(g_['File_Database']) if 'File_Database' in g_.columns else (_top(g_['Dealer_File_Asal']) if 'Dealer_File_Asal' in g_.columns else '-'),
                      'POINT CODE (baris)': _top(g_[_pc]) if _pc else '-'})
    df_r = pd.DataFrame(rows_).sort_values('AVG DB', ascending=False).reset_index(drop=True)
    st.dataframe(df_r, use_container_width=True, hide_index=True)
    st.caption('AVG DB = jumlah baris Database ÷ jumlah salesman unik yang mengisi ÷ hari aktif. BARIS KEMBAR = baris dengan Customer Name + tanggal prospek + salesman yang sama (indikasi file terunggah ganda atau data dobel). ASAL FILE yang lebih dari satu nama pada satu dealer = database dealer itu digabung dari beberapa file / Point Code.')
    _opts = list(df_r['DEALER'])
    _pick = st.selectbox('Rincian per salesman untuk dealer:', _opts, index=(_opts.index('SIP SRONO') if 'SIP SRONO' in _opts else 0), key='cek_avgdb_dealer')
    g_ = _dbx[_dbx['Nama_Dealer_Clean'] == _pick]
    det_ = []
    for sm_, gs_ in g_.groupby('Salesman_Clean'):
        det_.append({'SALESMAN': sm_, 'DB (BARIS)': len(gs_), 'HARI ADA INPUT': int(gs_['hari'].nunique()), 'DB / HARI AKTIF': round(len(gs_) / hari_aktif, 2),
                     'BARIS KEMBAR': int(gs_.duplicated(subset=_dup_cols, keep='first').sum()) if _dup_cols else 0,
                     'ASAL FILE': _top(gs_['File_Database'], 3) if 'File_Database' in gs_.columns else (_top(gs_['Dealer_File_Asal'], 3) if 'Dealer_File_Asal' in gs_.columns else '-'), 'POINT CODE': _top(gs_[_pc], 3) if _pc else '-'})
    st.dataframe(pd.DataFrame(det_).sort_values('DB (BARIS)', ascending=False), use_container_width=True, hide_index=True)

if menu_pilihan in (UPLOAD_TAB, UPLOAD_MD_TAB):   # UPLOAD FILE = data dari dealer · UPLOAD BY MD = data MD (kode akses)
    if ARCHIVE_MODE:
        st.warning('📦 MODE ARSIP aktif — menu Upload dinonaktifkan agar data terkini tidak tertimpa. Klik ↩️ Kembali ke data terkini di sidebar untuk mengunggah file baru.')
        st.stop()
    if menu_pilihan == UPLOAD_MD_TAB: st.markdown('<div class="main-title">UPLOAD BY MD</div><div class="sub-title">Data penjualan &amp; master dari MD — upload manual atau ⚡ Generate langsung dari RSSM (tersimpan otomatis &amp; permanen)</div>', unsafe_allow_html=True)
    else: st.markdown('<div class="main-title">UPLOAD FILE</div><div class="sub-title">Database, Rating &amp; Data Lookup dari dealer (tersimpan otomatis &amp; permanen)</div>', unsafe_allow_html=True)
    meta_info = load_json(RAW_META_FILE)

    def _status_line(kp, lbl):
        m_ = meta_info.get(kp)
        if m_ and os.path.exists(m_.get('saved_path', '')):
            st.markdown(f"<div style='font-size:12px;color:#3B5BC8;line-height:1.5;padding-bottom:18px;word-break:break-all;'>📌 <b>Aktif:</b> <code style='font-size:11px;'>{m_['original_name']}</code><br>🕒 {m_['updated_at']}</div>", unsafe_allow_html=True)
        else: st.markdown("<div style='font-size:12px;color:#D68A00;padding-bottom:18px;'>⚠️ Belum ada file.</div>", unsafe_allow_html=True)

    if menu_pilihan == UPLOAD_MD_TAB:
        # ---------- Grup 1: Data Penjualan & Master ----------
        with st.container(border=True):
            st.markdown("#### 📒 Data Penjualan & Master")
            st.caption('Diupload oleh admin MD')
            up_defs = [('Faktur', 'faktur', ['xls', 'xlsx'], 'File Faktur penjualan (.xls / .xlsx).'),
                       ('Nota', 'nota', ['xls', 'xlsx'], 'File Nota (.xls / .xlsx).'),
                       ('SPK', 'spk', ['xls', 'xlsx', 'csv'], 'File SPK leasing (.xls / .xlsx / .csv).'),
                       ('Stok Unit', 'stok', ['xls', 'xlsx'], 'File Stok Detail [ SEPEDA MOTOR ] (.xls / .xlsx) — sumber menu STOCK CONDITION.'),
                       ('Master Employee', 'employee', ['xls', 'xlsx', 'csv'], 'Target otomatis salesman — Kolom C: Nama, Kolom F: Posisi.')]   # Data Lookup dipindah ke menu UPLOAD FILE (bisa diunduh & diperbarui dealer)
            # Baris 1: FAKTUR - NOTA - SPK - STOK - MASTER EMPLOYEE
            _up_cols = st.columns(len(up_defs))
            for col_u, (lbl, kp, exts, hlp) in zip(_up_cols, up_defs):
                with col_u:
                    uf = st.file_uploader(lbl, type=exts, key=f'{kp}_up', help=hlp)
                    if uf: save_raw_file(uf, kp); st.success(f"✅ {lbl} diperbarui: **{uf.name}**"); bsg_toast_once(f'up_{kp}_{uf.name}_{uf.size}', f'{lbl} diperbarui: {uf.name}'); meta_info = load_json(RAW_META_FILE)
                    _status_line(kp, lbl)
                    if kp in ('faktur', 'nota', 'spk', 'stok'): rssm_generate_ui(kp)   # ⚡ tarik Faktur (RSSM) / Nota, SPK, Stok (RM) langsung dari server
            # Baris 2: Google Review · Trend TikTok · Token Apify
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            _ap_urls = {str(n_): v_ for n_, v_ in (load_json(KPI_SAVED_FILE).get('dealer', {}) or {}).items() if str((v_ or {}).get(KPI_URL_COL, '') or '').strip().lower().startswith('http')}
            _tok_ok = bool(apify_token())
            _g_cols = st.columns(3)
            with _g_cols[0]:   # Google Review hari ini (Apify)
                st.markdown('<div style="font-size:14px;margin-bottom:6px;">Google Review hari ini</div>', unsafe_allow_html=True)
                if not _tok_ok: st.warning('Token Apify belum diisi — isi pada kotak ⚙️ Token Apify (satu token untuk Google Review & Trend TikTok).')
                elif not _ap_urls: st.info('Belum ada dealer dengan URL GOOGLE (isi di MASTER TARGET › KPI Dealer).')
                elif _closing_day(): st.caption('🔒 Tarik Google Review dihentikan tgl 1 (closing). Normal tgl 2.')
                elif st.button('🔄 Tarik Google Review hari ini (Apify)', key='btn_apify_grev', type='primary', use_container_width=True):
                    apify_pull_grev(); st.rerun()
                _ap_last = []
                for _v_ in _ap_urls.values():
                    try: _ap_last.append(datetime.datetime.strptime(str((_v_ or {}).get('G REV UPDATE', '')), '%d/%m/%Y %H:%M'))
                    except Exception: pass
                if st.session_state.get('apify_grev_msg'): st.warning(st.session_state['apify_grev_msg'])
                elif _ap_last: st.caption(f"✅ SELESAI UPDATE {max(_ap_last).strftime('%d/%m/%Y %H:%M')}")
            with _g_cols[1]:   # Trend TikTok (Apify)
                st.markdown('<div style="font-size:14px;margin-bottom:6px;">Trend TikTok</div>', unsafe_allow_html=True)
                if _tok_ok: tiktok_trend_pull_ui()
                else: st.caption('Isi Token Apify terlebih dulu.')
            with _g_cols[2]:
                st.markdown('<div style="font-size:14px;margin-bottom:6px;">Pengaturan</div>', unsafe_allow_html=True)
                apify_token_settings('up')
                rssm_jadwal_ui()   # ⏰ jadwal Generate otomatis Faktur/Nota/SPK/Stok

        # ---------- Foto Awarding ----------
        with st.expander('📸 Foto Awarding (Shop Manager · Koord/Kapos · Sales Counter)'):
            st.caption('Aturan nama file: Dealer = SM + nama dealer (mis. SM SIP SOBO.jpg) · Counter = COUNTER + nama dealer (mis. COUNTER SIP SOBO.jpg) · Koordinator = nama koordinatornya sendiri (mis. MUCHAMMAD ISHAQ SETIAWAN.jpg). Format jpg / png / webp; foto bernama sama akan diganti. Tanpa foto, kartu menampilkan nama.')
            aw_ups = st.file_uploader('Upload foto (boleh banyak sekaligus)', type=['jpg', 'jpeg', 'png', 'webp'], accept_multiple_files=True, key='award_photo_up')
            if aw_ups:
                _aw_names = save_award_photos(aw_ups)
                st.success(f"✅ {len(_aw_names)} foto tersimpan: `{', '.join(_aw_names)}`")
                bsg_toast_once('up_aw_' + '|'.join(f'{u.name}{u.size}' for u in aw_ups), f'{len(aw_ups)} foto awarding tersimpan')
            _aw_saved = sorted(os.path.basename(p_) for p_ in glob.glob(os.path.join(glob.escape(AWARD_PHOTO_DIR), '*')))
            if _aw_saved:
                st.info(f"📌 **Foto aktif ({len(_aw_saved)}):** " + ' | '.join(f'`{n_}`' for n_ in _aw_saved))
                if st.button('🗑️ Hapus semua foto awarding', key='btn_rst_aw_photo'):
                    for n_ in _aw_saved:
                        try:
                            os.remove(os.path.join(AWARD_PHOTO_DIR, n_)); _GCS_PENDING_DEL.append('award_photos/' + n_)
                        except Exception: pass
                    gcs_sync_up(); st.rerun()
            else: st.warning('⚠️ Belum ada foto awarding.')

        # ---------- Bersihkan riwayat cloud (hanya dengan kode akses & cloud GitHub aktif) ----------
        if IS_ADMIN and _cloud_kind() == 'github':
            with st.expander('🧹 Bersihkan Riwayat Cloud (GitHub)'):
                st.caption('Setiap upload/simpan membuat versi baru di GitHub; versi lama tetap tertumpuk di riwayat sehingga ukuran repo terus bertambah. '
                           'Tombol ini membuang riwayat lama dan menyisakan VERSI TERAKHIR semua file — data yang dipakai dashboard tidak berubah. Disarankan sebulan sekali (mis. setelah closing).')
                if st.session_state.get('gh_squash_msg'):
                    ok_, m_ = st.session_state.pop('gh_squash_msg'); (st.success if ok_ else st.error)(('✅ ' if ok_ else '⚠️ ') + m_)
                if not st.session_state.get('gh_squash_confirm'):
                    if st.button('🧹 Bersihkan riwayat cloud', key='btn_gh_squash'): st.session_state['gh_squash_confirm'] = True; st.rerun()
                else:
                    st.warning('Riwayat versi lama di GitHub akan dihapus permanen (tidak bisa dikembalikan). Versi terakhir semua file tetap aman. Lanjutkan?')
                    _sq1, _sq2, _ = st.columns([1, 1, 3])
                    if _sq1.button('✅ Ya, bersihkan', key='btn_gh_squash_yes', type='primary'):
                        with st.spinner('Membersihkan riwayat cloud…'): st.session_state['gh_squash_msg'] = gh_squash_history()
                        st.session_state.pop('gh_squash_confirm', None); st.rerun()
                    if _sq2.button('Batal', key='btn_gh_squash_no'): st.session_state.pop('gh_squash_confirm', None); st.rerun()

        # ---------- Logo ----------
        with st.expander('🐺 Logo AZURA (pojok kiri atas)'):
            logo_uf = st.file_uploader('Upload Logo AZURA (.jpg / .png)', type=['jpg', 'jpeg', 'png'], key='azura_logo_up')
            if logo_uf: save_raw_file(logo_uf, 'azura_logo'); st.success(f"✅ Logo AZURA berhasil diperbarui: **{logo_uf.name}**"); st.rerun()

    else:
        # ---------- Grup 2: Data Operasional Dealer ----------
        with st.container(border=True):
            st.markdown("#### 🗂️ Data Operasional Dealer")
            st.caption('Diupload setiap sore oleh admin dealer')
            col_db, col_rt = st.columns(2)
            with col_db:
                db_ups = st.file_uploader('Database — 1 file (parsial) atau 6 file sekaligus (.xls / .xlsx / .csv)', type=['xls', 'xlsx', 'csv'], accept_multiple_files=True, key='db_up')
                if db_ups:
                    upd_list, total_active = save_database_files(db_ups)
                    st.success(f"✅ **Update Parsial Berhasil!** File diperbarui: `{', '.join(upd_list)}`. File dealer lainnya tetap aman (Total **{total_active} File Database** aktif).")
                    bsg_toast_once('up_db_' + '|'.join(f'{u.name}{u.size}' for u in db_ups), f'Database diperbarui ({len(db_ups)} file)')
                saved_db_paths_now = get_saved_database_paths()
                if saved_db_paths_now:
                    ftimes = load_json(RAW_META_FILE).get('database_multi', {}).get('file_times', {})
                    badge_items = [f"`{os.path.basename(p)}` → **{normalize_dealer_name(os.path.splitext(os.path.basename(p))[0])}** ({ftimes.get(os.path.basename(p), 'Tersimpan')})" for p in saved_db_paths_now]
                    st.info(f"📌 **Database Aktif ({len(saved_db_paths_now)} File):** " + " | ".join(badge_items))
                    if IS_ADMIN and st.button('🗑️ Reset Semua DB', key='btn_rst_all_db', help='Hapus seluruh file database jika ingin mulai dari 0'):   # hanya muncul dengan kode akses (BAMBURUNCING)
                        for old_p in saved_db_paths_now:
                            try:
                                os.remove(old_p); _GCS_PENDING_DEL.append(os.path.relpath(old_p, UPLOAD_DIR).replace(os.sep, '/'))
                            except Exception: pass
                        meta_info.pop('database_multi', None); save_json(meta_info, RAW_META_FILE); gcs_sync_up(); st.rerun()
                else: st.warning("⚠️ Belum ada file Database.")
                # ---- Database BULAN LALU (di bawah Database bulan ini; perlakuan sama: parsial / banyak file, nama file = dealer) ----
                st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
                db_lm_ups = st.file_uploader('Database Bulan Lalu — 1 file (parsial) atau 6 file sekaligus (.xls / .xlsx / .csv)', type=['xls', 'xlsx', 'csv'], accept_multiple_files=True, key='db_lm_up', help='Dipakai sebagai pembanding (vs bulan lalu) di menu Penjualan per Type. Nama file sama dengan Database bulan ini (mis. SIP PANJI.xlsx).')
                if db_lm_ups:
                    upd_lm_list, total_lm_active = save_database_files(db_lm_ups, DB_LM_DIR, 'database_lm_multi')
                    st.success(f"✅ **Update Parsial Database Bulan Lalu Berhasil!** File diperbarui: `{', '.join(upd_lm_list)}`. File dealer lainnya tetap aman (Total **{total_lm_active} File Database Bulan Lalu** aktif).")
                    bsg_toast_once('up_dblm_' + '|'.join(f'{u.name}{u.size}' for u in db_lm_ups), f'Database bulan lalu diperbarui ({len(db_lm_ups)} file)')
                saved_db_lm_now = get_saved_database_lm_paths()
                if saved_db_lm_now:
                    lm_ftimes = load_json(RAW_META_FILE).get('database_lm_multi', {}).get('file_times', {})
                    lm_badge_items = [f"`{os.path.basename(p)}` → **{normalize_dealer_name(os.path.splitext(os.path.basename(p))[0])}** ({lm_ftimes.get(os.path.basename(p), 'Tersimpan')})" for p in saved_db_lm_now]
                    st.info(f"📌 **Database Bulan Lalu Aktif ({len(saved_db_lm_now)} File):** " + " | ".join(lm_badge_items))
                    if IS_ADMIN and st.button('🗑️ Reset Semua DB Bulan Lalu', key='btn_rst_all_db_lm', help='Hapus seluruh file database bulan lalu jika ingin mulai dari 0'):   # hanya muncul dengan kode akses (BAMBURUNCING)
                        for old_p in saved_db_lm_now:
                            try:
                                os.remove(old_p); _GCS_PENDING_DEL.append(os.path.relpath(old_p, UPLOAD_DIR).replace(os.sep, '/'))
                            except Exception: pass
                        meta_info.pop('database_lm_multi', None); save_json(meta_info, RAW_META_FILE); gcs_sync_up(); st.rerun()
                else: st.warning("⚠️ Belum ada file Database Bulan Lalu.")
            with col_rt:
                rt_ups = st.file_uploader('Rating Dealer — 1 file (parsial) atau 6 file sekaligus (.xls / .xlsx / .csv)', type=['xls', 'xlsx', 'csv'], accept_multiple_files=True, key='rating_up')
                if rt_ups:
                    upd_rt_list, total_rt_active = save_rating_files(rt_ups)
                    st.success(f"✅ **Update Parsial Rating Berhasil!** File diperbarui: `{', '.join(upd_rt_list)}`. File dealer lainnya tetap aman (Total **{total_rt_active} File Rating** aktif).")
                    bsg_toast_once('up_rt_' + '|'.join(f'{u.name}{u.size}' for u in rt_ups), f'Rating diperbarui ({len(rt_ups)} file)')
                saved_rt_paths_now = get_saved_rating_paths()
                if saved_rt_paths_now:
                    rt_ftimes = load_json(RAW_META_FILE).get('rating_multi', {}).get('file_times', {})
                    rt_badge_items = [f"`{os.path.basename(p)}` → **{normalize_dealer_name(os.path.splitext(os.path.basename(p))[0])}** ({rt_ftimes.get(os.path.basename(p), 'Tersimpan')})" for p in saved_rt_paths_now]
                    st.info(f"📌 **File Rating Aktif ({len(saved_rt_paths_now)} File):** " + " | ".join(rt_badge_items))
                    if IS_ADMIN and st.button('🗑️ Reset Semua Rating', key='btn_rst_all_rt', help='Hapus seluruh file rating jika ingin mulai dari 0'):   # hanya muncul dengan kode akses (BAMBURUNCING)
                        for old_p in saved_rt_paths_now:
                            try:
                                os.remove(old_p); _GCS_PENDING_DEL.append(os.path.relpath(old_p, UPLOAD_DIR).replace(os.sep, '/'))
                            except Exception: pass
                        meta_info.pop('rating_multi', None); save_json(meta_info, RAW_META_FILE); gcs_sync_up(); st.rerun()
                else: st.warning("⚠️ Belum ada file Rating.")

        # ---------- Grup 3: Data Lookup (diunduh & diperbarui dealer) ----------
        render_lookup_card()

path_faktur, path_nota, path_lookup = get_saved_file_path('faktur'), get_saved_file_path('nota'), get_saved_file_path('lookup')
paths_database, paths_rating, path_spk = get_saved_database_paths(), get_saved_rating_paths(), get_saved_file_path('spk')
path_employee = get_saved_file_path('employee') or (glob.glob('*EMPLOYEE*.xls*')[0] if glob.glob('*EMPLOYEE*.xls*') else None)
mapping_emp_target, mapping_emp_target_ns = load_employee_targets(path_employee)

def load_hidden_koor(fpath):
    """Koordinator atas nama Shop Manager (Master Employee: kolom C = Nama, kolom F = Posisi): TETAP DIHITUNG, tetapi tidak ditampilkan di analisa, grafik & diagram."""
    out = set()
    if not fpath or not os.path.exists(fpath): return out
    try:
        df_e = xl_any(fpath, header=None)
        if df_e is not None and df_e.shape[1] >= 6:
            for nm, pos in zip((alnum_str(clean_str(v_)) for v_ in df_e.iloc[:, 2].tolist()), (alnum_str(clean_str(v_)) for v_ in df_e.iloc[:, 5].tolist())):
                if nm and 'SHOPMANAGER' in pos: out.add(nm)
    except Exception: pass
    return out
HIDDEN_KOOR = load_hidden_koor(path_employee)
def is_hidden_koor(name_val):
    a_ = alnum_str(clean_str(name_val))
    return bool(a_) and (a_ in HIDDEN_KOOR or 'SHOPMANAGER' in a_)

_EMP_JOIN_CACHE = {}
def load_employee_join(fpath):
    """Master Employee: kolom C = Nama, kolom K = Tgl Mulai (start join team). Return {nama alfanumerik: datetime}."""
    if not fpath or not os.path.exists(fpath): return {}
    try: key = (fpath, os.path.getmtime(fpath))
    except Exception: key = (fpath, 0)
    if key in _EMP_JOIN_CACHE: return _EMP_JOIN_CACHE[key]
    out = {}
    try:
        df_e = xl_any(fpath, header=None)
        if df_e is not None and df_e.shape[1] >= 11:
            for nm, v_ in zip((alnum_str(clean_str(x_)) for x_ in df_e.iloc[:, 2].tolist()), df_e.iloc[:, 10].tolist()):
                if not nm or nm in out or pd.isna(v_): continue
                if isinstance(v_, (datetime.datetime, datetime.date, pd.Timestamp)): dt_ = pd.Timestamp(v_)
                else: dt_ = pd.to_datetime(str(v_).strip(), dayfirst=True, errors='coerce')   # teks dd/mm/yyyy; judul 'Tgl Mulai' → NaT
                if pd.notna(dt_): out[nm] = dt_.to_pydatetime()
    except Exception: pass
    _EMP_JOIN_CACHE.clear(); _EMP_JOIN_CACHE[key] = out
    return out
def get_join_date_txt(name_val):
    """Tanggal start join team (dd/mm/yyyy) dari file Employee kolom K; '-' bila nama tidak ditemukan."""
    a_ = alnum_str(clean_str(name_val))
    if not a_: return '-'
    m_ = load_employee_join(path_employee)
    d_ = m_.get(a_)
    if d_ is None and len(a_) >= 8:   # nama di tabel bisa terpotong / sedikit berbeda → cocokkan hanya jika tepat satu kandidat
        c_ = [v_ for k_, v_ in m_.items() if a_ in k_ or k_ in a_]
        if len(c_) == 1: d_ = c_[0]
    return d_.strftime('%d/%m/%Y') if d_ is not None else '-'

_EMP_NAMES_CACHE = {}
def load_employee_names_ns(fpath):
    """Master Employee (kolom C = Nama): himpunan nama alfanumerik. Kosong bila file belum diupload / gagal dibaca → tidak ada penyaringan."""
    if not fpath or not os.path.exists(fpath): return set()
    try: key = (fpath, os.path.getmtime(fpath))
    except Exception: key = (fpath, 0)
    if key in _EMP_NAMES_CACHE: return _EMP_NAMES_CACHE[key]
    out = set()
    try:
        df_e = xl_any(fpath, header=None)
        if df_e is not None and df_e.shape[1] >= 3:
            out = {alnum_str(clean_str(v_)) for v_ in df_e.iloc[:, 2].tolist()} - {'', 'NAMA', 'NAN', 'NONE'}
    except Exception: out = set()
    _EMP_NAMES_CACHE.clear(); _EMP_NAMES_CACHE[key] = out
    return out

_EMP_DROP_LOG = []
def filter_by_employee(df_x, label):
    """Salesman yang namanya TIDAK ada di file Master Employee dibuang dari perhitungan (Database). Baris tanpa nama salesman dibiarkan. Tanpa file Employee → data tidak diubah."""
    if df_x is None or df_x.empty or 'Salesman_Clean' not in df_x.columns: return df_x
    names_ = load_employee_names_ns(path_employee)
    if not names_: return df_x
    an_ = df_x['Salesman_Clean'].map(lambda v_: alnum_str(v_) if (v_ is not None and not pd.isna(v_)) else '')
    drop_ = (an_ != '') & (~an_.isin(names_))
    if drop_.any():
        _EMP_DROP_LOG.append((label, int(drop_.sum()), sorted(df_x.loc[drop_, 'Salesman_Clean'].dropna().astype(str).unique())))
        return df_x[~drop_].reset_index(drop=True)
    return df_x

def get_fixed_counter_target(name_val):
    s = clean_str(name_val)
    if s in FIXED_COUNTER_TARGETS: return FIXED_COUNTER_TARGETS[s]
    s_no_prefix = clean_str(s.replace('COUNTER', '').replace('-', ' '))
    if s_no_prefix in FIXED_COUNTER_TARGETS: return FIXED_COUNTER_TARGETS[s_no_prefix]
    return next((v_fix for k_fix, v_fix in FIXED_COUNTER_TARGETS.items() if k_fix in s), None)

def is_counter_personnel(name_val):
    s = clean_str(name_val)
    return False if not s else (True if (s.startswith('COUNTER') or get_fixed_counter_target(s) is not None) else clean_str(mapping_salesman_koor.get(s, '')).startswith('COUNTER'))

def get_auto_sales_target(sm):
    fix_c = get_fixed_counter_target(sm)
    return fix_c if fix_c is not None else mapping_emp_target.get(clean_str(sm), mapping_emp_target_ns.get(alnum_str(clean_str(sm)), 0))

def get_koor_or_counter_target(ent_name, saved_tk_dict):
    fix_c = get_fixed_counter_target(ent_name)
    return fix_c if fix_c is not None else safe_int(saved_tk_dict.get(ent_name, 0))

def master_kpi_stu_target(ent_name):
    """Target STU Koordinator / Counter = sama persis dengan kolom T. STU di tabel MASTER KPI (tersimpan → target koor → default 25 koor / 20 counter)."""
    e = clean_str(ent_name); sec = 'counter' if e.startswith('COUNTER') else 'koor'
    sv = (load_json(KPI_SAVED_FILE).get(sec, {}) or {}).get(e, {}) or {}
    if 'T. STU' in sv: return safe_int(sv['T. STU'])
    return get_koor_or_counter_target(e, load_json(TARGET_KOOR_FILE)) or (20 if sec == 'counter' else 25)

def master_kpi_dealer_target(dealer_upper):
    """Target STU dealer = sama persis dengan kolom T. STU di tabel MASTER KPI Dealer (tersimpan di KPI → target 7 inti → target Jember)."""
    k = _nrm_dlr(dealer_upper)
    for n_, v_ in (load_json(KPI_SAVED_FILE).get('dealer', {}) or {}).items():
        if _nrm_dlr(n_) == k and isinstance(v_, dict) and 'T. STU' in v_: return safe_int(v_['T. STU'])
    for fl in (TARGET_DEALER_FILE, TARGET_LAIN_FILE):
        for n_, v_ in load_json(fl).items():
            if _nrm_dlr(n_) == k: return safe_int(v_)
    return 0

def get_resigned_koor(): return {clean_str(x) for x in (load_json(KPI_RESIGNED_FILE).get('names', []) or [])}
def set_resigned_koor(names): save_json({'names': sorted({clean_str(x) for x in names})}, KPI_RESIGNED_FILE)

mapping_salesman_koor, mapping_salesman_dealer, mapping_dealer_spk, mapping_type_lookup, mapping_type_lookup_nospace, daftar_kategori_type = {}, {}, {}, {}, {}, []
mapping_salesman_koor_dlr = {}   # (nama salesman tanpa spasi/tanda baca, DEALER) -> koordinator: dipakai SETELAH dealer ditentukan dari kode dealer / Point Code
if path_lookup:
    try:
        _lk_sheets = xl(path_lookup, sheet_name=None, header=None)   # semua sheet dibaca SEKALI (ter-cache per waktu ubah file)
        _lk_names = list(_lk_sheets.keys())
        sh_lk = next((s for s in _lk_names if 'LOOKUP' in s.strip().upper()), _lk_names[0])
        df_lk = _lk_sheets[sh_lk]
        _LKC = _clean_matrix(path_lookup, get_file_mtime(path_lookup), sh_lk, df_lk)   # matriks teks bersih (ter-cache) untuk semua pemindaian di bawah
        _tick('lookup dibaca')
        try:   # TARGET TETAP COUNTER: Data Lookup kolom AW (nama salesman counter) & AX (target STU) melengkapi FIXED_COUNTER_TARGETS; daftar bawaan kode tetap jadi cadangan
            if df_lk.shape[1] > 49:
                _fx_new = {}
                _col_fx = df_lk.iloc[:, 49].tolist()
                for _r_fx, _row_fx in enumerate(_LKC):
                    _n_fx = _row_fx[48]
                    if not _n_fx or _n_fx in ('NAN', 'NONE') or _n_fx.startswith('SALES '): continue
                    _v_fx = pd.to_numeric(_col_fx[_r_fx], errors='coerce')
                    if pd.notna(_v_fx) and _v_fx > 0: _fx_new[_n_fx] = int(_v_fx)   # baris 'SALES PLATINUM/GOLD/TRAINING' (5/3/2) dilewati: itu target jabatan, bukan counter
                if _fx_new:
                    FIXED_COUNTER_TARGETS.update(_fx_new); FIXED_COUNTER_TARGETS_NS.update({alnum_str(k_): v_ for k_, v_ in _fx_new.items()})
                    mapping_emp_target, mapping_emp_target_ns = load_employee_targets(path_employee)   # hitung ulang agar nama counter baru tidak ikut target jabatan
        except Exception: pass
        try:   # nama dealer dari Data Lookup: blok NAMA DEALER | STATUS | KOTA, kolom X (dealer Point Code) & kolom J (nama dealer SPK)
            for r_i in range(min(60, len(df_lk))):
                for c_i in range(df_lk.shape[1] - 2):
                    if _LKC[r_i][c_i] == 'NAMA DEALER' and _LKC[r_i][c_i + 1] == 'STATUS':
                        LOOKUP_DEALERS.update(clean_str(v_) for v_ in df_lk.iloc[r_i + 1:, c_i].dropna() if clean_str(v_) not in ('', 'NAN', 'NONE'))
            for c_i in (9, 23):
                if df_lk.shape[1] > c_i: LOOKUP_DEALERS.update(clean_str(v_) for v_ in df_lk.iloc[:, c_i].dropna() if clean_str(v_).startswith(('SIP', 'SENTRAL YAMAHA')))
        except Exception: pass
        if df_lk.shape[1] >= 2:
            skip_h = {'TYPE', 'TIPE', 'NAMA TYPE', 'NAMA TIPE', 'UNIT', 'MODEL', 'KATEGORI', 'GROUP TYPE', 'JENIS', 'ROW LABELS', 'NAN', 'NONE', ''}
            for _row_t in _LKC:
                ra, rb = _row_t[0], _row_t[1]
                if ra and rb and ra not in skip_h and rb not in skip_h:
                    mapping_type_lookup[ra] = mapping_type_lookup_nospace[nospace_str(ra)] = rb
                    if rb not in daftar_kategori_type: daftar_kategori_type.append(rb)
        sc, kc, dc, hr = None, None, None, None
        for r in range(min(50, len(df_lk))):
            for c, vs in enumerate(_LKC[r]):
                if any(k in vs for k in ['NAMA SALES', 'SALESMAN', 'PRAMUNIAGA', 'PEGAWAI']): sc = c
                elif 'KOOR' in vs: kc = c
                elif any(k in vs for k in ['DEALER', 'NAMA DEALER', 'CABANG', 'POINT NAME', 'OUTLET']): dc = c
            if sc is not None: hr = r; break
        if sc is not None:
            for i in range(hr + 1, len(df_lk)):
                sm = _LKC[i][sc] if sc is not None and sc < df_lk.shape[1] else ''
                kr = _LKC[i][kc] if kc is not None and kc < df_lk.shape[1] else ''
                dlr_lk = _LKC[i][dc] if dc is not None and dc < df_lk.shape[1] else ''
                if sm and sm not in ['NAN', 'NONE']:
                    if kr and kr not in ['NAN', 'NONE']: mapping_salesman_koor[sm] = kr
                    if dlr_lk and dlr_lk not in ['NAN', 'NONE']:
                        norm_dlr = normalize_dealer_name(dlr_lk)
                        if is_dealer_name(norm_dlr):
                            mapping_salesman_dealer[sm] = norm_dlr
                            if kr and kr not in ['NAN', 'NONE']: mapping_salesman_koor_dlr[(alnum_str(sm), norm_dlr)] = kr
        if df_lk.shape[1] > 9:
            for i in range(len(df_lk)):
                ri, rj = _LKC[i][8], _LKC[i][9]
                if ri.endswith('.0'): ri = ri[:-2].strip()
                if rj.endswith('.0'): rj = rj[:-2].strip()
                if ri and rj and ri not in ['NAN', 'NONE'] and rj not in ['NAN', 'NONE']:
                    ni, nj = normalize_dealer_name(ri), normalize_dealer_name(rj)
                    if is_dealer_name(nj):
                        mapping_dealer_spk[ri] = mapping_dealer_spk[alnum_str(ri)] = nj
                    elif is_dealer_name(ni):
                        mapping_dealer_spk[rj] = mapping_dealer_spk[alnum_str(rj)] = ni
                    else:
                        mapping_dealer_spk[ri] = nj
        for c_idx in range(df_lk.shape[1] - 1):
            for r_idx in range(len(df_lk)):
                v1, v2 = _LKC[r_idx][c_idx], _LKC[r_idx][c_idx + 1]
                if v1.endswith('.0'): v1 = v1[:-2].strip()
                if v2.endswith('.0'): v2 = v2[:-2].strip()
                if not v1 or not v2 or v1 in ['NAN', 'NONE'] or v2 in ['NAN', 'NONE']: continue
                n1, n2 = normalize_dealer_name(v1), normalize_dealer_name(v2)
                if is_dealer_name(n2) and not is_dealer_name(v1):
                    mapping_dealer_spk[v1] = mapping_dealer_spk[alnum_str(v1)] = n2
                elif is_dealer_name(n1) and not is_dealer_name(v2):
                    mapping_dealer_spk[v2] = mapping_dealer_spk[alnum_str(v2)] = n1
    except Exception as e: st.error(f'Error Lookup: {e}')
    try:   # tambahan: pindai semua sheet & semua blok tabel (Nama Sales | Koordinator | Dealer), agar salesman dealer mana pun ikut terbaca
        def _scan_lookup_sales(df_x):
            out_, nr_ = [], len(df_x)
            for r_ in range(min(80, nr_)):
                row_ = [clean_str(v_) for v_ in df_x.iloc[r_].tolist()]
                s_cols = [c_ for c_, v_ in enumerate(row_) if v_ and 'KOOR' not in v_ and any(k_ in v_ for k_ in ['NAMA SALES', 'SALESMAN', 'SALES NAME', 'PRAMUNIAGA', 'PEGAWAI'])]
                k_cols = [c_ for c_, v_ in enumerate(row_) if v_ and 'KOOR' in v_]
                if not s_cols or not k_cols: continue
                d_cols = [c_ for c_, v_ in enumerate(row_) if v_ and any(k_ in v_ for k_ in ['DEALER', 'CABANG', 'OUTLET', 'POINT NAME'])]
                for sc_ in s_cols:
                    kc_ = min(k_cols, key=lambda c_: abs(c_ - sc_))
                    if abs(kc_ - sc_) > 4: continue
                    dc_ = min(d_cols, key=lambda c_: abs(c_ - sc_)) if d_cols else None
                    sv_, kv_ = df_x.iloc[r_ + 1:, sc_].tolist(), df_x.iloc[r_ + 1:, kc_].tolist()
                    dv_ = df_x.iloc[r_ + 1:, dc_].tolist() if dc_ is not None else [None] * len(sv_)
                    for sm_, kr_, dl_ in zip(sv_, kv_, dv_):
                        sm_, kr_ = clean_str(sm_), clean_str(kr_)
                        if sm_ and sm_ not in ('NAN', 'NONE') and kr_ and kr_ not in ('NAN', 'NONE', '-', 'LAIN-LAIN'): out_.append((sm_, kr_, clean_str(dl_)))
            return out_
        if df_lk.shape[1] > 31:   # dealer di luar 7 inti: Data Lookup kolom AE (nama salesman) -> kolom AF (koordinator)
            for sm_, kr_ in zip(df_lk.iloc[:, 30].tolist(), df_lk.iloc[:, 31].tolist()):
                sm_, kr_ = clean_str(sm_), clean_str(kr_)
                if (sm_ and kr_ and sm_ not in ('NAN', 'NONE') and kr_ not in ('NAN', 'NONE', '-', 'LAIN-LAIN')
                        and 'KOOR' not in kr_ and not sm_.startswith(('SALESMAN', 'NAMA SALES'))):
                    mapping_salesman_koor.setdefault(sm_, kr_)
        for sh_ in _lk_names:
            df_sh = df_lk if sh_ == sh_lk else _lk_sheets[sh_]
            for sm_, kr_, dl_ in _scan_lookup_sales(df_sh):
                mapping_salesman_koor.setdefault(sm_, kr_)
                _nd_ = normalize_dealer_name(dl_) if (dl_ and dl_ not in ('NAN', 'NONE')) else ''
                if _nd_ and is_dealer_name(_nd_): mapping_salesman_koor_dlr.setdefault((alnum_str(sm_), _nd_), kr_)
    except Exception as e_sc: st.warning(f'Pemindaian tabel Salesman/Koordinator pada Data Lookup tidak lengkap: {e_sc}')

unmapped_types_all, sales_tanpa_koor, sales_tanpa_koor_db, sales_tanpa_koor_spk = set(), set(), set(), set()

_tick('lookup + mapping')
def apply_koor_dealer_aware(df, koor_col_name='Koor'):
    """URUTAN LOOKUP: (1) dealer sudah ditentukan dari kode dealer / Point Code, (2) baru nama salesman di-lookup ke koordinatornya PADA DEALER ITU.
    Bila lookup memuat salesman yang sama di beberapa dealer, koordinator yang dipakai adalah koordinator di dealer baris tersebut (bukan yang terakhir terbaca)."""
    if df is None or df.empty or not mapping_salesman_koor_dlr or 'Salesman_Clean' not in df.columns or koor_col_name not in df.columns: return df
    dcol = next((c_ for c_ in ('Nama_Dealer_Clean', 'Nama Dealer', 'Nama_Dealer_SPK', 'Dealer') if c_ in df.columns), None)
    if dcol is None: return df
    cache_ = {}
    def _kr(sm_, dl_, old_):
        if sm_ is None or (isinstance(sm_, float) and pd.isna(sm_)): return old_
        k_ = (alnum_str(sm_), str(dl_))
        if k_ not in cache_:
            v_ = mapping_salesman_koor_dlr.get(k_) or mapping_salesman_koor_dlr.get((k_[0], normalize_dealer_name(dl_)))
            cache_[k_] = clean_str(v_) if v_ else ''
        return cache_[k_] or old_
    df[koor_col_name] = [_kr(s_, d_, o_) for s_, d_, o_ in zip(df['Salesman_Clean'], df[dcol], df[koor_col_name])]
    return df

def assign_koor_and_sales(df, col_idx_override=None, tracker=None, koor_col_name='Koor'):
    if df is None: return df
    if df.empty:
        df['Salesman_Clean'], df[koor_col_name] = None, 'LAIN-LAIN'
        return df
    cu = [str(c).strip().upper() for c in df.columns]
    ign_col_kw = {'CUSTOMER', 'KONSUMEN', 'PELANGGAN', 'RATING', 'REVIEW', 'STAR', 'BINTANG', 'SCORE', 'NILAI', 'KOMENTAR', 'TANGGAL', 'DATE', 'KODE', 'PHONE', 'TELP', 'ALAMAT'}
    sc_name = df.columns[col_idx_override] if (col_idx_override is not None and df.shape[1] > col_idx_override) else None
    if sc_name is None:
        valid_cands = [x for x in ['NAMA PEGAWAI', 'NAMA SALES', 'NAMA PRAMUNIAGA', 'SALESMAN', 'PRAMUNIAGA', 'SALES', 'SALES NAME', 'NAMA SALESMAN', 'SALES PERSON', 'SALESPERSON', 'PIC', 'EMPLOYEE NAME', 'SALESMAN NAME', 'CREATED BY', 'USER INPUT'] if x in cu]
        if valid_cands: sc_name = df.columns[cu.index(valid_cands[0])]
    if sc_name is None:
        # Search columns that don't match ignored keywords
        for i, c_str in enumerate(cu):
            if not any(kw in c_str for kw in ign_col_kw) and any(k in c_str for k in ['NAMA', 'SALES', 'PEGAWAI', 'PRAMUNIAGA', 'PIC']):
                sc_name = df.columns[i]
                break
    if sc_name is not None:
        s_s = df[sc_name].iloc[:, 0] if isinstance(df[sc_name], pd.DataFrame) else df[sc_name]
        s_cl = s_s.astype(str).str.split().str.join(' ').str.upper()
        df['Salesman_Clean'] = s_cl.where(~s_cl.isin(['NAN', 'NONE', '', 'NA', '-', 'TOTAL', 'JUMLAH']), None)
        import difflib
        _an_kr = {alnum_str(k_): v_ for k_, v_ in mapping_salesman_koor.items() if alnum_str(k_)}
        _an_keys, _fz_cache = list(_an_kr.keys()), {}
        def _koor_toleran(s):   # 1) abaikan spasi/tanda baca  2) nama sangat mirip (>= 92%)
            a_ = alnum_str(s)
            if a_ in _an_kr: return _an_kr[a_]
            if len(a_) < 6 or not _an_keys: return ''
            if a_ not in _fz_cache:
                m_ = difflib.get_close_matches(a_, _an_keys, n=1, cutoff=0.92)
                _fz_cache[a_] = _an_kr[m_[0]] if m_ else ''
            return _fz_cache[a_]
        def map_kr(s):
            if s and pd.notna(s):
                kr_val = clean_str(mapping_salesman_koor.get(s, '')) if mapping_salesman_koor else ''
                if not kr_val or kr_val in ['NAN', 'NONE', '-', 'LAIN-LAIN']: kr_val = clean_str(_koor_toleran(s))
                if not kr_val or kr_val in ['NAN', 'NONE', '-', 'LAIN-LAIN']:
                    if tracker is not None: tracker.add(s)
                    return 'LAIN-LAIN'
                return kr_val
            return 'LAIN-LAIN'
        df[koor_col_name] = _memo_apply(df['Salesman_Clean'], map_kr)
        def _is_fz(s):   # True bila koordinator berasal dari kemiripan nama >= 92% (bukan nama persis / tanpa spasi di Lookup)
            if not s or pd.isna(s): return False
            if clean_str(mapping_salesman_koor.get(s, '')) not in ('', 'NAN', 'NONE', '-', 'LAIN-LAIN'): return False
            a_ = alnum_str(s)
            return (a_ not in _an_kr) and bool(_fz_cache.get(a_))
        df['_koor_fz'] = _memo_apply(df['Salesman_Clean'], _is_fz)
        df = apply_koor_dealer_aware(df, koor_col_name)   # koordinator disesuaikan dengan dealer baris (dealer lebih dulu, salesman → koordinator kemudian)
    else: df['Salesman_Clean'], df[koor_col_name] = None, 'LAIN-LAIN'
    return df

def _nrm_dlr(x): return re.sub(r'\s+', ' ', str(x).strip().upper())
mapping_dealer_status, mapping_dealer_kota, mapping_dealer_spv = {}, {}, {}
if path_lookup:   # Data Lookup kolom NAMA DEALER | STATUS | KOTA (AL:AN) -> otomatis ditambahkan ke file Faktur
    try:
        _found_sk = False
        for r_i in range(min(60, len(df_lk))):
            for c_i in range(df_lk.shape[1] - 2):
                if _nrm_dlr(df_lk.iloc[r_i, c_i]) == 'NAMA DEALER' and _nrm_dlr(df_lk.iloc[r_i, c_i + 1]) == 'STATUS' and _nrm_dlr(df_lk.iloc[r_i, c_i + 2]) == 'KOTA':
                    for r_j in range(r_i + 1, len(df_lk)):
                        nm_j = _nrm_dlr(df_lk.iloc[r_j, c_i])
                        if not nm_j or nm_j in ('NAN', 'NONE'): continue
                        st_j, kt_j = _nrm_dlr(df_lk.iloc[r_j, c_i + 1]), _nrm_dlr(df_lk.iloc[r_j, c_i + 2])
                        if st_j not in ('', 'NAN', 'NONE'): mapping_dealer_status[nm_j] = st_j
                        if kt_j not in ('', 'NAN', 'NONE'): mapping_dealer_kota[nm_j] = kt_j
                        if c_i + 3 < df_lk.shape[1] and _nrm_dlr(df_lk.iloc[r_i, c_i + 3]) == 'SPV':   # kolom AO = SPV (YONI / EGI / TEDDY)
                            sp_j = _nrm_dlr(df_lk.iloc[r_j, c_i + 3])
                            if sp_j not in ('', 'NAN', 'NONE'): mapping_dealer_spv[nm_j] = sp_j
                    _found_sk = True; break
            if _found_sk: break
    except Exception as e_sk: st.warning(f'Status/Kota dealer pada Data Lookup tidak terbaca: {e_sk}')
def is_mds_dealer(n_):
    """Dealer dianalisa hanya bila STATUS = MDS di Data Lookup (kolom AM). Dealer yang belum ada di lookup: SIP / SENTRAL YAMAHA dianggap MDS."""
    k_ = _nrm_dlr(n_) if n_ is not None else ''
    if not k_ or k_ in ('NAN', 'NONE'): return False
    st_ = mapping_dealer_status.get(k_)
    if st_: return st_ == 'MDS'
    return k_.startswith('SIP') or k_.startswith('SENTRAL YAMAHA')
COL_STATUS, COL_KOTA = 'STATUS', 'KOTA'
def add_status_kota(df_x):
    """Tambah kolom STATUS (MDS / DEALER) & KOTA ke faktur berdasar Data Lookup (AL:AN). Dealer SIP/SENTRAL YAMAHA yang belum ada di lookup otomatis = MDS."""
    global COL_STATUS, COL_KOTA
    if df_x is None or df_x.empty or 'Nama Dealer' not in df_x.columns: return df_x
    df_x = df_x.copy()
    COL_STATUS = 'STATUS' if 'STATUS' not in df_x.columns else 'STATUS DEALER'
    COL_KOTA = 'KOTA' if 'KOTA' not in df_x.columns else 'KOTA DEALER'
    key_x = df_x['Nama Dealer'].astype(str).map(_nrm_dlr)
    df_x[COL_STATUS] = key_x.map(lambda k_: mapping_dealer_status.get(k_) or ('MDS' if (k_.startswith('SIP') or k_.startswith('SENTRAL YAMAHA')) else 'DEALER'))
    df_x[COL_KOTA] = key_x.map(lambda k_: mapping_dealer_kota.get(k_, '-'))
    return df_x

def lookup_dealer_name(val):
    """Samakan penamaan dealer dengan Data Lookup (mapping nama dealer). Bila tidak ada di lookup, nama aslinya dipertahankan."""
    k_ = clean_str(val)
    if not k_ or k_ in ('NAN', 'NONE') or k_ in daftar_dealer: return val
    m_ = mapping_dealer_spk.get(k_) or mapping_dealer_spk.get(alnum_str(k_))
    return m_ if m_ else val

df_faktur, df_faktur_all, df_faktur_kontribusi = None, None, None   # df_faktur_kontribusi = SEMUA dealer, hanya untuk pie kontribusi di tab Penjualan
if path_faktur:
    try:
        df_faktur_raw = _faktur_base(path_faktur, get_file_mtime(path_faktur))   # baca + tanggal + leasing: ter-cache
        if 'Nama Dealer' in df_faktur_raw.columns: df_faktur_raw['Nama Dealer'] = df_faktur_raw['Nama Dealer'].map(lookup_dealer_name)
        df_faktur_raw = add_status_kota(df_faktur_raw)
        df_faktur_kontribusi = assign_koor_and_sales(assign_type_from_lookup(df_faktur_raw.copy(), mapping_type_lookup, mapping_type_lookup_nospace, unmapped_types_all), tracker=None)   # semua dealer (hanya untuk kontribusi)
        _m_mds_f = df_faktur_raw['Nama Dealer'].map(is_mds_dealer).values if 'Nama Dealer' in df_faktur_raw.columns else pd.Series(True, index=df_faktur_raw.index).values
        df_faktur_all = df_faktur_kontribusi[_m_mds_f].reset_index(drop=True)   # analisa: hanya dealer berstatus MDS
        df_faktur = df_faktur_raw[_m_mds_f].reset_index(drop=True)
        df_faktur = assign_koor_and_sales(assign_type_from_lookup(df_faktur, mapping_type_lookup, mapping_type_lookup_nospace, unmapped_types_all), tracker=sales_tanpa_koor)
    except Exception as e: st.error(f'Error Faktur: {e}')

_tick('faktur')
df_nota = None
if path_nota:
    try:
        df_nota = _nota_base(path_nota, get_file_mtime(path_nota))   # baca + tanggal: ter-cache
        cd = 'Nama Dealer' if 'Nama Dealer' in df_nota.columns else ('Dealer' if 'Dealer' in df_nota.columns else None)
        if cd: df_nota[cd] = df_nota[cd].map(lookup_dealer_name); df_nota = df_nota[df_nota[cd].map(is_mds_dealer)].reset_index(drop=True)   # hanya dealer MDS
        df_nota = assign_koor_and_sales(assign_type_from_lookup(df_nota, mapping_type_lookup, mapping_type_lookup_nospace, unmapped_types_all), tracker=sales_tanpa_koor)
    except Exception as e: st.error(f'Error Nota: {e}')

_tick('nota')
df_database = None
DB_DEDUP_REMOVED = 0
if paths_database:
    l_db = []
    for p_db_ in paths_database:   # type motor = Database kolom L -> Data Lookup kolom A & B
        d_db_ = assign_type_from_lookup(read_single_db_file(p_db_), mapping_type_lookup, mapping_type_lookup_nospace, unmapped_types_all, col_idx=11)
        if not d_db_.empty:
            d_db_['File_Database'] = os.path.basename(p_db_); d_db_['_src'] = len(l_db); l_db.append(d_db_)   # nama file asal (untuk cek & hapus data ganda antar file)
    if l_db:
        _db_cat = pd.concat(l_db, ignore_index=True)
        # Baris yang sama (Customer Name + KTP + Prospect Date + Point Code + Salesman) yang muncul di LEBIH DARI SATU FILE hanya dihitung sekali (versi file terakhir) -> mencegah DB ganda saat file kumulatif / file sub-titik ikut tersimpan
        _kc_up = {str(c_).strip().upper(): c_ for c_ in _db_cat.columns}
        _kc_dup = [_kc_up[k_] for k_ in ('CUSTOMER NAME', 'KTP NO.', 'PROSPECT DATE', 'POINT CODE', 'SALESMAN') if k_ in _kc_up]
        DB_DEDUP_REMOVED = 0
        if len(l_db) > 1 and len(_kc_dup) >= 3:
            _n_before = len(_db_cat)
            _db_cat = _db_cat[_db_cat['_src'] == _db_cat.groupby(_kc_dup, dropna=False)['_src'].transform('max')].reset_index(drop=True)
            DB_DEDUP_REMOVED = _n_before - len(_db_cat)
        _ac_ok = _db_cat.shape[1] > 28 and str(_db_cat.columns[28]).strip().upper() in ('SALESMAN', 'SALESMAN NAME', 'NAMA SALES', 'NAMA SALESMAN')   # kolom AC file Database
        df_database = assign_koor_and_sales(_db_cat, col_idx_override=(28 if _ac_ok else None), tracker=sales_tanpa_koor_db)
# ---- Lookup Point Code (kolom J file Database) -> Nama Dealer: Data Lookup kolom V (Point Code) & kolom X (Dealer) ----
def _pc_key(x_):
    """Kunci Point Code: buang spasi, huruf besar, dan akhiran '.0' (angka Excel 12345.0 = 12345)."""
    s_ = re.sub(r'\s+', '', str(x_).replace('\u2013', '-').replace('\u2014', '-').replace('\u2212', '-')).upper()   # samakan – — − menjadi '-'
    return s_[:-2] if s_.endswith('.0') else s_
def _pc_dealer_norm(n_):
    """Samakan nama dealer hasil lookup dengan nama baku di aplikasi (SIP BALUNG, SIP BONDOWOSO, SIP NANGKAAN, SENTRAL YAMAHA JEMBER, dst)."""
    s_ = clean_str(n_); u_ = re.sub(r'[^A-Z0-9]', '', s_)
    if not s_ or s_ in ('NAN', 'NONE'): return ''
    for k_, v_ in (('BALUNG', 'SIP BALUNG'), ('BONDOWOSO', 'SIP BONDOWOSO'), ('NANGKAAN', 'SIP NANGKAAN'), ('BESUKI', 'SIP BESUKI')):
        if k_ in u_: return v_
    if 'SENTRAL' in u_: return 'SENTRAL YAMAHA JEMBER'
    return normalize_dealer_name(s_)
mapping_point_code = {}
PC_CONFLICT = []   # Point Code yang di lookup punya >1 dealer berbeda (yang dipakai = kemunculan pertama)
try:
    if 'df_lk' in globals() and df_lk is not None and df_lk.shape[1] > 23:
        for _v_pc, _x_pc in zip(df_lk.iloc[:, 21], df_lk.iloc[:, 23]):   # kolom V = Point Code, kolom X = Dealer
            if pd.notna(_v_pc) and pd.notna(_x_pc):
                _k_pc, _d_pc = _pc_key(_v_pc), _pc_dealer_norm(_x_pc)
                if _k_pc and _d_pc and _k_pc not in ('NAN', 'NONE', 'POINTCODE'):
                    if _k_pc in mapping_point_code and mapping_point_code[_k_pc] != _d_pc: PC_CONFLICT.append((_k_pc, mapping_point_code[_k_pc], _d_pc))
                    mapping_point_code.setdefault(_k_pc, _d_pc)
except Exception: mapping_point_code = {}
if df_database is not None and not df_database.empty and 'Nama_Dealer_Clean' in df_database.columns and 'Dealer_File_Asal' not in df_database.columns:
    df_database['Dealer_File_Asal'] = df_database['Nama_Dealer_Clean']   # dealer menurut nama file (untuk rekonsiliasi)
def _db_apply_pointcode(df_database):
    """Pemecahan dealer via Point Code (kolom J Database → Data Lookup V/X) + override koordinator. Dipakai Database bulan ini & bulan lalu."""
    if not (mapping_point_code and df_database is not None and not df_database.empty and 'Nama_Dealer_Clean' in df_database.columns): return df_database
    _pc_col = next((c_ for c_ in df_database.columns if str(c_).strip().upper() == 'POINT CODE'), (df_database.columns[9] if df_database.shape[1] > 9 else None))   # kolom J
    if _pc_col is not None:
        _pc_ser = df_database[_pc_col]
        if isinstance(_pc_ser, pd.DataFrame): _pc_ser = _pc_ser.iloc[:, 0]
        _pc_dlr = _pc_ser.map(lambda v_: mapping_point_code.get(_pc_key(v_)) if pd.notna(v_) else None)
        # Aturan pemecahan: baris di file SENTRAL yang Point Code-nya SIP BALUNG -> SIP BALUNG (Sentral otomatis berkurang);
        # baris di file NANGKAAN yang Point Code-nya SIP BONDOWOSO -> SIP BONDOWOSO (Nangkaan otomatis berkurang). Tanpa kecocokan tetap dari nama file.
        _asal = df_database['Dealer_File_Asal']
        _pn_col = next((c_ for c_ in df_database.columns if str(c_).strip().upper() == 'POINT NAME'), (df_database.columns[10] if df_database.shape[1] > 10 else None))   # kolom K
        _pn_ser = df_database[_pn_col] if _pn_col is not None else pd.Series('', index=df_database.index)
        if isinstance(_pn_ser, pd.DataFrame): _pn_ser = _pn_ser.iloc[:, 0]
        _pn_u = _pn_ser.astype(str).str.upper()
        _pc_str = _pc_ser.astype(str).map(_pc_key)
        # File SENTRAL, NANGKAAN & PANJI: HANYA baris Balung / Bondowoso / Besuki yang dipisah; seluruh baris lain (Mother Shop, NEQ Puger, dst) tetap di file asalnya.
        _is_balung = (_pc_dlr == 'SIP BALUNG') | _pn_u.str.contains('BALUNG', na=False) | (_pc_str == 'EA05001-02')
        _is_bwso = (_pc_dlr == 'SIP BONDOWOSO') | _pn_u.str.contains('BONDOWOSO', na=False)
        _is_besuki = (_pc_dlr == 'SIP BESUKI') | _pn_u.str.contains('BESUKI', na=False)
        _m_sentral, _m_nangkaan, _m_panji = (_asal == 'SENTRAL YAMAHA JEMBER'), (_asal == 'SIP NANGKAAN'), (_asal == 'SIP PANJI')
        _new = _pc_dlr.where(_pc_dlr.notna(), _asal)   # SEMUA file sama: dealer = Point Code (kolom J Database) -> Data Lookup kolom V (Point Code) & X (Dealer); tanpa kecocokan = nama file
        _new = _new.mask(_pc_dlr.isna() & _m_sentral & _is_balung, 'SIP BALUNG').mask(_pc_dlr.isna() & _m_nangkaan & _is_bwso, 'SIP BONDOWOSO').mask(_pc_dlr.isna() & _m_panji & _is_besuki, 'SIP BESUKI')   # cadangan bila Point Code belum ada di lookup
        df_database['Nama_Dealer_Clean'] = _new
        df_database = apply_koor_dealer_aware(df_database, 'Koor')   # dealer sudah final dari Point Code → lookup ulang salesman ke koordinator pada dealer tsb
        # Koordinator SIP BONDOWOSO yang salesmannya menginput memakai Point Code Mother Shop Nangkaan (9RJ002) → barisnya dihitung ke SIP BONDOWOSO (Nangkaan hanya Counter Nangkaan & Ade Riswanto)
        _KOOR_DLR_OVR = {'BERTUS PRIBADI': 'SIP BONDOWOSO', 'EDY SUSANTO': 'SIP BONDOWOSO'}
        _m_ovr = (df_database['Nama_Dealer_Clean'] == 'SIP NANGKAAN') & df_database['Koor'].isin(list(_KOOR_DLR_OVR))
        if _m_ovr.any(): df_database.loc[_m_ovr, 'Nama_Dealer_Clean'] = df_database.loc[_m_ovr, 'Koor'].map(_KOOR_DLR_OVR)
    return df_database
if mapping_point_code and df_database is not None and not df_database.empty and 'Nama_Dealer_Clean' in df_database.columns: df_database = _db_apply_pointcode(df_database)
df_database_unfiltered = df_database   # semua dealer (hanya untuk cek pemecahan Point Code)
if df_database is not None and not df_database.empty and 'Nama_Dealer_Clean' in df_database.columns:
    df_database = df_database[df_database['Nama_Dealer_Clean'].map(is_mds_dealer)].reset_index(drop=True)   # analisa: hanya dealer MDS
df_database = filter_by_employee(df_database, 'Database')   # salesman yang tidak ada di file Employee tidak ikut dihitung (KPI, Benchmark, MP, dll.)
df_database_alldlr = df_database

# ---- Database BULAN LALU: alur sama dengan Database bulan ini (baca → type lookup → buang baris ganda antar file → salesman/koordinator → dealer via Point Code → hanya dealer MDS) ----
df_database_lm_alldlr = None
paths_database_lm = get_saved_database_lm_paths()
if paths_database_lm:
    try:
        _l_lm = []
        for _p_lm in paths_database_lm:
            _d_lm = assign_type_from_lookup(read_single_db_file(_p_lm), mapping_type_lookup, mapping_type_lookup_nospace, set(), col_idx=11)
            if not _d_lm.empty:
                _d_lm['File_Database'] = os.path.basename(_p_lm); _d_lm['_src'] = len(_l_lm); _l_lm.append(_d_lm)
        if _l_lm:
            _c_lm = pd.concat(_l_lm, ignore_index=True)
            _kc_lm = {str(c_).strip().upper(): c_ for c_ in _c_lm.columns}
            _kd_lm = [_kc_lm[k_] for k_ in ('CUSTOMER NAME', 'KTP NO.', 'PROSPECT DATE', 'POINT CODE', 'SALESMAN') if k_ in _kc_lm]
            if len(_l_lm) > 1 and len(_kd_lm) >= 3:
                _c_lm = _c_lm[_c_lm['_src'] == _c_lm.groupby(_kd_lm, dropna=False)['_src'].transform('max')].reset_index(drop=True)
            _ac_lm = _c_lm.shape[1] > 28 and str(_c_lm.columns[28]).strip().upper() in ('SALESMAN', 'SALESMAN NAME', 'NAMA SALES', 'NAMA SALESMAN')
            _x_lm = assign_koor_and_sales(_c_lm, col_idx_override=(28 if _ac_lm else None), tracker=set())
            _x_lm = _db_apply_pointcode(_x_lm)
            if _x_lm is not None and not _x_lm.empty and 'Nama_Dealer_Clean' in _x_lm.columns:
                df_database_lm_alldlr = filter_by_employee(_x_lm[_x_lm['Nama_Dealer_Clean'].map(is_mds_dealer)].reset_index(drop=True), 'Database bulan lalu')
    except Exception as _e_lm: st.warning(f'Database bulan lalu gagal dibaca: {_e_lm}')


def strip_sub_code(v):
    """Buang kode di depan nama sub prospect (mis. '03 - Pameran' / 'EV01: Pameran' -> 'PAMERAN')."""
    t = clean_str(v)
    t2 = re.sub(r'^[\[\(]?[A-Z]{0,5}[-_./]?\d+[A-Z0-9._/-]*[\]\)]?\s*[-–:.)|]\s*', '', t).strip()
    t2 = t2 or re.sub(r'^[\[\(]?[A-Z]{0,5}[-_./]?\d+[A-Z0-9._/-]*[\]\)]?\s+', '', t).strip()
    return t2 or t

def ktp_norm(v):
    if v is None or (not isinstance(v, str) and pd.isna(v)): return ''
    t = str(v).strip()
    if t.endswith('.0'): t = t[:-2]
    t = re.sub(r'\D', '', t)
    return t if len(t) >= 10 else ''

# Kolom STU otomatis di Database: KTP (kolom C Database) dicocokkan dengan KTP kolom I file Faktur -> keterangan 'STU'
def _tandai_stu(df_d):
    """Kolom STU: KTP kolom C Database ditemukan di KTP kolom I Faktur (acuan seluruh dashboard).
    Kolom STU_AKT (hanya sub menu AKTIFITAS): pencocokan SATU-KE-SATU dengan baris Faktur -> KTP dulu, lalu nama konsumen pada dealer yang sama;
    tiap baris Faktur hanya boleh dipakai satu baris Database (yang paling awal), jadi jumlah STU Aktifitas tidak pernah melebihi jumlah Faktur."""
    if df_d is None or df_d.empty: return
    df_d['STU'] = ''
    if df_d.shape[1] > 2 and df_faktur_all is not None and not df_faktur_all.empty and df_faktur_all.shape[1] > 8:
        _ktp_fak = set(k for k in df_faktur_all.iloc[:, 8].apply(ktp_norm) if k)
        _ktp_db = df_d.iloc[:, 2].apply(ktp_norm)
        df_d['STU'] = ['STU' if (k and k in _ktp_fak) else '' for k in _ktp_db]   # acuan umum dashboard: KTP vs file Faktur
        df_d['STU_AKT'] = df_d['STU']
        try:
            def _nm_key(v_):
                t_ = re.sub(r'[^A-Z0-9 ]', ' ', str(v_ if v_ is not None else '').upper()); t_ = re.sub(r'\s+', ' ', t_).strip()
                return t_ if (len(t_) >= 3 and t_ not in ('NAN', 'NONE', 'NULL')) else ''
            def _nm_col(df_x, cands):
                cu_ = [re.sub(r'[^A-Z0-9]', '', str(c_).upper()) for c_ in df_x.columns]
                for c_ in cands:
                    if c_ in cu_: return df_x.columns[cu_.index(c_)]
                return None
            _cands = ['NAMAKONSUMEN', 'NAMACUSTOMER', 'CUSTOMERNAME', 'NAMAPELANGGAN', 'NAMAPEMBELI', 'NAMAPEMILIK', 'NAMASTNK', 'NAMAKONSUMENSTNK', 'KONSUMEN', 'CUSTOMER', 'PEMBELI']
            _cf = 'Nama_Konsumen_Clean' if 'Nama_Konsumen_Clean' in df_faktur_all.columns else _nm_col(df_faktur_all, _cands)
            _cd = _nm_col(df_d, _cands)
            _use_dl = ('Nama Dealer' in df_faktur_all.columns) and ('Nama_Dealer_Clean' in df_d.columns)
            _use_bt = all(c_ in df_faktur_all.columns for c_ in ('bulan', 'tahun')) and all(c_ in df_d.columns for c_ in ('bulan', 'tahun'))   # Faktur & Database pada bulan yang sama
            _dk = lambda d_: _nrm_dlr(d_) if _use_dl else ''
            _bk = (lambda b_, t_: (safe_int(b_), safe_int(t_))) if _use_bt else (lambda b_, t_: 0)
            _fk = df_faktur_all.iloc[:, 8].apply(ktp_norm).tolist()
            _fn = df_faktur_all[_cf].map(_nm_key).tolist() if _cf is not None else [''] * len(df_faktur_all)
            _fd = df_faktur_all['Nama Dealer'].tolist() if _use_dl else [''] * len(df_faktur_all)
            _fb = list(zip(df_faktur_all['bulan'], df_faktur_all['tahun'])) if _use_bt else [(0, 0)] * len(df_faktur_all)
            _q_ktp, _q_nm = {}, {}
            for i_ in range(len(df_faktur_all)):
                bt_ = _bk(*_fb[i_])
                if _fk[i_]: _q_ktp.setdefault((_fk[i_], bt_), []).append(i_)
                if _fn[i_]: _q_nm.setdefault((_dk(_fd[i_]), _fn[i_], bt_), []).append(i_)
            _used = set()
            _dn = df_d[_cd].map(_nm_key).tolist() if _cd is not None else [''] * len(df_d)
            _dd_ = df_d['Nama_Dealer_Clean'].tolist() if _use_dl else [''] * len(df_d)
            _db_ = list(zip(df_d['bulan'], df_d['tahun'])) if _use_bt else [(0, 0)] * len(df_d)
            _dh = pd.to_numeric(df_d['hari'], errors='coerce').fillna(99).tolist() if 'hari' in df_d.columns else [0] * len(df_d)
            _kd_ = _ktp_db.tolist()
            _ord = sorted(range(len(df_d)), key=lambda i_: (_bk(*_db_[i_]), _dh[i_], i_))   # Database paling awal diprioritaskan
            _res = [''] * len(df_d)
            def _take(q_, key_):
                for j_ in q_.get(key_, []):
                    if j_ not in _used: _used.add(j_); return True
                return False
            for i_ in _ord:   # tahap 1: KTP
                if _kd_[i_] and _take(_q_ktp, (_kd_[i_], _bk(*_db_[i_]))): _res[i_] = 'STU'
            for i_ in _ord:   # tahap 2: nama konsumen + dealer yang sama
                if not _res[i_] and _dn[i_] and _take(_q_nm, (_dk(_dd_[i_]), _dn[i_], _bk(*_db_[i_]))): _res[i_] = 'STU'
            df_d['STU_AKT'] = _res
        except Exception:
            df_d['STU_AKT'] = df_d['STU']   # bila pencocokan gagal, pakai acuan KTP biasa

_tandai_stu(df_database)
if df_database_alldlr is not None and df_database_alldlr is not df_database: _tandai_stu(df_database_alldlr)   # database semua dealer (Dashboard Dealer) juga perlu kolom STU

_tick('database + STU')
df_spk = None
if path_spk:
    try:
        df_sr = _spk_raw(path_spk, get_file_mtime(path_spk))   # ter-cache
        if df_sr is not None and not df_sr.empty:
            hi = next((r for r in range(min(25, len(df_sr))) if len([v for v in df_sr.iloc[r].values if pd.notna(v)]) >= 4 and any(k in ' '.join(clean_str(v) for v in df_sr.iloc[r].values if pd.notna(v)) for k in ['NAMA DEALER', 'NO TRANSAKSI', 'TGL', 'LEASING', 'STATUS'])), 0)
            df_spk = df_sr.iloc[hi + 1:].copy()
            df_spk.columns = make_unique_columns([str(c).strip() for c in df_sr.iloc[hi].values])
            df_spk = df_spk.dropna(how='all').reset_index(drop=True)
            df_spk['Nama_Dealer_SPK'] = df_spk.iloc[:, 3].apply(lambda x: mapping_dealer_spk.get(clean_str(x), mapping_dealer_spk.get(normalize_dealer_name(x), normalize_dealer_name(x)))) if df_spk.shape[1] > 3 else 'TIDAK DIKETAHUI'
            df_spk = df_spk[~df_spk['Nama_Dealer_SPK'].astype(str).str.strip().str.upper().isin(['', 'NAN', 'NONE'])].reset_index(drop=True)   # semua dealer diproses sama
            df_spk['Leasing_SPK_Clean'] = df_spk.iloc[:, 16].apply(normalize_leasing_val) if df_spk.shape[1] > 16 else ''
            df_spk['Alasan_Reject_Clean'] = df_spk.iloc[:, 18].apply(lambda x: clean_str(x) if clean_str(x) not in ['', 'NAN', 'NONE', '-'] else 'TANPA KETERANGAN') if df_spk.shape[1] > 18 else 'TANPA KETERANGAN'
            if df_spk.shape[1] > 17:
                df_spk['Status_SPK_Clean'] = df_spk.iloc[:, 17].apply(clean_str)
                df_spk = df_spk[df_spk['Status_SPK_Clean'].isin(['DISETUJUI', 'DITOLAK', 'TERBUKA'])].reset_index(drop=True)
            else: df_spk['Status_SPK_Clean'] = ''
            # SPK = isi file SPK berstatus DISETUJUI / DITOLAK / TERBUKA. SPK tunai (leasing CASH/TUNAI) dan SPK batal TIDAK dihitung di tabel mana pun.
            _m_spk_ok = (df_spk['Leasing_SPK_Clean'] != 'CASH')
            if df_spk.shape[1] > 16: _m_spk_ok &= ~df_spk.iloc[:, 16].astype(str).str.upper().str.contains('BATAL|CANCEL', regex=True, na=False)
            df_spk = df_spk[_m_spk_ok].reset_index(drop=True)
            if df_spk.shape[1] > 5:
                df_spk['Tanggal_Parsed'] = smart_parse_datetime(df_spk.iloc[:, 5])
                df_spk['bulan'], df_spk['hari'], df_spk['tahun'] = df_spk['Tanggal_Parsed'].dt.month, df_spk['Tanggal_Parsed'].dt.day, df_spk['Tanggal_Parsed'].dt.year
            df_spk = assign_type_from_lookup(assign_koor_and_sales(df_spk, col_idx_override=25, tracker=sales_tanpa_koor_spk, koor_col_name='Koor_SPK'), mapping_type_lookup, mapping_type_lookup_nospace, unmapped_types_all)
    except Exception as e: st.error(f'Error SPK: {e}')
if df_spk is not None and not df_spk.empty and 'Nama_Dealer_SPK' in df_spk.columns:
    df_spk = df_spk[df_spk['Nama_Dealer_SPK'].map(is_mds_dealer)].reset_index(drop=True)   # analisa: hanya dealer MDS
df_spk_alldlr = df_spk

# Lengkapi mapping_salesman_dealer dan mapping_koor_dealer dari seluruh sumber data (Database, Faktur, Nota, SPK)

# ---- KUNCI KOORDINATOR -> DEALER ----
# File Database Sentral memuat Balung, Nangkaan memuat Bondowoso, Panji memuat Besuki. Koordinator di bawah ini HANYA boleh muncul di dealer yang ditulis
# (nama dicocokkan longgar, mis. SUYUT / SUYUTH GARBI). Baris koordinator tsb di dealer mana pun otomatis dipindah ke dealer kuncinya. Tambah baris baru di sini bila perlu.
KOOR_DEALER_LOCK = [(('SUYUT', 'GARBI'), 'SIP BALUNG'), (('COUNTER', 'BESUKI'), 'SIP BESUKI'), (('ADI', 'MOKHTAR'), 'SIP BESUKI')]   # Counter Besuki & Adi Mokhtar hanya boleh di SIP BESUKI (walau Point Code / file Faktur-SPK-nya Panji)
def _koor_lock_dealer(koor_val):
    u_ = re.sub(r'[^A-Z0-9 ]', '', str(koor_val).upper())
    for kws_, dlr_ in KOOR_DEALER_LOCK:
        if all(k_ in u_ for k_ in kws_): return dlr_
    return None
def apply_koor_dealer_lock(df_x, dlr_col, koor_col='Koor'):
    """Pindahkan baris Koordinator terkunci ke dealer kuncinya (Suyut Garbi hanya di SIP BALUNG)."""
    if df_x is None or not hasattr(df_x, 'columns') or df_x.empty or dlr_col not in df_x.columns or koor_col not in df_x.columns: return df_x
    kr_ = df_x[koor_col].map(_koor_lock_dealer)
    m_ = kr_.notna()
    if '_koor_fz' in df_x.columns:   # koordinator dari nama MIRIP (mis. FAISOL ≈ FAIZOL): jangan memindah dealer. Bila dealer baris (hasil Point Code) beda dengan dealer kunci koordinator → koordinator dibatalkan.
        fz_ = df_x['_koor_fz'].fillna(False).astype(bool); pj_ = (df_x[dlr_col] == 'SIP PANJI') & (kr_ == 'SIP BESUKI')   # file Panji memang memuat baris Besuki → tetap seperti semula
        bad_ = m_ & fz_ & (kr_ != df_x[dlr_col]) & ~pj_
        if bad_.any(): df_x.loc[bad_, koor_col] = 'LAIN-LAIN'
        m_ = m_ & (~fz_ | pj_)
    if m_.any(): df_x.loc[m_, dlr_col] = kr_[m_]
    return df_x
for _lk_df, _lk_dc, _lk_kc in [(df_database, 'Nama_Dealer_Clean', 'Koor'), (df_database_alldlr, 'Nama_Dealer_Clean', 'Koor'), (df_faktur, 'Nama Dealer', 'Koor'), (df_faktur_all, 'Nama Dealer', 'Koor'), (df_faktur_kontribusi, 'Nama Dealer', 'Koor'),
                              (df_nota, 'Nama Dealer' if (df_nota is not None and 'Nama Dealer' in df_nota.columns) else 'Dealer', 'Koor'), (df_spk, 'Nama_Dealer_SPK', 'Koor_SPK'), (df_spk_alldlr, 'Nama_Dealer_SPK', 'Koor_SPK')]:
    apply_koor_dealer_lock(_lk_df, _lk_dc, _lk_kc)
mapping_koor_dealer = {'ADI MOKHTAR': 'SIP BESUKI', 'COUNTER BESUKI': 'SIP BESUKI', 'SUYUT GARBI': 'SIP BALUNG', 'SUYUTH GIARBI': 'SIP BALUNG', 'SUYUTH GARBI': 'SIP BALUNG', 'BERTUS PRIBADI': 'SIP BONDOWOSO', 'EDY SUSANTO': 'SIP BONDOWOSO', 'COUNTER BONDOWOSO': 'SIP BONDOWOSO', 'COUNTER NANGKAAN': 'SIP NANGKAAN'}
for _df_s, _dlr_c, _kr_c in [
    (df_database, 'Nama_Dealer_Clean', 'Koor'),
    (df_faktur, 'Nama Dealer', 'Koor'),
    (df_nota, 'Nama Dealer' if (df_nota is not None and 'Nama Dealer' in df_nota.columns) else 'Dealer', 'Koor'),
    (df_spk, 'Nama_Dealer_SPK', 'Koor_SPK')
]:
    if _df_s is not None and not _df_s.empty and _dlr_c in _df_s.columns:
        if 'Salesman_Clean' in _df_s.columns:
            _sub_sm = _df_s[_df_s['Salesman_Clean'].notna() & _df_s[_dlr_c].map(is_dealer_name)][['Salesman_Clean', _dlr_c]].drop_duplicates()
            for _, _r in _sub_sm.iterrows():
                _sm_n, _dl_n = clean_str(_r['Salesman_Clean']), clean_str(_r[_dlr_c])
                if _sm_n and is_dealer_name(_dl_n) and _sm_n not in mapping_salesman_dealer:
                    mapping_salesman_dealer[_sm_n] = _dl_n
        if _kr_c in _df_s.columns:
            _sub_kr = _df_s[_df_s[_kr_c].notna() & (_df_s[_kr_c] != 'LAIN-LAIN') & _df_s[_dlr_c].map(is_dealer_name)][[_kr_c, _dlr_c]].drop_duplicates()
            for _, _r in _sub_kr.iterrows():
                _kr_n, _dl_n = clean_str(_r[_kr_c]), clean_str(_r[_dlr_c])
                if _kr_n and is_dealer_name(_dl_n) and _kr_n not in mapping_koor_dealer:
                    mapping_koor_dealer[_kr_n] = _dl_n

for _sm_k, _kr_v in mapping_salesman_koor.items():
    _kr_c = clean_str(_kr_v)
    if _sm_k not in mapping_salesman_dealer:
        if _kr_c in mapping_koor_dealer:
            mapping_salesman_dealer[_sm_k] = mapping_koor_dealer[_kr_c]
        else:
            _norm_k = normalize_dealer_name(_kr_c)
            if is_dealer_name(_norm_k):
                mapping_salesman_dealer[_sm_k] = _norm_k

_tick('spk + koordinator')
df_rating = None
if paths_rating:
    l_rt = [assign_type_from_lookup(assign_rating_dealer_and_koor(read_single_rating_file(p), mapping_dealer_spk), mapping_type_lookup, mapping_type_lookup_nospace, unmapped_types_all) for p in paths_rating]
    l_rt = [d for d in l_rt if not d.empty]
    if l_rt:
        df_rating = pd.concat(l_rt, ignore_index=True)
        _oc_ = next((c_ for c_ in df_rating.columns if str(c_).strip().upper().replace('_', ' ') == 'ORDER NO'), None)
        if _oc_ is not None:   # file Rating dealer yang sama bisa terbaca >1 kali (mis. nama file berbeda) → satu Order No dihitung sekali
            _ov_ = df_rating[_oc_].astype(str).str.strip()
            df_rating = df_rating[~(_ov_.duplicated(keep='last') & _ov_.ne('') & ~_ov_.str.upper().isin(['NAN', 'NONE']))].reset_index(drop=True)
        df_rating = apply_koor_dealer_lock(df_rating, 'Nama_Dealer_Clean', 'Koor')
        if 'Nama_Dealer_Clean' in df_rating.columns: df_rating = df_rating[df_rating['Nama_Dealer_Clean'].map(is_mds_dealer)].reset_index(drop=True)   # hanya dealer MDS

# ---- Aturan MDS: yang dihitung & dianalisa hanya salesman yang namanya muncul di file DATABASE ----
_tick('rating')
DB_SALESMAN, FILTER_SM_LOG = set(), {}
if df_database is not None and not df_database.empty and 'Salesman_Clean' in df_database.columns:
    DB_SALESMAN = {clean_str(x_) for x_ in df_database['Salesman_Clean'].dropna().unique() if clean_str(x_) and clean_str(x_) not in ('NAN', 'NONE', 'TOTAL', 'JUMLAH', '-')}
_DB_SM_AN = {alnum_str(x_) for x_ in DB_SALESMAN}
_DB_SM_FZ = {}
def _sm_in_database(v_):
    if v_ is None or (not isinstance(v_, str) and pd.isna(v_)): return False
    c_ = clean_str(v_)
    if c_ in DB_SALESMAN: return True
    a_ = alnum_str(c_)
    if a_ in _DB_SM_AN: return True
    if len(a_) < 6: return False
    if a_ not in _DB_SM_FZ:   # selisih ejaan kecil (mis. EFENDI / EFFENDI) tetap dianggap salesman yang sama
        import difflib
        _DB_SM_FZ[a_] = bool(difflib.get_close_matches(a_, list(_DB_SM_AN), n=1, cutoff=0.92))
    return _DB_SM_FZ[a_]
def only_db_salesmen(df_x, label, koor_col='Koor'):
    """Buang baris yang salesmannya tidak ada di file Database. Counter (Koordinator berawalan COUNTER) tetap dihitung.
    CATATAN: FAKTUR (STU) TIDAK lagi difilter — STU harus sama persis dengan file Faktur. Filter ini hanya untuk analisa funnel (Nota, SPK, Rating)."""
    if df_x is None or df_x.empty or 'Salesman_Clean' not in df_x.columns or not DB_SALESMAN: return df_x
    ok_ = df_x['Salesman_Clean'].map(_sm_in_database)
    if koor_col in df_x.columns: ok_ = ok_ | df_x[koor_col].astype(str).str.upper().str.startswith('COUNTER')
    dropped_ = {clean_str(v_) for v_ in df_x.loc[~ok_, 'Salesman_Clean'].dropna().unique() if clean_str(v_)}
    prev_ = FILTER_SM_LOG.get(label, (0, 0, set()))
    FILTER_SM_LOG[label] = (prev_[0] + len(df_x), prev_[1] + int(ok_.sum()), prev_[2] | dropped_)
    return df_x[ok_.values].reset_index(drop=True)
FAKTUR_TANPA_DB = pd.DataFrame()   # baris Faktur yang salesmannya TIDAK ada di Database (tetap dihitung sebagai STU; ditampilkan di menu Cek Data)
if DB_SALESMAN and df_faktur_all is not None and not df_faktur_all.empty and 'Salesman_Clean' in df_faktur_all.columns:
    try: FAKTUR_TANPA_DB = df_faktur_all[~df_faktur_all['Salesman_Clean'].map(_sm_in_database).values].copy()
    except Exception: FAKTUR_TANPA_DB = pd.DataFrame()
if DB_SALESMAN:
    # df_faktur_all & df_faktur sengaja TIDAK difilter -> angka STU = jumlah baris di file Faktur
    df_nota = only_db_salesmen(df_nota, 'NOTA')
    df_spk_alldlr = df_spk   # Dashboard Dealer: SPK = isi file SPK apa adanya (dealer dari kolom D, koordinator dari lookup nama salesman kolom Z); TIDAK difilter Database, sama seperti STU yang mengikuti file Faktur
    df_spk = only_db_salesmen(df_spk, 'SPK', 'Koor_SPK')   # filter Database tetap berlaku untuk menu lain yang memakai df_spk
    df_rating = only_db_salesmen(df_rating, 'RATING')

def detect_customer_col(df, is_rating=False):
    if df is None or df.empty: return None
    cu = [str(c).strip().upper() for c in df.columns]
    exact_cands = [
        'NAMA KONSUMEN', 'NAMA CUSTOMER', 'CUSTOMER NAME', 'NAMA PELANGGAN',
        'NAMA PEMILIK', 'NAMA STNK', 'NAMA BPKB', 'NAMA PEMBELI', 'KONSUMEN',
        'CUSTOMER', 'PEMBELI', 'PEMILIK', 'NAMA USER', 'USER NAME'
    ]
    for cand in exact_cands:
        if cand in cu:
            return df.columns[cu.index(cand)]
    ign_kw = {'DEALER', 'CABANG', 'OUTLET', 'SALES', 'PEGAWAI', 'PRAMUNIAGA', 'TEKNISI', 'TYPE', 'TIPE', 'BARANG', 'UNIT', 'FINCOY', 'LEASING', 'KOOR', 'KATEGORI', 'FILE', 'POINT', 'STATUS'}
    for i, c_str in enumerate(cu):
        if not any(kw in c_str for kw in ign_kw) and any(k in c_str for k in ['KONSUMEN', 'CUSTOMER', 'PELANGGAN', 'PEMBELI', 'PEMILIK', 'STNK', 'NAMA']):
            return df.columns[i]
    if is_rating and df.shape[1] > 4:
        return df.columns[4]
    return None

def detect_phone_col(df):
    if df is None or df.empty: return None
    cu = [str(c).strip().upper() for c in df.columns]
    for cand in ['NO HP', 'NO. HP', 'NO TELP', 'NO. TELP', 'TELEPON', 'TELP', 'HP', 'HANDPHONE', 'NO HANDPHONE', 'PHONE', 'MOBILE', 'MOBILE PHONE', 'PHONE NO', 'CONTACT', 'WA', 'NO WA']:
        if cand in cu:
            return df.columns[cu.index(cand)]
    for i, c_str in enumerate(cu):
        if any(k in c_str for k in ['HP', 'TELP', 'TELEPON', 'PHONE', 'MOBILE', 'WA', 'KONTAK']) and 'KODE' not in c_str:
            return df.columns[i]
    return None

def detect_raw_type_col(df):
    if df is None or df.empty: return None
    tc = detect_type_col(df, mapping_type_lookup, mapping_type_lookup_nospace)
    if tc is not None: return tc
    cu = [str(c).strip().upper() for c in df.columns]
    for cand in ['NAMA BARANG', 'DESKRIPSI UNIT', 'TIPE MOTOR', 'TYPE MOTOR', 'NAMA TYPE', 'NAMA TIPE', 'TYPE', 'TIPE', 'MODEL', 'UNIT']:
        if cand in cu: return df.columns[cu.index(cand)]
    return None

FAKTUR_IDX_PRODUK, FAKTUR_IDX_WARNA = 31, 5   # file Faktur: kolom AF (A=0 ... AF=31) = nama produk · kolom F (index 5) = warna
_WARNA_HEX = [('MERAH MUDA', '#F472B6'), ('PINK', '#EC4899'), ('MERAH', '#DC2626'), ('RED', '#DC2626'), ('BIRU', '#2563EB'), ('BLUE', '#2563EB'), ('HIJAU', '#16A34A'), ('GREEN', '#16A34A'), ('KUNING', '#FACC15'), ('YELLOW', '#FACC15'),
              ('ORANGE', '#F97316'), ('ORANYE', '#F97316'), ('JINGGA', '#F97316'), ('COKLAT', '#92400E'), ('BROWN', '#92400E'), ('UNGU', '#7C3AED'), ('PURPLE', '#7C3AED'), ('EMAS', '#CA8A04'), ('GOLD', '#CA8A04'),
              ('PUTIH', '#FFFFFF'), ('WHITE', '#FFFFFF'), ('HITAM', '#111827'), ('BLACK', '#111827'), ('ABU', '#94A3B8'), ('GREY', '#94A3B8'), ('GRAY', '#94A3B8'), ('SILVER', '#CBD5E1'), ('PERAK', '#CBD5E1')]   # swatch warna (perkiraan dari nama warna)

def produk_naik_turun(cur, lm, ref):
    """STU per produk (Faktur kolom AF): bulan ini vs bulan lalu (periode sama), plus rincian warna per produk (Faktur kolom F). ref = DataFrame Faktur utuh (hanya untuk membaca judul kolom)."""
    if ref is None or ref.shape[1] <= FAKTUR_IDX_PRODUK: return None
    def _grp(df_x):
        if df_x is None or df_x.empty or df_x.shape[1] <= FAKTUR_IDX_PRODUK: return {}, {}
        p_ = df_x.iloc[:, FAKTUR_IDX_PRODUK].map(lambda v_: clean_str(v_) or '(KOSONG)')
        w_ = df_x.iloc[:, FAKTUR_IDX_WARNA].map(lambda v_: clean_str(v_) or '(KOSONG)')
        return p_.value_counts().to_dict(), pd.DataFrame({'p': p_.values, 'w': w_.values}).groupby(['p', 'w']).size().to_dict()
    c_p, c_pw = _grp(cur); l_p, l_pw = _grp(lm)
    w_by_p = {}
    for p_, w_ in set(c_pw) | set(l_pw): w_by_p.setdefault(p_, []).append(w_)
    rows_ = []
    for p_ in set(c_p) | set(l_p):
        s_, l_ = int(c_p.get(p_, 0)), int(l_p.get(p_, 0))
        ws_ = sorted(({'w': w_, 'stu': int(c_pw.get((p_, w_), 0)), 'lm': int(l_pw.get((p_, w_), 0))} for w_ in w_by_p.get(p_, [])), key=lambda x_: (-(x_['stu'] - x_['lm']), -x_['stu'], x_['w']))
        rows_.append({'p': p_, 'stu': s_, 'lm': l_, 'd': s_ - l_, 'w': ws_})
    rows_.sort(key=lambda r_: (-r_['d'], -r_['stu'], r_['p']))
    return {'rows': rows_, 'h_produk': str(ref.columns[FAKTUR_IDX_PRODUK]), 'h_warna': str(ref.columns[FAKTUR_IDX_WARNA])}

_PDT_CSS = """
body{margin:0;background:transparent;font-family:'Source Sans Pro','Segoe UI',Arial,sans-serif}
.pn-banner{background:linear-gradient(90deg,#4318FF 0%,#3B6BFF 100%);color:#fff;font-size:16px;font-weight:800;padding:10px 14px;border-radius:8px;margin-bottom:12px;letter-spacing:.3px}
.cap-only{display:none}.capA .cap-all{display:block}.capC .cap-one{display:block}
.pdt3{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;align-items:start}
@media (max-width:900px){.pdt3{grid-template-columns:minmax(0,1fr)}}
.cap .pdt3{grid-template-columns:repeat(2,minmax(0,1fr))}
.cap .nocap{display:none}
.pdt{border:1px solid #8FA8F0;border-radius:12px;background:#FFFFFF;overflow:hidden;min-width:0}
.pdt-t{color:#FFFFFF;font-size:15px;font-weight:900;padding:7px 12px;letter-spacing:.3px;display:flex;align-items:center;justify-content:space-between;gap:8px}
.pdt-act{display:inline-flex;gap:6px}
.pdt-sum{display:flex;flex-wrap:wrap;gap:6px;padding:8px 10px;background:#F4F7FF;border-bottom:1px solid #D6E0FF}
.pdt-chip{font-size:11.5px;font-weight:800;border-radius:999px;padding:2px 9px;background:#FFFFFF;border:1px solid #D6E0FF;white-space:nowrap}
.pdt-sc{max-height:520px;overflow-y:auto}
.cap .pdt-sc{max-height:none;overflow:visible}
.pdt-h,.pdt-s{display:grid;grid-template-columns:minmax(0,1fr) 40px 40px 84px;gap:6px;align-items:center;padding:6px 10px}
.pdt-h{background:#EAF0FF;color:#1E3A8A;font-size:11px;font-weight:800;position:sticky;top:0;z-index:2;border-bottom:1px solid #8FA8F0}
.pdt-h span:not(:first-child){text-align:right;white-space:nowrap}
.pdt-r{border-bottom:1px solid #E6ECFF}
.pdt-s{cursor:pointer;list-style:none;font-size:12.5px;color:#1E3A8A}
.pdt-s::-webkit-details-marker{display:none}.pdt-s::marker{content:""}
.pdt-s:hover,.pdt-r[open]>.pdt-s{background:#EEF3FF}
.pdt-n{font-weight:800;line-height:1.2;overflow-wrap:anywhere}
.pdt-ch{display:inline-block;width:14px;color:#3B5BC8;transition:transform .15s}
.pdt-r[open]>.pdt-s .pdt-ch{transform:rotate(90deg)}
.pdt-v{text-align:right;font-weight:700;white-space:nowrap;font-size:12.5px}.pdt-v b{font-weight:900}.pdt-d{text-align:right;font-weight:900;font-size:13px;white-space:nowrap}
.pdt-w{background:#FAFBFF;padding:2px 10px 6px 24px;border-top:1px dashed #C7D5FF}
.pdt-wr{display:grid;grid-template-columns:minmax(0,1fr) 40px 40px 84px;gap:6px;align-items:center;padding:4px 0;font-size:12.5px;font-weight:600;color:#1E3A8A}
.pdt-wr span:not(:first-child){text-align:right;white-space:nowrap}.pdt-wr b{font-weight:900}   /* angka & segitiga warna sejajar dengan kolom produk */
.pdt-sw{display:inline-block;width:11px;height:11px;border-radius:50%;border:1px solid #64748B;margin-right:6px;vertical-align:-1px}
.pdt-em{padding:14px 12px;font-size:13px;color:#64748B}
.tb{display:flex;align-items:center;gap:8px;margin-top:8px;flex-wrap:wrap}
.btn{background:#EAF0FF;color:#1E3A8A;border:1px solid #8FA8F0;border-radius:6px;padding:6px 12px;font-size:12.5px;font-weight:600;cursor:pointer;font-family:inherit}
.btn:hover{background:#4318FF;border-color:#4318FF;color:#fff}
.btn.sm{padding:3px 9px;font-size:11.5px;background:rgba(255,255,255,.93);border-color:rgba(255,255,255,.93)}
.btn.sm:hover{background:#1E3A8A;border-color:#1E3A8A;color:#fff}
#st{font-size:12px;font-weight:600;margin-left:4px}
#hold{position:fixed;left:-99999px;top:0;width:1500px;background:#FFFFFF;padding:14px;z-index:-1}
"""

def _pdt_card(tname, tcolor, res, idx, title):
    """Satu kolom (satu kelompok type): daftar produk naik → turun; klik baris produk → rincian warna; tombol Copy HD milik type itu sendiri. Return (html, jumlah baris)."""
    def _sw(nm_):
        u_ = str(nm_).upper(); hx_ = next((h_ for k_, h_ in _WARNA_HEX if k_ in u_), None)
        return f'<span class="pdt-sw" style="background:{hx_}"></span>' if hx_ else '<span class="pdt-sw" style="background:transparent;border-style:dashed"></span>'
    rows_ = (res or {}).get('rows') or []
    btns_ = (f'<span class="nocap pdt-act"><button class="btn sm" onclick="pdtCap(\'copy\',{idx})">📸 Copy (HD)</button><button class="btn sm" onclick="pdtCap(\'jpg\',{idx})">📥 JPG</button></span>') if rows_ else ''
    head_t = f'<div class="pdt-t" style="background:{tcolor}"><span>{_esc(tname)}</span>{btns_}</div>'
    ban_ = f'<div class="cap-only cap-one pn-banner">🐺 {_esc(title)} — {_esc(tname)}</div>'
    if not rows_: return f'<div class="pdtc">{ban_}<div class="pdt">{head_t}<div class="pdt-em">Belum ada penjualan {_esc(tname)} (bulan ini maupun bulan lalu).</div></div></div>', 0
    up_, dn_ = [r_ for r_ in rows_ if r_['d'] > 0], [r_ for r_ in rows_ if r_['d'] < 0]
    sum_ = (f'<div class="pdt-sum"><span class="pdt-chip" style="color:{BSG_GRN}">▲ NAIK {len(up_)} · +{sum(r_["d"] for r_ in up_):,}</span><span class="pdt-chip" style="color:{BSG_RED}">▼ TURUN {len(dn_)} · {sum(r_["d"] for r_ in dn_):,}</span>'
            f'<span class="pdt-chip" style="color:#1E3A8A">{sum(r_["lm"] for r_ in rows_):,} → {sum(r_["stu"] for r_ in rows_):,} unit</span></div>')
    head_ = '<div class="pdt-h"><span>PRODUK (klik = warna)</span><span>LM</span><span>STU</span><span>NAIK / TURUN</span></div>'
    def _nt(stu_, lm_):   # segitiga + selisih: hijau ▲ naik · merah ▼ turun · abu ▬ sama
        d_ = stu_ - lm_
        ic_, co_ = ('▲', BSG_GRN) if d_ > 0 else (('▼', BSG_RED) if d_ < 0 else ('▬', '#64748B'))
        return f'<span class="pdt-d" style="color:{co_}">{ic_} {d_:+,}</span>' if d_ != 0 else f'<span class="pdt-d" style="color:{co_}">{ic_} 0</span>'
    body_ = []
    for r_ in rows_:
        wr_ = ''.join(f'<div class="pdt-wr"><span>{_sw(w_["w"])}{_esc(w_["w"])}</span><span>{w_["lm"]:,}</span><span><b>{w_["stu"]:,}</b></span>{_nt(w_["stu"], w_["lm"])}</div>' for w_ in r_['w'])
        body_.append(f'<details class="pdt-r"><summary class="pdt-s"><span class="pdt-n"><span class="pdt-ch">▸</span>{_esc(r_["p"])}</span><span class="pdt-v">{r_["lm"]:,}</span><span class="pdt-v"><b>{r_["stu"]:,}</b></span>{_nt(r_["stu"], r_["lm"])}</summary><div class="pdt-w">{wr_}</div></details>')
    return f'<div class="pdtc">{ban_}<div class="pdt">{head_t}{sum_}<div class="pdt-sc">{head_}{"".join(body_)}</div></div></div>', len(rows_)

_PDT_DOC = """<!DOCTYPE html><html><head><meta charset="utf-8">
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
<style>__CSS__</style></head><body>
<div id="fit"><div id="pdtp"><div class="cap-only cap-all pn-banner">🐺 __TITLE__</div><div class="pdt3">__CARDS__</div></div>
<div class="tb"><button class="btn" onclick="pdtCap('copy',-1)">📸 Copy Semua (HD)</button><button class="btn" onclick="pdtCap('jpg',-1)">📥 Download JPG (Semua)</button><span id="st"></span></div></div>
<div id="hold"></div>
<script>__H2C__
var FN='__FNAME__', TYPES=__TYPES__;
window.pdtCap=async function(mode,i){
 var st=document.getElementById('st');st.style.color='#F97316';st.textContent='Memproses gambar HD...';
 try{
  if(typeof html2canvas==='undefined')throw new Error('html2canvas belum termuat (cek koneksi internet)');
  var one=(typeof i==='number'&&i>=0), hold=document.getElementById('hold');hold.innerHTML='';
  var src=one?document.querySelectorAll('.pdtc')[i]:document.getElementById('pdtp');
  var c=src.cloneNode(true);c.removeAttribute('id');c.classList.add('cap');c.classList.add(one?'capC':'capA');
  c.querySelectorAll('details').forEach(function(d){if(!d.hasAttribute('open')){var w=d.querySelector('.pdt-w');if(w)w.remove();}});   /* baris yang tertutup: buang isi warna (html2canvas tidak menyembunyikannya) */
  hold.style.width=one?'640px':'1500px';hold.appendChild(c);await new Promise(function(r){setTimeout(r,120);});
  var canvas=await html2canvas(hold,h2cO(hold));hold.innerHTML='';
  var fn=FN+(one?'_'+TYPES[i]:'');
  function dl(){var a=document.createElement('a');a.href=canvas.toDataURL('image/jpeg',0.95);a.download=fn+'.jpg';a.click();}
  if(mode==='copy'){canvas.toBlob(async function(blob){try{await navigator.clipboard.write([new ClipboardItem({'image/png':blob})]);
    st.style.color='#12A150';st.textContent='✅ '+(one?TYPES[i].replace(/_/g,' ')+' ':'')+'disalin (HD). Siap Ctrl+V di WA/Word/Excel';}catch(e){dl();st.style.color='#12A150';st.textContent='📥 Browser membatasi clipboard, gambar diunduh sebagai JPG.';}
    setTimeout(function(){st.textContent='';},5000);},'image/png');}
  else{dl();st.style.color='#12A150';st.textContent='✅ '+fn+'.jpg berhasil diunduh!';setTimeout(function(){st.textContent='';},4500);}
 }catch(e){st.style.color='#DC2626';st.textContent='Gagal membuat gambar: '+e.message;}
};
</script></body></html>"""

def bsg_produk_panel(groups, title, file_label):
    """groups: [(nama type, warna header, hasil produk_naik_turun)] -> (dokumen HTML, tinggi awal iframe). Tinggi menyesuaikan otomatis (#fit) saat baris produk dibuka."""
    cards = [_pdt_card(t_, c_, r_, i_, title) for i_, (t_, c_, r_) in enumerate(groups)]
    mx_ = max([n_ for _, n_ in cards] + [1])
    doc = (_PDT_DOC.replace('__CSS__', _PDT_CSS).replace('__TITLE__', _esc(title)).replace('__CARDS__', ''.join(h_ for h_, _ in cards))
           .replace('__H2C__', _H2C_JS).replace('__FNAME__', re.sub(r'[^a-zA-Z0-9_-]', '_', file_label))
           .replace('__TYPES__', json.dumps([re.sub(r'[^a-zA-Z0-9_-]', '_', t_) for t_, _, _ in groups])))
    return doc, int(128 + max(1, -(-len(groups) // 2)) * (min(520, mx_ * 33 + 32) + 12) + 54)   # grid 2 kolom → 4 type = 2 baris kartu

# ---- Penentuan Fokus Koordinator / Salesman / Counter: urutan cek (yang terendah di cek pertama = fokus; bila sama persis, lanjut ke cek berikutnya) ----
FOKUS_URUTAN = ['STU vs Target', 'NOTA vs Target', 'NOTA vs STU LM', 'SPK vs SPK LM', 'ACC% vs ACC% LM', 'DB Quality', 'Jumlah Database', 'Jumlah Salesman']
FOKUS_TIP = 'Urutan cek fokus (terendah lebih dulu; bila sama lanjut ke cek berikutnya): ' + ' → '.join(f'{i_}. {t_}' for i_, t_ in enumerate(FOKUS_URUTAN, 1))
_FOK_BAD = ('', 'NAN', 'NONE', 'LAIN-LAIN', 'TOTAL', 'JUMLAH', '-')

def bsg_focus_rows(col, names, tg_fn, F_, F_lm, N_, D_, S_, SL_, ideal_frac):
    """Urut entitas (Koordinator / Counter: col='Koor' · Salesman: col='Salesman_Clean') dari yang paling perlu FOKUS (terendah) ke yang terbaik.
    Cek berurutan (nilai lebih rendah = lebih lemah; nilai dibulatkan 1 desimal, bila sama lanjut ke cek berikutnya):
      1 STU vs Target (STU ÷ target) · 2 NOTA vs Target (NOTA ÷ target) · 3 NOTA vs STU LM (NOTA ÷ STU bulan lalu) · 4 SPK vs SPK LM (SPK ÷ SPK bulan lalu) ·
      5 ACC% vs ACC% LM (selisih poin) · 6 DB Quality (HOT ÷ DB) · 7 Jumlah Database · 8 Jumlah Salesman (hanya Koordinator / Counter).
    Entitas yang punya target selalu didahulukan. Frame: F_ faktur, F_lm faktur bulan lalu (periode sama), N_ nota, D_ database, S_ SPK, SL_ SPK bulan lalu (semua sudah dibatasi periode & dealer terpilih)."""
    scol = 'Koor_SPK' if col == 'Koor' else col
    def _vc(d_, c_, mask=None):
        if d_ is None or d_.empty or c_ not in d_.columns: return {}
        x_ = d_ if mask is None else d_[mask]
        return x_[c_].map(clean_str).value_counts().to_dict()
    hot_m = (D_['Data_Type_Clean'] == 'DEAL PROSPECT') if (D_ is not None and not D_.empty and 'Data_Type_Clean' in D_.columns) else None
    f_, flm_, nt_ = _vc(F_, col), _vc(F_lm, col), _vc(N_, col)
    d_, h_ = _vc(D_, col), (_vc(D_, col, hot_m) if hot_m is not None else {})
    sp_, spl_ = _vc(S_, scol), _vc(SL_, scol)
    def _st(S0, v_): return _vc(S0, scol, S0['Status_SPK_Clean'] == v_) if (S0 is not None and not S0.empty and 'Status_SPK_Clean' in S0.columns) else {}
    ac_, rj_, acl_, rjl_ = _st(S_, 'DISETUJUI'), _st(S_, 'DITOLAK'), _st(SL_, 'DISETUJUI'), _st(SL_, 'DITOLAK')
    sm_cnt = {}
    if col == 'Koor' and D_ is not None and not D_.empty and 'Koor' in D_.columns and 'Salesman_Clean' in D_.columns:
        g_ = pd.DataFrame({'k': D_['Koor'].map(clean_str).values, 's': D_['Salesman_Clean'].map(clean_str).values})
        sm_cnt = g_[~g_['s'].isin(_FOK_BAD)].groupby('k')['s'].nunique().to_dict()
    out = []
    for n_ in names:
        tg_ = safe_int(tg_fn(n_)); stu_, db_, hot_ = f_.get(n_, 0), d_.get(n_, 0), h_.get(n_, 0)
        nota_, stulm_, spk_, spkl_ = nt_.get(n_, 0), flm_.get(n_, 0), sp_.get(n_, 0), spl_.get(n_, 0)
        a1, r1, a0, r0 = ac_.get(n_, 0), rj_.get(n_, 0), acl_.get(n_, 0), rjl_.get(n_, 0)
        accp_ = (a1 / (a1 + r1) * 100.0) if (a1 + r1) > 0 else 0.0
        accl_ = (a0 / (a0 + r0) * 100.0) if (a0 + r0) > 0 else 0.0
        dbq_ = (hot_ / db_ * 100.0) if db_ > 0 else 0.0
        smn_ = int(sm_cnt.get(n_, 0))
        key_ = (round(stu_ / tg_ * 100.0, 1) if tg_ > 0 else 0.0,            # 1 STU vs Target
                round(nota_ / tg_ * 100.0, 1) if tg_ > 0 else 0.0,           # 2 NOTA vs Target
                round(nota_ / stulm_ * 100.0, 1) if stulm_ > 0 else 100.0,   # 3 NOTA vs STU LM (tanpa pembanding bulan lalu = netral 100)
                round(spk_ / spkl_ * 100.0, 1) if spkl_ > 0 else 100.0,      # 4 SPK vs SPK LM (tanpa pembanding = netral 100)
                round(accp_ - accl_, 1),                                     # 5 ACC% vs ACC% LM (selisih poin)
                round(dbq_, 1), db_, smn_)                                   # 6 DB Quality · 7 Jumlah Database · 8 Jumlah Salesman
        out.append({'n': n_, 'tg': tg_, 'stu': stu_, 'db': db_, 'hot': hot_, 'idl': int(round(tg_ * ideal_frac)), 'pct': (stu_ / tg_ * 100.0) if tg_ > 0 else 0.0,
                    'nota': nota_, 'stulm': stulm_, 'spk': spk_, 'spk_lm': spkl_, 'accp': accp_, 'accl': accl_, 'dbq': dbq_, 'sm': smn_, 'key': key_})
    return sorted(out, key=lambda x: (0 if x['tg'] > 0 else 1,) + x['key'] + (x['n'],))

def assign_faktur_rating_status(df_f, df_rt):
    if df_f is None or df_f.empty:
        if df_f is not None:
            df_f['Nama_Konsumen_Clean'] = ''
            df_f['No_HP_Clean'] = '-'
            df_f['Tipe_Unit_Display'] = '-'
            df_f['Status_Registrasi_Rating'] = 'BELUM REGISTRASI'
        return df_f

    cust_col_f = detect_customer_col(df_f, is_rating=False)
    if cust_col_f is not None:
        s_cf = df_f[cust_col_f].iloc[:, 0] if isinstance(df_f[cust_col_f], pd.DataFrame) else df_f[cust_col_f]
        df_f['Nama_Konsumen_Clean'] = s_cf.apply(clean_str)
    else:
        df_f['Nama_Konsumen_Clean'] = ''

    hp_col_f = detect_phone_col(df_f)
    if hp_col_f is not None:
        s_hp = df_f[hp_col_f].iloc[:, 0] if isinstance(df_f[hp_col_f], pd.DataFrame) else df_f[hp_col_f]
        df_f['No_HP_Clean'] = s_hp.apply(lambda x: clean_str(x)[:-2] if clean_str(x).endswith('.0') else (clean_str(x) or '-'))
    else:
        df_f['No_HP_Clean'] = '-'

    raw_tc = detect_raw_type_col(df_f)
    if raw_tc is not None:
        s_rt = df_f[raw_tc].iloc[:, 0] if isinstance(df_f[raw_tc], pd.DataFrame) else df_f[raw_tc]
        df_f['Tipe_Unit_Display'] = s_rt.apply(lambda x: clean_str(x) or '-')
    else:
        df_f['Tipe_Unit_Display'] = df_f['Type_Clean'] if 'Type_Clean' in df_f.columns else '-'

    rt_names_exact = set()
    rt_names_alnum = set()
    if df_rt is not None and not df_rt.empty:
        cust_col_rt = detect_customer_col(df_rt, is_rating=True)
        cols_to_scan = [cust_col_rt] if cust_col_rt is not None else []
        # Tambahkan juga pengecekan pada seluruh kolom teks di file rating jika nama konsumen berada di kolom lain
        for cn in df_rt.columns:
            if cn not in cols_to_scan and str(cn).upper() not in {'NAMA_DEALER_CLEAN', 'SALESMAN_CLEAN', 'KOOR', 'KODE_DEALER_CLEAN', 'TANGGAL_PARSED', 'BULAN', 'HARI', 'TAHUN', 'TYPE_CLEAN'}:
                cols_to_scan.append(cn)
        if cust_col_rt is not None:
            # Utamakan kolom konsumen utama terlebih dahulu
            s_cr = df_rt[cust_col_rt].iloc[:, 0] if isinstance(df_rt[cust_col_rt], pd.DataFrame) else df_rt[cust_col_rt]
            for val in s_cr.dropna():
                c_v = clean_str(val)
                if c_v and c_v not in {'NAN', 'NONE', '-', 'CUSTOMER NAME', 'NAMA KONSUMEN', 'NAMA CUSTOMER'}:
                    rt_names_exact.add(c_v)
                    a_v = alnum_str(c_v)
                    if len(a_v) >= 3: rt_names_alnum.add(a_v)
        # Jika hasil kecocokan dengan kolom utama masih 0, scan kolom potensial lainnya di df_rt
        f_names_sample = {x for x in df_f['Nama_Konsumen_Clean'].unique() if x and len(x) >= 3}
        if f_names_sample and not f_names_sample.intersection(rt_names_exact):
            for cn in cols_to_scan:
                s_c = df_rt[cn].iloc[:, 0] if isinstance(df_rt[cn], pd.DataFrame) else df_rt[cn]
                cand_set = {clean_str(v) for v in s_c.dropna() if clean_str(v)}
                if f_names_sample.intersection(cand_set):
                    for c_v in cand_set:
                        rt_names_exact.add(c_v)
                        a_v = alnum_str(c_v)
                        if len(a_v) >= 3: rt_names_alnum.add(a_v)

    def check_reg_status(nm):
        c_nm = clean_str(nm)
        if not c_nm or c_nm in {'NAN', 'NONE', '-', ''}:
            return 'BELUM REGISTRASI'
        if c_nm in rt_names_exact:
            return 'SUDAH REGISTRASI'
        a_nm = alnum_str(c_nm)
        if a_nm and len(a_nm) >= 3 and a_nm in rt_names_alnum:
            return 'SUDAH REGISTRASI'
        return 'BELUM REGISTRASI'

    df_f['Status_Registrasi_Rating'] = df_f['Nama_Konsumen_Clean'].apply(check_reg_status)
    return df_f

if df_faktur is not None:
    df_faktur = assign_faktur_rating_status(df_faktur, df_rating)
if df_faktur_all is not None:
    df_faktur_all = assign_faktur_rating_status(df_faktur_all, df_rating)


def get_unmapped_salesman_details():
    details = {}
    def collect_from_df(df_src, koor_col, dlr_col, src_label):
        if df_src is None or df_src.empty or 'Salesman_Clean' not in df_src.columns: return
        sub = df_src[df_src['Salesman_Clean'].notna() & (df_src[koor_col] == 'LAIN-LAIN')] if koor_col in df_src.columns else df_src[df_src['Salesman_Clean'].notna()]
        sub = sub[[c_ for c_ in ('Salesman_Clean', dlr_col) if c_ in sub.columns]].drop_duplicates()   # unik per salesman-dealer (jauh lebih cepat)
        for _, r in sub.iterrows():
            sm = clean_str(r.get('Salesman_Clean', ''))
            if not sm or sm in ['NAN', 'NONE', 'TOTAL', 'JUMLAH', '-']: continue
            dlr = clean_str(r.get(dlr_col, '')) if dlr_col in df_src.columns else ''
            if sm not in details: details[sm] = {'dealers': set(), 'sources': set()}
            if dlr and dlr not in ['NAN', 'NONE']: details[sm]['dealers'].add(dlr)
            details[sm]['sources'].add(src_label)
    collect_from_df(df_database, 'Koor', 'Nama_Dealer_Clean', 'Database')
    collect_from_df(df_faktur, 'Koor', 'Nama Dealer', 'Faktur')
    cd_nt = 'Nama Dealer' if (df_nota is not None and 'Nama Dealer' in df_nota.columns) else 'Dealer'
    collect_from_df(df_nota, 'Koor', cd_nt, 'Nota')
    collect_from_df(df_spk, 'Koor_SPK', 'Nama_Dealer_SPK', 'SPK')
    collect_from_df(df_rating, 'Koor', 'Nama_Dealer_Clean', 'Rating')
    return details

def render_unmapped_salesman_alert(key_prefix='sales'):
    unmapped_info = get_unmapped_salesman_details()
    if not unmapped_info:
        st.markdown('<div class="unmapped-sales-box" style="border-left-color:#12A150; background:linear-gradient(90deg, rgba(0,255,102,0.10) 0%, #1E3A8A 100%);">✅ <b>Status Data Lookup Koordinator:</b> Seluruh nama salesman pada Database, Faktur, Nota, dan SPK sudah memiliki Koordinator.</div>', unsafe_allow_html=True)
        return
    sorted_names = sorted(unmapped_info.keys())
    bsg_toast_once(f'unmapped_{key_prefix}_{len(sorted_names)}', f'{len(sorted_names)} salesman belum punya Koordinator di Data Lookup', '⚠️')
    db_only_names = [nm for nm in sorted_names if 'Database' in unmapped_info[nm]['sources']]
    badges_html = []
    rows_detail = []
    for nm in sorted_names:
        dlrs = ', '.join(sorted(unmapped_info[nm]['dealers'])) or '-'
        srcs = ', '.join(sorted(unmapped_info[nm]['sources']))
        badges_html.append(f'<span class="unmapped-badge">{nm} <span style="color:#3B5BC8;font-weight:400;">({dlrs} | {srcs})</span></span>')
        rows_detail.append({'NAMA SALESMAN (BELUM ADA KOORDINATOR)': nm, 'DEALER': dlrs, 'SUMBER DATA': srcs})
    st.markdown(f"""<div class="unmapped-sales-box">
        <div>⚠️ <b>Ditemukan {len(sorted_names)} Nama Salesman Belum Memiliki Koordinator di Data Lookup ({len(db_only_names)} dari Database):</b></div>
        <div style="margin-top:6px;">{''.join(badges_html)}</div>
    </div>""", unsafe_allow_html=True)
    with st.expander(f"📋 Klik untuk Salin / Lihat Tabel {len(sorted_names)} Nama Salesman Tanpa Koordinator (Untuk Update Data Lookup)"):
        c_u1, c_u2 = st.columns([2, 1])
        with c_u1:
            st.dataframe(pd.DataFrame(rows_detail), hide_index=True, use_container_width=True)
        with c_u2:
            st.caption("Salin daftar nama di bawah ini langsung ke kolom Salesman di Excel **Data Lookup**:")
            st.code('\n'.join(sorted_names), language='text')

today_wib = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)).date()
current_month, current_year = today_wib.month, today_wib.year
for dc in [df_faktur_all, df_faktur, df_nota, df_spk, df_database]:
    if dc is not None and not dc.empty and 'bulan' in dc.columns and dc['bulan'].notna().any():
        current_year = int(dc['tahun'].dropna().max())
        current_month = int(dc[dc['tahun'] == current_year]['bulan'].dropna().max())
        break
if _closing_day() and not ARCHIVE_MODE:   # tgl 1 → bulan analisa = bulan kalender sebelumnya (closing)
    current_month, current_year = (today_wib.month - 1, today_wib.year) if today_wib.month > 1 else (12, today_wib.year - 1)
last_month, last_month_year = (current_month - 1, current_year) if current_month > 1 else (12, current_year - 1)
NAMA_BULAN_ID = {1: 'Januari', 2: 'Februari', 3: 'Maret', 4: 'April', 5: 'Mei', 6: 'Juni', 7: 'Juli', 8: 'Agustus', 9: 'September', 10: 'Oktober', 11: 'November', 12: 'Desember'}
nama_bulan_curr = NAMA_BULAN_ID.get(current_month, 'Oktober')
periode_bulan_tahun = f'{nama_bulan_curr} {current_year}'

max_day_in_month = pycal.monthrange(current_year, current_month)[1]
default_day_today = min(today_wib.day, max_day_in_month)
if _closing_day() and not ARCHIVE_MODE: default_day_today = max_day_in_month   # tgl 1: tampilkan sampai akhir bulan closing
if ARCHIVE_MODE and ARCHIVE_META.get('tanggal_akhir'): default_day_today = min(max(1, int(ARCHIVE_META['tanggal_akhir'])), max_day_in_month)
st.sidebar.markdown('### 📅 Periode Analisa')
if _closing_day() and not ARCHIVE_MODE: st.sidebar.info(CLOSING_NOTE)
tgl_kal_pilihan = st.sidebar.date_input('Pilih Tanggal Akhir Periode (Kalender):', value=datetime.date(current_year, current_month, default_day_today), min_value=datetime.date(current_year, current_month, 1), max_value=datetime.date(current_year, current_month, max_day_in_month), format='DD/MM/YYYY')
tanggal_akhir = int(tgl_kal_pilihan[-1].day) if isinstance(tgl_kal_pilihan, (tuple, list)) and len(tgl_kal_pilihan) > 0 else (int(tgl_kal_pilihan.day) if hasattr(tgl_kal_pilihan, 'day') else default_day_today)
max_day_last_month = pycal.monthrange(last_month_year, last_month)[1]
tanggal_akhir_lm = max_day_last_month if tanggal_akhir >= max_day_in_month else min(tanggal_akhir, max_day_last_month)   # pembanding bulan lalu: akhir bulan vs akhir bulan (mis. 30 Nov vs 31 Okt; 31 Mar vs 28/29 Feb)

target_persen_harian = tabel_target_harian.get(tanggal_akhir, 0.0)
persen_desimal = target_persen_harian / 100.0
col_name_pct = f'{target_persen_harian:.0f}%' if target_persen_harian.is_integer() else f'{target_persen_harian}%'
LIBUR_FILE = _ABS('libur_nasional.json')
DEFAULT_LIBUR_NASIONAL = ['2026-01-01', '2026-01-16', '2026-02-17', '2026-03-19', '2026-03-21', '2026-03-22', '2026-04-03', '2026-04-05', '2026-05-01', '2026-05-14', '2026-05-27', '2026-05-31', '2026-06-01', '2026-06-16', '2026-08-17', '2026-08-25', '2026-12-25']
def _parse_libur(lst):
    out = set()
    for x in lst:
        try: out.add(datetime.date.fromisoformat(str(x).strip()))
        except Exception: pass
    return out
_libur_saved = load_json(LIBUR_FILE)
LIBUR_SET = _parse_libur(_libur_saved['dates'] if isinstance(_libur_saved, dict) and 'dates' in _libur_saved else DEFAULT_LIBUR_NASIONAL)
def is_workday_date(dt): return dt.weekday() != 6 and dt not in LIBUR_SET   # Minggu & libur nasional bukan hari aktif
def is_workday_day(d_n): return is_workday_date(datetime.date(current_year, current_month, d_n))
WORKDAYS_UPTO = [d_n for d_n in range(1, tanggal_akhir + 1) if is_workday_day(d_n)]
SISA_HARI_KERJA = sum(1 for d_n in range(tanggal_akhir + 1, max_day_in_month + 1) if is_workday_day(d_n))
hari_aktif = max(1, len(WORKDAYS_UPTO))
st.sidebar.markdown(f'<div class="target-ideal-caption">🎯 Target Ideal Tgl {tanggal_akhir}: {col_name_pct}</div>', unsafe_allow_html=True)
if _arsip_do_export:
    try:
        _arsip_bytes, _arsip_name = bsg_build_export_zip({'bulan': int(current_month), 'tahun': int(current_year), 'periode': periode_bulan_tahun, 'tanggal_akhir': int(tanggal_akhir)})
        st.session_state['arsip_export'] = (_arsip_name, _arsip_bytes); bsg_toast('Arsip siap diunduh', '📦')
    except Exception as _e_exp:
        st.session_state['arsip_export'] = None
        with _arsip_slot: st.error(f'Gagal membuat arsip: {_e_exp}')
if st.session_state.get('arsip_export'):
    with _arsip_slot:
        st.download_button('⬇️ Unduh file arsip', data=st.session_state['arsip_export'][1], file_name=st.session_state['arsip_export'][0], mime='application/zip', use_container_width=True, key='dl_arsip')
        st.caption(f"{st.session_state['arsip_export'][0]} · {len(st.session_state['arsip_export'][1]) / 1048576:.1f} MB")

# ===================== ALARM HARIAN — hanya notifikasi popup tepat di jam alarm (tanpa checklist / rekap / alarm susulan) =====================
DEFAULT_REMINDERS = [('briefing', 'Sudah Kirim Laporan Briefing Pagi ?', '08:30'), ('rekrutmen', 'Sudah Kirim Laporan Rekrutmen ?', '11:00'),
                     ('visit', 'Sudah Kirim Laporan Visit Market ?', '13:00'), ('daily', 'Sudah Kirim Laporan Daily Report ?', '16:00')]
_now_wib = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=7)
_today_s = _now_wib.date().isoformat()
_rm_pending = [{'key': k_r, 'label': lbl_r, 'time': t_r, 'minutes': int(t_r[:2]) * 60 + int(t_r[3:5])} for k_r, lbl_r, t_r in DEFAULT_REMINDERS] if is_workday_date(_now_wib.date()) else []

# popup realtime di browser (hanya saat aplikasi terbuka): muncul sekali tepat di menit jam alarm; jika dibuka setelah jam alarm, tidak ada yang dimunculkan
_rm_js = """<script>
(function(){ try {
  const P = window.parent, D = P.document, items = __ITEMS__, today = '__TODAY__';
  if (P.__bushidoAlarmTimer) P.clearInterval(P.__bushidoAlarmTimer);
  P.__bushidoFired = P.__bushidoFired || {};
  function holder(){ let b = D.getElementById('bushido-alarm-box'); if (!b) { b = D.createElement('div'); b.id = 'bushido-alarm-box'; b.style.cssText = 'position:fixed;top:70px;right:18px;z-index:99999;display:flex;flex-direction:column;gap:10px;max-width:340px;'; D.body.appendChild(b); } return b; }
  function beep(){ try { const A = new (P.AudioContext || P.webkitAudioContext)(), o = A.createOscillator(), g = A.createGain(); o.connect(g); g.connect(A.destination); o.frequency.value = 880; g.gain.value = 0.08; o.start(); setTimeout(() => { o.stop(); A.close(); }, 450); } catch(e) {} }
  function show(it){
    const d = D.createElement('div'); d.className = 'bushido-alarm-pop'; d.dataset.key = it.key;
    d.style.cssText = 'background:#FFFFFF;color:#1E3A8A;border:2px solid #4318FF;border-left:6px solid #E0115F;border-radius:10px;padding:12px 14px;font-family:sans-serif;box-shadow:0 6px 24px rgba(67,24,255,.25);';
    d.innerHTML = '<div style=\"font-weight:800;font-size:15px;\">🔔 ' + it.label + '</div><div style=\"font-size:12px;margin-top:4px;color:#1E3A8A;\">Jadwal ' + it.time + ' WIB</div><div style=\"margin-top:8px;display:flex;gap:8px;\"><button class=\"x\" style=\"cursor:pointer;\">Tutup</button></div>';
    d.querySelector('.x').onclick = () => d.remove();
    holder().appendChild(d); beep();
    try { if (P.Notification && P.Notification.permission === 'granted') new P.Notification(it.label, { body: 'Jadwal ' + it.time + ' WIB' }); } catch(e) {}
  }
  function check(){
    const n = new Date(new Date().toLocaleString('en-US', { timeZone: 'Asia/Jakarta' })), mins = n.getHours() * 60 + n.getMinutes();
    items.forEach(it => { const k = today + it.key; if (mins === it.minutes && !P.__bushidoFired[k]) { P.__bushidoFired[k] = true; show(it); } });
  }
  check(); P.__bushidoAlarmTimer = P.setInterval(check, 10000);
} catch(e) {} })();
</script>"""
with st.sidebar: components.html(_rm_js.replace('__ITEMS__', json.dumps(_rm_pending)).replace('__TODAY__', _today_s), height=0)

_FIT_JS = """<script>(function(){try{var P=window.parent,D=P.document;if(D.getElementById('bsg-fit-js'))return;
var code="(function(){function fit(){document.querySelectorAll('iframe').forEach(function(f){try{var d=f.contentDocument,c=d&&d.getElementById('fit');if(!c)return;"
+"d.documentElement.style.overflow='hidden';if(d.body)d.body.style.overflow='hidden';"
+"var h=Math.ceil(Math.max(c.getBoundingClientRect().height,0))+4;if(h<=12)return;var fr=f.getBoundingClientRect(),cur=Math.round(fr.height);if(Math.abs(cur-h)<=2)return;"
+"if(f.__fstop&&Math.abs((f.__fw||0)-fr.width)<20)return;var hs=f.__fh||(f.__fh=[]);"
+"if(hs.length>=2&&Math.abs(h-hs[hs.length-2])<=2&&Math.abs(hs[hs.length-1]-hs[hs.length-2])>2){h=Math.max(h,hs[hs.length-1],hs[hs.length-2]);f.__fstop=1;f.__fw=fr.width;}hs.push(h);if(hs.length>6)hs.shift();"
+"f.style.setProperty('height',h+'px','important');f.setAttribute('height',h);var el=f.parentElement,i=0;"
+"while(el&&el.children.length===1&&i<6){el.style.setProperty('height',h+'px','important');el.style.setProperty('min-height',h+'px','important');el=el.parentElement;i++;}}catch(e){}});}"
+"setInterval(fit,300);window.addEventListener('resize',fit);})();";
var s=D.createElement('script');s.id='bsg-fit-js';s.textContent=code;D.head.appendChild(s);}catch(e){}})();</script>"""
components.html(_FIT_JS, height=0)

def nota_metrics(df_n):
    """AVG NOTA, AVG 7, AVG 3 (rata-rata per HARI KERJA: Minggu & libur nasional tidak dihitung) + forecast s.d akhir bulan."""
    last7, last3 = set(WORKDAYS_UPTO[-7:]), set(WORKDAYS_UPTO[-3:])
    n_all = len(df_n) if df_n is not None else 0
    ok = df_n is not None and not df_n.empty and 'hari' in df_n.columns
    n7 = int(df_n['hari'].isin(last7).sum()) if ok else 0
    n3 = int(df_n['hari'].isin(last3).sum()) if ok else 0
    d7, d3 = max(1, len(last7)), max(1, len(last3))
    avg, avg7, avg3 = n_all / hari_aktif, n7 / d7, n3 / d3
    return {'n': n_all, 'n7': n7, 'n3': n3, 'd7': d7, 'd3': d3, 'avg': avg, 'avg7': avg7, 'avg3': avg3,
            'f_nota': int(round(n_all + avg * SISA_HARI_KERJA)), 'f7': int(round(n_all + avg7 * SISA_HARI_KERJA)), 'f3': int(round(n_all + avg3 * SISA_HARI_KERJA))}

def calc_sales_row(name_label, name_col, targ, df_f_c, df_f_l, df_n_c, df_n_t):
    ideal, stu, stulm, nota, today = round(targ * persen_desimal), len(df_f_c), len(df_f_l), len(df_n_c), len(df_n_t)
    forc, pct = (round(nota / persen_desimal) if persen_desimal > 0 else 0), ((stu / targ * 100.0) if targ > 0 else 0.0)
    _nm = nota_metrics(df_n_c)
    return {name_col: name_label, 'TARGET': targ, 'IDEAL': ideal, 'STU': stu, 'NOTA': nota, 'TODAY': today, col_name_pct: f'{pct:.2f}%', 'GAP TG': stu - targ, 'STU LM': stulm, '% LM': f'{(stu / stulm * 100.0):.2f}%' if stulm > 0 else '0.00%', 'GAP LM': stu - stulm, 'FORC': forc, 'F. NOTA': _nm['f_nota'], 'FORC 7': _nm['f7'], 'FORC 3': _nm['f3'], '_nota': nota, '_ideal': ideal, '_pct': pct}

def calc_proses_row(name_label, name_col, df_db_sub, stu_cnt, df_n_sub=None):
    db_c = len(df_db_sub)
    hot_c = len(df_db_sub[df_db_sub['Data_Type_Clean'] == 'DEAL PROSPECT']) if (not df_db_sub.empty and 'Data_Type_Clean' in df_db_sub.columns) else 0
    mp_c = int(df_db_sub['Salesman_Clean'].dropna().nunique()) if (not df_db_sub.empty and 'Salesman_Clean' in df_db_sub.columns) else 0
    avg_db, db_q, stu_p = ((db_c / mp_c / hari_aktif) if mp_c > 0 else 0.0), ((hot_c / db_c * 100.0) if db_c > 0 else 0.0), ((stu_cnt / db_c * 100.0) if db_c > 0 else 0.0)
    _nm = nota_metrics(df_n_sub)
    return {name_col: name_label, 'JML MP': mp_c, 'AVG DB': f'{avg_db:.2f}', 'DB': db_c, 'HOT': hot_c, 'DB Q': f'{db_q:.2f}%', 'STU': stu_cnt, 'STU%': f'{stu_p:.2f}%', 'AVG NOTA': f"{_nm['avg']:.2f}", 'AVG 7': f"{_nm['avg7']:.2f}", 'AVG 3': f"{_nm['avg3']:.2f}", '_stu_pct': stu_p}

def calc_leasing_row(label_nama, df_c, df_l, name_col):
    spk_c, spk_l = len(df_c), len(df_l)
    acc = len(df_c[df_c['Status_SPK_Clean'] == 'DISETUJUI']) if (not df_c.empty and 'Status_SPK_Clean' in df_c.columns) else 0
    rej = len(df_c[df_c['Status_SPK_Clean'] == 'DITOLAK']) if (not df_c.empty and 'Status_SPK_Clean' in df_c.columns) else 0
    opn = len(df_c[df_c['Status_SPK_Clean'] == 'TERBUKA']) if (not df_c.empty and 'Status_SPK_Clean' in df_c.columns) else 0
    grw, acc_p = ((spk_c / spk_l * 100.0) if spk_l > 0 else 0.0), ((acc / (acc + rej) * 100.0) if (acc + rej) > 0 else 0.0)
    r = {name_col: label_nama, 'SPK': spk_c, 'SPK LM': spk_l, 'GROWTH': f'{grw:.2f}%', 'ACC%': f'{acc_p:.2f}%', 'TERBUKA': opn, '_acc_val': acc_p, '_spk_val': spk_c, '_spk_lm_val': spk_l}
    for lsg in ['BAF', 'ADIRA', 'SOF', 'IMFI']:
        sub_l = df_c[df_c['Leasing_SPK_Clean'] == lsg] if (not df_c.empty and 'Leasing_SPK_Clean' in df_c.columns) else pd.DataFrame()
        la, lr = (len(sub_l[sub_l['Status_SPK_Clean'] == 'DISETUJUI']) if not sub_l.empty else 0), (len(sub_l[sub_l['Status_SPK_Clean'] == 'DITOLAK']) if not sub_l.empty else 0)
        r[lsg], r[f'%{lsg}'] = len(sub_l), f'{(la / (la + lr) * 100.0):.2f}%' if (la + lr) > 0 else '0.00%'
    return r

def build_type_table(df_fc, df_fl, df_dbc, df_spkc, filter_col_vals, col_headers_name, tot_label='TOTAL', sort_by_growth=True):
    lsg_list, rows, t_acc, t_rej = ['BAF', 'ADIRA', 'SOF'], [], 0, 0
    t_lf, t_la, t_lr = {l: 0 for l in lsg_list}, {l: 0 for l in lsg_list}, {l: 0 for l in lsg_list}
    for item_val, f_col_f, f_col_db, f_col_spk in filter_col_vals:
        sf_c = df_fc[df_fc[f_col_f] == item_val] if (not df_fc.empty and f_col_f in df_fc.columns) else pd.DataFrame()
        sf_l = df_fl[df_fl[f_col_f] == item_val] if (not df_fl.empty and f_col_f in df_fl.columns) else pd.DataFrame()
        sdb = df_dbc[df_dbc[f_col_db] == item_val] if (not df_dbc.empty and f_col_db in df_dbc.columns) else pd.DataFrame()
        sspk = df_spkc[df_spkc[f_col_spk] == item_val] if (not df_spkc.empty and f_col_spk in df_spkc.columns) else pd.DataFrame()
        stu, stulm, db_v, spk_v = len(sf_c), len(sf_l), len(sdb), len(sspk)
        hot_v = len(sdb[sdb['Data_Type_Clean'] == 'DEAL PROSPECT']) if (not sdb.empty and 'Data_Type_Clean' in sdb.columns) else 0
        acc_v = len(sspk[sspk['Status_SPK_Clean'] == 'DISETUJUI']) if (not sspk.empty and 'Status_SPK_Clean' in sspk.columns) else 0
        rej_v = len(sspk[sspk['Status_SPK_Clean'] == 'DITOLAK']) if (not sspk.empty and 'Status_SPK_Clean' in sspk.columns) else 0
        t_acc += acc_v; t_rej += rej_v
        grw, dbq, accp, stup = ((stu / stulm * 100.0) if stulm > 0 else 0.0), ((hot_v / db_v * 100.0) if db_v > 0 else 0.0), ((acc_v / (acc_v + rej_v) * 100.0) if (acc_v + rej_v) > 0 else 0.0), ((stu / db_v * 100.0) if db_v > 0 else 0.0)
        r = {col_headers_name: item_val, 'STU': stu, 'STU LM': stulm, 'GROWTH': f'{grw:.2f}%', 'DB': db_v, 'HOT': hot_v, 'DB Q': f'{dbq:.2f}%', 'SPK': spk_v, 'ACC%': f'{accp:.2f}%', 'STU%': f'{stup:.2f}%', '_stu_val': stu, '_growth_val': grw}
        for l in lsg_list:
            fcnt = len(sf_c[sf_c['Leasing_Faktur_Clean'] == l]) if (not sf_c.empty and 'Leasing_Faktur_Clean' in sf_c.columns) else 0
            t_lf[l] += fcnt
            sl = sspk[sspk['Leasing_SPK_Clean'] == l] if (not sspk.empty and 'Leasing_SPK_Clean' in sspk.columns) else pd.DataFrame()
            la, lr = (len(sl[sl['Status_SPK_Clean'] == 'DISETUJUI']) if not sl.empty else 0), (len(sl[sl['Status_SPK_Clean'] == 'DITOLAK']) if not sl.empty else 0)
            t_la[l] += la; t_lr[l] += lr
            r[l], r[f'%{l}'] = fcnt, f'{(la / (la + lr) * 100.0):.2f}%' if (la + lr) > 0 else '0.00%'
            r[f'STU {l}'] = fcnt
        r['STU CASH'] = len(sf_c[sf_c['Leasing_Faktur_Clean'] == 'CASH']) if (not sf_c.empty and 'Leasing_Faktur_Clean' in sf_c.columns) else 0
        rows.append(r)
    if not rows: return pd.DataFrame(), pd.DataFrame(), {}
    df_it = pd.DataFrame(rows).sort_values(by=(['_growth_val', '_stu_val'] if sort_by_growth else ['_stu_val', 'DB']), ascending=([True, True] if sort_by_growth else [False, False])).reset_index(drop=True)
    ts, tsl, tdb, thot, tspk = int(df_it['STU'].sum()), int(df_it['STU LM'].sum()), int(df_it['DB'].sum()), int(df_it['HOT'].sum()), int(df_it['SPK'].sum())
    tgrw, tdbq, taccp, tstup = ((ts / tsl * 100.0) if tsl > 0 else 0.0), ((thot / tdb * 100.0) if tdb > 0 else 0.0), ((t_acc / (t_acc + t_rej) * 100.0) if (t_acc + t_rej) > 0 else 0.0), ((ts / tdb * 100.0) if tdb > 0 else 0.0)
    tot_r = {col_headers_name: tot_label, 'STU': ts, 'STU LM': tsl, 'GROWTH': f'{tgrw:.2f}%', 'DB': tdb, 'HOT': thot, 'DB Q': f'{tdbq:.2f}%', 'SPK': tspk, 'ACC%': f'{taccp:.2f}%', 'STU%': f'{tstup:.2f}%', '_stu_val': ts, '_growth_val': tgrw}
    for l in lsg_list: tot_r[l], tot_r[f'%{l}'] = t_lf[l], f'{(t_la[l] / (t_la[l] + t_lr[l]) * 100.0):.2f}%' if (t_la[l] + t_lr[l]) > 0 else '0.00%'
    for l in lsg_list: tot_r[f'STU {l}'] = t_lf[l]
    tot_r['STU CASH'] = int(df_it['STU CASH'].sum())
    return df_it, pd.concat([df_it, pd.DataFrame([tot_r])], ignore_index=True), tot_r

df_fak_curr_g = df_faktur[(df_faktur['bulan'] == current_month) & (df_faktur['tahun'] == current_year) & (df_faktur['hari'] <= tanggal_akhir)] if (df_faktur is not None and 'bulan' in df_faktur.columns) else pd.DataFrame()
df_fak_lm_g = df_faktur[(df_faktur['bulan'] == last_month) & (df_faktur['tahun'] == last_month_year) & (df_faktur['hari'] <= tanggal_akhir_lm)] if (df_faktur is not None and 'bulan' in df_faktur.columns) else pd.DataFrame()
df_nota_curr_g = df_nota[(df_nota['bulan'] == current_month) & (df_nota['tahun'] == current_year) & (df_nota['hari'] <= tanggal_akhir)] if (df_nota is not None and 'bulan' in df_nota.columns) else pd.DataFrame()
df_nota_tod_g = df_nota[(df_nota['bulan'] == current_month) & (df_nota['tahun'] == current_year) & (df_nota['hari'] == tanggal_akhir)] if (df_nota is not None and 'bulan' in df_nota.columns) else pd.DataFrame()
if df_database is not None and not df_database.empty and 'hari' in df_database.columns and df_database['hari'].notna().any():
    if 'bulan' in df_database.columns and 'tahun' in df_database.columns and ((df_database['bulan'] == current_month) & (df_database['tahun'] == current_year)).any():
        df_db_curr_g = df_database[(df_database['bulan'] == current_month) & (df_database['tahun'] == current_year) & (df_database['hari'] >= 1) & (df_database['hari'] <= tanggal_akhir)]
    else:
        df_db_curr_g = df_database[(df_database['hari'] >= 1) & (df_database['hari'] <= tanggal_akhir)]
else:
    df_db_curr_g = df_database.copy() if df_database is not None else pd.DataFrame()
if df_rating is not None and not df_rating.empty and 'hari' in df_rating.columns and df_rating['hari'].notna().any():
    if 'bulan' in df_rating.columns and 'tahun' in df_rating.columns and ((df_rating['bulan'] == current_month) & (df_rating['tahun'] == current_year)).any():
        df_rating_curr_g = df_rating[(df_rating['bulan'] == current_month) & (df_rating['tahun'] == current_year) & (df_rating['hari'] >= 1) & (df_rating['hari'] <= tanggal_akhir)]
    else:
        df_rating_curr_g = df_rating[(df_rating['hari'] >= 1) & (df_rating['hari'] <= tanggal_akhir)]
else:
    df_rating_curr_g = df_rating.copy() if df_rating is not None else pd.DataFrame()
df_spk_curr_g = df_spk[(df_spk['bulan'] == current_month) & (df_spk['tahun'] == current_year) & (df_spk['hari'] <= tanggal_akhir)] if (df_spk is not None and 'bulan' in df_spk.columns) else pd.DataFrame()
df_spk_lm_g = df_spk[(df_spk['bulan'] == last_month) & (df_spk['tahun'] == last_month_year) & (df_spk['hari'] <= tanggal_akhir_lm)] if (df_spk is not None and 'bulan' in df_spk.columns) else pd.DataFrame()

saved_kpi = load_json(KPI_SAVED_FILE)
saved_td = load_json(TARGET_DEALER_FILE)
saved_tk = load_json(TARGET_KOOR_FILE)
KPI_MANUAL_FILE = _ABS('kpi_dashboard_manual.json')
DEFAULT_T_DB = {'koor': 200, 'counter': 100}   # default T. DB (masih bisa diedit & disimpan di MASTER KPI)
DEFAULT_T_WALKIN = 25                           # default T. Walk In counter (masih bisa diedit & disimpan)

def detect_prospect_type_cols(df):
    """Kolom Prospect Type di file database: cari via nama header (huruf besar/kecil bebas), fallback kolom G (indeks 6)."""
    if df is None or df.empty: return []
    cols = [c for c in df.columns if alnum_str(c).startswith(('PROSPECTTYPE', 'TIPEPROSPECT', 'JENISPROSPECT'))]
    if cols: return cols
    return [df.columns[6]] if df.shape[1] > 6 else []

def count_walkin(df_db_sub):
    """Jumlah baris database dengan Prospect Type (kolom G) = Walk In."""
    cols = detect_prospect_type_cols(df_db_sub)
    if not cols: return 0
    is_walk = pd.Series(False, index=df_db_sub.index)
    for c in cols:
        ser = df_db_sub[c]
        ser = ser.iloc[:, 0] if isinstance(ser, pd.DataFrame) else ser
        is_walk = is_walk | (ser.apply(alnum_str) == 'WALKIN')
    return int(is_walk.sum())

def kpi_entity_dealer(ent):
    """Dealer (dari 7 dealer fokus) tempat koordinator/counter bertugas; None jika di luar 7 dealer fokus."""
    e = clean_str(ent)
    d = mapping_koor_dealer.get(e)
    _dl_k = _kpi_dealers()
    if d in _dl_k: return d
    n = normalize_dealer_name(e)
    return n if n in _dl_k else None

_ACTIVE_DB_SM = None
def get_active_db_salesmen():
    """Nama salesman yang masih ada di file Database (acuan MP aktif). Salesman yang sudah tidak ada di Database (resign) tidak dihitung."""
    global _ACTIVE_DB_SM
    if _ACTIVE_DB_SM is None:
        _ACTIVE_DB_SM = set()
        if df_database is not None and not df_database.empty and 'Salesman_Clean' in df_database.columns:
            _ACTIVE_DB_SM = set(clean_str(x) for x in df_database['Salesman_Clean'].dropna().unique() if clean_str(x))
    return _ACTIVE_DB_SM

def is_counter_row_name(nm, *dfs):
    """Counter: lolos is_counter_personnel ATAU di data baris salesman tsb terpetakan ke Koordinator berawalan COUNTER."""
    if is_counter_personnel(nm): return True
    for d_x in dfs:
        for kc in ('Koor', 'Koor_SPK'):
            if d_x is not None and not d_x.empty and kc in d_x.columns and 'Salesman_Clean' in d_x.columns:
                kk = d_x.loc[d_x['Salesman_Clean'] == nm, kc].dropna()
                if not kk.empty and kk.astype(str).str.upper().str.startswith('COUNTER').any(): return True
    return False

def compute_auto_kpi_results(df_f_sub, df_db_sub, df_spk_sub):
    r_stu = len(df_f_sub) if df_f_sub is not None else 0
    if df_f_sub is not None and not df_f_sub.empty and 'Type_Clean' in df_f_sub.columns:
        r_maxi = int(df_f_sub['Type_Clean'].isin(['AT PREMIUM', 'MAXI', 'AT MAXI']).sum())
        r_classy = int(df_f_sub['Type_Clean'].isin(CLASSY_ALL).sum())
    else:
        r_maxi, r_classy = 0, 0

    mp_set = set()
    for ds in [df_db_sub, df_f_sub, df_spk_sub]:
        if ds is not None and not ds.empty and 'Salesman_Clean' in ds.columns:
            mp_set.update(clean_str(x) for x in ds['Salesman_Clean'].dropna().unique() if clean_str(x) and clean_str(x) not in ['NAN', 'NONE', 'TOTAL'])
    _act = get_active_db_salesmen()
    if _act: mp_set = {m for m in mp_set if m in _act}   # acuan file Database: yang tidak ada di Database (resign) diabaikan
    mp_set = {m for m in mp_set if not is_counter_row_name(m, df_db_sub, df_f_sub, df_spk_sub)}   # counter tidak dihitung sbg QTY Salesman
    r_mp = len(mp_set)

    r_inc = len(df_spk_sub) if df_spk_sub is not None else 0
    acc_c = len(df_spk_sub[df_spk_sub['Status_SPK_Clean'] == 'DISETUJUI']) if (df_spk_sub is not None and not df_spk_sub.empty and 'Status_SPK_Clean' in df_spk_sub.columns) else 0
    rej_c = len(df_spk_sub[df_spk_sub['Status_SPK_Clean'] == 'DITOLAK']) if (df_spk_sub is not None and not df_spk_sub.empty and 'Status_SPK_Clean' in df_spk_sub.columns) else 0
    r_acc_pct = round((acc_c / (acc_c + rej_c) * 100.0), 1) if (acc_c + rej_c) > 0 else 0.0
    return r_stu, r_maxi, r_classy, r_mp, r_inc, r_acc_pct, acc_c, rej_c

_DLR_ROW_CACHE = {}
def get_dealer_master_row(dealer):
    """T./R. MYDR & T./R. G REV dari baris dealer induk di tabel MASTER KPI Dealer (dipakai Koordinator & Counter)."""
    zero = {'T. MYDR': 0, 'R. MYDR': 0, 'T. G REV': 0, 'R. G REV': 0}
    if not dealer or dealer not in _kpi_dealers(): return zero
    ck = (dealer, json.dumps(saved_kpi.get('dealer', {}).get(dealer, {}), sort_keys=True), tanggal_akhir)
    if ck not in _DLR_ROW_CACHE:
        df_d, _ = build_kpi_section_df([dealer], 'NAMA DEALER', 'dealer', 'dealer')
        _DLR_ROW_CACHE[ck] = zero if (df_d is None or df_d.empty) else {k: safe_int(df_d.iloc[0][k]) for k in zero}
    return _DLR_ROW_CACHE[ck]

def _dlr_sub(df_x, col, ent):
    """Filter baris dealer tanpa peduli huruf besar/kecil & spasi ganda."""
    if df_x is None or df_x.empty or col not in df_x.columns: return pd.DataFrame()
    k_ = _nrm_dlr(ent)
    return df_x[df_x[col].astype(str).map(_nrm_dlr) == k_]

def _tj_nonkor():
    """Target dealer non-inti (disimpan di TARGET_LAIN_FILE, sama dengan input Target Dealer di menu CEK DATA)."""
    return {_nrm_dlr(k_): v_ for k_, v_ in load_json(TARGET_LAIN_FILE).items()}

def get_mds_dealer_list():
    """Semua dealer MDS: 7 dealer inti + dealer MDS lain dari Data Lookup & data Faktur/Database/SPK bulan berjalan."""
    out, seen = list(daftar_dealer), {alnum_str(d_) for d_ in daftar_dealer}
    cand = set()
    for k_, st_ in mapping_dealer_status.items():
        if st_ == 'MDS': cand.add(k_)
    for df_x, col in ((df_fak_curr_g, 'Nama Dealer'), (df_db_curr_g, 'Nama_Dealer_Clean'), (df_spk_curr_g, 'Nama_Dealer_SPK')):
        if df_x is not None and not df_x.empty and col in df_x.columns:
            cand |= {_nrm_dlr(v_) for v_ in df_x[col].dropna().unique()}
    for n_ in sorted(cand):
        if not n_ or n_ in ('NAN', 'NONE', 'TOTAL') or not is_mds_dealer(n_): continue
        a_ = alnum_str(n_)
        if a_ in seen: continue
        seen.add(a_); out.append(n_)
    return out

_KPI_DLR_CACHE = {}
def _kpi_dealers():
    """Seluruh dealer MDS (7 SIP inti + dealer MDS lain) — dipakai Dashboard KPI, Dashboard Dealer & CREATE PPT. Dihitung sekali per proses rerun."""
    if 'v' not in _KPI_DLR_CACHE:
        try: _KPI_DLR_CACHE['v'] = list(get_mds_dealer_list())
        except Exception: _KPI_DLR_CACHE['v'] = list(daftar_dealer)
    return list(_KPI_DLR_CACHE['v'])

def build_kpi_section_df(entity_list, name_col, section_key, filter_mode):
    sec_saved = saved_kpi.get(section_key, {})
    rows = []
    tot_acc_c, tot_rej_c = 0, 0
    for ent in entity_list:
        ent_saved = sec_saved.get(ent, {})
        if filter_mode == 'dealer':
            f_sub = _dlr_sub(df_fak_curr_g, 'Nama Dealer', ent)
            db_sub = _dlr_sub(df_db_curr_g, 'Nama_Dealer_Clean', ent)
            spk_sub = _dlr_sub(df_spk_curr_g, 'Nama_Dealer_SPK', ent)
            rt_sub = _dlr_sub(df_rating_curr_g, 'Nama_Dealer_Clean', ent)
            def_vals = DEFAULT_KPI_DEALER.get(ent, {})
            if ent in daftar_dealer: def_t_stu = safe_int(saved_td.get(ent, def_vals.get('T. STU', 0)))
            else: def_t_stu = safe_int(_tj_nonkor().get(_nrm_dlr(ent), 0))
            def_t_maxi = def_vals.get('T. MAXI', 0)
            def_t_classy = def_vals.get('T. CLASSY', 0)
            def_t_mp = def_vals.get('T. MP', 0)
            def_t_inc = def_vals.get('T. INC', 0)
            def_t_acc = def_vals.get('T. ACC%', 50.0)
        else:
            f_sub = df_fak_curr_g[df_fak_curr_g['Koor'] == ent] if not df_fak_curr_g.empty else pd.DataFrame()
            db_sub = df_db_curr_g[df_db_curr_g['Koor'] == ent] if not df_db_curr_g.empty else pd.DataFrame()
            spk_sub = df_spk_curr_g[df_spk_curr_g['Koor_SPK'] == ent] if not df_spk_curr_g.empty else pd.DataFrame()
            rt_sub = df_rating_curr_g[df_rating_curr_g['Koor'] == ent] if not df_rating_curr_g.empty else pd.DataFrame()
            _dl_ent = kpi_entity_dealer(ent)   # batasi ke dealer induk koordinator/counter (sama dgn Dashboard Dealer: dealer + koor); tanpa ini baris koor yg sudah dipindah ke dealer lain (mis. pemecahan Point Code) ikut terhitung
            if _dl_ent:
                f_sub = _dlr_sub(f_sub, 'Nama Dealer', _dl_ent) if (f_sub is not None and not f_sub.empty and 'Nama Dealer' in f_sub.columns) else f_sub
                db_sub = _dlr_sub(db_sub, 'Nama_Dealer_Clean', _dl_ent) if (db_sub is not None and not db_sub.empty and 'Nama_Dealer_Clean' in db_sub.columns) else db_sub
                spk_sub = _dlr_sub(spk_sub, 'Nama_Dealer_SPK', _dl_ent) if (spk_sub is not None and not spk_sub.empty and 'Nama_Dealer_SPK' in spk_sub.columns) else spk_sub
            def_t_stu = get_koor_or_counter_target(ent, saved_tk) or (20 if filter_mode == 'counter' else 25)
            def_t_maxi = 8 if filter_mode == 'counter' else 10
            def_t_classy = 3 if filter_mode == 'counter' else 5
            def_t_mp = 1 if filter_mode == 'counter' else 6
            def_t_inc = 15 if filter_mode == 'counter' else 18
            def_t_acc = 50.0

        r_stu, r_maxi, r_classy, r_mp, r_inc, r_acc_pct, acc_c, rej_c = compute_auto_kpi_results(f_sub, db_sub, spk_sub)
        tot_acc_c += acc_c; tot_rej_c += rej_c

        t_stu = safe_int(ent_saved.get('T. STU', def_t_stu))
        t_maxi = safe_int(ent_saved.get('T. MAXI', def_t_maxi))
        t_classy = safe_int(ent_saved.get('T. CLASSY', def_t_classy))
        t_mp = safe_int(ent_saved.get('T. MP', def_t_mp))
        t_inc = safe_int(ent_saved.get('T. INC', def_t_inc))
        t_acc = safe_float(ent_saved.get('T. ACC%', def_t_acc))
        t_mydr = int(round(r_stu * 0.40))   # target MYDR = 40% dari STU
        r_mydr = len(rt_sub) if (df_rating is not None and not df_rating.empty) else safe_int(ent_saved.get('R. MYDR', 0))
        if filter_mode == 'dealer':
            _g_total, _g_start = safe_int(ent_saved.get('R. G REV', 0)), safe_int(ent_saved.get(GREV_START_COL, 0))
            _g_url = str(ent_saved.get('URL GOOGLE', '') or '').strip()
            t_grev = GREV_TARGET_ADD if (_g_total > 0 or _g_url) else 0   # target tambahan 40 review / bulan (dealer tanpa data Google tidak punya target)
            r_grev = max(_g_total - _g_start, 0) if _g_start > 0 else 0   # result = review hasil tarikan terakhir − START (START belum diisi → 0, ditandai di Master Target)
            extra_cols = {'URL GOOGLE': _g_url, GREV_START_COL: _g_start, GREV_TOTAL_COL: _g_total}   # link Google Maps dealer (untuk tarik jumlah review via Apify) + START & TOTAL review
        else:
            # MYDR & Google Review koordinator / counter: target & result mengikuti dealer induk (baris dealer di MASTER KPI)
            _dm = get_dealer_master_row(kpi_entity_dealer(ent))
            t_mydr, r_mydr = _dm['T. MYDR'], _dm['R. MYDR']
            t_grev, r_grev = _dm['T. G REV'], _dm['R. G REV']
            # KPI Database (koordinator & counter) dan Walk In (counter) — result dari file database
            extra_cols = {'T. DB': safe_int(ent_saved.get('T. DB', DEFAULT_T_DB[filter_mode])), 'R. DB': len(db_sub), '_dealer': kpi_entity_dealer(ent)}
            if filter_mode == 'counter':
                extra_cols['T. Walk In'] = safe_int(ent_saved.get('T. Walk In', DEFAULT_T_WALKIN))
                extra_cols['R. Walk In'] = count_walkin(db_sub)

        pct_stu = (r_stu / t_stu * 100.0) if t_stu > 0 else 0.0
        rows.append({
            name_col: ent,
            'T. STU': t_stu, 'R. STU': r_stu,
            'T. MAXI': t_maxi, 'R. MAXI': r_maxi,
            'T. CLASSY': t_classy, 'R. CLASSY': r_classy,
            'T. MP': t_mp, 'R. MP': r_mp,
            'T. INC': t_inc, 'R. INC': r_inc,
            'T. ACC%': round(t_acc, 1), 'R. ACC%': round(r_acc_pct, 1),
            'T. MYDR': t_mydr, 'R. MYDR': r_mydr,
            'T. G REV': t_grev, 'R. G REV': r_grev,
            **extra_cols,
            '_pct_stu': pct_stu
        })
    if not rows:
        return pd.DataFrame(), pd.DataFrame()
    df_items = pd.DataFrame(rows).reset_index(drop=True)
    tot_t_acc = round(float(df_items['T. ACC%'].mean()), 1) if not df_items.empty else 50.0
    tot_r_acc = round((tot_acc_c / (tot_acc_c + tot_rej_c) * 100.0), 1) if (tot_acc_c + tot_rej_c) > 0 else 0.0
    tot_t_stu = int(df_items['T. STU'].sum())
    tot_r_stu = int(df_items['R. STU'].sum())
    tot_row = {
        name_col: 'TOTAL',
        'T. STU': tot_t_stu, 'R. STU': tot_r_stu,
        'T. MAXI': int(df_items['T. MAXI'].sum()), 'R. MAXI': int(df_items['R. MAXI'].sum()),
        'T. CLASSY': int(df_items['T. CLASSY'].sum()), 'R. CLASSY': int(df_items['R. CLASSY'].sum()),
        'T. MP': int(df_items['T. MP'].sum()), 'R. MP': int(df_items['R. MP'].sum()),
        'T. INC': int(df_items['T. INC'].sum()), 'R. INC': int(df_items['R. INC'].sum()),
        'T. ACC%': tot_t_acc, 'R. ACC%': tot_r_acc,
        'T. MYDR': int(df_items['T. MYDR'].sum()), 'R. MYDR': int(df_items['R. MYDR'].sum()),
        'T. G REV': int(df_items['T. G REV'].sum()), 'R. G REV': int(df_items['R. G REV'].sum()),
        '_pct_stu': (tot_r_stu / tot_t_stu * 100.0) if tot_t_stu > 0 else 0.0
    }
    if 'URL GOOGLE' in df_items.columns: tot_row['URL GOOGLE'] = ''
    for _gc in (GREV_START_COL, GREV_TOTAL_COL):
        if _gc in df_items.columns: tot_row[_gc] = int(df_items[_gc].sum())
    if filter_mode != 'dealer' and '_dealer' in df_items.columns:
        _ud = df_items.drop_duplicates('_dealer')
        for _c in ['T. MYDR', 'R. MYDR', 'T. G REV', 'R. G REV']: tot_row[_c] = int(_ud[_c].sum())
    for _tc, _rc in [('T. DB', 'R. DB'), ('T. Walk In', 'R. Walk In')]:
        if _tc in df_items.columns:
            tot_row[_tc], tot_row[_rc] = int(df_items[_tc].sum()), int(df_items[_rc].sum())
    return df_items, pd.concat([df_items, pd.DataFrame([tot_row])], ignore_index=True)

# ===================== DASHBOARD KPI: skema poin (sesuai Excel KPI Report) =====================
KPI_CODES = ['STU','MAX','CLS','OPR','SAL','APV','INC','MYM','MYD','GRT','GRV','OPS']
KPI_NAMES = {'STU':'STU Total','MAX':'STU MAXI','CLS':'STU AT Classy','OPR':'Operational Dealer','SAL':'QTY Salesman','APV':'Approval Ratio Total','INC':'Incoming Total','MYM':'My Yamaha Member Point','MYD':'My Yamaha Dealer Rating','GRT':'Google Rating','GRV':'Google Review','OPS':'Operational Supervisor'}
KPI_MIN_ACV = {'STU':0.95,'MAX':0.95,'CLS':0.95,'OPR':0.90,'SAL':0.85,'APV':0.85,'INC':0.85,'MYM':0.85,'MYD':0.85,'GRT':1.0,'GRV':0.85,'OPS':0.90}   # sesuai Excel KPI (sheet Detail MDS / KPI Cat): QTY Salesman, Approval Ratio, Incoming & Google Review minimal 85% baru dapat poin; OPR/MYM/GRT/OPS tetap dikunci (lihat kpi_score_entity)
KPI_WEIGHT_MDS = {'STU':20,'MAX':10,'CLS':10,'OPR':5,'SAL':10,'APV':5,'INC':9,'MYM':3,'MYD':8,'GRT':5,'GRV':5,'OPS':10}
KPI_WEIGHT_DEALER = {'STU':20,'MAX':10,'CLS':10,'OPR':15,'SAL':10,'APV':5,'INC':9,'MYM':3,'MYD':8,'GRT':5,'GRV':5,'OPS':0}
KPI_SALES_CODES, KPI_PROCESS_CODES = ['STU','MAX','CLS'], ['OPR','SAL','APV','INC','MYM','MYD','GRT','GRV','OPS']
KPI_DEALER_CODES = {'SIP SOBO':'ED05002','SIP PANJI':'EB05002','SIP SRONO':'ED05005','SIP BESUKI':'EB05002-01','SIP SIAGA':'ED05003','SIP GIRI':'ED05006','SIP A. YANI':'ED05001'}
KPI_MANUAL_COLS = ['T. OPR','R. OPR','T. MYM','R. MYM','T. GRT','R. GRT']
DEFAULT_KPI_OPS = {'T. OPS': 44, 'R. OPS': 48}
DEFAULT_KPI_MANUAL = {
    'SIP PANJI':   {'T. OPR':156,'R. OPR':149,'T. MYM':70.0,'R. MYM':97.14,'T. GRT':4.9,'R. GRT':4.9},
    'SIP BESUKI':  {'T. OPR':156,'R. OPR':153,'T. MYM':70.0,'R. MYM':93.75,'T. GRT':5.0,'R. GRT':5.0},
    'SIP A. YANI': {'T. OPR':0,'R. OPR':0,'T. MYM':70.0,'R. MYM':100.0,'T. GRT':4.8,'R. GRT':4.8},
    'SIP SRONO':   {'T. OPR':156,'R. OPR':156,'T. MYM':70.0,'R. MYM':94.74,'T. GRT':4.9,'R. GRT':4.9},
    'SIP SIAGA':   {'T. OPR':156,'R. OPR':156,'T. MYM':70.0,'R. MYM':100.0,'T. GRT':4.9,'R. GRT':4.9},
    'SIP SOBO':    {'T. OPR':156,'R. OPR':156,'T. MYM':70.0,'R. MYM':100.0,'T. GRT':5.0,'R. GRT':5.0},
    'SIP GIRI':    {'T. OPR':156,'R. OPR':156,'T. MYM':70.0,'R. MYM':100.0,'T. GRT':5.0,'R. GRT':5.0},
}

def kpi_point_generic(achv, min_acv, weight, split=0.5):
    try:
        if achv >= 1: return int(weight)
        if min_acv == 0: return int(math.floor(achv * weight + 1e-9))
        if achv >= min_acv:
            base = math.ceil(split * weight - 1e-9)
            extra = math.floor((achv - min_acv) / (1 - min_acv) * math.floor((1 - split) * weight + 1e-9) + 1e-9)
            return int(base + extra)
        return 0
    except Exception:
        return 0


def kpi_score_entity(tr, scheme='MDS'):
    weights = KPI_WEIGHT_MDS if scheme == 'MDS' else KPI_WEIGHT_DEALER
    rows = {}
    for c in KPI_CODES:
        t, r = tr.get(c, (0, 0))
        t, r = float(t or 0), float(r or 0)
        achv = (r / t) if t > 0 else 0.0
        if c in ('OPR', 'MYM', 'GRT', 'OPS'): r, achv = t, 1.0   # Operational Dealer, My Yamaha Member Point, Operational Supervisor & Google Rating dikunci: pasti Achieve 100% (poin penuh)
        w = weights[c]
        if c in ('MYM', 'GRT', 'OPS'): pt = w
        else: pt = kpi_point_generic(achv, KPI_MIN_ACV[c], w, 0.75 if (scheme == 'DEALER' and c in KPI_SALES_CODES) else 0.5)
        rows[c] = dict(code=c, name=KPI_NAMES[c], weight=w, min_acv=KPI_MIN_ACV[c], target=t, result=r, achv=achv, point=pt)
    sales = sum(rows[c]['point'] for c in KPI_SALES_CODES)
    process = sum(rows[c]['point'] for c in KPI_PROCESS_CODES)
    return rows, sales, process, sales + process

def kpi_grade(p): return 'D' if p < 60 else ('C' if p < 70 else ('B' if p < 95 else 'A'))
def kpi_note(process): return '' if process >= 45 else ('CUT 30%' if process >= 30 else 'CUT 50%')

KPI_TOT_BS, KPI_TOT_JB, KPI_PICK = 'MDS SITUBONDO+BANYUWANGI', 'MDS JEMBER+BONDOWOSO', '(please select dealer)'   # pilihan Dashboard KPI: total per kelompok kota + placeholder
def _kpi_subset_dealers(key):
    """Dealer MDS pada kelompok kota: MDS JEMBER+BONDOWOSO (kota Jember & Bondowoso) atau MDS SITUBONDO+BANYUWANGI (kota Banyuwangi & Situbondo; 7 SIP inti tanpa data kota dianggap kelompok ini)."""
    kt_ = {'JEMBER', 'BONDOWOSO'} if key == KPI_TOT_JB else {'BANYUWANGI', 'SITUBONDO'}
    out_ = []
    for d_ in _kpi_dealers():
        k_ = mapping_dealer_kota.get(_nrm_dlr(d_))
        if k_ in kt_ or (key == KPI_TOT_BS and not k_ and d_ in daftar_dealer): out_.append(d_)
    return out_

def get_dashboard_kpi_inputs(tot_keys=()):
    """Target & Result per KPI. STU/MAX/CLS/SAL/APV/INC/MYD/GRV dari MASTER KPI; OPR/MYM/GRT/OPS dari input manual."""
    _dl_all = _kpi_dealers()
    df_it, df_fl = build_kpi_section_df(_dl_all, 'NAMA DEALER', 'dealer', 'dealer')
    man = load_json(KPI_MANUAL_FILE)
    man_d, man_ops = man.get('dealers', {}), {**DEFAULT_KPI_OPS, **man.get('ops', {})}
    ops_pair = (safe_float(man_ops.get('T. OPS')), safe_float(man_ops.get('R. OPS')))
    inputs = {}
    def _g(r_x, k_x): return safe_float(r_x[k_x]) if r_x is not None else 0.0
    for d in _dl_all:
        mv = {**DEFAULT_KPI_MANUAL.get(d, {}), **man_d.get(d, {})}
        r = df_it[df_it['NAMA DEALER'] == d].iloc[0] if (df_it is not None and not df_it.empty and d in df_it['NAMA DEALER'].values) else None
        inputs[d] = {'STU': (_g(r, 'T. STU'), _g(r, 'R. STU')), 'MAX': (_g(r, 'T. MAXI'), _g(r, 'R. MAXI')), 'CLS': (_g(r, 'T. CLASSY'), _g(r, 'R. CLASSY')),
                     'OPR': (safe_float(mv.get('T. OPR')), safe_float(mv.get('T. OPR'))), 'SAL': (_g(r, 'T. MP'), _g(r, 'R. MP')),
                     'APV': (_g(r, 'T. ACC%') / 100.0, _g(r, 'R. ACC%') / 100.0), 'INC': (_g(r, 'T. INC'), _g(r, 'R. INC')),
                     'MYM': (safe_float(mv.get('T. MYM')) / 100.0, safe_float(mv.get('R. MYM')) / 100.0), 'MYD': (_g(r, 'T. MYDR'), _g(r, 'R. MYDR')),
                     'GRT': (safe_float(mv.get('T. GRT')), safe_float(mv.get('R. GRT'))), 'GRV': (_g(r, 'T. G REV'), _g(r, 'R. G REV')), 'OPS': ops_pair}
    def _mk_total(ds_x, rt_x):   # total satu kelompok dealer: sama seperti perhitungan total sebelumnya, hanya untuk dealer di kelompok tsb
        if not ds_x: return {c_: (0.0, 0.0) for c_ in KPI_CODES}
        ds_t = [d for d in ds_x if inputs[d]['GRT'][0] > 0 or inputs[d]['MYM'][0] > 0] or ds_x   # rata-rata MYM & GRT hanya dari dealer yang punya target
        stu_w = [max(inputs[d]['STU'][1], 0.0) for d in ds_t]
        def _mean(idx, pos): return sum(inputs[d][idx][pos] for d in ds_t) / len(ds_t)
        mym_r = (sum(inputs[d]['MYM'][1] * w for d, w in zip(ds_t, stu_w)) / sum(stu_w)) if sum(stu_w) > 0 else _mean('MYM', 1)
        return {'STU': (_g(rt_x, 'T. STU'), _g(rt_x, 'R. STU')), 'MAX': (_g(rt_x, 'T. MAXI'), _g(rt_x, 'R. MAXI')), 'CLS': (_g(rt_x, 'T. CLASSY'), _g(rt_x, 'R. CLASSY')),
                'OPR': (sum(inputs[d]['OPR'][0] for d in ds_x), sum(inputs[d]['OPR'][0] for d in ds_x)), 'SAL': (_g(rt_x, 'T. MP'), _g(rt_x, 'R. MP')),
                'APV': (_g(rt_x, 'T. ACC%') / 100.0, _g(rt_x, 'R. ACC%') / 100.0), 'INC': (_g(rt_x, 'T. INC'), _g(rt_x, 'R. INC')),
                'MYM': (_mean('MYM', 0), mym_r), 'MYD': (_g(rt_x, 'T. MYDR'), _g(rt_x, 'R. MYDR')),
                'GRT': (_mean('GRT', 0), _mean('GRT', 1)), 'GRV': (_g(rt_x, 'T. G REV'), _g(rt_x, 'R. G REV')), 'OPS': ops_pair}
    for k_ in (tot_keys or ()):   # 'MDS SITUBONDO+BANYUWANGI' / 'MDS JEMBER+BONDOWOSO' (dihitung hanya bila dipilih)
        sub_ = [d for d in _kpi_subset_dealers(k_) if d in inputs]
        if sub_:
            _, df_fl_s = build_kpi_section_df(sub_, 'NAMA DEALER', 'dealer', 'dealer')
            rt_s = df_fl_s[df_fl_s['NAMA DEALER'] == 'TOTAL'].iloc[0] if (df_fl_s is not None and not df_fl_s.empty and 'TOTAL' in df_fl_s['NAMA DEALER'].values) else None
        else: rt_s = None
        inputs[k_] = _mk_total(sub_, rt_s)
    return inputs

# ===================== DASHBOARD KPI: tampilan HTML =====================
DASH_NAVY, DASH_TEAL = '#0B2A5B', '#1B5E75'
DASH_ABBR = {1:'JAN',2:'FEB',3:'MAR',4:'APR',5:'MEI',6:'JUN',7:'JUL',8:'AGU',9:'SEP',10:'OKT',11:'NOV',12:'DES'}
DASH_GRADE_COL = {'A':'#12A150','B':'#0891B2','C':'#D68A00','D':'#E0115F'}

def _dash_fmt(code, v):
    if code in ('APV', 'MYM', 'YCN'): return f'{v * 100:.1f}%'
    if code == 'GRT': return f'{v:.1f}'
    if code == 'PRD': return f'{v:.2f}'
    return f'{v:,.0f}'

DASH_ST_COL = {'ok': '#16A34A', 'warn': '#D68A00', 'bad': '#E11D48', 'na': '#64748B'}
DASH_ST_BG = {'ok': 'rgba(34,197,94,0.15)', 'warn': 'rgba(250,204,21,0.14)', 'bad': 'rgba(251,113,133,0.17)', 'na': 'rgba(148,163,184,0.10)'}
DASH_GRADE_BG = {'A': 'rgba(0,255,102,0.14)', 'B': 'rgba(0,229,255,0.14)', 'C': 'rgba(255,234,0,0.14)', 'D': 'rgba(255,77,141,0.16)'}
DASH_CONCL = {'VERY GOOD': ('#16A34A', 'rgba(34,197,94,0.15)', 'rgba(34,197,94,0.45)'), 'GOOD': ('#D68A00', 'rgba(250,204,21,0.14)', 'rgba(250,204,21,0.45)'),
              'NOT GOOD': ('#E11D48', 'rgba(251,113,133,0.16)', 'rgba(251,113,133,0.45)')}

def _dash_status(r):
    if r['weight'] == 0: return 'na'
    if r.get('fixed') or r['point'] >= r['weight']: return 'ok'
    return 'warn' if r['point'] > 0 else 'bad'

def _dash_chip(txt, fg, bg, bd='transparent'):
    return f'<span style="display:inline-block;padding:2px 10px;border-radius:999px;font-size:11px;font-weight:800;letter-spacing:.3px;color:{fg};background:{bg};border:1px solid {bd};white-space:nowrap;">{txt}</span>'

def _dash_tile(label, value, suffix, color, prog=None, concl=None):
    bar = ''
    if prog is not None:
        p = max(0.0, min(100.0, prog))
        bar = f'<div style="height:7px;border-radius:4px;background:#EAF0FF;margin-top:9px;overflow:hidden;"><div style="width:{p:.1f}%;height:100%;border-radius:4px;background:{color};"></div></div>'
    ch = ''
    if concl:
        fg, bg, bd = DASH_CONCL.get(concl, ('#94A3B8', 'rgba(148,163,184,0.10)', 'rgba(148,163,184,0.3)'))
        ch = f'<div style="margin-top:8px;">{_dash_chip(concl, fg, bg, bd)}</div>'
    return (f'<div style="flex:1 1 128px;min-width:120px;background:linear-gradient(160deg,#FFFFFF 0%,#FFFFFF 100%);border:1px solid #8FA8F0;border-top:3px solid {color};border-radius:12px;padding:10px 14px 12px 14px;box-sizing:border-box;">'
            f'<div style="font-size:12px;font-weight:800;letter-spacing:.9px;color:#3B5BC8;">{label}</div>'
            f'<div style="font-size:36px;font-weight:900;color:{color};line-height:1.1;margin-top:2px;">{value}<span style="font-size:14px;font-weight:700;color:#3B5BC8;"> {suffix}</span></div>{bar}{ch}</div>')

def build_dashboard_kpi_html(sel_name, date_lbl, date_short, rows, s_pt, p_pt, tot_pt, dealer_tbl, hl_dealer, show_concl, scheme_note, codes=None, rank_kind=None, with_rank=True):
    codes_l = list(codes) if codes else list(KPI_CODES)
    grade = kpi_grade(tot_pt); gcol = DASH_GRADE_COL.get(grade, '#1E3A8A')
    res_set = set(KPI_ENT_RESULT_CODES) if rank_kind else set(KPI_SALES_CODES)
    max_res = sum(rows[c]['weight'] for c in codes_l if c in res_set); max_prc = sum(rows[c]['weight'] for c in codes_l if c not in res_set)
    res_c = ('VERY GOOD' if s_pt >= 38 else ('GOOD' if s_pt >= 20 else 'NOT GOOD')) if show_concl else None
    prc_c = ('VERY GOOD' if p_pt >= 57 else ('GOOD' if p_pt >= 45 else 'NOT GOOD')) if show_concl else None
    # ---------- baris hero: identitas + 4 tile ----------
    identity = (f'<div style="flex:1.35 1 340px;background:linear-gradient(120deg,{DASH_NAVY} 0%,#1E3A8A 100%);border:1px solid #1E3A8A;border-radius:12px;padding:14px 20px;display:flex;flex-direction:column;justify-content:center;box-sizing:border-box;">'
                f'<div style="font-size:11px;font-weight:800;letter-spacing:1.4px;color:#BFD3FF;">KEY PERFORMANCE INDICATOR REPORT</div>'
                f'<div style="font-size:27px;font-weight:900;color:#FFFFFF;line-height:1.15;margin:5px 0 9px 0;">{sel_name}</div>'
                f'<div>{_dash_chip("📅 " + date_lbl, "#FFFFFF", "rgba(255,255,255,0.18)", "rgba(255,255,255,0.45)")}</div></div>')
    grade_tile = (f'<div style="flex:0.75 1 118px;min-width:110px;background:linear-gradient(160deg,#FFFFFF 0%,#FFFFFF 100%);border:1px solid #8FA8F0;border-top:3px solid {gcol};border-radius:12px;padding:10px 12px;display:flex;flex-direction:column;align-items:center;justify-content:center;box-sizing:border-box;">'
                  f'<div style="font-size:12px;font-weight:800;letter-spacing:.9px;color:#3B5BC8;">GRADE</div>'
                  f'<div style="width:62px;height:62px;border-radius:16px;background:{DASH_GRADE_BG.get(grade, "rgba(67,24,255,0.07)")};border:2px solid {gcol};color:{gcol};font-size:40px;font-weight:900;display:flex;align-items:center;justify-content:center;margin-top:6px;">{grade}</div></div>')
    tiles = (grade_tile + _dash_tile('TOTAL POINT', f'{tot_pt}', '/ 100', '#1E3A8A', tot_pt)
             + _dash_tile('RESULT', f'{s_pt}', f'/ {max_res}', '#2563EB', (s_pt / max_res * 100) if max_res else 0, res_c)
             + _dash_tile('PROCESS', f'{p_pt}', f'/ {max_prc}', '#6D4DFF', (p_pt / max_prc * 100) if max_prc else 0, prc_c))
    hero = f'<div style="display:flex;gap:12px;flex-wrap:wrap;align-items:stretch;margin-bottom:12px;">{identity}<div style="flex:2.4 1 560px;display:flex;gap:12px;flex-wrap:wrap;">{tiles}</div></div>'
    # ---------- sorotan ----------
    lost = sorted([(c, rows[c]['weight'] - rows[c]['point']) for c in codes_l if rows[c]['weight'] > 0 and not rows[c].get('fixed') and rows[c]['point'] < rows[c]['weight']], key=lambda t: -t[1])
    zero = [c for c, _ in lost if rows[c]['point'] == 0]
    full = [c for c in codes_l if rows[c]['weight'] > 0 and (rows[c].get('fixed') or rows[c]['point'] >= rows[c]['weight'])]
    chips = ''
    if zero: chips += _dash_chip(f'🚨 {len(zero)} KPI belum menghasilkan poin: ' + ', '.join(zero), '#E11D48', 'rgba(251,113,133,0.14)', 'rgba(251,113,133,0.4)') + ' '
    if lost: chips += _dash_chip('📉 Poin hilang terbesar: ' + ' · '.join(f'{rows[c]["name"]} −{l}' for c, l in lost[:3]), '#D68A00', 'rgba(250,204,21,0.12)', 'rgba(250,204,21,0.4)') + ' '
    chips += _dash_chip(f'✅ {len(full)} KPI poin penuh', '#16A34A', 'rgba(34,197,94,0.14)', 'rgba(34,197,94,0.4)')
    spot = f'<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:14px;"><span style="font-size:12px;font-weight:800;letter-spacing:1px;color:#3B5BC8;">SOROTAN</span>{chips}</div>'
    # ---------- tabel pencapaian + diagram (SATU tabel: tiap baris KPI punya sel diagram di kanan, otomatis sejajar) ----------
    th = f'background:{DASH_NAVY};color:#fff;font-size:12px;font-weight:800;letter-spacing:.3px;padding:8px 6px;border-bottom:2px solid #1E3A8A;'
    heads = ['CODE', 'PERFORMANCE CATEGORY', 'WEIGHT', 'MIN ACV', 'TARGET', 'RESULT', 'ACHIEVEMENT', 'POINT']
    td = 'padding:6px 6px;border-bottom:1px solid #8FA8F0;font-size:12.5px;color:#1E3A8A;'
    max_a = max([rows[c]['achv'] for c in codes_l] + [1.0]); axis = max(1.2, max_a * 1.25); mark = 100.0 / axis
    NCOL = len(heads) + 1
    body = ''
    for g_lbl, g_codes, g_pt, g_max in (('RESULT', [c for c in codes_l if c in res_set], s_pt, max_res), ('PROCESS', [c for c in codes_l if c not in res_set], p_pt, max_prc)):
        if not g_codes: continue
        body += (f'<tr><td colspan="{NCOL}" style="background:#EAF0FF;padding:6px 10px;border-bottom:1px solid #8FA8F0;"><span style="font-size:12px;font-weight:900;letter-spacing:1px;color:#1E3A8A;">{g_lbl}</span>'
                 f'<span style="float:right;font-size:11.5px;font-weight:800;color:#1E3A8A;">{g_pt} <span style="color:#3B5BC8;">/ {g_max} poin</span></span></td></tr>')
        for c in g_codes:
            r = rows[c]; stt = _dash_status(r); col, bgc = DASH_ST_COL[stt], DASH_ST_BG[stt]
            pb = max(0.0, min(r['achv'], 1.0)) * 100
            w = max(0.0, min(r['achv'] / axis, 1.0)) * 100
            tgt_txt = '—' if r.get('fixed') else _dash_fmt(c, r['target']); res_txt = '—' if r.get('fixed') else _dash_fmt(c, r['result'])
            min_txt = '—' if (r['weight'] == 0 or r.get('no_min')) else f'{r["min_acv"] * 100:.0f}%'
            chart_cell = (f'<td style="{td}width:36%;min-width:230px;padding:6px 16px 6px 12px;border-left:2px solid #1E3A8A;vertical-align:middle;">'
                          f'<div style="position:relative;height:18px;background:#EAF0FF;border-radius:9px;"><div style="position:absolute;left:0;top:0;height:18px;width:{w:.1f}%;background:{col};border-radius:9px;"></div>'
                          f'<div style="position:absolute;left:{mark:.1f}%;top:-4px;height:26px;border-left:2px dashed #DC2626;"></div>'
                          f'<div style="position:absolute;left:calc({w:.1f}% + 7px);top:1px;font-size:12px;font-weight:800;color:#1E3A8A;white-space:nowrap;">{r["achv"] * 100:.1f}%</div></div></td>')
            body += (f'<tr style="background:{bgc};"><td style="{td}width:44px;padding:6px 6px;"><span style="display:inline-block;min-width:34px;text-align:center;padding:2px 4px;border-radius:6px;background:rgba(67,24,255,0.07);color:{col};font-weight:900;font-size:11px;">{c}</span></td>'
                     f'<td style="{td}line-height:1.25;">{r["name"]}</td><td style="{td}text-align:right;color:#3B5BC8;">{r["weight"]}</td><td style="{td}text-align:right;color:#3B5BC8;">{min_txt}</td>'
                     f'<td style="{td}text-align:right;">{tgt_txt}</td><td style="{td}text-align:right;">{res_txt}</td>'
                     f'<td style="{td}text-align:right;white-space:nowrap;"><span style="display:inline-block;width:56px;height:7px;border-radius:4px;background:#EAF0FF;vertical-align:middle;margin-right:7px;overflow:hidden;"><span style="display:block;width:{pb:.1f}%;height:100%;background:{col};"></span></span>'
                     f'<span style="display:inline-block;min-width:46px;font-weight:800;color:{col};">{r["achv"] * 100:.1f}%</span></td>'
                     f'<td style="{td}text-align:right;white-space:nowrap;"><span style="font-weight:900;color:#1E3A8A;font-size:14px;">{r["point"]}</span><span style="color:#3B5BC8;font-size:12px;">/{r["weight"]}</span></td>{chart_cell}</tr>')
    head1 = (f'<tr><th colspan="{len(heads)}" style="background:{DASH_TEAL};color:#fff;font-size:12px;font-weight:800;letter-spacing:.7px;padding:8px 14px;text-align:left;border-radius:10px 0 0 0;">ACHIEVEMENT BY PERFORMANCE CATEGORY</th>'
             f'<th style="background:{DASH_TEAL};color:#fff;font-size:12px;font-weight:800;letter-spacing:.7px;padding:8px 14px;text-align:left;white-space:nowrap;border-radius:0 10px 0 0;">ACHIEVEMENT VS TARGET PER KPI'
             f'<span style="float:right;margin-left:14px;">{date_short}</span></th></tr>')
    head2 = '<tr>' + ''.join(f'<th style="{th}text-align:{"left" if i < 2 else "right"};">{h}</th>' for i, h in enumerate(heads)) + f'<th style="{th}text-align:left;border-left:2px solid #1E3A8A;padding-left:12px;">CAPAIAN (garis merah putus-putus = 100% target)</th></tr>'
    legend = ('<div style="display:flex;gap:14px;flex-wrap:wrap;justify-content:flex-end;font-size:12px;color:#3B5BC8;padding:6px 14px;">'
              '<span><span style="color:#16A34A;">●</span> poin penuh</span><span><span style="color:#D68A00;">●</span> sebagian poin</span><span><span style="color:#E11D48;">●</span> 0 poin</span></div>')
    table_html = (f'<div style="overflow-x:auto;border:1px solid #8FA8F0;border-radius:10px;background:#FFFFFF;"><table style="width:100%;border-collapse:collapse;"><thead>{head1}{head2}</thead><tbody>{body}</tbody></table>{legend}</div>')
    mid = f'<div style="margin-bottom:14px;">{table_html}</div>'
    if not dealer_tbl or not with_rank:   # dashboard koordinator / counter, atau versi capture: tanpa tabel ranking
        return f'<div style="font-family:Source Sans Pro,sans-serif;color:#1E3A8A;">{hero}{spot}{mid}<div style="font-size:11px;color:#3B5BC8;margin-top:2px;">{scheme_note}</div></div>'
    # ---------- tabel ranking (dealer / koordinator / counter) ----------
    rk_codes = list(KPI_ENT_CODES[rank_kind]) if rank_kind else ['STU', 'MAX', 'CLS', 'OPR', 'SAL', 'APV', 'INC', 'MYM', 'MYD', 'GRT', 'GRV']
    rk_min = (lambda c: KPI_ENT_MIN_ACV[rank_kind].get(c, 0.0)) if rank_kind else (lambda c: KPI_MIN_ACV[c])
    rk_title = {'koor': 'RANKING KOORDINATOR', 'counter': 'RANKING COUNTER'}.get(rank_kind, 'RANKING DEALER')
    rk_name_hdr = {'koor': 'KOORDINATOR NAME', 'counter': 'COUNTER NAME'}.get(rank_kind, 'DEALER NAME')
    dh = ['#', 'CODE', rk_name_hdr, 'POINT', 'GRADE', 'SALES', 'PROCESS'] + rk_codes + ['NOTE']
    dth = f'background:{DASH_NAVY};color:#fff;font-size:11px;font-weight:800;padding:8px 6px;border-bottom:2px solid #1E3A8A;text-align:center;white-space:nowrap;'
    medal = {1: '#D68A00', 2: '#6D8BD8', 3: '#EA580C'}
    drows = ''
    for i, dr in enumerate(dealer_tbl, 1):
        gc = DASH_GRADE_COL.get(dr['grade'], '#1E3A8A'); hl = (dr['name'] == hl_dealer)
        outl = 'outline:2px solid #0891B2;outline-offset:-2px;' if hl else ''
        dtd = 'padding:6px 6px;border-bottom:1px solid #8FA8F0;font-size:12.5px;text-align:center;white-space:nowrap;color:#1E3A8A;'
        rk_col = medal.get(i, '#64748B')
        pbar = f'<span style="display:inline-block;width:46px;height:6px;border-radius:3px;background:#EAF0FF;vertical-align:middle;margin-left:6px;overflow:hidden;"><span style="display:block;width:{max(0, min(100, dr["point"])):.0f}%;height:100%;background:{gc};"></span></span>'
        cells = (f'<td style="{dtd}"><span style="display:inline-block;min-width:22px;padding:1px 0;border-radius:50%;font-weight:900;color:{rk_col};">{i}</span></td><td style="{dtd}color:#3B5BC8;">{dr["code"]}</td>'
                 f'<td style="{dtd}text-align:left;font-weight:800;color:#1E3A8A;">{dr["name"]}</td><td style="{dtd}font-weight:900;color:#1E3A8A;">{dr["point"]}{pbar}</td>'
                 f'<td style="{dtd}"><span style="display:inline-block;min-width:26px;padding:1px 0;border-radius:8px;background:{DASH_GRADE_BG.get(dr["grade"], "transparent")};border:1px solid {gc};font-weight:900;color:{gc};">{dr["grade"]}</span></td>'
                 f'<td style="{dtd}">{dr["sales"]}</td><td style="{dtd}">{dr["process"]}</td>')
        for c in rk_codes:
            av = dr['achv'][c]; stt = 'ok' if av >= 1 else ('warn' if av >= rk_min(c) else 'bad')
            cells += f'<td style="{dtd}padding:4px 3px;"><span style="display:inline-block;min-width:42px;padding:2px 4px;border-radius:6px;font-weight:800;font-size:12px;color:{DASH_ST_COL[stt]};background:{DASH_ST_BG[stt]};">{av * 100:.0f}%</span></td>'
        cells += f'<td style="{dtd}font-weight:800;color:#E0115F;">{dr["note"]}</td>'
        drows += f'<tr style="{outl}">{cells}</tr>'
    dealer_html = (f'<div style="background:{DASH_TEAL};color:#fff;font-size:12px;font-weight:800;letter-spacing:.7px;padding:8px 14px;border-radius:10px 10px 0 0;">{rk_title} — POINT, GRADE & ACHIEVEMENT PER KPI</div>'
                   f'<div style="overflow-x:auto;border:1px solid #8FA8F0;border-radius:0 0 10px 10px;background:#FFFFFF;"><table style="width:100%;border-collapse:collapse;"><thead><tr>'
                   + ''.join(f'<th style="{dth}">{h}</th>' for h in dh) + f'</tr></thead><tbody>{drows}</tbody></table></div>'
                   f'<div style="font-size:11px;color:#3B5BC8;margin-top:6px;">{scheme_note}</div>')
    return f'<div style="font-family:Source Sans Pro,sans-serif;color:#1E3A8A;">{hero}{spot}{mid}{dealer_html}</div>'


# ===================== DASHBOARD KPI KOORDINATOR & COUNTER (rumus & bobot = sheet Dashboard MASTER_KPI_KOOR / MASTER_KPI_COUNTER) =====================
KPI_ENT_CODES = {'koor':    ['STU', 'CLS', 'MAX', 'PRM', 'SAL', 'PRD', 'DBS', 'INC', 'MYD', 'GRV'],
                 'counter': ['STU', 'CLS', 'MAX', 'PRM', 'WLK', 'MYM', 'DBS', 'INC', 'MYD', 'GRV']}
KPI_ENT_RESULT_CODES = ['STU', 'CLS', 'MAX']
KPI_ENT_NAMES = {'STU': 'STU Total', 'CLS': 'STU AT Classy', 'MAX': 'STU AT PRM (Maxi)', 'PRM': 'Promosi', 'SAL': 'QTY Salesman', 'PRD': 'Productivity Salesman',
                 'WLK': 'Walk In', 'MYM': 'Member Point', 'DBS': 'Database', 'INC': 'Incoming', 'MYD': 'My Yamaha Dealer Rating (MYDR)', 'GRV': 'Google Review'}
KPI_ENT_NAMES_KIND = {'koor': {'PRM': 'Promosi - Aktifitas Online 2X & Offline 2X'}, 'counter': {'PRM': 'Promosi - Live TikTok/IG'}}
KPI_ENT_WEIGHT = {'koor':    {'STU': 20, 'CLS': 10, 'MAX': 10, 'PRM': 15, 'SAL': 10, 'PRD': 5, 'DBS': 10, 'INC': 10, 'MYD': 5, 'GRV': 5},
                  'counter': {'STU': 20, 'CLS': 10, 'MAX': 10, 'PRM': 15, 'WLK': 10, 'MYM': 5, 'DBS': 10, 'INC': 10, 'MYD': 5, 'GRV': 5}}
KPI_ENT_MIN_ACV = {'koor':    {'STU': .70, 'CLS': .70, 'MAX': .70, 'PRM': .85, 'SAL': .85, 'PRD': .85, 'DBS': .85, 'INC': .85, 'MYD': .85, 'GRV': 1.0},
                   'counter': {'PRM': .85, 'WLK': .60, 'MYM': .85, 'DBS': .85, 'INC': .75, 'MYD': .85, 'GRV': 1.0}}   # counter STU/CLS/MAX: poin dari tabel lookup (tanpa min ACV)
KPI_ENT_FIXED_ACHV = {'koor': {'PRM'}, 'counter': {'PRM', 'MYM'}}   # Achiev dikunci 100% (permintaan: Promosi semua & Member Point counter = poin penuh)
KPI_ENT_PROD_TARGET = 2.5                                           # target Productivity Salesman koordinator (sheet Dashboard koor, sel F16)
# Tabel poin counter (sheet Sheet5 MASTER_KPI_COUNTER): index = jumlah result unit (0..30) -> (poin COUNTER ADMIN, poin COUNTER MURNI/SALES)
KPI_COUNTER_TABLE = {
    'STU': [(0,0),(0,0),(0,0),(0,0),(0,0),(0,0),(0,0),(0,0),(0,0),(10,0),(11,0),(13,0),(15,10),(17,11),(18,12),(20,14),(20,15),(20,16),(20,18),(20,19),(20,20)] + [(20,20)] * 10,
    'MAX': [(0,0),(0,0),(0,0),(0,0),(6,0),(8,5),(10,7),(10,8),(10,10)] + [(10,10)] * 22,
    'CLS': [(0,0),(5,0),(10,5),(10,10)] + [(10,10)] * 27,
}
KPI_COUNTER_MURNI = ['NUR AFIFAH APRILIANA', 'EMILIA DIANA', 'SITI NURJANAH', 'KOESMIATI', 'ALBERTINE CHRISANTINA PUTRI', 'IIN BARIROH', 'TRIA DAMAYANTI']
KPI_COUNTER_MURNI_DEALER = {'SIP PANJI', 'SENTRAL YAMAHA JEMBER', 'SIP SRONO', 'SIP SUMBERSARI', 'SIP SIAGA'}   # dealer yang counter-nya COUNTER MURNI (sheet Target Excel kolom E)

def _kpi_num(x): return int(round(x)) if abs(x - round(x)) < 1e-9 else x

KPI_COUNTER_MURNI_MIN_TARGET = 20   # target STU di MASTER TARGET: >= 20 (default 25) = COUNTER MURNI, 1-19 (default 15) = COUNTER ADMIN

def detect_counter_type(ent):
    """'MURNI' / 'ADMIN' otomatis dari Target STU counter di MASTER TARGET (25 = MURNI, 15 = ADMIN). Target kosong/0 -> pakai nama & dealer (cadangan). Bisa diganti manual di dashboard."""
    try:
        _t_stu = float(get_entity_kpi_inputs('counter', ent).get('STU', (0, 0))[0] or 0)
        if _t_stu > 0: return 'MURNI' if _t_stu >= KPI_COUNTER_MURNI_MIN_TARGET else 'ADMIN'
    except Exception: pass
    e = alnum_str(ent).replace('COUNTER', '')
    def hit(names): return any(alnum_str(n) and (alnum_str(n) in e or (len(e) >= 5 and e in alnum_str(n))) for n in names)
    if hit(KPI_COUNTER_MURNI): return 'MURNI'
    try:   # entitas counter bernama 'COUNTER <DEALER>' (bukan nama orang) -> tentukan tipe dari dealer (kolom STATUS sheet Target MASTER_KPI_COUNTER)
        if kpi_entity_dealer(ent) in KPI_COUNTER_MURNI_DEALER: return 'MURNI'
    except Exception: pass
    return 'ADMIN'

def kpi_point_ent(kind, code, target, result, weight, ctype='ADMIN'):
    """Poin per item persis rumus kolom Point sheet Dashboard (koor: MASTER_KPI_KOOR, counter: MASTER_KPI_COUNTER). Dibatasi maksimal bobot."""
    t, r = float(target or 0), float(result or 0)
    achv = (r / t) if t > 0 else 0.0
    w = weight
    half_up = int(math.ceil(0.5 * w - 1e-9))
    def mid(mn, mult): return min(w, half_up + int(math.floor((achv - mn) / 0.15 * mult + 1e-9)))
    def near_miss(): return _kpi_num(0.5 * w) if (t <= 8 and r == t - 1 and r > 0) else 0
    if kind == 'counter' and code in ('STU', 'CLS', 'MAX'):
        return KPI_COUNTER_TABLE[code][max(0, min(int(round(r)), 30))][0 if ctype == 'ADMIN' else 1]
    if achv >= 1 - 1e-9: return w
    if code in ('STU', 'CLS', 'MAX'): return mid(0.70, 4) if achv >= 0.70 else near_miss()
    if code in ('PRM', 'DBS'):        return mid(0.85, 4) if achv >= 0.85 else near_miss()
    if code == 'SAL':                 return mid(0.85, 4) if achv >= 0.85 else (_kpi_num(0.5 * w) if (t == 6 and r == 5) else 0)
    if code == 'PRD':                 return mid(0.85, 4) if achv >= 0.85 else 0
    if code == 'WLK':                 return mid(0.60, 2) if achv >= 0.60 else (_kpi_num(0.6 * w) if (t == 6 and r == 5) else 0)
    if code == 'INC':                 return mid(0.75 if kind == 'counter' else 0.85, 2) if achv >= (0.75 if kind == 'counter' else 0.85) else 0
    if code == 'GRV':                 return 0   # Google Review: belum achieve 100% = tanpa poin (achv >= 100% sudah return bobot penuh di atas)
    return mid(0.85, 2) if achv >= 0.85 else 0   # MYD, MYM

def kpi_score_entity_sim(tr, kind, ctype='ADMIN'):
    rows = {}
    for c in KPI_ENT_CODES[kind]:
        t, r = tr.get(c, (0, 0))
        fixed = c in KPI_ENT_FIXED_ACHV[kind]
        if fixed: t, r = 1.0, 1.0
        t, r = float(t or 0), float(r or 0)
        achv = (r / t) if t > 0 else 0.0
        w = KPI_ENT_WEIGHT[kind][c]
        pt = kpi_point_ent(kind, c, t, r, w, ctype)
        no_min = kind == 'counter' and c in ('STU', 'CLS', 'MAX')
        rows[c] = dict(code=c, name=KPI_ENT_NAMES_KIND[kind].get(c, KPI_ENT_NAMES[c]), weight=w, min_acv=KPI_ENT_MIN_ACV[kind].get(c, KPI_ENT_MIN_ACV[kind].get('STU', 0.0)) if not no_min else 0.0,
                       target=t, result=r, achv=achv, point=pt, fixed=fixed, no_min=no_min)
    sales = sum(rows[c]['point'] for c in KPI_ENT_RESULT_CODES)
    process = sum(rows[c]['point'] for c in KPI_ENT_CODES[kind] if c not in KPI_ENT_RESULT_CODES)
    return rows, _kpi_num(sales), _kpi_num(process), _kpi_num(sales + process)

def get_entity_kpi_inputs(kind, ent):
    """Target & Result per item. Semua angka dari tabel MASTER KPI (koordinator / counter); MYDR & Google Review = dealer induk."""
    df_it, _ = build_kpi_section_df([ent], 'NAMA KOORDINATOR' if kind == 'koor' else 'NAMA COUNTER', kind, kind)
    r = df_it.iloc[0] if (df_it is not None and not df_it.empty) else None
    def g(k): return safe_float(r[k]) if (r is not None and k in r.index) else 0.0
    t_stu, r_stu, t_mp, r_mp = g('T. STU'), g('R. STU'), g('T. MP'), g('R. MP')
    inp = {'STU': (t_stu, r_stu), 'CLS': (g('T. CLASSY'), g('R. CLASSY')), 'MAX': (g('T. MAXI'), g('R. MAXI')), 'PRM': (1.0, 1.0),
           'INC': (g('T. INC'), g('R. INC')), 'DBS': (g('T. DB'), g('R. DB')), 'MYD': (g('T. MYDR'), g('R. MYDR')), 'GRV': (g('T. G REV'), g('R. G REV'))}
    if kind == 'koor':
        inp['SAL'] = (t_mp, r_mp)
        inp['PRD'] = (KPI_ENT_PROD_TARGET, (r_stu / r_mp) if r_mp > 0 else 0.0)
    else:
        inp['WLK'] = (g('T. Walk In'), g('R. Walk In'))
        inp['MYM'] = (1.0, 1.0)
    return inp

def get_focus_entities():
    """Daftar koordinator & counter yang bertugas di 7 dealer fokus (urut sesuai daftar_dealer)."""
    ent_all = set(clean_str(v) for v in mapping_salesman_koor.values() if clean_str(v)) | set(k for k in saved_tk.keys() if k != 'TOTAL')
    for d_s, ck in [(df_faktur, 'Koor'), (df_nota, 'Koor'), (df_database, 'Koor'), (df_spk, 'Koor_SPK'), (df_rating, 'Koor')]:
        if d_s is not None and ck in d_s.columns:
            ent_all.update(clean_str(k) for k in d_s[ck].dropna().unique() if clean_str(k) and clean_str(k) not in ['LAIN-LAIN', 'NAN', 'NONE'])
    focus = [e for e in ent_all - get_resigned_koor() if kpi_entity_dealer(e)]
    _dl_f = _kpi_dealers(); key_fn = lambda e: (_dl_f.index(kpi_entity_dealer(e)), e)
    return sorted([e for e in focus if not e.upper().startswith('COUNTER')], key=key_fn), sorted([e for e in focus if e.upper().startswith('COUNTER')], key=key_fn)

def render_entity_kpi_dashboard(kind, entities, title_txt, sel_key, date_lbl, date_short):
    st.markdown(f'<div class="section-title">{title_txt}</div>', unsafe_allow_html=True)
    lbl = 'Koordinator' if kind == 'koor' else 'Counter'
    if not entities:
        st.info(f'ℹ️ Belum ada {lbl} dari 7 dealer fokus. Pastikan file Data Lookup & Database sudah diupload.')
        return
    if st.session_state.get(sel_key) not in entities: st.session_state.pop(sel_key, None)   # daftar berubah (mis. ganti pilihan MDS) → mulai dari pilihan pertama
    sel = st.selectbox(f'👤 Pilih {lbl}:', entities, index=0, key=sel_key, format_func=lambda e: f'{e}  —  {kpi_entity_dealer(e)}')
    ctype = 'ADMIN'
    if kind == 'counter':
        auto_t = detect_counter_type(sel)
        ctype = st.radio('Tipe Counter (menentukan tabel poin STU / Classy / PRM):', ['ADMIN', 'MURNI'], index=['ADMIN', 'MURNI'].index(auto_t), horizontal=True, key=f'ctype_{sel}_{auto_t}')   # key ikut tipe otomatis: ganti target di MASTER TARGET -> pilihan ikut berubah
    rows_e, s_e, p_e, t_e = kpi_score_entity_sim(get_entity_kpi_inputs(kind, sel), kind, ctype)
    if kind == 'koor':
        note_e = (f'Dealer: {kpi_entity_dealer(sel)}. Bobot & rumus poin sesuai file MASTER_KPI_KOOR (Result 40 + Process 60 = 100). Target & Result dari tabel MASTER KPI Koordinator; MYDR & Google Review mengikuti dealer induk. '
                  f'Promosi Achiev dikunci 100%. Productivity = STU ÷ QTY Salesman, target {KPI_ENT_PROD_TARGET}.')
    else:
        note_e = (f'Dealer: {kpi_entity_dealer(sel)} | Tipe: COUNTER {ctype}. Bobot & rumus poin sesuai file MASTER_KPI_COUNTER (Result 40 + Process 60 = 100); poin STU / Classy / PRM dari tabel lookup Sheet5. '
                  'Target & Result dari tabel MASTER KPI Counter; MYDR & Google Review mengikuti dealer induk; Walk In dari kolom Prospect Type (Walk In). Promosi & Member Point Achiev dikunci 100%.')
    rank_tbl = []
    for e_k in entities:
        ct_k = detect_counter_type(e_k) if kind == 'counter' else 'ADMIN'
        if e_k == sel: ct_k = ctype
        r_k, s_k, p_k, t_k = kpi_score_entity_sim(get_entity_kpi_inputs(kind, e_k), kind, ct_k)
        rank_tbl.append({'name': e_k, 'code': (kpi_entity_dealer(e_k) or '-').replace('SIP ', ''), 'point': t_k, 'grade': kpi_grade(t_k), 'sales': s_k, 'process': p_k,
                         'achv': {c: r_k[c]['achv'] for c in KPI_ENT_CODES[kind]}, 'note': kpi_note(p_k)})
    rank_tbl.sort(key=lambda x_d: (-x_d['point'], -x_d['process'], x_d['name']))
    html_e = build_dashboard_kpi_html(sel, date_lbl, date_short, rows_e, s_e, p_e, t_e, rank_tbl, sel, False, note_e, codes=KPI_ENT_CODES[kind], rank_kind=kind)
    st.markdown(html_e, unsafe_allow_html=True)
    html_e_cap = build_dashboard_kpi_html(sel, date_lbl, date_short, rows_e, s_e, p_e, t_e, rank_tbl, sel, False, note_e, codes=KPI_ENT_CODES[kind], rank_kind=kind, with_rank=False)   # copy/download HD: dashboard saja, tanpa tabel ranking
    cap_e = f'<div style="width:1320px;background-color:#FFFFFF;padding:18px 20px;box-sizing:border-box;">{html_e_cap}</div>'
    render_table_image_buttons(f'cap_dashboard_kpi_{kind}', f'Dashboard_KPI_{lbl}_{sel}_Tgl_{tanggal_akhir}', standalone_html=cap_e)


# Daftar dealer per area untuk tabel STU PER LEASING — level modul agar bisa dipakai fungsi bantu (_nota_grp_dealers) dan panel SPK & Leasing
AREA_DEALERS_STU_LEASING = [
    ('JEMBER', ['SENTRAL YAMAHA JEMBER', 'SIP AMBULU', 'SIP BALUNG', 'SIP GAJAH MADA', 'SIP KEBONSARI', 'SIP RAMBIPUJI', 'SIP SUMBERSARI', 'SIP TRUNOJOYO', 'INDO PERKASA JEMBER', 'INDO PERKASA KENCONG', 'SUMBER MAS MOTOR']),
    ('BONDOWOSO', ['SIP BONDOWOSO', 'SIP NANGKAAN']),
    ('SITUBONDO', ['SIP BESUKI', 'SIP PANJI', 'KARUNIA PUTRA MOTOR / SIT']),
    ('BANYUWANGI', ['SIP A. YANI', 'SIP GIRI', 'SIP SIAGA', 'SIP SOBO', 'SIP SRONO', 'AMIN MOTOR BANYUWANGI', 'AMIN MOTOR GENTENG', 'BUDI JAYA MOTOR (BWI)', 'BUDI JAYA MOTOR/ PHJ', 'INDO PERKASA', 'INDO PERKASA CLURING', 'KARUNIA MOTOR (JJG)', 'KARUNIA MOTOR (RGJ)'])
]
ALL_28_DEALERS = [d for _, d_list in AREA_DEALERS_STU_LEASING for d in d_list]

def _nota_grp_dealers():
    """Grup SIP (STU bulan ini diambil dari file NOTA): semua dealer berawalan 'SIP ' + SENTRAL YAMAHA JEMBER."""
    return [d_ for d_ in ALL_28_DEALERS if d_.startswith('SIP ') or d_.strip().upper() == 'SENTRAL YAMAHA JEMBER']

def _nota_lsg_norm(nm, kd):
    """Leasing baris NOTA → BAF/ADIRA/SOF/IMFI/OTHERS/CASH ('' bila kosong). Utama: kolom 'Nama Leasing' (nama lengkap); cadangan: 'Kode Leasing' (CSR = tunai)."""
    v_ = normalize_leasing_val(nm)
    if v_ == '':
        k_ = clean_str(kd)
        v_ = 'CASH' if k_ == 'CSR' else normalize_leasing_val(kd)
    return v_

def _nota_leasing_rows(path_nota_, dealer_fn, only_dealers, month, year, day_to):
    """Baris NOTA bulan ini (tgl 1 s.d day_to) milik dealer 'only_dealers' + leasing ternormalisasi.
    Return DataFrame[Dealer_Map_Leasing, Leasing_Faktur_Clean] (nama kolom sama dgn Faktur agar bisa digabung); kosong bila file/kolom tidak tersedia."""
    try:
        if not path_nota_: return pd.DataFrame()
        d_ = _nota_base(path_nota_, get_file_mtime(path_nota_)).copy()
        cdn_ = 'Nama Dealer' if 'Nama Dealer' in d_.columns else ('Dealer' if 'Dealer' in d_.columns else None)
        cl_ = next((c_ for c_ in d_.columns if str(c_).strip().upper() == 'NAMA LEASING'), None)
        ck_ = next((c_ for c_ in d_.columns if str(c_).strip().upper() == 'KODE LEASING'), None)
        if not cdn_ or cl_ is None or 'bulan' not in d_.columns: return pd.DataFrame()
        d_ = d_[(d_['bulan'] == month) & (d_['tahun'] == year) & (d_['hari'] >= 1) & (d_['hari'] <= day_to)]
        if d_.empty: return pd.DataFrame()
        out_ = pd.DataFrame({'Dealer_Map_Leasing': d_[cdn_].map(lookup_dealer_name).map(dealer_fn).values,
                             'Leasing_Faktur_Clean': [_nota_lsg_norm(a_, b_) for a_, b_ in zip(d_[cl_].values, (d_[ck_].values if ck_ is not None else [''] * len(d_)))]})
        return out_[out_['Dealer_Map_Leasing'].isin(only_dealers)].reset_index(drop=True)
    except Exception: return pd.DataFrame()

def bsg_render_stu_per_leasing_faktur():
    """STU PER LEASING — FAKTUR (semua dealer) — kini di tab STU › Analisa & Action Plan."""
    jdl_stu_lsg_fak = f'STU PER LEASING — FAKTUR (1 s.d {tanggal_akhir} {periode_bulan_tahun} vs Bulan Lalu)'   # judul diganti di bawah bila SIP memakai NOTA

    def match_dealer_stu_leasing(val):
        s = clean_str(val)
        if not s or s in ['NAN', 'NONE']: return ''
        if s in ALL_28_DEALERS: return s
        s_ns = alnum_str(s)
        for d in ALL_28_DEALERS:
            if alnum_str(d) == s_ns: return d
        for k1, k2, res in [('KARUNIA PUTRA', '', 'KARUNIA PUTRA MOTOR / SIT'), ('BUDI JAYA', 'PHJ', 'BUDI JAYA MOTOR/ PHJ'), ('BUDI JAYA', '', 'BUDI JAYA MOTOR (BWI)'), ('KARUNIA MOTOR', 'JJG', 'KARUNIA MOTOR (JJG)'), ('KARUNIA MOTOR', 'RGJ', 'KARUNIA MOTOR (RGJ)'), ('INDO PERKASA', 'KENCONG', 'INDO PERKASA KENCONG'), ('INDO PERKASA', 'CLURING', 'INDO PERKASA CLURING'), ('INDO PERKASA', 'JEMBER', 'INDO PERKASA JEMBER'), ('AMIN MOTOR', 'GENTENG', 'AMIN MOTOR GENTENG'), ('AMIN MOTOR', '', 'AMIN MOTOR BANYUWANGI'), ('SENTRAL YAMAHA', '', 'SENTRAL YAMAHA JEMBER'), ('SUMBER MAS', '', 'SUMBER MAS MOTOR')]:
            if k1 in s and (not k2 or k2 in s): return res
        return normalize_dealer_name(s)

    df_source_faktur_lsg = next((d_ for d_ in (df_faktur_kontribusi, df_faktur_all, df_faktur) if d_ is not None and not d_.empty), None)   # df_faktur_kontribusi = SEMUA dealer di file Faktur (termasuk sub dealer)
    if df_source_faktur_lsg is not None and not df_source_faktur_lsg.empty:
        df_fa = df_source_faktur_lsg.copy()
        dlr_col_fa = 'Nama Dealer' if 'Nama Dealer' in df_fa.columns else next((c for c in df_fa.columns if 'DEALER' in str(c).upper()), df_fa.columns[1] if df_fa.shape[1] > 1 else df_fa.columns[0])
        df_fa['Dealer_Map_Leasing'] = df_fa[dlr_col_fa].apply(match_dealer_stu_leasing)
        fa_curr = df_fa[(df_fa['bulan'] == current_month) & (df_fa['tahun'] == current_year) & (df_fa['hari'] >= 1) & (df_fa['hari'] <= tanggal_akhir)] if 'bulan' in df_fa.columns else pd.DataFrame()
        fa_lm = df_fa[(df_fa['bulan'] == last_month) & (df_fa['tahun'] == last_month_year) & (df_fa['hari'] >= 1) & (df_fa['hari'] <= tanggal_akhir_lm)] if 'bulan' in df_fa.columns else pd.DataFrame()
        _sip_dlr = _nota_grp_dealers()   # SIP grup (SIP* + Sentral Yamaha Jember): STU BULAN INI diambil dari file NOTA (bulan lalu tetap Faktur / closing)
        _nota_sip = _nota_leasing_rows(path_nota, match_dealer_stu_leasing, _sip_dlr, current_month, current_year, tanggal_akhir)
        if not _nota_sip.empty:
            fa_curr = pd.concat([(fa_curr[~fa_curr['Dealer_Map_Leasing'].isin(_sip_dlr)][['Dealer_Map_Leasing', 'Leasing_Faktur_Clean']] if not fa_curr.empty else pd.DataFrame(columns=['Dealer_Map_Leasing', 'Leasing_Faktur_Clean'])), _nota_sip], ignore_index=True)
            jdl_stu_lsg_fak = f'STU PER LEASING — SIP GRUP: NOTA · LAINNYA: FAKTUR (1 s.d {tanggal_akhir} {periode_bulan_tahun} vs Bulan Lalu Faktur)'
        st.markdown(f'<div class="section-title">{jdl_stu_lsg_fak}</div>', unsafe_allow_html=True)
        KREDIT_CATS = ['BAF', 'ADIRA', 'SOF', 'IMFI', 'OTHERS']

        def calc_stu_per_leasing_row(label_row, dealer_subset):   # dealer_subset=None → seluruh baris Faktur (semua dealer + sub dealer)
            sub_c = (fa_curr if dealer_subset is None else fa_curr[fa_curr['Dealer_Map_Leasing'].isin(dealer_subset)]) if not fa_curr.empty else pd.DataFrame()
            sub_l = (fa_lm if dealer_subset is None else fa_lm[fa_lm['Dealer_Map_Leasing'].isin(dealer_subset)]) if not fa_lm.empty else pd.DataFrame()
            row_d, kredit_c, kredit_l = {'NAMA DEALER': label_row}, 0, 0
            for lsg in KREDIT_CATS:
                c_val = int((sub_c['Leasing_Faktur_Clean'] == lsg).sum()) if not sub_c.empty else 0
                l_val = int((sub_l['Leasing_Faktur_Clean'] == lsg).sum()) if not sub_l.empty else 0
                row_d[lsg], row_d[f'{lsg} LM'] = c_val, l_val
                kredit_c += c_val; kredit_l += l_val
                if lsg == 'BAF': row_d['_baf_grw'], row_d['_baf_val'] = ((c_val / l_val * 100.0) if l_val > 0 else 0.0), c_val
            row_d['BCS'] = f'{(row_d["BAF"] / kredit_c * 100.0 if kredit_c > 0 else 0.0):.1f}%'
            row_d['KREDIT'], row_d['KREDIT LM'] = kredit_c, kredit_l
            cash_c = int((sub_c['Leasing_Faktur_Clean'] == 'CASH').sum()) if not sub_c.empty else 0
            cash_l = int((sub_l['Leasing_Faktur_Clean'] == 'CASH').sum()) if not sub_l.empty else 0
            row_d['CASH'], row_d['CASH LM'], row_d['TOTAL'], row_d['TOTAL LM'] = cash_c, cash_l, kredit_c + cash_c, kredit_l + cash_l
            return row_d

        full_rows_stu_lsg, item_rows_stu_lsg = [], []
        for area_name, d_list in AREA_DEALERS_STU_LEASING:
            area_dealer_rows = sorted([calc_stu_per_leasing_row(d_nm, [d_nm]) for d_nm in d_list], key=lambda r: (r['_baf_grw'], r['_baf_val']))
            full_rows_stu_lsg.extend(area_dealer_rows); item_rows_stu_lsg.extend(area_dealer_rows)
            full_rows_stu_lsg.append(calc_stu_per_leasing_row(area_name, d_list))

        _extra_dlr = sorted({str(d_) for _df_ in (fa_curr, fa_lm) if not _df_.empty for d_ in _df_['Dealer_Map_Leasing'].unique() if str(d_).strip() and str(d_) not in ALL_28_DEALERS})   # dealer / sub dealer di Faktur yang belum ada di daftar area
        if _extra_dlr:
            _ex_rows = sorted([calc_stu_per_leasing_row(d_nm, [d_nm]) for d_nm in _extra_dlr], key=lambda r: (r['_baf_grw'], r['_baf_val']))
            full_rows_stu_lsg.extend(_ex_rows); item_rows_stu_lsg.extend(_ex_rows)
            full_rows_stu_lsg.append(calc_stu_per_leasing_row('SUB DEALER / LAINNYA', _extra_dlr))
        full_rows_stu_lsg.append(calc_stu_per_leasing_row('TOTAL JEMBER', None))   # semua dealer di Faktur
        row_tot_bushido = calc_stu_per_leasing_row('TOTAL BUSHIDO', ['SIP PANJI', 'SIP BESUKI', 'SIP SIAGA', 'SIP SRONO', 'SIP SOBO', 'SIP GIRI', 'SIP A. YANI'])   # BUSHIDO = 7 SIP kota Situbondo & Banyuwangi; CREDIT SHARE mengikuti baris ini
        full_rows_stu_lsg.append(row_tot_bushido)

        kredit_bushido_c, kredit_bushido_l = safe_int(row_tot_bushido.get('KREDIT', 0)), safe_int(row_tot_bushido.get('KREDIT LM', 0))
        tot_bushido_c, tot_bushido_l = safe_int(row_tot_bushido.get('TOTAL', 0)), safe_int(row_tot_bushido.get('TOTAL LM', 0))
        cash_bushido_c, cash_bushido_l = safe_int(row_tot_bushido.get('CASH', 0)), safe_int(row_tot_bushido.get('CASH LM', 0))

        row_cs_bushido = {'NAMA DEALER': 'CREDIT SHARE BUSHIDO', 'BCS': row_tot_bushido.get('BCS', '0.0%'), '_baf_grw': 0.0, '_baf_val': 0}
        for lsg in KREDIT_CATS:
            val_c, val_l = safe_int(row_tot_bushido.get(lsg, 0)), safe_int(row_tot_bushido.get(f'{lsg} LM', 0))
            row_cs_bushido[lsg] = f'{(val_c / kredit_bushido_c * 100.0):.1f}%' if kredit_bushido_c > 0 else '0.0%'
            row_cs_bushido[f'{lsg} LM'] = f'{(val_l / kredit_bushido_l * 100.0):.1f}%' if kredit_bushido_l > 0 else '0.0%'
        row_cs_bushido['KREDIT'] = f'{(kredit_bushido_c / tot_bushido_c * 100.0):.1f}%' if tot_bushido_c > 0 else '0.0%'
        row_cs_bushido['KREDIT LM'] = f'{(kredit_bushido_l / tot_bushido_l * 100.0):.1f}%' if tot_bushido_l > 0 else '0.0%'
        row_cs_bushido['CASH'] = f'{(cash_bushido_c / tot_bushido_c * 100.0):.1f}%' if tot_bushido_c > 0 else '0.0%'
        row_cs_bushido['CASH LM'] = f'{(cash_bushido_l / tot_bushido_l * 100.0):.1f}%' if tot_bushido_l > 0 else '0.0%'
        row_cs_bushido['TOTAL'], row_cs_bushido['TOTAL LM'] = ('100.0%' if tot_bushido_c > 0 else '0.0%'), ('100.0%' if tot_bushido_l > 0 else '0.0%')
        full_rows_stu_lsg.append(row_cs_bushido)

        kol_stu_per_lsg = ['NAMA DEALER', 'BCS', 'BAF', 'BAF LM', 'ADIRA', 'ADIRA LM', 'SOF', 'SOF LM', 'IMFI', 'IMFI LM', 'OTHERS', 'OTHERS LM', 'KREDIT', 'KREDIT LM', 'CASH', 'CASH LM', 'TOTAL', 'TOTAL LM']
        render_compact_html_table(pd.DataFrame(item_rows_stu_lsg), pd.DataFrame(full_rows_stu_lsg), kol_stu_per_lsg, 'NAMA DEALER', '_baf_grw', key_suffix=f'STU_Per_Leasing_Tgl_{tanggal_akhir}', header_labels=kol_stu_per_lsg, ultra_compact=True, title_text=jdl_stu_lsg_fak)
    else:
        st.markdown(f'<div class="section-title">{jdl_stu_lsg_fak}</div>', unsafe_allow_html=True)
        st.warning('⚠️ File Faktur belum tersedia. Silakan unggah file Faktur di menu **📁 UPLOAD FILE**.')


# ============ RUNNING TEXT (pesan dari admin/SPV, tampil di atas dropdown dealer) ============
RUNNING_TEXT_FILE = _ABS('running_text.json')
HOT_HASIL_FILE = _ABS('hot_prospect_hasil.json')   # hasil tindak lanjut Hot Prospect per konsumen: {kunci: STU | FU | Reject by Leasing | Batal}
HOT_HASIL_OPTS = ['FU', 'STU', 'Reject by Leasing', 'Batal']

def bsg_render_running_text():
    """Tampilkan pesan berjalan (marquee) bila admin sudah mengisi & mengaktifkannya di tab Analisa & Action Plan."""
    d = load_json(RUNNING_TEXT_FILE)
    txt = str(d.get('text', '') or '').strip()
    if not txt or not d.get('active', True): return
    msg = ' &nbsp;&nbsp;•&nbsp;&nbsp; '.join(_esc(x_.strip()) for x_ in txt.splitlines() if x_.strip())
    dur = max(18, int(len(txt) * 0.22))   # makin panjang pesan, makin lama durasi agar tetap terbaca
    st.markdown(
        '<style>@keyframes bsgmq{0%{transform:translateX(0)}100%{transform:translateX(-100%)}}'
        '.bsg-mq{background:linear-gradient(90deg,#4318FF 0%,#3B6BFF 100%);border:1px solid #4318FF;border-radius:10px;overflow:hidden;white-space:nowrap;margin:0 0 12px 0;padding:8px 0;}'
        f'.bsg-mq span{{display:inline-block;padding-left:100%;font-size:15px;font-weight:700;color:#FFFFFF;animation:bsgmq {dur}s linear infinite;}}'
        '.bsg-mq:hover span{animation-play-state:paused;}</style>'
        f'<div class="bsg-mq"><span>📢 {msg}</span></div>', unsafe_allow_html=True)

# ============ AWARDING (label penghargaan + foto di atas running text — hanya Dashboard Dealer) ============
# (tampil tgl dari, tampil tgl sampai, data tgl dari, data tgl sampai, level, label) → performa AKUMULASI tgl 1 s.d d2
BSG_AWARD_CLUSTERS = [('JEMBER & BONDOWOSO', {'JEMBER', 'BONDOWOSO'}), ('BANYUWANGI & SITUBONDO', {'BANYUWANGI', 'SITUBONDO'})]
BSG_AWARD_LEVELS = [('dealer', 'DEALER'), ('koor', 'KOORDINATOR'), ('counter', 'COUNTER')]

def _bsg_award_photo_index():
    """Foto di menu UPLOAD FILE › Foto Awarding (cadangan: folder foto/). Aturan nama file:
    'SM SIP SOBO' = foto Shop Manager dealer · 'COUNTER SIP SOBO' = foto Counter dealer · selain itu = nama Koordinator itu sendiri."""
    try: base = os.path.dirname(os.path.abspath(__file__))
    except Exception: base = os.getcwd()
    idx = []
    for d_ in (AWARD_PHOTO_DIR, os.path.join(base, 'foto'), os.path.join(base, 'foto_awarding')):
        for p_ in glob.glob(os.path.join(glob.escape(d_), '*')):
            if not p_.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')): continue
            stem = clean_str(os.path.splitext(os.path.basename(p_))[0]); k_ = alnum_str(stem)
            if stem.startswith('SM '): idx.append(('sm', k_[2:], p_))
            elif stem.startswith('COUNTER'): idx.append(('counter', k_[7:], p_))
            else: idx.append(('person', k_, p_))
    return idx

def _bsg_award_find_photo(idx, level, ent, dlr):
    if not idx: return None
    if level == 'koor':
        k_ = alnum_str(clean_str(ent)); pl_ = [(r_, p_) for kd_, r_, p_ in idx if kd_ == 'person']
        if not k_ or not pl_: return None
        for r_, p_ in pl_:
            if r_ == k_: return p_
        for r_, p_ in pl_:
            if len(r_) >= 4 and len(k_) >= 4 and (r_ in k_ or k_ in r_): return p_
        import difflib
        best_ = max(pl_, key=lambda x_: difflib.SequenceMatcher(None, x_[0], k_).ratio())
        return best_[1] if difflib.SequenceMatcher(None, best_[0], k_).ratio() >= 0.88 else None
    t_ = alnum_str(clean_str(dlr)); kind = 'sm' if level == 'dealer' else 'counter'
    for kd_, r_, p_ in idx:
        if kd_ == kind and r_ and (r_ == t_ or (len(r_) >= 6 and (t_.startswith(r_) or r_.startswith(t_)))): return p_
    return None

@st.cache_data(show_spinner=False, max_entries=12)
def _bsg_award_img_uri(path_x, mt_x):
    import io
    from PIL import Image
    im = Image.open(path_x).convert('RGB'); w_, h_ = im.size; s_ = min(w_, h_)
    l_ = (w_ - s_) // 2
    im = im.crop((l_, 0, l_ + s_, s_)).resize((240, 240))   # kotak dari bagian atas foto (wajah)
    bf = io.BytesIO(); im.save(bf, format='JPEG', quality=85)
    return 'data:image/jpeg;base64,' + base64.b64encode(bf.getvalue()).decode()

def bsg_award_compute(level, d1, d2, cm=None, cy=None, lmm=None, lmy=None):
    """Performa AKUMULASI tgl d1..d2 per Dealer / Koordinator / Counter, dikelompokkan per cluster.
    Achievement = STU ÷ Target bulanan (sama dgn kartu Achievement dashboard) · Growth = STU vs STU bulan lalu pada rentang tanggal yang sama."""
    df = df_faktur_all
    if df is None or df.empty or any(c_ not in df.columns for c_ in ('Nama Dealer', 'bulan', 'tahun', 'hari')): return None
    key_col = 'Nama Dealer' if level == 'dealer' else 'Koor'
    if key_col not in df.columns: return None
    ok_d = {n_ for n_ in df['Nama Dealer'].astype(str).unique() if is_mds_dealer(n_)}
    f = df[df['Nama Dealer'].astype(str).isin(ok_d)]
    if f.empty: return None
    nrm = lambda s_: s_.astype(str).str.upper().str.replace(r'\s+', ' ', regex=True).str.strip()
    f = f.assign(_k=nrm(f[key_col]), _d=nrm(f['Nama Dealer']))
    cm, cy, lmm, lmy = (cm or current_month), (cy or current_year), (lmm or last_month), (lmy or last_month_year)   # bulan yang dinilai & pembandingnya
    m_cur, m_lm = (f['bulan'] == cm) & (f['tahun'] == cy), (f['bulan'] == lmm) & (f['tahun'] == lmy)
    rng = (f['hari'] >= d1) & (f['hari'] <= d2)
    cur, lm = f[m_cur & rng]['_k'].value_counts().to_dict(), f[m_lm & rng]['_k'].value_counts().to_dict()
    rec = f[m_cur | m_lm]
    cand = set(rec['_k'].unique())   # banner award: entitas HANYA yang tercatat di file Faktur (tanpa Database / Nota / SPK / Rating)
    if level != 'dealer':
        resigned = get_resigned_koor()
        cand = {e_ for e_ in cand if e_ and e_ not in ('NAN', 'NONE', 'LAIN-LAIN') and e_ not in resigned and not is_hidden_koor(e_) and (e_.startswith('COUNTER') == (level == 'counter'))}   # Shop Manager tidak ditampilkan
    else: cand = {e_ for e_ in cand if e_ and e_ not in ('NAN', 'NONE')}
    dlr_of = {}   # dealer tempat entitas bertugas (yang paling sering muncul di Faktur bulan ini / lalu)
    if level == 'dealer': dlr_of = {e_: e_ for e_ in cand}
    else:
        for e_, g_ in rec.groupby('_k')['_d']:
            if len(g_): dlr_of[e_] = g_.value_counts().index[0]
    if tabel_target_harian.get(d2, 0.0) <= 0: return None
    rows = []
    for e_ in cand:
        dl_ = dlr_of.get(e_)
        if not dl_: continue
        kota_ = mapping_dealer_kota.get(_nrm_dlr(dl_))
        cl_ = next((i_ for i_, (_, ks_) in enumerate(BSG_AWARD_CLUSTERS) if kota_ in ks_), None)
        if cl_ is None: continue
        tg = master_kpi_dealer_target(e_) if level == 'dealer' else master_kpi_stu_target(e_)   # T. STU di MASTER KPI (sama dgn dashboard)
        if tg <= 0: continue
        stu, stl = int(cur.get(e_, 0)), int(lm.get(e_, 0))
        rows.append({'n': e_, 'dlr': dl_, 'cl': cl_, 'stu': stu, 'stl': stl, 'tg': tg, 'ach': stu / tg * 100.0, 'grw': ((stu / stl - 1.0) * 100.0) if stl > 0 else None})
    return rows or None

def bsg_render_award_label():
    """Label AWARDING (foto) di atas running text — per cluster: 6 foto = (Dealer · Koordinator · Counter) × (Lowest Growth · Best Achievement).
    Tgl 8-14 → performa tgl 1-7 · tgl 15-21 → tgl 1-14 · tgl 22-akhir bulan → tgl 1-21."""
    cm_args, ttl_per = {}, None
    if tanggal_akhir <= 7:   # tgl 1-7: tampilkan HASIL CLOSING bulan lalu (1 bulan penuh) vs 2 bulan lalu, dari file Faktur yang sama
        d2 = 31; m2_, y2_ = (last_month - 1, last_month_year) if last_month > 1 else (12, last_month_year - 1)
        cm_args = {'cm': last_month, 'cy': last_month_year, 'lmm': m2_, 'lmy': y2_}; ttl_per = f'CLOSING {NAMA_BULAN_ID.get(last_month, last_month).upper()} {last_month_year}'
    elif tanggal_akhir <= 14: d2 = 7
    elif tanggal_akhir <= 21: d2 = 14
    else: d2 = 21
    ttl_per = ttl_per or f'Tgl 1 s.d {d2}'
    data = {}
    for lv, _lb in BSG_AWARD_LEVELS:
        try: data[lv] = bsg_award_compute(lv, 1, d2, **cm_args) or []
        except Exception: data[lv] = []
    if not any(data.values()): return
    idx = _bsg_award_photo_index()
    cats = [('grw', 'LOWEST GROWTH', '#D9480F', '#FFF1E8', 'min'), ('ach', 'BEST ACHIEVEMENT', '#15803D', '#E8F8EE', 'max')]   # Growth = terendah · Achievement = TERBAIK per cluster
    panels = ''
    for ci_, (cl_nm, _ks) in enumerate(BSG_AWARD_CLUSTERS):
        cards = ''
        for k_, ttl_, col_, bg_, md_ in cats:
            for lv, lv_lbl in BSG_AWARD_LEVELS:
                v_ = [r_ for r_ in data[lv] if r_['cl'] == ci_ and r_[k_] is not None]
                dlr_h = '-'
                if len(v_) < 2: pic_h = f'<div class="bsg-aw-img bsg-aw-ini" style="border-color:{col_};color:#94A3B8;">-</div>'
                else:
                    w_ = (min(v_, key=lambda r_: (round(r_[k_], 1), r_['stu'], r_['n'])) if md_ == 'min' else
                          max(v_, key=lambda r_: (round(r_[k_], 1), r_['stu'], r_['n'])))   # best = achievement tertinggi (seri → STU terbanyak)
                    dlr_h = _esc(w_['dlr'])   # nama dealer (untuk Koordinator & Counter = dealer tempat bertugas)
                    p_ = _bsg_award_find_photo(idx, lv, w_['n'], w_['dlr'])
                    try: uri_ = _bsg_award_img_uri(p_, os.path.getmtime(p_)) if p_ else None
                    except Exception: uri_ = None
                    pic_h = (f'<img class="bsg-aw-img" style="border-color:{col_};" src="{uri_}">' if uri_ else
                             f'<div class="bsg-aw-img bsg-aw-ini" style="border-color:{col_};color:{col_};" title="Foto belum diupload">{_esc(w_["n"] if lv != "dealer" else w_["dlr"])}</div>')
                cards += f'<div class="bsg-aw-c" style="--c:{col_};--bg:{bg_};">{pic_h}<div class="bsg-aw-t">{ttl_} {lv_lbl}</div><div class="bsg-aw-r">{dlr_h}</div></div>'
        panels += f'<div class="bsg-aw-p"><div class="bsg-aw-h">🏆 LOW GROWTH & BEST ACHIEVEMENT ( {cl_nm} ) — {ttl_per}</div><div class="bsg-aw-g">{cards}</div></div>'
    st.markdown(
        '<style>.bsg-aw{display:flex;flex-direction:column;gap:10px;margin:0 0 10px 0;}'
        '.bsg-aw-p{border:2px solid #F5B301;border-radius:14px;background:#FFFFFF;padding:8px 12px 10px 12px;}'
        '.bsg-aw-h{font-size:14px;font-weight:800;color:#C2570C;text-align:center;margin-bottom:8px;}'
        '.bsg-aw-g{display:grid;grid-template-columns:repeat(6,1fr);gap:8px;}@media(max-width:900px){.bsg-aw-g{grid-template-columns:repeat(3,1fr);}}'
        '.bsg-aw-c{border-radius:12px;padding:8px 4px;border-top:4px solid var(--c);background:var(--bg);text-align:center;}'
        '.bsg-aw-img{width:118px;height:118px;max-width:90%;aspect-ratio:1/1;border-radius:50%;object-fit:cover;border:4px solid;margin:0 auto 6px auto;display:block;}'
        '.bsg-aw-ini{display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;background:#FFFFFF;padding:8px;box-sizing:border-box;line-height:1.2;word-break:break-word;}'
        '.bsg-aw-t{font-size:11.5px;font-weight:800;color:var(--c);line-height:1.2;}.bsg-aw-r{font-size:14px;font-weight:800;color:#0F172A;margin-top:3px;line-height:1.2;}</style>'
        f'<div class="bsg-aw">{panels}</div>', unsafe_allow_html=True)

def bsg_admin_running_text_editor():
    """Hanya dipanggil dari tab Analisa & Action Plan (tab ini hanya tampil untuk SPV/admin)."""
    d = load_json(RUNNING_TEXT_FILE)
    st.markdown('<div class="section-title">📢 RUNNING TEXT — Pesan untuk Semua Tim</div>', unsafe_allow_html=True)
    st.caption('Pesan ini tampil berjalan di atas dropdown "Pilih Dealer untuk Review" untuk semua pengguna. Hanya akun SPV/admin yang melihat kotak ini. Baris baru dipisahkan dengan tanda •.')
    txt_new = st.text_area('Isi pesan:', value=str(d.get('text', '') or ''), height=100, max_chars=600, key='rt_text_in', placeholder='Contoh: Briefing pagi 08.30 · Laporan rekrutmen 11.00 · Visit market 13.00 · Daily report 16.00')
    act_new = st.checkbox('Tampilkan running text', value=bool(d.get('active', True)), key='rt_active_in')
    c_s, c_h, _ = st.columns([1, 1, 4])
    if c_s.button('💾 Simpan pesan', key='rt_save', type='primary', use_container_width=True):
        save_json({'text': txt_new.strip(), 'active': bool(act_new)}, RUNNING_TEXT_FILE); st.success('✅ Running text disimpan.'); st.rerun()
    if c_h.button('🗑️ Hapus pesan', key='rt_clear', use_container_width=True):
        save_json({'text': '', 'active': False}, RUNNING_TEXT_FILE); st.success('✅ Running text dihapus.'); st.rerun()
    st.divider()

# ---------------------------------------------------------------- helper CEK DATA (dipakai menu 🔎 CEK DATA) ----
def _jb_ok(n_x): return is_mds_dealer(n_x)   # hanya dealer berstatus MDS (Data Lookup kolom AM)
@st.cache_data(show_spinner=False, max_entries=6)   # dibatasi: Nota diperbarui otomatis → versi lama tidak menumpuk
def _jb_read_nota(path_x, mt_x, lk_mt_x=0.0):   # lk_mt_x = waktu ubah Data Lookup (cache ikut berubah saat lookup diganti)
    df_r = _nota_base(path_x, mt_x)
    cdn_x = 'Nama Dealer' if 'Nama Dealer' in df_r.columns else ('Dealer' if 'Dealer' in df_r.columns else None)
    if not cdn_x: return pd.DataFrame()
    df_r[cdn_x] = df_r[cdn_x].map(lookup_dealer_name)
    df_r = df_r[df_r[cdn_x].apply(_jb_ok)].copy(); df_r['_jb'] = df_r[cdn_x].astype(str).str.strip().str.upper(); df_r['_dlr0'] = df_r['_jb']   # _dlr0 = dealer asli (tetap walau _jb diganti kunci koor/salesman)
    _cl_n = next((c_ for c_ in df_r.columns if str(c_).strip().upper() == 'NAMA LEASING'), None); _ck_n = next((c_ for c_ in df_r.columns if str(c_).strip().upper() == 'KODE LEASING'), None)
    df_r['Leasing_Faktur_Clean'] = ([_nota_lsg_norm(a_, b_) for a_, b_ in zip(df_r[_cl_n].values, (df_r[_ck_n].values if _ck_n is not None else [''] * len(df_r)))] if _cl_n is not None else '')   # leasing NOTA → STU per leasing dari Nota
    df_r = assign_koor_and_sales(assign_type_from_lookup(df_r, mapping_type_lookup, mapping_type_lookup_nospace, None), tracker=None)   # Koordinator & Type Motor dari Data Lookup
    return df_r

jt_mkt = jt_dc = None   # tab Market Overview & Digital Content (khusus dealer SIP terdaftar di DEALER_LOKASI)
jt_an_tab = None   # tab Analisa di Dashboard Dealer (diisi di dalam cabang dashboard, dipakai halaman analisa di bawah)
_tick('siap tampil menu')
if IS_ADMIN and _TICKS:
    with st.sidebar.expander('⏱️ Waktu muat data (admin)'):
        _prev_t = 0.0
        for _lb_t, _tt_t in _TICKS: st.caption(f'{_lb_t}: +{_tt_t - _prev_t:.2f} dtk (total {_tt_t:.2f})'); _prev_t = _tt_t
if menu_pilihan == MASTER_TAB:
    st.markdown(f'<div class="main-title">MASTER TARGET (1 s.d {tanggal_akhir} {periode_bulan_tahun})</div><div class="sub-title">Target (T.) vs Result (R.) — Dealer, Koordinator & Counter · isi langsung di tabel atau lewat Excel (unduh template → isi → unggah)</div>', unsafe_allow_html=True)

    with st.expander('📆 Hari Libur Nasional', expanded=False):
        st.caption('Hari Minggu & tanggal libur di bawah ini tidak dihitung sebagai hari aktif (AVG, AVG 3/7, Forecast).')
        _lib_txt = st.text_area('Tanggal libur (YYYY-MM-DD, satu per baris)', value='\n'.join(sorted(d_l.isoformat() for d_l in LIBUR_SET)), height=200, key='libur_txt')
        if st.button('💾 Simpan Hari Libur', key='libur_save', use_container_width=True):
            save_json({'dates': sorted(d_l.isoformat() for d_l in _parse_libur(re.split(r'[\s,;]+', _lib_txt)))}, LIBUR_FILE); st.rerun()

    saved_kpi = load_json(KPI_SAVED_FILE)
    saved_td = load_json(TARGET_DEALER_FILE)
    saved_tk = load_json(TARGET_KOOR_FILE)

    KPI_METRIC_COLS = ['T. STU', 'R. STU', 'T. MAXI', 'R. MAXI', 'T. CLASSY', 'R. CLASSY', 'T. MP', 'R. MP', 'T. INC', 'R. INC', 'T. ACC%', 'R. ACC%', 'T. MYDR', 'R. MYDR', 'T. G REV', 'R. G REV']
    KPI_EDITABLE_COLS = ['T. STU', 'T. MAXI', 'T. CLASSY', 'T. MP', 'T. INC', 'T. ACC%']   # T. G REV (target tetap 40) & R. G REV (= TOTAL − START) dihitung otomatis; yang diisi manual: START G REV & TOTAL G REV (tabel Dealer)
    KPI_PAIRS_ALL = [('T. STU', 'R. STU'), ('T. MAXI', 'R. MAXI'), ('T. CLASSY', 'R. CLASSY'), ('T. MP', 'R. MP'), ('T. INC', 'R. INC'), ('T. ACC%', 'R. ACC%'), ('T. MYDR', 'R. MYDR'), ('T. G REV', 'R. G REV'), ('T. DB', 'R. DB'), ('T. Walk In', 'R. Walk In')]

    def kpi_metric_cols(section_key):
        # Koordinator: + DB | Counter: + DB & Walk In | Dealer: kolom dasar
        return KPI_METRIC_COLS + {'koor': ['T. DB', 'R. DB'], 'counter': ['T. DB', 'R. DB', 'T. Walk In', 'R. Walk In'], 'dealer': [GREV_START_COL, GREV_TOTAL_COL, KPI_URL_COL]}.get(section_key, [])

    def kpi_editable_cols(section_key):
        if section_key == 'dealer': return list(KPI_EDITABLE_COLS) + [GREV_START_COL, GREV_TOTAL_COL, KPI_URL_COL]
        # G REV koordinator/counter mengikuti dealer -> tidak diedit di sini
        return list(KPI_EDITABLE_COLS) + ['T. DB'] + (['T. Walk In'] if section_key == 'counter' else [])

    def build_kpi_capture_html(df_full, name_col, title_txt, dom_id, metric_cols=None):
        cols_all = [name_col] + (metric_cols or KPI_METRIC_COLS)
        html = [f'<div id="{dom_id}" class="compact-table-wrap"><div class="cap-title-banner">🐺 {title_txt}</div><table class="compact-tbl"><thead><tr>']
        for c in cols_all:
            bg_th = 'background-color:#EAF0FF;color:#1E3A8A;'
            html.append(f'<th style="{bg_th}">{c}</th>')
        html.append('</tr></thead><tbody>')
        for _, row in df_full.iterrows():
            nm = str(row[name_col])
            is_tot = nm == 'TOTAL'
            tr_style = 'background-color:#FFFFFF;color:#1E3A8A;font-weight:800;' if is_tot else ''
            html.append(f'<tr style="{tr_style}">')
            for c in cols_all:
                val = row[c]
                disp_v = f"{val:.1f}%" if c in ['T. ACC%', 'R. ACC%'] else str(val)
                cell_st = 'color:#1E3A8A;background-color:#FFFFFF;' + ('font-weight:700;' if (c == name_col or is_tot) else '')
                html.append(f'<td style="{cell_st}">{disp_v}</td>')
            html.append('</tr>')
        html.append('</tbody></table></div>')
        return ''.join(html)

    def render_kpi_section(df_items, df_full, name_col, section_key, title_txt, btn_label):
        if df_full is None or df_full.empty:
            st.info(f"ℹ️ Belum ada data untuk {title_txt}.")
            return
        metric_cols_sec, edit_cols_sec = kpi_metric_cols(section_key), kpi_editable_cols(section_key)
        cols_show = [name_col] + metric_cols_sec

        def sty_kpi(row):   # tabel Master Target: semua sel berwarna putih (tanpa warna status)
            if str(row[name_col]) == 'TOTAL':
                return ['background-color: #FFFFFF; color: #1E3A8A; font-weight: 800'] * len(row)
            return ['background-color: #FFFFFF; color: #1E3A8A' + ('; font-weight: 700' if c == name_col else '') if c != '✖' else '' for c in row.index]

        col_cfg = {name_col: st.column_config.TextColumn(name_col, width="medium")}
        for c in metric_cols_sec:
            if c == KPI_URL_COL:
                col_cfg[c] = st.column_config.TextColumn(c, width="large", help='Tempel link Google Maps dealer (boleh diisi lewat Excel). Dipakai untuk menarik jumlah review via Apify.')
            elif c in ['T. ACC%', 'R. ACC%']:
                col_cfg[c] = st.column_config.NumberColumn(c, width="small", format="%.1f%%")
            elif c == GREV_START_COL:
                col_cfg[c] = st.column_config.NumberColumn(c, width="small", format="%d", help=f'Jumlah TOTAL review Google dealer di AWAL bulan (isi manual). Result bulan ini = {GREV_TOTAL_COL} − {GREV_START_COL}.')
            elif c == GREV_TOTAL_COL:
                col_cfg[c] = st.column_config.NumberColumn(c, width="small", format="%d", help='Jumlah total review Google hasil tarikan terakhir (otomatis dari Apify; boleh diisi manual).')
            elif c == 'T. G REV' and section_key == 'dealer':
                col_cfg[c] = st.column_config.NumberColumn(c, width="small", format="%d", help=f'Target TAMBAHAN review Google per bulan = {GREV_TARGET_ADD} (tetap).')
            elif c == 'R. G REV' and section_key == 'dealer':
                col_cfg[c] = st.column_config.NumberColumn(c, width="small", format="%d", help=f'Result bulan ini = {GREV_TOTAL_COL} − {GREV_START_COL}.')
            else:
                col_cfg[c] = st.column_config.NumberColumn(c, width="small", format="%d")

        disabled_cols = [c for c in cols_show if c not in edit_cols_sec]
        _can_del = section_key in ('koor', 'counter')   # kolom ✖ = hapus Koordinator / Counter yang resign
        df_view = df_full[cols_show].copy()
        if _can_del:
            df_view.insert(1, '✖', False)
            col_cfg['✖'] = st.column_config.CheckboxColumn('✖', width='small', help='Centang lalu klik tombol Hapus di bawah tabel (untuk koordinator / counter yang resign)')
        ed_df = st.data_editor(
            df_view.style.apply(sty_kpi, axis=1),
            hide_index=True,
            use_container_width=True,
            height=calc_table_height(df_full),
            column_config=col_cfg,
            disabled=disabled_cols,
            key=f'editor_kpi_{section_key}'
        )
        def _save_rows(df_rows):
            cur_all = load_json(KPI_SAVED_FILE)
            sec_dict = cur_all.get(section_key, {})
            td_sync = load_json(TARGET_DEALER_FILE) if section_key == 'dealer' else load_json(TARGET_KOOR_FILE)
            tj_sync = load_json(TARGET_LAIN_FILE) if section_key == 'dealer' else {}
            _grev_chg = {}   # R. G REV yang diubah manual → ikut dicatat ke riwayat harian Google Review
            for _, r in df_rows.iterrows():
                enm = str(r[name_col])
                if enm == 'TOTAL': continue
                if section_key == 'dealer' and GREV_TOTAL_COL in edit_cols_sec and safe_int(r[GREV_TOTAL_COL]) != safe_int((sec_dict.get(enm, {}) or {}).get('R. G REV', 0)): _grev_chg[enm] = safe_int(r[GREV_TOTAL_COL])
                sec_dict[enm] = {**(sec_dict.get(enm, {}) or {}), **{k_ed: (str(r[k_ed] if not pd.isna(r[k_ed]) else '').strip() if k_ed == KPI_URL_COL else (safe_float(r[k_ed]) if 'ACC%' in k_ed else safe_int(r[k_ed]))) for k_ed in edit_cols_sec}}   # kolom lain (mis. waktu tarik Apify) dipertahankan
                if section_key == 'dealer' and GREV_TOTAL_COL in sec_dict[enm]: sec_dict[enm]['R. G REV'] = sec_dict[enm].pop(GREV_TOTAL_COL)   # TOTAL G REV disimpan di kunci lama 'R. G REV' (dipakai tarikan Apify & riwayat harian)
                if section_key == 'dealer' and enm not in daftar_dealer:
                    for k_old in [k_ for k_ in tj_sync if _nrm_dlr(k_) == _nrm_dlr(enm)]: tj_sync.pop(k_old, None)
                    tj_sync[enm] = safe_int(r['T. STU'])
                else:
                    td_sync[enm] = safe_int(r['T. STU'])
            cur_all[section_key] = sec_dict
            save_json(cur_all, KPI_SAVED_FILE)
            if _grev_chg and grev_hist_record(_grev_chg):
                try: gcs_sync_up()
                except Exception: pass
            if section_key == 'dealer': save_json(tj_sync, TARGET_LAIN_FILE)
            save_json(td_sync, TARGET_DEALER_FILE if section_key == 'dealer' else TARGET_KOOR_FILE)
            st.success(f'✅ Target & Data {title_txt} berhasil disimpan!')
            st.rerun()
        c_b1, c_b2 = st.columns([1, 3])
        with c_b1:
            if st.button(btn_label, type='primary', key=f'btn_save_kpi_{section_key}'): _save_rows(ed_df)
        if section_key == 'dealer': st.caption('ℹ️ Penarikan Google Review hari ini (Apify) ada di menu 🗃️ UPLOAD BY MD (baris ke-2). Kolom URL GOOGLE tetap diisi di tabel ini.')
        if section_key == 'dealer' and GREV_START_COL in df_items.columns:
            _no_start = [str(r_[name_col]) for _, r_ in df_items.iterrows() if safe_int(r_[GREV_TOTAL_COL]) > 0 and safe_int(r_[GREV_START_COL]) <= 0]
            st.caption(f'ℹ️ Google Review: target tambahan **{GREV_TARGET_ADD} review / bulan** · Result = {GREV_TOTAL_COL} (tarikan terakhir) − {GREV_START_COL} (isi manual di awal bulan).')
            if _no_start: st.warning(f'⚠️ {GREV_START_COL} belum diisi untuk: ' + ', '.join(_no_start) + ' — result Google Review dihitung 0 sampai START diisi.')
        if _can_del:
            _sel_del = [str(r_[name_col]) for _, r_ in ed_df.iterrows() if bool(r_.get('✖')) and str(r_[name_col]) != 'TOTAL']
            _pk = f'kpi_del_pending_{section_key}'
            if _sel_del and st.button(f'✖ Hapus {len(_sel_del)} terpilih (resign)', key=f'btn_del_kpi_{section_key}'):
                st.session_state[_pk] = _sel_del; st.rerun()
            _pend = st.session_state.get(_pk)
            if _pend:
                st.warning('Hapus data **' + ', '.join(_pend) + '**? Target & isian KPI-nya dihapus dan namanya disembunyikan dari tabel Master KPI & Dashboard KPI.')
                _cy, _cn, _ = st.columns([1, 1, 3])
                if _cy.button('✅ Ya, hapus', key=f'btn_del_yes_{section_key}', type='primary'):
                    _all = load_json(KPI_SAVED_FILE); _sd = _all.get(section_key, {}); _tkf = load_json(TARGET_KOOR_FILE)
                    for _n in _pend: _sd.pop(_n, None); _tkf.pop(_n, None)
                    _all[section_key] = _sd; save_json(_all, KPI_SAVED_FILE); save_json(_tkf, TARGET_KOOR_FILE)
                    set_resigned_koor(get_resigned_koor() | {clean_str(x_) for x_ in _pend})
                    st.session_state.pop(_pk, None); st.success('✅ Data berhasil dihapus: ' + ', '.join(_pend)); st.rerun()
                if _cn.button('Batal', key=f'btn_del_no_{section_key}'): st.session_state.pop(_pk, None); st.rerun()
        with c_b2:
            cap_id = f'cap_kpi_{section_key}'
            cap_html = build_kpi_capture_html(df_full, name_col, title_txt, cap_id, [c_ for c_ in metric_cols_sec if c_ != KPI_URL_COL])
            render_table_image_buttons(cap_id, f'{title_txt}_Tgl_{tanggal_akhir}', standalone_html=cap_html)

        with st.expander('📥 Excel — unduh template, isi di Excel, lalu unggah kembali', expanded=False):
            import io as _io
            _xl_cols = [name_col] + edit_cols_sec
            _xl_base = df_full[df_full[name_col].astype(str) != 'TOTAL'][_xl_cols].copy().reset_index(drop=True)
            _bio = _io.BytesIO()
            with pd.ExcelWriter(_bio, engine='openpyxl') as _wr:
                _xl_base.to_excel(_wr, index=False, sheet_name='Master Target')
                _ws = _wr.sheets['Master Target']
                for _ci, _cn in enumerate(_xl_cols, start=1): _ws.column_dimensions[_ws.cell(row=1, column=_ci).column_letter].width = 30 if _ci == 1 else (60 if _cn == KPI_URL_COL else 13)
            st.download_button('⬇️ Unduh template Excel', data=_bio.getvalue(), file_name=f'Master_Target_{section_key}_{periode_bulan_tahun.replace(" ", "_")}.xlsx',
                               mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', key=f'dl_kpi_{section_key}')
            st.caption(f'Isi kolom target ({", ".join(edit_cols_sec)}). Jangan ubah kolom nama — nama dicocokkan dengan tabel; sel kosong = nilai lama dipertahankan.')
            _up = st.file_uploader('Unggah Excel yang sudah diisi', type=['xlsx', 'xls'], key=f'up_kpi_{section_key}')
            if _up is not None:
                try:
                    _du = pd.read_excel(_up)
                    _du.columns = [str(c_).strip() for c_ in _du.columns]
                    if name_col not in _du.columns: raise ValueError(f'Kolom "{name_col}" tidak ditemukan — gunakan template yang diunduh dari sini.')
                    _du['_k'] = _du[name_col].map(lambda v_: clean_str(v_))
                    _du = _du[_du['_k'] != ''].drop_duplicates('_k', keep='last').set_index('_k')
                    _mrg, _ign = _xl_base.copy(), [n_ for n_ in _du.index if n_ not in set(_xl_base[name_col].map(clean_str))]
                    _chg = 0
                    for _ix, _rw in _mrg.iterrows():
                        _kk = clean_str(_rw[name_col])
                        if _kk not in _du.index: continue
                        for _c in edit_cols_sec:
                            if _c not in _du.columns: continue
                            _v = _du.at[_kk, _c]
                            if pd.isna(_v) or str(_v).strip() == '': continue
                            _nv = str(_v).strip() if _c == KPI_URL_COL else (safe_float(str(_v).replace('%', '').replace(',', '.')) if 'ACC%' in _c else safe_int(safe_float(str(_v).replace(',', '.'))))
                            if _nv != _rw[_c]: _chg += 1
                            _mrg.at[_ix, _c] = _nv
                    st.dataframe(_mrg, hide_index=True, use_container_width=True, height=min(420, calc_table_height(_mrg)))
                    st.info(f'Terbaca {len(_du)} baris · {_chg} sel berubah' + (f' · nama tidak ada di tabel & diabaikan: {", ".join(_ign)}' if _ign else ''))
                    if st.button('✅ Terapkan ke sistem', type='primary', key=f'btn_apply_xl_{section_key}'): _save_rows(_mrg)
                except Exception as _e:
                    st.error(f'❌ File Excel tidak dapat dibaca: {_e}')

    df_kpi_dlr_items, df_kpi_dlr_full = build_kpi_section_df(get_mds_dealer_list(), 'NAMA DEALER', 'dealer', 'dealer')
    if not df_kpi_dlr_full.empty:
        tot_d = df_kpi_dlr_full.iloc[-1]
        tot_d = df_kpi_dlr_full.iloc[-1]
        bsg_safe(bsg_render_master_kpi_cards, tot_d, target_persen_harian, label="Kartu KPI")

    st.divider()
    jdl_kpi_1 = f'1. TABEL KPI DEALER (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
    st.markdown(f'<div class="section-title">{jdl_kpi_1}</div>', unsafe_allow_html=True)
    render_kpi_section(df_kpi_dlr_items, df_kpi_dlr_full, 'NAMA DEALER', 'dealer', jdl_kpi_1, '💾 Simpan KPI Dealer')

    ent_all_kpi = set(clean_str(v) for v in mapping_salesman_koor.values() if clean_str(v)) | set(k for k in saved_tk.keys() if k != 'TOTAL')
    for d_s, ck in [(df_faktur, 'Koor'), (df_nota, 'Koor'), (df_database, 'Koor'), (df_spk, 'Koor_SPK'), (df_rating, 'Koor')]:
        if d_s is not None and ck in d_s.columns:
            ent_all_kpi.update(clean_str(k) for k in d_s[ck].dropna().unique() if clean_str(k) and clean_str(k) not in ['LAIN-LAIN', 'NAN', 'NONE'])

    ent_all_kpi -= get_resigned_koor()   # koordinator / counter yang sudah dihapus (resign)
    koor_entities = sorted([e for e in ent_all_kpi if not e.upper().startswith('COUNTER')])
    cnt_entities = sorted([e for e in ent_all_kpi if e.upper().startswith('COUNTER')])

    st.divider()
    jdl_kpi_2 = f'2. TABEL KPI KOORDINATOR (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
    st.markdown(f'<div class="section-title">{jdl_kpi_2}</div>', unsafe_allow_html=True)
    render_unmapped_salesman_alert('kpi_koor')
    df_kpi_kr_items, df_kpi_kr_full = build_kpi_section_df(koor_entities, 'NAMA KOORDINATOR', 'koor', 'koor')
    render_kpi_section(df_kpi_kr_items, df_kpi_kr_full, 'NAMA KOORDINATOR', 'koor', jdl_kpi_2, '💾 Simpan KPI Koordinator')

    st.divider()
    jdl_kpi_3 = f'3. TABEL KPI COUNTER (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
    st.markdown(f'<div class="section-title">{jdl_kpi_3}</div>', unsafe_allow_html=True)
    df_kpi_cnt_items, df_kpi_cnt_full = build_kpi_section_df(cnt_entities, 'NAMA COUNTER', 'counter', 'counter')
    render_kpi_section(df_kpi_cnt_items, df_kpi_cnt_full, 'NAMA COUNTER', 'counter', jdl_kpi_3, '💾 Simpan KPI Counter')

    _rs_now = sorted(get_resigned_koor())
    if _rs_now:
        with st.expander(f'♻️ Koordinator / Counter yang dihapus ({len(_rs_now)})', expanded=False):
            st.caption('Pulihkan bila salah hapus. Target & isian KPI yang sudah dihapus tidak kembali (diisi ulang dari default).')
            _rs_pick = st.multiselect('Pilih nama untuk dipulihkan:', _rs_now, key='kpi_restore_pick')
            if st.button('♻️ Pulihkan terpilih', key='btn_kpi_restore', disabled=not _rs_pick):
                set_resigned_koor(set(_rs_now) - {clean_str(x_) for x_ in _rs_pick}); st.rerun()

elif menu_pilihan == KPI_TAB:
    st.markdown(f'<div class="main-title">DASHBOARD KPI (1 s.d {tanggal_akhir} {periode_bulan_tahun})</div><div class="sub-title">Laporan Key Performance Indicator — poin, grade & capaian tiap KPI (Target & Result dari MASTER KPI)</div>', unsafe_allow_html=True)
    col_d1, col_d2 = st.columns([1, 2])
    _kpi_opts = [KPI_PICK] + _kpi_dealers() + [KPI_TOT_JB, KPI_TOT_BS]   # 2 total kelompok kota MDS (tersedia untuk semua pengguna); default tetap '(please select dealer)'
    if st.session_state.get('sel_dash_kpi') not in _kpi_opts: st.session_state['sel_dash_kpi'] = KPI_PICK   # pilihan lama (mis. TOTAL BUSHIDO) tidak lagi ada → kembali ke default
    with col_d1: sel_dash = st.selectbox('🏢 Pilih Dealer:', _kpi_opts, index=0, key='sel_dash_kpi')   # default: belum ada dealer dipilih · total per kelompok kota di paling bawah
    # Bobot otomatis: total kelompok kota -> bobot MDS (sesuai gambar) | pilih dealer -> bobot Dealer (sesuai Excel R-MDS)
    scheme_dash = 'MDS' if sel_dash in (KPI_TOT_JB, KPI_TOT_BS) else 'DEALER'
    _grp_dash = set(_kpi_subset_dealers(sel_dash)) if sel_dash in (KPI_TOT_JB, KPI_TOT_BS) else None   # pilih MDS → tabel ranking Dealer/Koordinator/Counter hanya berisi dealer kelompok itu; pilihan lain → semua
    with col_d2:
        st.write('')
        if sel_dash != KPI_PICK: st.caption('⚖️ Bobot poin otomatis: **' + ('MDS (sesuai gambar)' if scheme_dash == 'MDS' else 'Dealer (sesuai Excel R-MDS)') + '**')

    st.caption('ℹ️ Input KPI Manual (OPR, MYM, GRT, OPS) & Input Target Dealer sekarang ada di menu ✅ CEK DATA — lihat bagian "Data input yang masih perlu dilengkapi".')
    date_lbl_dash = f'{tanggal_akhir} {DASH_ABBR.get(current_month, "")} {current_year}'   # dipakai juga oleh Dashboard KPI Koordinator & Counter di bawah
    date_short_dash = f'{tanggal_akhir:02d}/{current_month:02d}/{current_year}'
    if sel_dash == KPI_PICK:
        st.info('ℹ️ Pilih dealer pada drop box **🏢 Pilih Dealer** untuk menampilkan Dashboard KPI. ')
    else:
        inputs_dash = get_dashboard_kpi_inputs((sel_dash,) if scheme_dash == 'MDS' else ())
        rows_sel, s_sel, p_sel, t_sel = kpi_score_entity(inputs_dash[sel_dash], scheme_dash)
        dealer_tbl = []
        for d_k in _kpi_dealers():
            if _grp_dash is not None and d_k not in _grp_dash: continue
            r_k, s_k, p_k, t_k = kpi_score_entity(inputs_dash[d_k], scheme_dash)
            dealer_tbl.append({'name': d_k, 'code': KPI_DEALER_CODES.get(d_k, '-'), 'point': t_k, 'grade': kpi_grade(t_k), 'sales': s_k, 'process': p_k, 'achv': {c: r_k[c]['achv'] for c in KPI_CODES}, 'note': kpi_note(p_k)})
        dealer_tbl.sort(key=lambda x_d: (-x_d['point'], -x_d['process']))
        note_dash = ('Bobot skema MDS (sesuai gambar): OPS level supervisor, nilainya sama untuk semua dealer.' if scheme_dash == 'MDS' else 'Bobot skema Dealer (Excel R-MDS): OPR 15 & OPS 0; STU/MAX/CLS memakai 75% poin dasar.') + ' Kolom NOTE: PROCESS ≥45 tanpa potongan, 30–44 = CUT 30%, <30 = CUT 50%. CONCLUTION tampil mulai tgl 27.'
        dash_html = build_dashboard_kpi_html(sel_dash, date_lbl_dash, date_short_dash, rows_sel, s_sel, p_sel, t_sel, dealer_tbl, sel_dash, tanggal_akhir >= 27, note_dash)
        st.markdown(dash_html, unsafe_allow_html=True)
        dash_html_cap = build_dashboard_kpi_html(sel_dash, date_lbl_dash, date_short_dash, rows_sel, s_sel, p_sel, t_sel, dealer_tbl, sel_dash, tanggal_akhir >= 27, note_dash, with_rank=False)   # copy/download HD: dashboard saja, tanpa tabel ranking
        cap_dash = f'<div style="width:1320px;background-color:#FFFFFF;padding:18px 20px;box-sizing:border-box;">{dash_html_cap}</div>'
        render_table_image_buttons('cap_dashboard_kpi', f'Dashboard_KPI_{sel_dash}_Tgl_{tanggal_akhir}', standalone_html=cap_dash)

    koor_focus, cnt_focus = get_focus_entities()
    if _grp_dash is not None:   # hanya koordinator & counter dari dealer kelompok MDS terpilih (pilihan & tabel ranking)
        koor_focus = [e_ for e_ in koor_focus if kpi_entity_dealer(e_) in _grp_dash]; cnt_focus = [e_ for e_ in cnt_focus if kpi_entity_dealer(e_) in _grp_dash]
        st.caption(f'📌 Ranking Dealer, Koordinator & Counter di bawah hanya menampilkan dealer {sel_dash}. Pilih dealer lain / kosongkan pilihan untuk melihat semua.')
    st.divider()
    render_entity_kpi_dashboard('koor', koor_focus, f'DASHBOARD KPI KOORDINATOR (1 s.d {tanggal_akhir} {periode_bulan_tahun})', 'sel_dash_kpi_koor', date_lbl_dash, date_short_dash)
    st.divider()
    render_entity_kpi_dashboard('counter', cnt_focus, f'DASHBOARD KPI COUNTER (1 s.d {tanggal_akhir} {periode_bulan_tahun})', 'sel_dash_kpi_counter', date_lbl_dash, date_short_dash)

elif menu_pilihan == CEK_TAB:
    bsg_render_running_text()
    st.markdown(f'<div class="main-title">🔎 CEK DATA (1 s.d {tanggal_akhir} {periode_bulan_tahun})</div>', unsafe_allow_html=True)
    st.caption('Pusat notifikasi & pengecekan data: salesman tanpa Koordinator, pemecahan Point Code, dan hasil Lookup Koordinator / Type Motor / Nama Dealer.')
    render_unmapped_salesman_alert('cek_data')   # notifikasi salesman yang belum punya Koordinator di Data Lookup
    with st.expander('🔍 Cek pemecahan Database per Point Code (Sentral → Balung, Nangkaan → Bondowoso, Panji → Besuki)', expanded=False):
        _pcd = df_database_unfiltered
        if _pcd is None or _pcd.empty or 'Dealer_File_Asal' not in _pcd.columns: st.caption('Belum ada data Database.')
        else:
            _pcd = _pcd[_pcd['Dealer_File_Asal'].isin(['SENTRAL YAMAHA JEMBER', 'SIP NANGKAAN', 'SIP PANJI', 'SIP BALUNG', 'SIP BONDOWOSO', 'SIP BESUKI'])]
            if _pcd.empty: st.caption('File Database Sentral / Nangkaan belum diunggah.')
            else:
                st.dataframe(pd.crosstab(_pcd['Dealer_File_Asal'].rename('FILE ASAL'), _pcd['Nama_Dealer_Clean'].rename('DEALER HASIL LOOKUP'), margins=True, margins_name='TOTAL'), use_container_width=True)
                st.caption(f'Point Code terbaca di lookup: {len(mapping_point_code):,}. Baris yang Point Code-nya tidak ada di lookup tetap memakai dealer dari nama file.')
                _pcd2 = _pcd[_pcd['Dealer_File_Asal'].isin(['SIP PANJI', 'SIP BESUKI'])].copy()
                _pcc = next((c_ for c_ in _pcd2.columns if str(c_).strip().upper() == 'POINT CODE'), None)
                _pnc = next((c_ for c_ in _pcd2.columns if str(c_).strip().upper() == 'POINT NAME'), None)
                if _pcc is not None and not _pcd2.empty:
                    _pcd2['_PC'] = _pcd2[_pcc].map(lambda v_: _pc_key(v_) if pd.notna(v_) else '(KOSONG)')
                    _pcd2['_PN'] = _pcd2[_pnc].astype(str).str.strip().str.upper() if _pnc is not None else '-'
                    _pcd2['_ADA_LOOKUP'] = _pcd2['_PC'].map(lambda k_: 'YA' if k_ in mapping_point_code else 'TIDAK')
                    st.markdown('**Rincian Panji / Besuki: Point Code × Point Name × hasil lookup**')
                    st.dataframe(_pcd2.groupby(['_PC', '_PN', '_ADA_LOOKUP', 'Nama_Dealer_Clean']).size().rename('BARIS').reset_index().rename(columns={'_PC': 'POINT CODE', '_PN': 'POINT NAME', '_ADA_LOOKUP': 'ADA DI LOOKUP', 'Nama_Dealer_Clean': 'DEALER FINAL'}), use_container_width=True, hide_index=True)
                    _miss = _pcd2[_pcd2['_ADA_LOOKUP'] == 'TIDAK']
                    if len(_miss): st.warning(f'{len(_miss):,} baris Panji/Besuki memiliki Point Code yang TIDAK ada di Data Lookup (kolom V): ' + ', '.join(sorted(_miss['_PC'].unique())) + '. Baris ini memakai nama file / Point Name.')
                    _mm = _pcd2[(_pcd2['_PN'].str.contains('BESUKI', na=False)) != (_pcd2['Nama_Dealer_Clean'] == 'SIP BESUKI')]
                    if len(_mm): st.warning(f'{len(_mm):,} baris: Point Name dan hasil lookup tidak sejalan (cek Point Code-nya).')
                if PC_CONFLICT: st.warning('Point Code ganda di Data Lookup dengan dealer berbeda (dipakai yang pertama): ' + '; '.join(f'{a_}: {b_} vs {c_}' for a_, b_, c_ in PC_CONFLICT[:10]))
    with st.expander('✅ Cek Lookup — Koordinator, Type Motor & Nama Dealer (Database, Faktur, Nota, SPK)', expanded=False):
        try: _nt_aud = _jb_read_nota(path_nota, get_file_mtime(path_nota), get_file_mtime(path_lookup)) if path_nota else pd.DataFrame()
        except Exception: _nt_aud = pd.DataFrame()
        _aud, _tk_map = [], {}
        for _fn_a, _d_a, _dc_a, _kc_a in [('DATABASE (type = kolom L)', df_database_alldlr, 'Nama_Dealer_Clean', 'Koor'), ('FAKTUR', df_faktur_all, 'Nama Dealer', 'Koor'), ('NOTA', _nt_aud, '_jb', 'Koor'), ('SPK', df_spk_alldlr, 'Nama_Dealer_SPK', 'Koor_SPK')]:
            if _d_a is None or _d_a.empty: _aud.append({'FILE': _fn_a, 'BARIS': 0, 'TYPE TERLOOKUP': '-', 'KOORDINATOR TERLOOKUP': '-', 'DEALER TERLOOKUP': '-'}); continue
            _n_a = len(_d_a)
            if _kc_a in _d_a.columns and 'Salesman_Clean' in _d_a.columns and _dc_a in _d_a.columns:
                for (_dl_k, _sm_k), _c_k in _d_a[_d_a[_kc_a].astype(str) == 'LAIN-LAIN'].groupby([_dc_a, 'Salesman_Clean']).size().items():
                    _tk_map[(str(_dl_k), str(_sm_k))] = max(_tk_map.get((str(_dl_k), str(_sm_k)), 0), int(_c_k))
            _t_a = int((_d_a['Type_Clean'] != 'LAIN-LAIN').sum()) if 'Type_Clean' in _d_a.columns else 0
            _k_a = int((_d_a[_kc_a].astype(str) != 'LAIN-LAIN').sum()) if _kc_a in _d_a.columns else 0
            _dl_a = int(_d_a[_dc_a].astype(str).str.strip().str.upper().apply(lambda x_: _jb_ok(x_) or x_ in daftar_dealer).sum()) if _dc_a in _d_a.columns else 0
            _aud.append({'FILE': _fn_a, 'BARIS': _n_a, 'TYPE TERLOOKUP': f'{_t_a:,} ({_t_a / _n_a * 100:.1f}%)', 'KOORDINATOR TERLOOKUP': f'{_k_a:,} ({_k_a / _n_a * 100:.1f}%)', 'DEALER TERLOOKUP': f'{_dl_a:,} ({_dl_a / _n_a * 100:.1f}%)'})
        st.dataframe(pd.DataFrame(_aud), use_container_width=True, hide_index=True)
        if FILTER_SM_LOG:
            st.caption('Aturan funnel: untuk Nota, SPK & Rating hanya salesman yang namanya ada di file Database yang dihitung (Counter tetap dihitung). FAKTUR / STU tidak difilter, jadi angkanya sama dengan file Faktur. Baris dengan salesman di luar Database dibuang dari analisa funnel:')
            st.dataframe(pd.DataFrame([{'FILE': k_, 'BARIS ASAL (MDS)': v_[0], 'DIHITUNG': v_[1], 'DIBUANG': v_[0] - v_[1], 'SALESMAN DIBUANG': ', '.join(sorted(v_[2])[:25]) + (' …' if len(v_[2]) > 25 else '')} for k_, v_ in FILTER_SM_LOG.items()]), use_container_width=True, hide_index=True)
        elif not DB_SALESMAN: st.caption('File Database belum terbaca — filter salesman Database belum aktif.')
        if FAKTUR_TANPA_DB is not None and not FAKTUR_TANPA_DB.empty:
            try:
                _ft = FAKTUR_TANPA_DB.copy()
                _ft['_bi'] = ((_ft['bulan'] == current_month) & (_ft['tahun'] == current_year)).astype(int) if ('bulan' in _ft.columns and 'tahun' in _ft.columns) else 0
                _ft['_dl'] = _ft['Nama Dealer'].astype(str) if 'Nama Dealer' in _ft.columns else '-'
                _ft['_kr'] = _ft['Koor'].astype(str) if 'Koor' in _ft.columns else '-'
                _ftg = _ft.groupby(['_dl', 'Salesman_Clean', '_kr']).agg(**{'FAKTUR BULAN INI': ('_bi', 'sum'), 'TOTAL FAKTUR (SEMUA PERIODE FILE)': ('_bi', 'size')}).reset_index()
                _ftg.columns = ['DEALER', 'SALESMAN (ADA DI FAKTUR, TIDAK ADA DI DATABASE)', 'KOORDINATOR'] + list(_ftg.columns[3:])
                _ftg = _ftg.sort_values(['FAKTUR BULAN INI', 'TOTAL FAKTUR (SEMUA PERIODE FILE)'], ascending=False).reset_index(drop=True)
                st.warning(f'⚠️ Ada {len(_ftg)} salesman di file Faktur yang tidak ditemukan di file Database ({int(_ftg["FAKTUR BULAN INI"].sum()):,} faktur bulan ini). Faktur mereka TETAP dihitung sebagai STU, tetapi prospek/SPK mereka tidak terbaca di Database. Pastikan nama sama persis dengan di Database atau input prospeknya.')
                st.dataframe(_ftg, use_container_width=True, hide_index=True, height=min(420, 38 + 35 * len(_ftg)))
            except Exception as e_ft: st.caption(f'⚠️ Daftar salesman Faktur di luar Database tidak dapat ditampilkan ({type(e_ft).__name__}).')
        elif DB_SALESMAN and df_faktur_all is not None and not df_faktur_all.empty:
            st.success('✅ Semua salesman di file Faktur sudah ada di file Database.')
        if _tk_map:
            st.warning('Salesman di bawah ini belum punya Koordinator di Data Lookup, sehingga tampil sebagai LAIN-LAIN. Isi nama salesman (persis seperti di file) dan koordinatornya di Data Lookup, lalu unggah ulang.')
            st.dataframe(pd.DataFrame([{'DEALER': d_, 'SALESMAN': m_, 'BARIS': n_} for (d_, m_), n_ in sorted(_tk_map.items())]), use_container_width=True, hide_index=True, height=300)
        if unmapped_types_all: st.warning('Type motor belum ada di Data Lookup kolom A (tambahkan beserta kelompoknya di kolom B): ' + ', '.join(sorted(unmapped_types_all)[:40]) + (' …' if len(unmapped_types_all) > 40 else ''))
        _sm_tk = sorted({m_ for (_d_k, m_) in _tk_map})
        if _sm_tk: st.warning('Salesman belum punya Koordinator di Data Lookup: ' + ', '.join(_sm_tk[:40]) + (' …' if len(_sm_tk) > 40 else ''))
        if not unmapped_types_all and not _sm_tk: st.success('Semua type motor & salesman sudah terlookup.')

    with st.expander('🔎 Cek AVG DB per Dealer — cari penyebab angka terlalu besar (mis. SIP SRONO)', expanded=False):
        bsg_cek_avg_db()
    if IS_ADMIN:   # Input KPI Manual & Target Dealer hanya dipakai Dashboard KPI / Dashboard Dealer -> hanya dengan kode akses
        st.markdown('#### 📝 Data input yang masih perlu dilengkapi')
        st.caption('Bagian yang dipakai Dashboard KPI & Dashboard Dealer. Tanda ⚠️ = masih ada data kosong, ✅ = sudah lengkap.')
        man_cur = load_json(KPI_MANUAL_FILE)
        man_d_cur = man_cur.get('dealers', {})
        man_ops_cur = {**DEFAULT_KPI_OPS, **man_cur.get('ops', {})}
        _mn_e = [d_ for d_ in _kpi_dealers() if all(safe_float(({**DEFAULT_KPI_MANUAL.get(d_, {}), **man_d_cur.get(d_, {})}).get(k_, 0)) == 0 for k_ in KPI_MANUAL_COLS)]
        _ops_e = safe_float(man_ops_cur.get('T. OPS')) == 0 and safe_float(man_ops_cur.get('R. OPS')) == 0
        _mn_st = (f'⚠️ {len(_mn_e)} dealer belum diisi' + (' · OPS kosong' if _ops_e else '')) if (_mn_e or _ops_e) else '✅ lengkap'
        with st.expander(f'✏️ Input KPI Manual — OPR, MYM, GRT & OPS (belum ada di MASTER KPI) · {_mn_st}'):
            st.caption('Nilai awal diambil dari file KPI Report (15 Okt 2026). Update sesuai data terbaru lalu klik Simpan. MYM dalam persen (contoh 97.5). OPS bersifat level supervisor dan dipakai untuk semua pilihan.')
            df_man = pd.DataFrame([{'DEALER': d, **{k: safe_float(({**DEFAULT_KPI_MANUAL.get(d, {}), **man_d_cur.get(d, {})}).get(k, 0)) for k in KPI_MANUAL_COLS}} for d in _kpi_dealers()])
            cfg_man = {'DEALER': st.column_config.TextColumn('DEALER', width='medium')}
            for k in KPI_MANUAL_COLS: cfg_man[k] = st.column_config.NumberColumn(k, format='%.2f' if ('MYM' in k or 'GRT' in k) else '%d')
            ed_man = st.data_editor(df_man, hide_index=True, use_container_width=True, disabled=['DEALER'], column_config=cfg_man, key='editor_kpi_manual')
            c_o1, c_o2, c_o3 = st.columns([1, 1, 2])
            with c_o1: ops_t_in = st.number_input('T. OPS (Operational Supervisor)', value=float(safe_float(man_ops_cur.get('T. OPS'))), step=1.0, key='inp_t_ops')
            with c_o2: ops_r_in = st.number_input('R. OPS (Operational Supervisor)', value=float(safe_float(man_ops_cur.get('R. OPS'))), step=1.0, key='inp_r_ops')
            with c_o3:
                st.write('')
                if st.button('💾 Simpan Input Manual', type='primary', key='btn_save_kpi_manual'):
                    cur_m = load_json(KPI_MANUAL_FILE)
                    cur_m['dealers'] = {str(r_m['DEALER']): {k: safe_float(r_m[k]) for k in KPI_MANUAL_COLS} for _, r_m in ed_man.iterrows()}
                    cur_m['ops'] = {'T. OPS': float(ops_t_in), 'R. OPS': float(ops_r_in)}
                    save_json(cur_m, KPI_MANUAL_FILE)
                    st.success('✅ Input manual KPI berhasil disimpan!')
                    st.rerun()

        _tj_cur0 = {str(k_).strip().upper(): v_ for k_, v_ in load_json(TARGET_LAIN_FILE).items()}
        _tj_nm0 = set(_tj_cur0.keys()) | ({str(x_).strip().upper() for x_ in df_faktur_all['Nama Dealer'].dropna().unique() if dealer_sip_ok(x_)} if (df_faktur_all is not None and not df_faktur_all.empty and 'Nama Dealer' in df_faktur_all.columns) else set())
        _tj_nm0 = {n_ for n_ in _tj_nm0 if n_ not in {str(x_).strip().upper() for x_ in daftar_dealer}}
        _tj_e = [n_ for n_ in _tj_nm0 if safe_int(_tj_cur0.get(n_, 0)) == 0]
        _tj_st = (f'⚠️ {len(_tj_e)} dealer belum ada target' if _tj_e else '✅ lengkap') if _tj_nm0 else '⚠️ belum ada data Faktur'
        with st.expander(f'🏙️ Input Target Dealer — SIP lain & SENTRAL YAMAHA (di luar 7 dealer SIP inti) · {_tj_st}', expanded=False):
            st.caption('Target 7 dealer SIP inti diisi pada menu 🎯 MASTER TARGET (tabel KPI Dealer). Dealer lain (SIP lainnya & SENTRAL YAMAHA) diisi di sini; hasilnya dipakai pada menu 🧑‍💼 DASHBOARD DEALER. Isi target (unit STU) lalu klik Simpan.')
            _tj_cur = {str(k_).strip().upper(): v_ for k_, v_ in load_json(TARGET_LAIN_FILE).items()}
            _tj_core = {str(x_).strip().upper() for x_ in daftar_dealer}
            _tj_names = set(_tj_cur.keys())
            if df_faktur_all is not None and not df_faktur_all.empty and 'Nama Dealer' in df_faktur_all.columns:
                _tj_names |= {str(x_).strip().upper() for x_ in df_faktur_all['Nama Dealer'].dropna().unique() if dealer_sip_ok(x_)}
            _tj_names = sorted(n_ for n_ in _tj_names if n_ not in _tj_core)
            if not _tj_names:
                st.info('ℹ️ Belum ada dealer SIP / SENTRAL YAMAHA lain pada file Faktur. Unggah file Faktur terlebih dahulu.')
            else:
                _tj_ed = st.data_editor(pd.DataFrame([{'DEALER': n_, 'TARGET': safe_int(_tj_cur.get(n_, 0))} for n_ in _tj_names]), hide_index=True, use_container_width=True, disabled=['DEALER'],
                                        column_config={'DEALER': st.column_config.TextColumn('DEALER', width='medium'), 'TARGET': st.column_config.NumberColumn('TARGET (unit STU)', min_value=0, step=1, format='%d')}, key='editor_target_jember')
                if st.button('💾 Simpan Target Dealer', type='primary', key='btn_save_target_jember'):
                    save_json({str(r_['DEALER']): safe_int(r_['TARGET']) for _, r_ in _tj_ed.iterrows()}, TARGET_LAIN_FILE)
                    st.success('✅ Target dealer tersimpan!'); st.rerun()

elif menu_pilihan == MD_TAB:
    st.markdown(f'<div class="main-title">DASHBOARD MD (1 s.d {tanggal_akhir} {periode_bulan_tahun})</div><div class="sub-title">Penjualan seluruh dealer pada file Faktur — per kota, lengkap dengan sub total · T. MD input manual, T. SD dari MASTER TARGET</div>', unsafe_allow_html=True)
    _md_tabs = st.tabs([MD_SUB_JUAL, MD_SUB_TYPE])   # sub-menu DASHBOARD MD berbentuk tab (sama seperti Dashboard Dealer)
    with _md_tabs[0]:
        _md_fk = df_faktur_kontribusi   # semua dealer yang ada di file Faktur (tidak dibatasi status MDS)
        if _md_fk is None or _md_fk.empty or 'Nama Dealer' not in _md_fk.columns:
            st.info('Belum ada file Faktur. Unggah dulu di menu 📁 UPLOAD FILE.')
        elif not all(c_ in _md_fk.columns for c_ in ('bulan', 'tahun', 'hari')):
            st.warning('Kolom tanggal pada file Faktur tidak terbaca, sehingga penjualan tidak bisa dihitung.')
        else:
            _md_fk = _md_fk.copy(); _md_fk['_k'] = _md_fk['Nama Dealer'].astype(str).map(_nrm_dlr)
            _md_cur = _md_fk[(_md_fk['bulan'] == current_month) & (_md_fk['tahun'] == current_year) & (_md_fk['hari'] <= tanggal_akhir)]
            _md_lm = _md_fk[(_md_fk['bulan'] == last_month) & (_md_fk['tahun'] == last_month_year) & (_md_fk['hari'] <= tanggal_akhir_lm)]
            _md_tod = _md_cur[_md_cur['hari'] == tanggal_akhir]
            _c_stu, _c_lm, _c_tod = _md_cur['_k'].value_counts().to_dict(), _md_lm['_k'].value_counts().to_dict(), _md_tod['_k'].value_counts().to_dict()
            _nt_col = 'Nama Dealer' if (df_nota is not None and 'Nama Dealer' in df_nota.columns) else 'Dealer'
            _c_nota = df_nota_curr_g[_nt_col].astype(str).map(_nrm_dlr).value_counts().to_dict() if (df_nota_curr_g is not None and not df_nota_curr_g.empty and _nt_col in df_nota_curr_g.columns) else {}
            # daftar dealer = semua dealer unik di file Faktur
            _md_names = {}
            for _n_, _k_ in zip(_md_fk['Nama Dealer'].astype(str), _md_fk['_k']):
                if _k_ and _k_ not in ('NAN', 'NONE') and 'EGI DANANG' not in _k_ and _k_ not in _md_names: _md_names[_k_] = _n_.strip()   # "EGI DANANG" dihapus dari daftar dealer
            _md_kota = {k_: ('JEMBER' if 'INDOPERKASATANGGUL' in alnum_str(k_) else (mapping_dealer_kota.get(k_) or 'TANPA KOTA')) for k_ in _md_names}   # INDO PERKASA TANGGUL → sub kota JEMBER
            _md_status = {k_: (mapping_dealer_status.get(k_) or ('MDS' if (k_.startswith('SIP') or k_.startswith('SENTRAL YAMAHA')) else 'DEALER')) for k_ in _md_names}
            def _md_spv_lbl(k_):   # SPV dari Data Lookup (AO); dealer berstatus DEALER tanpa SPV → TEDDY
                sp_ = mapping_dealer_spv.get(k_, '')
                if 'YONI' in sp_: return 'YONI'
                if 'EGI' in sp_: return 'EGI DANANG'
                if 'TEDDY' in sp_: return 'TEDDY'
                return '' if _md_status[k_] == 'MDS' else 'TEDDY'
            _md_spv = {k_: _md_spv_lbl(k_) for k_ in _md_names}
            _nota_present = set(df_nota[_nt_col].astype(str).map(_nrm_dlr)) if (df_nota is not None and not df_nota.empty and _nt_col in df_nota.columns) else set()   # dealer yang muncul di file Nota
            _md_raw = {_nrm_dlr(k_): v_ for k_, v_ in load_json(MD_TARGET_FILE).items()}
            _md_saved = {k_: safe_int(v_.get('tmd', 0) if isinstance(v_, dict) else v_) for k_, v_ in _md_raw.items()}   # T. MD manual
            _md_sd_man = {k_: safe_int(v_.get('tsd', 0)) for k_, v_ in _md_raw.items() if isinstance(v_, dict)}   # T. SD manual (hanya bila Master Target kosong)
            _md_sd_mst = {k_: master_kpi_dealer_target(nm_) for k_, nm_ in _md_names.items()}   # T. SD dari MASTER TARGET

            # ---------- input T. MD (manual) ----------
            with st.expander('✏️ Input T. MD per dealer (manual)', expanded=False):
                st.caption('T. MD diisi manual. T. SD otomatis dari MASTER TARGET (T. STU dealer); bila dealer belum punya T. SD di Master Target, isi kolom T. SD MANUAL.')
                _ed_keys = sorted(_md_names, key=lambda k_: (_md_kota[k_], _md_names[k_]))
                _ed_df = pd.DataFrame([{'KOTA': _md_kota[k_], 'DEALER': _md_names[k_], 'T. MD': _md_saved.get(k_, 0), 'T. SD MASTER': _md_sd_mst[k_], 'T. SD MANUAL': _md_sd_man.get(k_, 0)} for k_ in _ed_keys])
                _ed_out = st.data_editor(_ed_df, hide_index=True, use_container_width=True, disabled=['KOTA', 'DEALER', 'T. SD MASTER'], key='editor_md_target',
                                         column_config={'KOTA': st.column_config.TextColumn('KOTA', width='small'), 'DEALER': st.column_config.TextColumn('DEALER', width='medium'), 'T. MD': st.column_config.NumberColumn('T. MD', min_value=0, step=1, format='%d'), 'T. SD MASTER': st.column_config.NumberColumn('T. SD (Master Target)', format='%d'), 'T. SD MANUAL': st.column_config.NumberColumn('T. SD MANUAL', min_value=0, step=1, format='%d', help='Dipakai hanya bila T. SD Master Target = 0')})
                if st.button('💾 Simpan T. MD', type='primary', key='btn_save_md_target', use_container_width=True):
                    save_json({_nrm_dlr(r_['DEALER']): {'tmd': safe_int(r_['T. MD']), 'tsd': safe_int(r_['T. SD MANUAL'])} for _, r_ in _ed_out.iterrows()}, MD_TARGET_FILE)
                    st.success('✅ T. MD tersimpan!'); st.rerun()

            # ---------- hitung baris ----------
            def _md_calc(lm_, stu_, nota_, tod_, tmd_, tsd_, ideal_=None, p96_=None):
                return {'lm': lm_, 'stu': stu_, 'nota': nota_, 'tod': tod_, 'tmd': tmd_, 'tsd': tsd_,
                        'ideal': int(round(tmd_ * persen_desimal)) if ideal_ is None else ideal_, 'p96': int(round(tmd_ * 0.96)) if p96_ is None else p96_}
            _md_rows = []
            for k_, nm_ in _md_names.items():
                stu_k = _c_stu.get(k_, 0)
                nota_k = _c_nota.get(k_, 0) if k_ in _nota_present else stu_k   # dealer yang tidak ada di file Nota: NOTA = STU
                r_ = _md_calc(_c_lm.get(k_, 0), stu_k, nota_k, _c_tod.get(k_, 0), _md_saved.get(k_, 0), (_md_sd_mst[k_] or _md_sd_man.get(k_, 0)))
                r_['dealer'], r_['kota'], r_['status'], r_['spv'] = nm_, _md_kota[k_], _md_status[k_], _md_spv[k_]; _md_rows.append(r_)
            def _md_sum(rows_): return _md_calc(*[sum(x_[c_] for x_ in rows_) for c_ in ('lm', 'stu', 'nota', 'tod', 'tmd', 'tsd')], ideal_=sum(x_['ideal'] for x_ in rows_), p96_=sum(x_['p96'] for x_ in rows_))
            _md_by_kota = {}
            for r_ in _md_rows: _md_by_kota.setdefault(r_['kota'], []).append(r_)
            _MD_KOTA_FIX = ['JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI']   # urutan tetap sub total kota dari atas
            _md_kota_order = sorted(_md_by_kota, key=lambda k_: (_MD_KOTA_FIX.index(str(k_).strip().upper()) if str(k_).strip().upper() in _MD_KOTA_FIX else 99, -sum(x_['stu'] for x_ in _md_by_kota[k_]), k_))

            def _md_cells(r_, bg='#FFFFFF'):   # semua baris (dealer / sub total / total) memakai penulisan yang sama; hanya latar yang berbeda
                def _pct(a_, b_): return (a_ / b_ * 100.0) if b_ and b_ > 0 else None
                grw = _pct(r_['stu'], r_['lm'])   # GROWTH = STU ÷ STU LM
                a_md, a_sd = _pct(r_['stu'], r_['tmd']), _pct(r_['stu'], r_['tsd'])
                gap, g96, g100, has_t = r_['stu'] - r_['ideal'], r_['nota'] - r_['p96'], r_['nota'] - r_['tmd'], bool(r_['tmd'])
                def _td(txt_, col_='#1E3A8A', bold_=False):
                    return f'<td style="text-align:right;background-color:{bg};color:{col_};padding:6px 3px;overflow:hidden;font-size:12.5px;font-weight:{700 if bold_ else 400};">{txt_}</td>'
                def _pt(v_, good_): return _td('-') if v_ is None else _td(f'{v_:.2f}%', BSG_GRN if good_ else BSG_RED, True)
                def _gp(v_): return _td(f'{v_:+d}' if has_t else '-', BSG_GRN if v_ >= 0 else BSG_RED, True)
                return ''.join([_td(r_['lm']), _td(r_['stu'], bold_=True), _td(r_['nota']), _pt(grw, (grw or 0) >= 100), _td(r_['tod']),
                                _td(r_['tmd'] if r_['tmd'] else '-'), _pt(a_md, (a_md or 0) >= target_persen_harian),
                                _td(r_['tsd'] if r_['tsd'] else '-'), _pt(a_sd, (a_sd or 0) >= target_persen_harian),
                                _td(r_['ideal'] if has_t else '-'), _gp(gap), _td(r_['p96'] if has_t else '-'), _gp(g96), _gp(g100)])

            _md_heads = ['Nama Dealer', 'STU LM', 'STU', 'NOTA', 'GROWTH', 'STU TODAY', 'T. MD', 'ACV', 'T. SD', 'ACV', 'IDEAL MD', 'GAP', '96%', 'GAP 96', 'GAP 100']
            _MD_BG = {'row': '#FFFFFF', 'sub': '#DCE6FF', 'tot': '#C3D3FF'}
            def _md_build(dom_, title_, specs_, cap_=False):   # specs_: [(jenis 'row'|'sub'|'tot', label, data)] · cap_=True → lebar tetap 1400px untuk gambar
                wrap_ = ' style="width:1400px;"' if cap_ else ''
                h_ = [f'<div id="{dom_}" class="compact-table-wrap"{wrap_}><div class="cap-title-banner">🐺 {title_} — 1 s.d {tanggal_akhir} {periode_bulan_tahun} (Target Ideal {col_name_pct})</div><table class="compact-tbl" style="table-layout:fixed;width:100%;"><colgroup><col style="width:17%">' + '<col style="width:5.93%">' * 14 + '</colgroup><thead><tr>']
                for i_, c_ in enumerate(_md_heads): h_.append(f'<th style="{"text-align:left;" if i_ == 0 else "text-align:center;padding:7px 2px;font-size:12px;"}">{_esc(c_)}</th>')
                h_.append('</tr></thead><tbody>')
                for kind_, lbl_, d_ in specs_:
                    h_.append(f'<tr><td style="text-align:left;background-color:{_MD_BG[kind_]};color:#1E3A8A;font-weight:{600 if kind_ == "row" else 800};overflow:hidden;text-overflow:ellipsis;font-size:12.5px;">{_esc(lbl_)}</td>{_md_cells(d_, _MD_BG[kind_])}</tr>')
                h_.append('</tbody></table></div>')
                return ''.join(h_)

            # ---------- tabel 1: penjualan per dealer + sub total kota ----------
            _sp1 = []
            for kt_ in _md_kota_order:
                for r_ in sorted(_md_by_kota[kt_], key=lambda x_: (-x_['stu'], x_['dealer'])): _sp1.append(('row', r_['dealer'], r_))
                _sp1.append(('sub', f'SUB TOTAL {kt_}', _md_sum(_md_by_kota[kt_])))
            _sp1.append(('tot', 'TOTAL SEMUA DEALER', _md_sum(_md_rows)))
            st.markdown(_md_build('cap_dashboard_md_penjualan', 'PENJUALAN MD', _sp1), unsafe_allow_html=True)
            render_table_image_buttons('cap_dashboard_md_penjualan', f'Dashboard_MD_Penjualan_Tgl_{tanggal_akhir}', standalone_html=_md_build('cap_dashboard_md_penjualan_cap', 'PENJUALAN MD', _sp1, cap_=True))

            # ---------- tabel 2: penjualan detail (MDS per kota, total MDS/Dealer, per SPV) ----------
            _mds_all, _dlr_all = [x_ for x_ in _md_rows if x_['status'] == 'MDS'], [x_ for x_ in _md_rows if x_['status'] != 'MDS']
            def _md_kt(rows_, kt_): return [x_ for x_ in rows_ if str(x_['kota']).strip().upper() == kt_]
            _sp2 = [('row', f'MDS {kt_}', _md_sum(_md_kt(_mds_all, kt_))) for kt_ in _MD_KOTA_FIX] + [('sub', 'TOTAL MDS', _md_sum(_mds_all))]
            _sp2 += [('row', f'DEALER {kt_}', _md_sum(_md_kt(_dlr_all, kt_))) for kt_ in _MD_KOTA_FIX] + [('sub', 'TOTAL DEALER', _md_sum(_dlr_all))]
            _sp2 += [('sub', f'TOTAL {kt_}', _md_sum(_md_kt(_md_rows, kt_))) for kt_ in _MD_KOTA_FIX]
            _sp2 += [('row', lb_, _md_sum([x_ for x_ in _md_rows if x_['spv'] == lb_])) for lb_ in ('YONI', 'EGI DANANG', 'TEDDY')]
            _md_html2 = _md_build('cap_dashboard_md_detail', 'PENJUALAN DETAIL', _sp2)
            st.markdown('<div class="section-title">PENJUALAN DETAIL</div>', unsafe_allow_html=True)
            st.markdown(_md_html2, unsafe_allow_html=True)
            render_table_image_buttons('cap_dashboard_md_detail', f'Dashboard_MD_Penjualan_Detail_Tgl_{tanggal_akhir}', standalone_html=_md_build('cap_dashboard_md_detail_cap', 'PENJUALAN DETAIL', _sp2, cap_=True))
            # ---------- pie kontribusi STU MDS (tengah: naik / turun vs kontribusi MDS bulan lalu, periode sama) ----------
            def _md_pie(rows_, ttl_, ctr_):
                t_n, t_p = sum(x_['stu'] for x_ in rows_), sum(x_['lm'] for x_ in rows_)
                m_n, m_p = sum(x_['stu'] for x_ in rows_ if x_['status'] == 'MDS'), sum(x_['lm'] for x_ in rows_ if x_['status'] == 'MDS')
                return bsg_chart_donut(ttl_, '', [('MDS', m_n, '#2563EB'), ('DEALER', t_n - m_n, '#12A150')], ctr_, parts=True, keep_zero=True,
                                       prev={'MDS': m_p, 'DEALER': t_p - m_p}, prev_note=f'bulan lalu (1 s.d {tanggal_akhir_lm})',
                                       center_cmp=((m_n / t_n * 100.0) if t_n > 0 else 0.0, (m_p / t_p * 100.0) if t_p > 0 else 0.0))
            try:
                _md_pies = [_md_pie(_md_rows, 'MDS vs Total STU', 'Total STU')] + [_md_pie(_md_kt(_md_rows, kt_), f'MDS — Kota {kt_.title()}', 'STU') for kt_ in _MD_KOTA_FIX]
                bsg_panel_charts('Kontribusi STU MDS', [c_ for c_ in _md_pies if c_], f'MD_Kontribusi_STU_MDS_Tgl_{tanggal_akhir}', chart_cols='repeat(5,minmax(0,1fr))')
            except Exception as _e_pie: st.warning(f'Diagram kontribusi MDS gagal ditampilkan: {_e_pie}')

            # ---------- kurva STU per pilihan (ALL DEALER / SPV / dealer): target ideal MD vs STU harian + Forc 3 vs STU LM ----------
            try:
                _MDCV_SPV = ['YONI', 'EGI DANANG', 'TEDDY']
                _mdcv_opts = ['ALL DEALER'] + _MDCV_SPV + sorted(_md_names.values(), key=lambda x_: str(x_).upper())
                _mdcv_nm2k = {v_: k_ for k_, v_ in _md_names.items()}
                st.markdown('<div class="section-title">KURVA STU HARIAN</div>', unsafe_allow_html=True)
                _mdcv_c1, _mdcv_c2 = st.columns([1, 2])
                with _mdcv_c1: _mdcv_sel = st.selectbox('🏢 Pilih Dealer / SPV:', _mdcv_opts, index=0, key='md_curve_sel')
                if _mdcv_sel == 'ALL DEALER': _mdcv_keys = set(_md_names)
                elif _mdcv_sel in _MDCV_SPV: _mdcv_keys = {k_ for k_ in _md_names if _md_spv.get(k_) == _mdcv_sel}
                else: _mdcv_keys = {_mdcv_nm2k[_mdcv_sel]}
                _mdcv_tmd = sum(_md_saved.get(k_, 0) for k_ in _mdcv_keys)   # target ideal MD = T. MD (jumlah dealer terpilih) x target % harian
                _mdcv_cur = _md_cur[_md_cur['_k'].isin(_mdcv_keys)]   # STU bulan ini s.d tanggal terpilih (dihitung kumulatif per hari)
                _mdcv_lm = _md_fk[(_md_fk['bulan'] == last_month) & (_md_fk['tahun'] == last_month_year) & (_md_fk['_k'].isin(_mdcv_keys))]   # STU bulan lalu 1 bulan penuh
                # Forc 3 = NOTA + AVG 3 (per hari kerja) x sisa hari kerja; dealer yang tidak ada di file Nota memakai STU sebagai NOTA (sama seperti tabel di atas)
                _mdcv_parts = []
                _mdcv_nk, _mdcv_no = _mdcv_keys & _nota_present, _mdcv_keys - _nota_present
                if _mdcv_nk and df_nota_curr_g is not None and not df_nota_curr_g.empty and _nt_col in df_nota_curr_g.columns:
                    _mdcv_parts.append(df_nota_curr_g[df_nota_curr_g[_nt_col].astype(str).map(_nrm_dlr).isin(_mdcv_nk)][['hari']])
                if _mdcv_no: _mdcv_parts.append(_md_cur[_md_cur['_k'].isin(_mdcv_no)][['hari']])
                _mdcv_nota = pd.concat(_mdcv_parts, ignore_index=True) if _mdcv_parts else pd.DataFrame({'hari': []})
                _mdcv_f3 = nota_metrics(_mdcv_nota)['f3']
                if _mdcv_tmd <= 0:
                    st.info(f'T. MD untuk "{_mdcv_sel}" belum diisi, sehingga kurva target ideal belum bisa dibuat. Isi dulu pada ✏️ Input T. MD per dealer (manual) di atas.')
                else:
                    _mdcv_chart = bsg_chart_curve(f'STU Kumulatif Harian — {_mdcv_sel}', '', _mdcv_cur, _mdcv_tmd, tanggal_akhir, max_day_in_month, forc=None, df_lm=_mdcv_lm,
                                                  extra=[('Forc 3', _mdcv_f3, '#DC2626', '8 3 2 3')], h=360, parts=True)
                    if _mdcv_chart: bsg_panel_charts(f'Kurva STU — {_mdcv_sel}', [_mdcv_chart], f'MD_Kurva_STU_{_mdcv_sel}_Tgl_{tanggal_akhir}', chart_cols='minmax(0,1fr)')
            except Exception as _e_mdcv: st.warning(f'Kurva STU gagal ditampilkan: {_e_mdcv}')
            st.caption('STU LM = penjualan bulan lalu (rentang tanggal sama) · GROWTH = STU ÷ STU LM · ACV = STU ÷ target · IDEAL MD = target ideal × T. MD · GAP = STU − IDEAL MD · 96% = T. MD × 96% · GAP 96 = NOTA − 96% · GAP 100 = NOTA − T. MD · dealer yang tidak ada di file Nota: NOTA = STU · T. SD = Master Target (bila kosong, pakai input manual) · TOTAL DEALER = dealer berstatus DEALER · TOTAL <kota> = MDS + DEALER di kota itu · YONI / EGI DANANG / TEDDY = SPV pada Data Lookup kolom AL:AO · Pie: kontribusi STU MDS terhadap total STU; panah di tengah = naik (hijau) / turun (merah) dibanding kontribusi MDS bulan lalu pada periode yang sama (selisih dalam poin persen). · Kurva STU: target ideal = T. MD × target % harian; STU = kumulatif penjualan per hari; Forc 3 = NOTA + rata-rata NOTA 3 hari kerja terakhir × sisa hari kerja (dilanjutkan dari STU terakhir); garis abu-abu = STU kumulatif bulan lalu. Pilihan YONI / EGI DANANG / TEDDY = gabungan dealer di bawah SPV tersebut.')

    with _md_tabs[1]:   # ---------- PENJUALAN BY TYPE: LM vs STU per series / kategori, per kota ----------
        _ty_fk = df_faktur_kontribusi
        if _ty_fk is None or _ty_fk.empty or 'Nama Dealer' not in _ty_fk.columns:
            st.info('Belum ada file Faktur. Unggah dulu di menu 📁 UPLOAD FILE.')
        elif not all(c_ in _ty_fk.columns for c_ in ('bulan', 'tahun', 'hari')):
            st.warning('Kolom tanggal pada file Faktur tidak terbaca, sehingga penjualan tidak bisa dihitung.')
        elif detect_raw_type_col(_ty_fk) is None:
            st.warning('Kolom type motor pada file Faktur tidak terbaca.')
        else:
            _ty_col = detect_raw_type_col(_ty_fk)
            _ty_scope = st.radio('Cakupan dealer:', ['SEMUA DEALER', 'HANYA MDS'], horizontal=True, key='md_type_scope')
            _TY_KOTA = ['JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI']
            _TY_KBG = {'JEMBER': '#BDD7EE', 'BONDOWOSO': '#C6E0B4', 'SITUBONDO': '#D9C7EC', 'BANYUWANGI': '#FFE699', 'GRAND TOTAL': '#CFE2F3'}
            # urutan tampil series (sesuai tabel contoh) & kata kunci pencocokan nama type di file Faktur (urutan pencocokan = urutan list ini)
            _TY_ORDER = ['VEGA SERIES', 'JUPITER SERIES', 'MX KING SERIES', 'MIO SERIES', 'XRIDE SERIES', 'FREE GO SERIES', 'GEAR SERIES', 'FINO SERIES', 'FAZZIO SERIES', 'GRAND FILANO', 'LEXI SERIES', 'AEROX SERIES', 'NMAX SERIES', 'R15 SERIES', 'MT 25 SERIES', 'XMAX', 'ALL NEW XSR 155', 'ALL NEW VIXION SERIES', 'WR 155 R']
            _TY_KEYS = [('GRAND FILANO', r'FILANO'), ('FREE GO SERIES', r'FREE\s*-?\s*GO'), ('MX KING SERIES', r'MX\s*-?\s*KING'), ('XRIDE SERIES', r'X\s*-?\s*RIDE'), ('VEGA SERIES', r'VEGA'), ('JUPITER SERIES', r'JUPITER'),
                        ('GEAR SERIES', r'GEAR'), ('MIO SERIES', r'MIO'), ('FINO SERIES', r'FINO'), ('FAZZIO SERIES', r'FAZZIO'), ('LEXI SERIES', r'LEXI'), ('AEROX SERIES', r'AEROX'),
                        ('NMAX SERIES', r'N\s*-?\s*MAX'), ('R15 SERIES', r'\bR\s*-?\s*15'), ('MT 25 SERIES', r'MT\s*-?\s*25'), ('XMAX', r'X\s*-?\s*MAX'), ('ALL NEW XSR 155', r'XSR'),
                        ('ALL NEW VIXION SERIES', r'VIXION'), ('WR 155 R', r'WR\s*-?\s*155')]
            def _ty_series(v_):
                u_ = str(v_).upper()
                for nm_, rx_ in _TY_KEYS:
                    if re.search(rx_, u_): return nm_
                return 'LAINNYA'
            def _ty_nmax(v_):
                u_ = str(v_).upper()
                if re.search(r'TECH\s*-?\s*MAX', u_): return 'NMAX TURBO TECH MAX'
                if 'TURBO' in u_: return 'NMAX TURBO'
                if re.search(r'NEO\s*-?\s*S\b', u_): return 'NMAX NEO S'
                if 'NEO' in u_: return 'NMAX NEO'
                return 'NMAX LAINNYA'
            _tf = _ty_fk.copy()
            _tf['_k'] = _tf['Nama Dealer'].astype(str).map(_nrm_dlr)
            _tf = _tf[(~_tf['_k'].isin(['', 'NAN', 'NONE'])) & (~_tf['_k'].str.contains('EGI DANANG', na=False))]
            _tf['_kota'] = _tf['_k'].map(lambda k_: 'JEMBER' if 'INDOPERKASATANGGUL' in alnum_str(k_) else str(mapping_dealer_kota.get(k_) or '').strip().upper())
            if _ty_scope == 'HANYA MDS':
                _tf = _tf[_tf['_k'].map(lambda k_: (mapping_dealer_status.get(k_) or ('MDS' if (k_.startswith('SIP') or k_.startswith('SENTRAL YAMAHA')) else 'DEALER')) == 'MDS')]
            _ty_raw = _tf[_ty_col].astype(str)
            _ty_map = {v_: _ty_series(v_) for v_ in _ty_raw.unique()}
            _tf['_ser'] = _ty_raw.map(_ty_map)
            _tf['_det'] = _ty_raw.map(lambda v_: _ty_nmax(v_))
            _ty_cur = _tf[(_tf['bulan'] == current_month) & (_tf['tahun'] == current_year) & (_tf['hari'] <= tanggal_akhir)]
            _ty_lm = _tf[(_tf['bulan'] == last_month) & (_tf['tahun'] == last_month_year) & (_tf['hari'] <= tanggal_akhir_lm)]
            _ty_grp = 'Type_Clean' if 'Type_Clean' in _tf.columns else None

            def _ty_fmt(n_): return '-' if not n_ else f'{int(n_):,}'.replace(',', '.')
            def _ty_acv(stu_, lm_): return f'{(stu_ / lm_ * 100.0):.1f}%'.replace('.', ',') if lm_ > 0 else '0,0%'
            def _ty_block(title_, title_bg, fixed_, lab_, d_c, d_l, tot_lbl, tot_bg):
                cc_ = d_c.groupby(['_kota', lab_]).size().to_dict() if not d_c.empty else {}
                cl_ = d_l.groupby(['_kota', lab_]).size().to_dict() if not d_l.empty else {}
                labs_ = list(fixed_) + sorted({l_ for (_k, l_) in list(cc_) + list(cl_)} - set(fixed_), key=lambda l_: (l_.endswith('LAINNYA'), l_))   # type di luar daftar tetap tetap ditampilkan agar total sesuai
                B_ = 'border:1px solid #8FA8F0;'
                def _c(txt_, bg_='#FFFFFF', al_='right', bold_=False, extra_=''): return f'<td style="{B_}background-color:{bg_};color:#1E3A8A;text-align:{al_};padding:3px 4px;font-size:12.5px;font-weight:{700 if bold_ else 400};overflow:hidden;{extra_}">{txt_}</td>'
                h_ = ['<table class="compact-tbl" style="table-layout:fixed;width:100%;margin-bottom:8px;"><colgroup><col style="width:17%">' + '<col style="width:5.53%">' * 15 + '</colgroup><thead>']
                h_.append(f'<tr><th rowspan="2" style="{B_}background-color:{title_bg};color:#1E3A8A;text-align:center;font-size:13px;font-weight:800;">{_esc(title_)}</th>')
                for kt_ in _TY_KOTA + ['GRAND TOTAL']: h_.append(f'<th colspan="2" style="{B_}background-color:{_TY_KBG[kt_]};color:#1E3A8A;text-align:center;padding:4px 2px;font-size:12px;font-weight:800;">{kt_}</th><th rowspan="2" style="{B_}background-color:{_TY_KBG[kt_]};color:#1E3A8A;text-align:center;padding:4px 2px;font-size:12px;font-weight:800;">ACV %</th>')
                h_.append('</tr><tr>')
                for kt_ in _TY_KOTA + ['GRAND TOTAL']: h_.append(f'<th style="{B_}background-color:{_TY_KBG[kt_]};color:#1E3A8A;text-align:center;padding:3px 2px;font-size:12px;font-weight:800;">LM</th><th style="{B_}background-color:{_TY_KBG[kt_]};color:#1E3A8A;text-align:center;padding:3px 2px;font-size:12px;font-weight:800;">STU</th>')
                h_.append('</tr></thead><tbody>')
                tot_l, tot_s = {k_: 0 for k_ in _TY_KOTA}, {k_: 0 for k_ in _TY_KOTA}
                for lb_ in labs_:
                    cells_, gl_, gs_ = [], 0, 0
                    for kt_ in _TY_KOTA:
                        l_, s_ = int(cl_.get((kt_, lb_), 0)), int(cc_.get((kt_, lb_), 0)); gl_ += l_; gs_ += s_; tot_l[kt_] += l_; tot_s[kt_] += s_
                        cells_ += [_c(_ty_fmt(l_)), _c(_ty_fmt(s_)), _c(_ty_acv(s_, l_))]
                    cells_ += [_c(_ty_fmt(gl_)), _c(_ty_fmt(gs_)), _c(_ty_acv(gs_, gl_))]
                    h_.append(f'<tr>{_c(_esc(lb_), al_="left", bold_=True)}{"".join(cells_)}</tr>')
                cells_ = []
                for kt_ in _TY_KOTA: cells_ += [_c(_ty_fmt(tot_l[kt_]), tot_bg, bold_=True), _c(_ty_fmt(tot_s[kt_]), tot_bg, bold_=True), _c(_ty_acv(tot_s[kt_], tot_l[kt_]), tot_bg, bold_=True)]
                gl_, gs_ = sum(tot_l.values()), sum(tot_s.values())
                cells_ += [_c(_ty_fmt(gl_), tot_bg, bold_=True), _c(_ty_fmt(gs_), tot_bg, bold_=True), _c(_ty_acv(gs_, gl_), tot_bg, bold_=True)]
                h_.append(f'<tr>{_c(_esc(tot_lbl), tot_bg, "left", True)}{"".join(cells_)}</tr></tbody></table>')
                return ''.join(h_)

            def _ty_all(cap_=False):
                _g = lambda d_, g_: d_[d_[_ty_grp] == g_] if (_ty_grp and not d_.empty) else d_.iloc[0:0]
                _nm = lambda d_: d_[d_['_ser'] == 'NMAX SERIES']
                parts_ = [_ty_block('KATEGORI', '#9DC3E6', _TY_ORDER, '_ser', _ty_cur, _ty_lm, 'GRAND TOTAL', '#F4C7C3'),
                          _ty_block('AT PREMIUM', '#B4C7E7', ['AEROX SERIES', 'NMAX SERIES', 'LEXI SERIES', 'XMAX'], '_ser', _g(_ty_cur, 'AT PREMIUM'), _g(_ty_lm, 'AT PREMIUM'), 'TOTAL', '#FFFF00'),
                          _ty_block('AT CLASSY ENTRY', '#A9D18E', ['FAZZIO SERIES', 'FINO SERIES'], '_ser', _g(_ty_cur, 'AT CLASSY ENTRY'), _g(_ty_lm, 'AT CLASSY ENTRY'), 'TOTAL', '#FFFF00'),
                          _ty_block('AT CLASSY MID', '#9DC3E6', ['GRAND FILANO', 'FAZZIO SERIES'], '_ser', _g(_ty_cur, 'AT CLASSY MID'), _g(_ty_lm, 'AT CLASSY MID'), 'TOTAL', '#FFFF00'),
                          _ty_block('AT LPM', '#FFC000', ['MIO SERIES', 'GEAR SERIES'], '_ser', _g(_ty_cur, 'AT LPM'), _g(_ty_lm, 'AT LPM'), 'TOTAL', '#FFFF00'),
                          _ty_block('NMAX SERIES', '#F8CBAD', ['NMAX NEO', 'NMAX NEO S', 'NMAX TURBO', 'NMAX TURBO TECH MAX'], '_det', _nm(_ty_cur), _nm(_ty_lm), 'TOTAL', '#FFFF00')]
                _wr, _sfx = (' style="width:1400px;"', '_cap') if cap_ else ('', '')
                return (f'<div id="cap_md_by_type{_sfx}" class="compact-table-wrap"{_wr}><div class="cap-title-banner">🐺 PENJUALAN BY TYPE — {_esc(_ty_scope)} · LM vs STU 1 s.d {tanggal_akhir} {periode_bulan_tahun}</div>'
                        + ''.join(parts_) + '</div>')
            st.markdown(_ty_all(), unsafe_allow_html=True)
            render_table_image_buttons('cap_md_by_type', f'Dashboard_MD_Penjualan_By_Type_Tgl_{tanggal_akhir}', standalone_html=_ty_all(True))
            _ty_unm = sorted({v_ for v_, s_ in _ty_map.items() if s_ == 'LAINNYA'})
            if _ty_unm: st.caption('⚠️ Type di file Faktur yang belum masuk series mana pun (tampil di baris LAINNYA): ' + ', '.join(_ty_unm[:12]) + (' …' if len(_ty_unm) > 12 else '') + '. Beri tahu saya bila ada yang perlu dimasukkan ke series tertentu.')
            if not _ty_grp: st.caption('ℹ️ Kelompok type (AT PREMIUM / AT CLASSY ENTRY / AT CLASSY MID / AT LPM) tidak tersedia di Data Lookup, sehingga tabel AT PREMIUM, AT CLASSY ENTRY, AT CLASSY MID dan AT LPM kosong.')
            st.caption('LM = STU bulan lalu pada rentang tanggal yang sama · STU = penjualan bulan ini · ACV % = STU ÷ LM · GRAND TOTAL = jumlah 4 kota (Jember, Bondowoso, Situbondo, Banyuwangi) · 4 fokus (AT PREMIUM / AT CLASSY ENTRY / AT CLASSY MID / AT LPM) mengikuti kelompok type di Data Lookup · series dikenali dari nama type pada file Faktur.')

elif menu_pilihan == STOCK_TAB:
    st.markdown('<div class="main-title">STOCK CONDITION</div><div class="sub-title">Cari unit yang tersedia di dealer beserta umur stoknya (hari)</div>', unsafe_allow_html=True)
    _stk_path = get_saved_file_path('stok')
    if not _stk_path:
        st.info('ℹ️ File Stok belum diunggah. Admin MD mengunggah / Generate-nya di menu 🗃️ UPLOAD BY MD › Stok Unit.')
    else:
        try: _stk_df, _stk_per = load_stok_detail(_stk_path, os.path.getmtime(_stk_path))
        except Exception as _e_stk: _stk_df, _stk_per = None, ''; st.error(f'⚠️ File stok tidak bisa dibaca: {_e_stk}')
        if _stk_df is not None:
            _stk_meta = load_json(RAW_META_FILE).get('stok', {})
            st.caption(f"📌 Data stok per {_stk_per or '-'} · file {_stk_meta.get('original_name', os.path.basename(_stk_path))} · diunggah {_stk_meta.get('updated_at', '-')} · total {len(_stk_df):,} unit di {_stk_df['DEALER'].nunique()} dealer")
            _sc1, _sc2, _sc3 = st.columns(3)
            _stk_ser = _sc1.selectbox('Series', STOCK_SERIES, index=None, placeholder='Pilih series', key='stk_series')
            _stk_mdl_opts = sorted(_stk_df.loc[_stk_df['SERIES'] == _stk_ser, 'MODEL'].unique().tolist()) if _stk_ser else []
            _stk_mdl = _sc2.selectbox('Type / Model', _stk_mdl_opts, index=None, placeholder='Pilih type' if _stk_ser else 'Pilih series dulu', disabled=not _stk_ser, key=f'stk_model_{_stk_ser}')   # key ikut series → pilihan type & warna otomatis ter-reset saat series diganti
            _stk_col_cnt = _stk_df.loc[(_stk_df['SERIES'] == _stk_ser) & (_stk_df['MODEL'] == _stk_mdl), 'WARNA'].value_counts().sort_index() if _stk_mdl else pd.Series(dtype=int)
            _stk_wrn = _sc3.selectbox('Warna', _stk_col_cnt.index.tolist(), index=None, format_func=lambda w_: f'{w_} ({int(_stk_col_cnt[w_])} unit)', placeholder='Pilih warna' if _stk_mdl else 'Pilih type dulu', disabled=not _stk_mdl, key=f'stk_color_{_stk_ser}_{_stk_mdl}')
            if _stk_ser and _stk_ser != 'OTHERS' and not _stk_mdl_opts: st.info(f'Tidak ada stok {_stk_ser} pada file ini.')
            if _stk_ser and _stk_mdl and _stk_wrn:
                _stk_hit = _stk_df[(_stk_df['SERIES'] == _stk_ser) & (_stk_df['MODEL'] == _stk_mdl) & (_stk_df['WARNA'] == _stk_wrn)].copy()
                _stk_hit = _stk_hit.sort_values(['DEALER', 'UMUR'], ascending=[True, False], na_position='last').reset_index(drop=True)
                _stk_um = _stk_hit['UMUR'].dropna()
                _stk_um_txt = lambda v_: ('>100' if v_ >= 101 else f'{int(v_)}')
                st.markdown(f"**{_stk_mdl} · {_stk_wrn}** — **{len(_stk_hit)} unit** tersedia di **{_stk_hit['DEALER'].nunique()} dealer**" + (f" · umur tertua **{_stk_um_txt(_stk_um.max())} hari** · rata-rata **{_stk_um.mean():.0f} hari**" if len(_stk_um) else ''))
                _stk_grp = _stk_hit.groupby(['DEALER', 'TAHUN'], dropna=False, sort=False).agg(JUMLAH=('UMUR', 'size'), UMUR=('UMUR', 'max')).reset_index()   # 1 baris per Dealer + Tahun: jumlah unit & umur TERTUA
                _stk_grp = _stk_grp.sort_values(['DEALER', 'UMUR', 'TAHUN'], ascending=[True, False, True], na_position='last').reset_index(drop=True)
                _stk_rows = ''.join(
                    f"<tr><td style='text-align:left;'>{_html.escape(r_['DEALER'])}</td><td style='text-align:center;'>{_html.escape(r_['TAHUN'] or '-')}</td>"
                    f"<td style='text-align:center;font-weight:800;'>{int(r_['JUMLAH'])}</td><td style='text-align:center;'>{stok_umur_cell(r_['UMUR'])}</td></tr>"
                    for _, r_ in _stk_grp.iterrows())
                _stk_rows += (f"<tr style='background-color:#EAF0FF;'><td colspan='2' style='text-align:left;font-weight:800;'>TOTAL ({_stk_hit['DEALER'].nunique()} dealer)</td>"
                              f"<td style='text-align:center;font-weight:800;'>{len(_stk_hit)}</td><td style='text-align:center;'>{stok_umur_cell(_stk_um.max() if len(_stk_um) else None)}</td></tr>")   # baris TOTAL: jumlah semua unit & umur tertua
                _stk_cl, _stk_cr = st.columns([3, 2], gap='medium')   # kiri: tabel stok per dealer · kanan: pie kontribusi warna
                with _stk_cl:
                    st.markdown('<style>table.compact-tbl.stk-tbl th{padding:3px 6px !important;font-size:11.5px !important;} table.compact-tbl.stk-tbl td{padding:2px 6px !important;font-size:12px !important;line-height:1.25 !important;}</style>'
                                f'<div class="compact-table-wrap"><div class="cap-title-banner" style="font-size:13px;padding:6px 12px;">📦 STOK {_html.escape(_stk_mdl)} · {_html.escape(_stk_wrn)}</div>'
                                f'<table class="compact-tbl stk-tbl"><thead><tr><th style="text-align:left;">DEALER</th><th style="text-align:center;">TAHUN</th><th style="text-align:center;">JUMLAH</th><th style="text-align:center;">UMUR (HARI)</th></tr></thead>'
                                f'<tbody>{_stk_rows}</tbody></table></div>', unsafe_allow_html=True)
                    st.caption('JUMLAH = total unit pada dealer dan tahun yang sama · UMUR = umur unit TERTUA di kelompok itu (kolom Usia laporan Stok Detail) · hijau ≤ 30 hari · oranye 31–60 hari · merah > 60 hari · baris TOTAL = seluruh unit & umur tertua · ">100" = laporan hanya mencatat sampai 101 hari · "-" = laporan tidak mencantumkan usia.')
                with _stk_cr:
                    st.markdown(stok_pie_html(_stk_col_cnt, _stk_wrn, _stk_mdl), unsafe_allow_html=True)   # semua warna type terpilih (semua dealer); warna yang dipilih disorot
            else:
                st.info('👆 Pilih **Series → Type → Warna** untuk melihat unit tersebut ada di dealer mana saja dan sudah berapa hari di dealer.')

elif menu_pilihan == DEALER_TAB:
    BSG_ONE_ROW = True   # DASHBOARD DEALER: bisa difilter Dealer / Koor-Counter / Salesman
    _dd_dealer, _dd_koor, _dd_sales, _dd_lbl = 'SEMUA DEALER', None, None, 'SIP & SENTRAL YAMAHA'
    _dd_picked = False   # True bila nama dealer SUDAH dipilih di drop box (default kosong) → tab Analisa baru bekerja setelah itu
    _dd_grp = None   # Dashboard Dealer: grup MDS gabungan yang dipilih di drop box (None = dealer biasa / SEMUA DEALER)
    _DD_GRP = {'MDS JEMBER+BONDOWOSO': {'JEMBER', 'BONDOWOSO'}, 'MDS SITUBONDO+BANYUWANGI': {'SITUBONDO', 'BANYUWANGI'}}
    def _kota_ok(n_x):   # dealer termasuk kota di _sub_kota? (grup Dashboard Dealer: 7 SIP inti tanpa data kota dianggap kelompok SITUBONDO+BANYUWANGI, sama seperti Dashboard KPI)
        k_ = mapping_dealer_kota.get(_nrm_dlr(n_x))
        return k_ in _sub_kota or (_dd_grp is not None and not k_ and 'SITUBONDO' in _sub_kota and _nrm_dlr(n_x) in daftar_dealer)
    _sub_kota, _bm_slot = None, None   # _sub_kota: filter Sub Area / grup MDS (None = ALL) | _bm_slot: tempat Benchmark KPI (di bawah drop box)
    _dd_lvl = 'dealer'   # level baris tabel/grafik: 'dealer' (semua dealer) → 'koor' (dealer dipilih: Koordinator & Counter) → 'sales' (koor dipilih: Salesman)
    _dd_totname, _dd_tot, _dd_scope, _NM_COL = 'Total Area', 'TOTAL AREA', 'SIP & SENTRAL YAMAHA', 'NAMA DEALER'
    if 'tgl_award_banner' not in st.session_state: st.session_state['tgl_award_banner'] = False   # default toggle: OFF untuk semua akses (tetap bisa dinyalakan manual)
    if st.session_state.get('tgl_award_banner', False): bsg_render_award_label()   # label AWARDING tepat di atas running text (hanya Dashboard Dealer) — bisa di-hide lewat toggle di kanan judul
    bsg_render_running_text()
    _tt_c, _tg_c = st.columns([5, 1], vertical_alignment='center')
    with _tt_c: st.markdown(f'<div class="main-title">DASHBOARD DEALER (1 s.d {tanggal_akhir} {periode_bulan_tahun})</div>' + data_update_html(), unsafe_allow_html=True)   # + jam update terakhir Faktur / Nota (otomatis oleh sistem)
    with _tg_c: st.toggle('🏅 Banner Awarding', key='tgl_award_banner', help='Default: OFF · ON = tampilkan banner awarding · OFF = sembunyikan')
    _job = st.session_state.get('ppt_job'); _job_on = bool(_job and _job['idx'] < len(_job['stages']))
    if _job_on:   # CREATE PPT berjalan: tampilkan status saja, sisa halaman disembunyikan (tetap dihitung di belakang layar)
        st.info(f"⏳ Menyiapkan PPT {_job['dealer']} — tahap {_job['idx'] + 1}/{len(_job['stages'])}: {_PPT_STAGE_LBL[_job['stages'][_job['idx']]]}. Mohon tunggu, jangan klik apa pun.")
        st.markdown('<div class="ppt-hide-after"></div><style>[data-testid="stElementContainer"]:has(.ppt-hide-after) ~ * { display: none !important; }</style>', unsafe_allow_html=True)
    def _jb_sep(jdl_x):   # garis pemisah + judul tabel dalam SATU blok, jarak ke tabel di atas/bawahnya dirapatkan
        st.markdown(f'<div style="margin:-8px 0 0 0;border-top:1px solid #8FA8F0;"><div class="section-title" style="margin:8px 0 4px 0 !important;">{jdl_x}</div></div>', unsafe_allow_html=True)
    if df_faktur_all is None or df_faktur_all.empty or 'Nama Dealer' not in df_faktur_all.columns or 'bulan' not in df_faktur_all.columns:
        st.info('ℹ️ File Faktur belum diunggah / belum terbaca. Unggah di menu 📁 UPLOAD FILE.')
    else:
        _jf = df_faktur_all[df_faktur_all['Nama Dealer'].apply(_jb_ok)].copy()
        _jf['_jb'] = _jf['Nama Dealer'].astype(str).str.strip().str.upper(); _jf['_dlr0'] = _jf['_jb']
        _jf_unf = _jf.copy()
        # ---- Dropdown DASHBOARD DEALER: Dealer → Koordinator / Counter → Salesman ----
        _dd_ALL_K, _dd_ALL_S = 'ALL (SEMUA KOOR / COUNTER)', 'ALL (SEMUA SALESMAN)'
        def _dd_rows(df_x, dcol, per_month=False):
            if df_x is None or df_x.empty or dcol not in df_x.columns: return pd.DataFrame()
            d_ = df_x[df_x[dcol].astype(str).str.strip().str.upper().apply(_jb_ok)]
            if _dd_dealer != 'SEMUA DEALER': d_ = d_[d_[dcol].astype(str).str.strip().str.upper() == _dd_dealer]
            elif _dd_grp is not None: d_ = d_[d_[dcol].astype(str).apply(_kota_ok)]
            if per_month and 'bulan' in d_.columns and 'tahun' in d_.columns: d_ = d_[(d_['bulan'] == current_month) & (d_['tahun'] == current_year)]
            return d_
        _dd_srcs = [(_jf_unf, '_jb', False), (df_database_alldlr, 'Nama_Dealer_Clean', True), (df_spk_alldlr, 'Nama_Dealer_SPK', True)]
        _dd_c1, _dd_c2, _dd_c4 = st.columns([1, 1, 0.55])   # kolom ke-4: tombol CREATE PPT (posisi tetap, tidak naik-turun)
        _dd_all_dlr, _dd_seen = [], set()   # semua dealer MDS: Data Lookup (STATUS=MDS) + 7 SIP inti + dealer yang ada di Faktur/Database/SPK
        for _n_dd in list(get_mds_dealer_list()) + list(_jf_unf['_jb'].unique()):
            _n_dd = _nrm_dlr(_n_dd); _a_dd = alnum_str(_n_dd)
            if _n_dd and _a_dd not in _dd_seen and is_mds_dealer(_n_dd): _dd_seen.add(_a_dd); _dd_all_dlr.append(_n_dd)
        if _job_on: st.session_state['dd_sel_dealer'] = _job['dealer']   # CREATE PPT: dealer dipaksa sesuai proses
        with _dd_c1: _dd_dealer = st.selectbox('🏢 Pilih Dealer:', ['SEMUA DEALER'] + sorted(_dd_all_dlr) + list(_DD_GRP), index=0, key='dd_sel_dealer')   # DEFAULT = SEMUA DEALER (tampil per dealer MDS); Analisa hanya jalan bila satu dealer dipilih
        _dd_picked = _dd_dealer is not None
        if _dd_dealer is None: _dd_dealer = 'SEMUA DEALER'
        if _dd_dealer in _DD_GRP: _dd_grp = _dd_dealer; _sub_kota = _DD_GRP[_dd_grp]; _dd_dealer = 'SEMUA DEALER'   # grup MDS = SEMUA DEALER yang difilter per kota
        _dd_ent = set()
        for ds_, dc_, pm_ in _dd_srcs:
            d_ = _dd_rows(ds_, dc_, pm_)
            for kc_ in ('Koor', 'Koor_SPK'):
                if not d_.empty and kc_ in d_.columns: _dd_ent.update(clean_str(v_) for v_ in d_[kc_].dropna().unique() if clean_str(v_) and clean_str(v_) not in ('NAN', 'NONE', 'LAIN-LAIN'))
        _dd_ent = sorted([e_ for e_ in _dd_ent if not e_.startswith('COUNTER')]) + sorted([e_ for e_ in _dd_ent if e_.startswith('COUNTER')])
        bsg_ppt_job_apply_selection(_dd_ALL_K, _dd_ent)   # CREATE PPT: pilih koordinator / counter terlemah sesuai tahap (juga memulihkan pilihan semula)
        with _dd_c2: _dd_sel_k = st.selectbox('👤 Pilih Koordinator / Counter:', [_dd_ALL_K] + _dd_ent, index=0, key=f'dd_sel_koor_{_dd_dealer}_{_dd_grp}', disabled=_dd_grp is not None, help=('Pilih nama dealer terlebih dulu untuk memilih Koordinator / Counter.' if _dd_grp is not None else None))
        _dd_koor = None if (_dd_sel_k == _dd_ALL_K or _dd_grp is not None) else _dd_sel_k
        _dd_nokoor = bool(_dd_grp is None and _dd_dealer != 'SEMUA DEALER' and not _dd_koor and not [e_ for e_ in _dd_ent if not e_.startswith('COUNTER') and not is_hidden_koor(e_)])   # dealer terpilih TIDAK punya koordinator sales (hanya LAIN-LAIN / Counter)
        _dd_sm = set(); _dd_sm_db = set()
        for ds_, dc_, pm_ in _dd_srcs:
            d_ = _dd_rows(ds_, dc_, pm_)
            if d_.empty or 'Salesman_Clean' not in d_.columns: continue
            if _dd_koor:
                kc_ = 'Koor' if 'Koor' in d_.columns else ('Koor_SPK' if 'Koor_SPK' in d_.columns else None)
                d_ = d_[d_[kc_] == _dd_koor] if kc_ else d_.iloc[0:0]
            v_s = set(clean_str(v_) for v_ in d_['Salesman_Clean'].dropna().unique() if clean_str(v_) and clean_str(v_) not in ('NAN', 'NONE', 'TOTAL'))
            _dd_sm |= v_s
            if dc_ == 'Nama_Dealer_Clean': _dd_sm_db = v_s
        if _dd_sm_db: _dd_sm = {m_ for m_ in _dd_sm if m_ in _dd_sm_db}   # salesman yang sudah tidak ada di Database (resign) tidak ditampilkan
        if _job_on: st.session_state[f'dd_sel_sales_{_dd_dealer}_{_dd_koor}'] = _dd_ALL_S
        _dd_sales = None   # Pilih Salesman dipindah ke sub menu MAN POWER (menampilkan tabel Daily Database salesman); tidak lagi memfilter seluruh dashboard
        with _dd_c4:   # CREATE PPT: klik → loading (tahap dealer → koordinator → counter) → tombol UNDUH PPT muncul di sini
            st.markdown('<div style="height:34px"></div>', unsafe_allow_html=True)
            _ppt_go, _ppt_err = st.button('📑 CREATE PPT', key='btn_go_create_ppt', type='primary', use_container_width=True, disabled=not _dd_picked or _job_on or _dd_grp is not None or _dd_dealer == 'SEMUA DEALER', help='Buat PowerPoint review dealer terpilih: kolom CONDITION & gambar dashboard terisi otomatis (kecuali slide Recruitment & Documentation).'), None
            components.html("""<script>(function(){try{var d=window.parent.document;
function al(){var b=d.querySelector('.st-key-btn_go_create_ppt button');if(!b){var bs=d.querySelectorAll('button');for(var i=0;i<bs.length;i++){if(/CREATE PPT/.test(bs[i].textContent)){b=bs[i];break;}}}
 if(!b)return;var blk=b.closest('[data-testid="stHorizontalBlock"]');if(!blk)return;var sel=blk.querySelector('[data-baseweb="select"]');if(!sel)return;
 var w=b.closest('[data-testid="stElementContainer"]')||b.parentElement;var sr=sel.getBoundingClientRect(),br=b.getBoundingClientRect();
 var dl=sr.top-br.top;if(Math.abs(dl)>1){var cur=parseFloat(w.getAttribute('data-ppt-mt')||'0')+dl;w.setAttribute('data-ppt-mt',cur);w.style.marginTop=cur+'px';}
 var h=Math.round(sr.height);if(h>24&&Math.abs(br.height-h)>1){b.style.height=h+'px';b.style.minHeight=h+'px';}}
al();setInterval(al,600);}catch(e){}})();</script>""", height=0)   # tombol CREATE PPT diratakan otomatis dengan kotak drop box (atas & tinggi sama)
            if _ppt_go:
                with st.spinner(f'Menyiapkan PPT {_dd_dealer}…'):
                    try: bsg_ppt_job_start(_dd_dealer)
                    except ImportError as e_: _ppt_err = f'Library python-pptx belum terpasang: {e_}. Tambahkan `python-pptx` ke requirements.txt lalu reboot aplikasi.'
                    except FileNotFoundError as e_: _ppt_err = str(e_)
                    except Exception as e_: _ppt_err = f'Gagal membuat PPT: {type(e_).__name__}: {e_}'
                if _ppt_err: st.error(_ppt_err)
                else: st.rerun()
            _ppt2_go = st.button('📑 CREATE PPT 2', key='btn_go_create_ppt2', type='primary', use_container_width=True, disabled=not _dd_picked or _job_on or _dd_grp is not None or _dd_dealer == 'SEMUA DEALER', help='Buat PowerPoint review (template JUMAT): cover, kolom CONDITION koordinator & counter terlemah, gambar Dealer Condition, Y-On Rating & Google Review, dan Dealer KPI. Slide Recruitment diisi manual.')
            if _ppt2_go:
                _ppt_err = None
                with st.spinner(f'Menyiapkan PPT 2 {_dd_dealer}…'):
                    try: bsg_ppt2_job_start(_dd_dealer)
                    except ImportError as e_: _ppt_err = f'Library python-pptx belum terpasang: {e_}. Tambahkan `python-pptx` ke requirements.txt lalu reboot aplikasi.'
                    except FileNotFoundError as e_: _ppt_err = str(e_)
                    except Exception as e_: _ppt_err = f'Gagal membuat PPT 2: {type(e_).__name__}: {e_}'
                if _ppt_err: st.error(_ppt_err)
                else: st.rerun()
            _ppt_fin = st.session_state.get('ppt_final')
            if _ppt_fin and not _job_on and _ppt_fin.get('dealer') != _dd_dealer:   # PPT hasil buatan dealer lain dibuang saat ganti dealer → tombol UNDUH PPT hanya muncul untuk dealer yang PPT-nya baru dibuat
                st.session_state.pop('ppt_final', None); _ppt_fin = None
            if _dd_picked and _ppt_fin and _ppt_fin['dealer'] == _dd_dealer and not _job_on:   # tampil hanya untuk dealer yang sedang dipilih
                st.markdown('<style>.st-key-ppt_reset_btn{display:none !important}</style>', unsafe_allow_html=True)
                if st.button('reset', key='ppt_reset_btn'):   # diklik otomatis oleh JS setelah file terunduh → tombol UNDUH PPT & notif kembali seperti semula
                    st.session_state.pop('ppt_final', None); st.rerun()
                components.html(_PPT_JS.replace('__H2C__', _H2C_JS).replace('__PAYLOAD__', _ppt_fin['payload']), height=96)
                for w_ in _ppt_fin['warn']:
                    if not w_.startswith('ℹ️'): st.warning(w_)
        _dd_lbl = (_dd_grp or _dd_dealer) + (f' · {_dd_koor}' if _dd_koor else '') + (f' · {_dd_sales}' if _dd_sales else '')
        _dd_lvl = 'sales' if (_dd_koor or _dd_sales) else ('dealer' if (_dd_grp is not None or _dd_dealer == 'SEMUA DEALER') else 'koor')   # Sub Area (grup MDS) → baris per DEALER · dealer dipilih → per Koordinator / Counter · dealer + koordinator → per Salesman · SEMUA DEALER → per Koordinator / Counter
        if _dd_lvl == 'dealer' and _dd_grp is not None:   # Sub Area: judul / total memakai nama Sub Area; kolom nama tetap NAMA DEALER
            _dd_totname, _dd_tot, _dd_scope = _dd_grp.title().replace('Mds ', 'MDS '), f'TOTAL {_dd_grp}', _dd_grp
        if _dd_lvl == 'dealer' and _dd_grp is None: _dd_scope = 'SEMUA DEALER'   # default: semua dealer MDS (baris = dealer)
        if _dd_lvl != 'dealer':
            _dd_totname, _dd_tot, _dd_scope = _dd_lbl.title().replace('Sip ', 'SIP ').replace('Mds ', 'MDS '), f'TOTAL {_dd_lbl}', _dd_lbl   # judul = nama dealer saja; nama Koordinator / Salesman baru tampil bila dipilih
            _NM_COL = 'NAMA KOOR / COUNTER' if _dd_lvl == 'koor' else 'NAMA SALESMAN'
        st.caption({'dealer': f'ℹ️ Menampilkan data per Dealer MDS' + (f' di bawah **{_dd_grp}**' if _dd_grp else ' (**SEMUA DEALER**)') + '. Pilih nama dealer untuk melihat per Koordinator / Counter.', 'koor': f'ℹ️ Menampilkan data per Koordinator / Counter dari **{_dd_grp or _dd_dealer}**. Pilih Koordinator / Counter untuk melihat per Salesman.', 'sales': f'ℹ️ Menampilkan data per Salesman dari **{_dd_lbl}**.'}[_dd_lvl])
        _bm_slot = st.container()   # Benchmark KPI tepat di bawah drop box
        def _dd_apply(df_x, dcol):
            """Terapkan pilihan Dealer / Koor-Counter / Salesman pada DataFrame (tidak berpengaruh bila semua pilihan = ALL)."""
            if df_x is None or df_x.empty: return df_x
            if _sub_kota is not None:   # Sub Area (grup MDS): hanya dealer (MDS) di kota terpilih
                if dcol not in df_x.columns: return df_x.iloc[0:0]
                _ok_n = {n_ for n_ in df_x[dcol].astype(str).unique() if _kota_ok(n_)}
                df_x = df_x[df_x[dcol].astype(str).isin(_ok_n)]
            if df_x.empty: return df_x
            if _dd_dealer == 'SEMUA DEALER' and not _dd_koor and not _dd_sales: return df_x
            m_ = pd.Series(True, index=df_x.index)
            if _dd_dealer != 'SEMUA DEALER':
                if dcol not in df_x.columns: return df_x.iloc[0:0]
                m_ &= (df_x[dcol].astype(str).str.strip().str.upper() == _dd_dealer)
            if _dd_koor:
                kc_ = 'Koor' if 'Koor' in df_x.columns else ('Koor_SPK' if 'Koor_SPK' in df_x.columns else None)
                if kc_ is None: return df_x.iloc[0:0]
                m_ &= (df_x[kc_] == _dd_koor)
            if _dd_sales:
                if 'Salesman_Clean' not in df_x.columns: return df_x.iloc[0:0]
                m_ &= (df_x['Salesman_Clean'] == _dd_sales)
            return df_x[m_].copy()
        def _dd_key(df_x, dcol):
            """Kunci baris tabel/grafik: nama dealer (semua dealer), nama Koordinator-Counter, atau nama Salesman (Dashboard Dealer)."""
            if df_x is None or df_x.empty: return pd.Series(dtype='object')
            if _dd_lvl == 'dealer': return df_x[dcol].astype(str).str.strip().str.upper()
            ec_ = 'Salesman_Clean' if _dd_lvl == 'sales' else next((c_ for c_ in ('Koor', 'Koor_SPK') if c_ in df_x.columns), None)
            if ec_ is None or ec_ not in df_x.columns: return pd.Series([''] * len(df_x), index=df_x.index, dtype='object')
            return df_x[ec_].astype(str).str.strip().str.upper()
        _jf = _dd_apply(_jf, '_jb')
        if _dd_lvl != 'dealer' and not _jf.empty: _jf['_jb'] = _dd_key(_jf, '_jb')
        jb_f_c = _jf[(_jf['bulan'] == current_month) & (_jf['tahun'] == current_year) & (_jf['hari'] <= tanggal_akhir)]
        jb_f_l = _jf[(_jf['bulan'] == last_month) & (_jf['tahun'] == last_month_year) & (_jf['hari'] <= tanggal_akhir_lm)]
        jb_f_l_full = _jf[(_jf['bulan'] == last_month) & (_jf['tahun'] == last_month_year)]   # STU bulan lalu 1 bulan penuh → kurva kumulatif bulan lalu
        jb_n_c, jb_n_t = pd.DataFrame(), pd.DataFrame()
        if path_nota:
            try:
                _jn = _jb_read_nota(path_nota, get_file_mtime(path_nota), get_file_mtime(path_lookup))
                if not _jn.empty and 'bulan' in _jn.columns:
                    jb_n_c = _jn[(_jn['bulan'] == current_month) & (_jn['tahun'] == current_year) & (_jn['hari'] <= tanggal_akhir)]
                    jb_n_t = _jn[(_jn['bulan'] == current_month) & (_jn['tahun'] == current_year) & (_jn['hari'] == tanggal_akhir)]
            except Exception as e_jn: st.caption(f'⚠️ File Nota tidak terbaca untuk Dashboard Dealer ({type(e_jn).__name__}).')
        jb_n_c, jb_n_t = _dd_apply(jb_n_c, '_jb'), _dd_apply(jb_n_t, '_jb')
        if _dd_lvl != 'dealer':
            jb_n_c, jb_n_t = jb_n_c.copy(), jb_n_t.copy()
            if not jb_n_c.empty: jb_n_c['_jb'] = _dd_key(jb_n_c, '_jb')
            if not jb_n_t.empty: jb_n_t['_jb'] = _dd_key(jb_n_t, '_jb')
        saved_td_jb = {d_: master_kpi_dealer_target(d_) for d_ in set(_jf['_jb'].unique())}   # TARGET = kolom T. STU di MASTER KPI (tetap, tidak berubah menurut tanggal)
        if _dd_lvl != 'dealer':   # target per Koordinator/Counter (Master KPI koor, bila kosong = total target salesman-nya) atau per Salesman (Master Employee)
            _tk_dd = load_json(TARGET_KOOR_FILE)
            def _dd_sm_of_koor(k_x):
                ss_ = set()
                for ds_, dc_, pm_ in [(_jf_unf, '_jb', False), (df_database_alldlr, 'Nama_Dealer_Clean', True)]:
                    if ds_ is None or ds_.empty or dc_ not in ds_.columns or 'Salesman_Clean' not in ds_.columns or 'Koor' not in ds_.columns: continue
                    dd_ = ds_[ds_['Koor'] == k_x]
                    if _dd_dealer != 'SEMUA DEALER': dd_ = dd_[dd_[dc_].astype(str).str.strip().str.upper() == _dd_dealer]
                    elif _dd_grp is not None: dd_ = dd_[dd_[dc_].astype(str).apply(_kota_ok)]
                    if pm_ and 'bulan' in dd_.columns and 'tahun' in dd_.columns: dd_ = dd_[(dd_['bulan'] == current_month) & (dd_['tahun'] == current_year)]
                    ss_ |= set(clean_str(v_) for v_ in dd_['Salesman_Clean'].dropna().unique() if clean_str(v_))
                return ss_
            def _dd_tgt(e_x):
                if _dd_lvl == 'sales': return safe_int(get_auto_sales_target(e_x))
                if _dd_nokoor and clean_str(e_x) == 'LAIN-LAIN': return 20   # dealer tanpa koordinator sales → target "LAIN-LAIN" ditetapkan 20
                if clean_str(e_x) not in ('', 'LAIN-LAIN', 'NAN', 'NONE'): return master_kpi_stu_target(e_x)   # = T. STU di tabel MASTER KPI Koordinator / Counter
                t_ = safe_int(get_koor_or_counter_target(e_x, _tk_dd))
                return t_ if t_ > 0 else int(sum(safe_int(get_auto_sales_target(s_)) for s_ in _dd_sm_of_koor(e_x)))   # LAIN-LAIN (tidak ada di Master KPI)
            saved_td_jb = {e_: _dd_tgt(e_) for e_ in saved_td_jb}
        st.caption('ℹ️ Target dealer di luar 7 SIP inti (SIP lainnya & SENTRAL YAMAHA) diinput di menu 🔎 CEK DATA › 🏙️ Input Target Dealer.')
        def _jsub(df_x, d_x): return df_x[df_x['_jb'] == d_x] if (df_x is not None and not df_x.empty and '_jb' in df_x.columns) else pd.DataFrame()
        kol_nm_jb = 'KOOR / COUNTER / DEALER'
        kol_pj_jb = [kol_nm_jb, 'TARGET', 'IDEAL', 'STU', 'NOTA', 'TODAY', col_name_pct, 'GAP TG', 'STU LM', '% LM', 'GAP LM']
        rows_jb = []
        for d_jb in sorted(_jf['_jb'].unique()):
            r_jb = calc_sales_row(d_jb, kol_nm_jb, safe_int(saved_td_jb.get(d_jb, 0)), _jsub(jb_f_c, d_jb), _jsub(jb_f_l, d_jb), _jsub(jb_n_c, d_jb), _jsub(jb_n_t, d_jb))
            if r_jb['TARGET'] == 0 and r_jb['STU'] == 0 and r_jb['NOTA'] == 0 and r_jb['STU LM'] == 0: continue
            rows_jb.append(r_jb)
        if not rows_jb:
            st.info('ℹ️ Tidak ada data dealer SIP / SENTRAL YAMAHA pada periode ini.')
        else:
            _mk_show = bool(_dd_picked and _dd_dealer != 'SEMUA DEALER' and _lokasi_dealer(_dd_dealer))   # Market Overview & Digital Content: default tersembunyi, muncul hanya bila dealer terdaftar (DEALER_LOKASI) dipilih
            _jt_all = st.tabs(['💰 PENJUALAN', '👥 MAN POWER', '⚙️ PROSES', '🎯 AKTIFITAS', '🏦 SPK & LEASING', '📊 PENJUALAN BY TYPE'] + ['⭐ DEALER RATING'] + (['🌾 MARKET OVERVIEW', '🎬 DIGITAL CONTENT'] if _mk_show else []) + (['🧠 ANALISA PROBLEM & PERBAIKAN'] if IS_SPV else []))   # sub-menu Dashboard Dealer (+ CREATE PPT di samping MAN POWER)
            jt_pj, jt_mp, jt_pr, jt_ak, jt_sl, jt_ty = _jt_all[:6]; jt_rt = _jt_all[6]; _ix_ = 7
            if _mk_show: jt_mkt, jt_dc = _jt_all[_ix_], _jt_all[_ix_ + 1]; _ix_ += 2
            jt_an_tab = _jt_all[_ix_] if IS_SPV else None
            for r_ in rows_jb: r_['_lm_val'] = (r_['STU'] / r_['STU LM'] * 100.0) if r_['STU LM'] > 0 else -1.0
            df_jb = pd.DataFrame(rows_jb); df_jb['_nt0'] = (df_jb['TARGET'] <= 0)
            df_jb = df_jb.sort_values(by=['_nt0', '_pct', 'STU'], ascending=[True, True, True]).reset_index(drop=True)   # tabel: STU/TARGET terjelek -> terbaik (tanpa target di bawah)
            _tg_tot_jb = int(sum(r_['TARGET'] for r_ in rows_jb))
            if _dd_lvl == 'koor':   # Dashboard Dealer (level Koordinator/Counter, belum pilih koor): TARGET TOTAL = T. STU DEALER di MASTER KPI, bukan jumlah target koor/counter
                _tg_dl = [_dd_dealer] if _dd_dealer != 'SEMUA DEALER' else sorted(d_ for d_ in _jf_unf['_jb'].unique() if (_dd_grp is None or _kota_ok(d_)))
                _tg_tot_jb = int(sum(master_kpi_dealer_target(d_) for d_ in _tg_dl))
            if _dd_lvl == 'sales' and _dd_koor: _tg_tot_jb = int(master_kpi_stu_target(_dd_koor))   # level Koordinator terpilih: TARGET TOTAL = angka MASTER TARGET koordinator (bukan jumlah target salesman)
            r_tot_jb = calc_sales_row(_dd_tot, kol_nm_jb, _tg_tot_jb, jb_f_c, jb_f_l, jb_n_c, jb_n_t)
            _mp_note_box = {}   # teks badge Man Power (diisi _bm_badges_html) → dipakai ulang sebagai note di bawah tabel Man Power
            def _bm_badges_html():
                """Badge ringkasan perform dealer (di bawah kotak Benchmark): Fokus Koordinator · Fokus Salesman · Perform Counter · Walk In Dealer. Acuan = dealer terpilih (tidak ikut filter Koordinator / Salesman)."""
                GRN_, YEL_, RED_, CYN_, GRY_ = '#12A150', '#D68A00', '#E0115F', '#0891B2', '#64748B'
                idl_ = float(target_persen_harian) if target_persen_harian else 100.0
                def _scp(df_x, dcol, per_month):
                    d_ = _dd_rows(df_x, dcol, per_month)
                    if d_ is None or d_.empty or 'hari' not in d_.columns: return pd.DataFrame()
                    if not per_month: d_ = d_[(d_['bulan'] == current_month) & (d_['tahun'] == current_year)]
                    return d_[d_['hari'] <= tanggal_akhir]
                F_, D_ = _scp(_jf_unf, '_jb', False), _scp(df_database_alldlr, 'Nama_Dealer_Clean', True)
                def _scp_lm(df_x, dcol):   # periode sama bulan lalu, mengikuti dealer terpilih (dipakai urutan cek Fokus)
                    d_ = _dd_rows(df_x, dcol, False)
                    if d_ is None or d_.empty or 'hari' not in d_.columns or 'bulan' not in d_.columns: return pd.DataFrame()
                    d_ = d_[(d_['bulan'] == last_month) & (d_['tahun'] == last_month_year)]
                    return d_[d_['hari'] <= tanggal_akhir_lm]
                F_lm_ = _scp_lm(_jf_unf, '_jb')
                try: N_ = _scp(_jb_read_nota(path_nota, get_file_mtime(path_nota), get_file_mtime(path_lookup)), '_jb', False) if path_nota else pd.DataFrame()
                except Exception: N_ = pd.DataFrame()
                S_, SL_ = _scp(df_spk_alldlr, 'Nama_Dealer_SPK', False), _scp_lm(df_spk_alldlr, 'Nama_Dealer_SPK')
                def _vc(d_, col, mask=None):
                    if d_ is None or d_.empty or col not in d_.columns: return {}
                    x_ = d_ if mask is None else d_[mask]
                    return x_[col].map(clean_str).value_counts().to_dict()
                hot_m = (D_['Data_Type_Clean'] == 'DEAL PROSPECT') if (not D_.empty and 'Data_Type_Clean' in D_.columns) else None
                bad_ = ('', 'NAN', 'NONE', 'LAIN-LAIN', 'TOTAL', 'JUMLAH', '-')
                def _rows(col, names, tg_fn): return bsg_focus_rows(col, names, tg_fn, F_, F_lm_, N_, D_, S_, SL_, persen_desimal)   # urutan cek: STU vs Target → NOTA vs Target → NOTA vs STU LM → SPK vs SPK LM → ACC% vs ACC% LM → DB Quality → Jumlah DB → Jumlah Salesman
                def _ln(r_):
                    c_ = bsg_stat_color(r_['pct'], idl_, 0.85 * idl_) if r_['tg'] > 0 else GRY_
                    dbq_ = (r_['hot'] / r_['db'] * 100.0) if r_['db'] > 0 else 0.0; stup_ = (r_['stu'] / r_['db'] * 100.0) if r_['db'] > 0 else 0.0
                    ex_ = f" · NOTA <b>{r_['nota']:,}</b> (STU LM {r_['stulm']:,}) · SPK <b>{r_['spk']:,}</b> (LM {r_['spk_lm']:,}) · ACC% <b>{r_['accp']:.1f}%</b> (LM {r_['accl']:.1f}%)" + (f" · MP <b>{r_['sm']:,}</b>" if r_.get('sm') else '')
                    return (f"<b style='color:{c_};'>{_esc(r_['n'])}</b> — Target/STU <b>{r_['tg']:,}/{r_['stu']:,}</b> (<b style='color:{c_};'>{r_['pct']:.1f}%</b> | Ideal {r_['idl']:,}) · DB <b>{r_['db']:,}</b> · DB Q <b>{dbq_:.1f}%</b> · STU% <b>{stup_:.1f}%</b>" + ex_, c_)
                ent_ = sorted({k_ for k_ in list(_vc(F_, 'Koor')) + list(_vc(D_, 'Koor')) if k_ not in bad_ and not is_hidden_koor(k_)})
                koor_r = _rows('Koor', [k_ for k_ in ent_ if not k_.startswith('COUNTER')], master_kpi_stu_target)
                cnt_r = _rows('Koor', [k_ for k_ in ent_ if k_.startswith('COUNTER')], master_kpi_stu_target)
                db_sm = _vc(D_, 'Salesman_Clean')
                sm_n = sorted(n_ for n_, v_ in db_sm.items() if n_ not in bad_ and v_ >= 2 and not is_counter_personnel(n_))   # salesman aktif non-counter (DB ≥ 2)
                sm_r = _rows('Salesman_Clean', sm_n, lambda n_: get_auto_sales_target(n_))
                b1, c1 = _ln(koor_r[0]) if koor_r else ('Tidak ada data Koordinator', GRY_)
                b2, c2 = _ln(sm_r[0]) if sm_r else ('Tidak ada Salesman aktif (Non-Counter dengan DB ≥ 2)', GRY_)
                if not cnt_r: b3, c3 = 'Tidak ada data Counter', GRY_
                elif len(cnt_r) <= 3: ls_ = [_ln(r_) for r_ in cnt_r]; b3, c3 = '<br>'.join(x_[0] for x_ in ls_), ls_[0][1]
                else:
                    tg_t, stu_t = sum(r_['tg'] for r_ in cnt_r), sum(r_['stu'] for r_ in cnt_r); lo_ = sum(1 for r_ in cnt_r if r_['tg'] > 0 and r_['pct'] < idl_)
                    w_ = _ln(cnt_r[0]); b3, c3 = f"{len(cnt_r)} counter · Total Target/STU <b>{tg_t:,}/{stu_t:,}</b> · <b style='color:{RED_ if lo_ else GRN_};'>{lo_}</b> di bawah ideal · Terendah: {w_[0]}", w_[1]
                # Walk In dealer: Prospect Type (kolom G database) = Walk In
                db_wi = stu_wi = tod_wi = 0
                if not D_.empty:
                    wm_ = pd.Series(False, index=D_.index)
                    for c_ in detect_prospect_type_cols(D_):
                        sr_ = D_[c_]; sr_ = sr_.iloc[:, 0] if isinstance(sr_, pd.DataFrame) else sr_
                        wm_ = wm_ | (sr_.apply(alnum_str) == 'WALKIN')
                    db_wi = int(wm_.sum())
                    stu_wi = int((wm_ & (D_['STU'] == 'STU')).sum()) if 'STU' in D_.columns else 0
                    tod_wi = int((wm_ & (D_['hari'] == tanggal_akhir)).sum())
                if db_wi > 0: b4 = f"DB Walk In <b>{db_wi:,}</b> · STU Walk In <b>{stu_wi:,}</b> · Belum STU <b style='color:{YEL_ if db_wi - stu_wi > 0 else GRN_};'>{db_wi - stu_wi:,}</b> <span style='color:#3B5BC8;'>(DB Walk In − STU Walk In)</span> · Today Walk In <b>{tod_wi:,}</b> <span style='color:#3B5BC8;'>(tgl {tanggal_akhir})</span>"
                else: b4 = f"Tidak ada data Walk In pada periode ini · Today Walk In <b>{tod_wi:,}</b>"
                _only_wi_mp = bool(_dd_koor and str(_dd_koor).strip().upper().startswith('COUNTER'))
                _mp_ks = {str(x_[kol_nm_jb]).strip().upper() for _, x_ in df_jb.iterrows()} if (_dd_lvl == 'sales') else None   # koordinator terpilih: hanya salesman di bawah koordinator tsb (sama dgn tabel Man Power)
                _mp_tg_d = int(_tg_tot_jb)   # target dealer (atau koordinator) dari Master Target
                _mp_set_b = {str(v_) for v_ in D_['Salesman_Clean'].dropna().unique() if str(v_).strip() and str(v_).strip().upper() not in ('NAN', 'NONE', 'TOTAL')} if (not D_.empty and 'Salesman_Clean' in D_.columns) else set()   # MP = salesman unik yang mengisi database (SAMA dgn tabel Man Power, termasuk Counter)
                if _mp_ks is not None: _mp_set_b = {v_ for v_ in _mp_set_b if str(v_).strip().upper() in _mp_ks}
                _mp_tg_s = int(sum(safe_int(get_auto_sales_target(v_)) for v_ in _mp_set_b))   # target total MP = TARGET STU MP baris TOTAL di tabel Man Power
                _mp_rw = (_mp_tg_d * 1.20 - _mp_tg_s) / 2.0; _mp_nd = int(-(-_mp_rw // 1)) if _mp_rw > 0 else 0
                _mp_tx = f"(Target <b>{_mp_tg_d:,}</b> × 120% − Target total MP <b>{_mp_tg_s:,}</b>) ÷ 2 = <b>{max(_mp_rw, 0):.2f}</b>"
                if _mp_tg_d <= 0: b5, c5 = 'Target dealer belum diisi — kebutuhan Man Power belum dapat dihitung', GRY_
                elif _mp_nd > 0: b5, c5 = f"Untuk mencapai target bulan ini dengan lancar butuh <b style='color:{YEL_};'>{_mp_nd} salesman baru</b> <span style='color:#3B5BC8;'>(MP Health 120% · {_mp_tx} → dibulatkan ke atas)</span>", YEL_
                else: b5, c5 = f"<b style='color:{GRN_};'>Man Power mencukupi</b> — tidak perlu salesman baru <span style='color:#3B5BC8;'>(MP Health 120% · {_mp_tx})</span>", GRN_
                _mp_note_box.clear()
                if not _only_wi_mp: _mp_note_box.update({'b5': b5, 'c5': c5})
                css_ = ('<style>.bmk-one{background:#FFFFFF;border:1px solid #8FA8F0;border-left:4px solid #2563EB;border-radius:10px;padding:1px 10px;margin:0 0 6px 0;width:100%;box-sizing:border-box;font-size:13px;color:#1E3A8A}'
                        '.bmk-r{display:flex;align-items:baseline;gap:10px;padding:3px 0;border-bottom:1px dashed #C7D3F7}.bmk-r:last-child{border-bottom:0}'
                        '.bmk-rl{flex:none;width:160px;white-space:nowrap;font-size:12px;font-weight:800;letter-spacing:.2px;color:#2563EB;border-left:3px solid #2563EB;padding-left:7px}.bmk-rv{flex:1;min-width:0;line-height:1.35;white-space:nowrap}'
                        '@media (max-width:1300px){.bmk-rv{white-space:normal}}@media (max-width:700px){.bmk-r{flex-direction:column;gap:2px}.bmk-rl{width:auto}}</style>')
                def _bd(ic, lb, body, col, tip=''): return f'<div class="bmk-r"><div class="bmk-rl" style="border-left-color:{col};"' + (f' title="{_esc(tip)}"' if tip else '') + f'>{ic} {lb}</div><div class="bmk-rv">{body}</div></div>'
                _only_wi = bool(_dd_koor and str(_dd_koor).strip().upper().startswith('COUNTER'))   # Counter tidak punya target / salesman / koordinator → hanya Walk In yang relevan
                _bd_all = ('' if _only_wi else _bd('🎯', 'Fokus Koordinator', b1, c1, FOKUS_TIP) + _bd('👤', 'Fokus Salesman', b2, c2, FOKUS_TIP) + _bd('🏪', 'Perform Counter', b3, c3, FOKUS_TIP)) \
                          + _bd('🚶', 'Walk In Dealer', b4, CYN_) + ('' if _only_wi else _bd('👷', 'Man Power', b5, c5))
                _bd_all = f'<div class="bmk-one">{_bd_all}</div>'   # SEMUA badge digabung dalam 1 kotak (lebih ringkas saat di-copy)
                return (css_ + f'<div class="bmk-wrap"><div class="bmk-ttl">🧭 RINGKASAN PERFORM DEALER — {_esc(_dd_grp or _dd_dealer)} (1 s.d {tanggal_akhir})</div>' + _bd_all + '</div>')
            _bm3_html = ''
            if _bm_slot is not None:   # Benchmark KPI: Sub Area atau Dealer / Koor / Salesman terpilih (Dashboard Dealer)
                def _bm_scope(df_a, dcol, lm=False, tbl=True):   # data dealer / koor / salesman terpilih; lm=True → bulan lalu (periode tanggal sama)
                    if df_a is None or df_a.empty or dcol not in df_a.columns or 'hari' not in df_a.columns: return pd.DataFrame()
                    d_ = df_a[(df_a['bulan'] == (last_month if lm else current_month)) & (df_a['tahun'] == (last_month_year if lm else current_year)) & (df_a['hari'] <= (tanggal_akhir_lm if lm else tanggal_akhir))]
                    d_ = _dd_apply(d_, dcol)
                    if d_.empty or not tbl: return d_   # tbl=False (Database): semua baris dealer / koor / salesman terpilih, TIDAK dibatasi baris tabel → angka DB sama dengan KPI
                    d_ = d_.copy(); d_['_jbk'] = _dd_key(d_, dcol)
                    return d_[d_['_jbk'].isin({str(n_).strip().upper() for n_ in df_jb[kol_nm_jb]})]
                _bm1_html = bsg_benchmark_kpi_html(_dd_scope.split(' — ')[0], r_tot_jb, nota_metrics(jb_n_c), target_persen_harian, jb_f_c,
                                                   _bm_scope(df_database_alldlr, 'Nama_Dealer_Clean', tbl=False), _bm_scope(df_spk_alldlr, 'Nama_Dealer_SPK'), _bm_scope(df_spk_alldlr, 'Nama_Dealer_SPK', lm=True), jb_n_t)
                _bm2_html = ''
                try: _bm3_html = _bm_badges_html()
                except Exception as _e_bd: _bm3_html = ''; st.caption(f'⚠️ Badge ringkasan perform dealer tidak dapat dibuat ({type(_e_bd).__name__}: {_e_bd}).')
                with _bm_slot: st.markdown(_bm1_html + _bm2_html + _bm3_html, unsafe_allow_html=True)
            if not _dd_picked and not _job_on:   # Dashboard Dealer: belum ada dealer dipilih → hanya Benchmark KPI + Ringkasan; tabel & grafik TIDAK dirender (hemat scroll & proses)
                st.info('ℹ️ Pilih dealer pada drop box **🏢 Pilih Dealer** di atas untuk menampilkan tabel & grafik penjualan. (Pilih **SEMUA DEALER** untuk melihat seluruh dealer.)')
                st.stop()
            df_jb_full = pd.concat([df_jb, pd.DataFrame([r_tot_jb])], ignore_index=True)
            with jt_pj:
                jdl_jb = f'1. TABEL PENJUALAN — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
                st.markdown(f'<div class="section-title">{jdl_jb}</div>', unsafe_allow_html=True)
                _cap_jb = f'<div style="font-size:30px;font-weight:800;color:#4318FF;margin-bottom:4px;line-height:1.1;">DASHBOARD DEALER — {_dd_lbl} (1 s.d {tanggal_akhir} {periode_bulan_tahun})</div>' + ((_bm1_html + _bm2_html).replace('class="bmk-grid"', 'class="bmk-grid" style="grid-template-columns:repeat(7,minmax(0,1fr))"') + _bm3_html if _bm_slot is not None else '')   # kartu Benchmark KPI (2 baris) ikut tertangkap tombol Copy / Download HD
                _jb_rh = {'v': 0}   # tinggi alami grafik kanan (diisi _jb_growth_chart, dibaca _jb_bottom)
                def _jb_hot_cards(tgt_stu=None):   # [grafik batang Hot Prospect harian, pie status Hot Prospect] untuk scope dashboard (dealer / koordinator / MDS); aturan status sama dgn tabel Hot Prospect
                    try:
                        import hashlib as _hl_, calendar as _cal_
                        _d_ = df_database_alldlr
                        if _d_ is None or _d_.empty or not {'Nama_Dealer_Clean', 'hari', 'bulan', 'tahun', 'Data_Type_Clean', 'Salesman_Clean'}.issubset(_d_.columns): _d_ = pd.DataFrame()
                        if not _d_.empty:
                            _d_ = _d_[(_d_['bulan'] == current_month) & (_d_['tahun'] == current_year) & (_d_['hari'] <= tanggal_akhir) & (_d_['Data_Type_Clean'] == 'DEAL PROSPECT')]
                            _d_ = _dd_apply(_d_, 'Nama_Dealer_Clean')
                        _cn_c = next((c_ for c_ in _d_.columns if alnum_str(c_) == 'CUSTOMERNAME'), None) if not _d_.empty else None
                        _im_c = (next((c_ for c_ in _d_.columns if alnum_str(c_) == 'INTERESTMOTOR'), (_d_.columns[11] if _d_.shape[1] > 11 else None))) if not _d_.empty else None
                        _store_ = load_json(HOT_HASIL_FILE); _recs_, _seen_ = [], set()
                        if not _d_.empty:
                            for _, r_ in _d_.sort_values(['Salesman_Clean', 'hari']).iterrows():
                                tp_ = r_['Tanggal_Parsed'] if 'Tanggal_Parsed' in _d_.columns else None
                                tg_ = tp_.strftime('%d/%m/%Y') if (tp_ is not None and not pd.isna(tp_)) else f"{int(r_['hari']):02d}/{current_month:02d}/{current_year}"
                                nm_ = (clean_str(r_[_cn_c]) if _cn_c else '') or '-'; mn_ = (clean_str(r_[_im_c]) if _im_c else '') or '-'
                                dl_ = str(_dd_dealer) if _dd_dealer != 'SEMUA DEALER' else str(r_['Nama_Dealer_Clean'])   # kunci hasil = dealer terpilih (sama dgn tabel Hot Prospect); level MDS → dealer tiap baris
                                k_ = '|'.join([dl_, clean_str(r_['Salesman_Clean']), nm_, tg_, mn_])
                                if k_ in _seen_: continue
                                _seen_.add(k_)
                                inv_ = (clean_str(r_['STU']) == 'STU') if 'STU' in _d_.columns else False   # sudah muncul di Faktur (KTP cocok) = STU
                                try: dt0_ = pd.Timestamp(tp_).date() if (tp_ is not None and not pd.isna(tp_)) else datetime.date(int(current_year), int(current_month), int(r_['hari']))
                                except Exception: dt0_ = datetime.date(int(current_year), int(current_month), int(r_['hari']))
                                _recs_.append((int(r_['hari']), 'STU' if inv_ else (_store_.get(k_) if _store_.get(k_) in HOT_HASIL_OPTS else 'FU'), max(0, (_wib_now().date() - dt0_).days)))   # (tgl input, status, umur hari ini)
                        yr_, mo_, last_ = int(current_year), int(current_month), int(tanggal_akhir); nd_ = _cal_.monthrange(yr_, mo_)[1]
                        _byd_ = {}
                        for d_, st_, _ag_ in _recs_: _byd_.setdefault(d_, {}); _byd_[d_][st_] = _byd_[d_].get(st_, 0) + 1
                        days_ = []
                        for i_ in range(nd_):
                            dn_ = i_ + 1
                            if dn_ > last_: days_.append(None); continue
                            sd_ = _byd_.get(dn_, {}); n_ = sum(sd_.values())
                            days_.append((n_, False, f'<b>Tgl {dn_} {_ID_BULAN[mo_ - 1]}</b><br>Hot Prospect <b>{n_:,}</b>' + (('<br>' + ' · '.join(f'{o_} {sd_[o_]:,}' for o_ in HOT_HASIL_OPTS if sd_.get(o_))) if n_ else '')))
                        bar_ = _bsg_daily_bars('Hot Prospect Harian', yr_, mo_, nd_, days_, f'{_ID_BULAN[mo_ - 1]} {yr_} · Hot Prospect per tanggal input · total {len(_recs_):,}', (yr_, mo_, last_), 'Belum ada Hot Prospect pada tanggal ini', leg_main='Hot Prospect', plus=False, leg_today='Tgl akhir periode', leg_acc=False, basis=170, target_=((float(tgt_stu) * 3.0 / 25.0) if (tgt_stu and tgt_stu > 0) else None), target_lbl='target')   # target Hot harian = Target STU × 3 ÷ 25
                        _cnt_ = {o_: sum(1 for _d2_, s2_, _a2_ in _recs_ if s2_ == o_) for o_ in HOT_HASIL_OPTS}
                        _fu_age_ = [a_ for _d3_, s3_, a_ in _recs_ if s3_ == 'FU']; _nfu_ = len(_fu_age_)   # umur Hot FU dihitung dari TANGGAL HARI INI
                        _bk_ = [('> 6 hari', sum(1 for a_ in _fu_age_ if a_ > 6), '#DC2626'), ('3 – 6 hari', sum(1 for a_ in _fu_age_ if 3 <= a_ <= 6), '#F59E0B'), ('0 – 3 hari', sum(1 for a_ in _fu_age_ if a_ < 3), '#12A150')]
                        _foot_ = ('<div class="dlgw"><div class="dlg" style="font-weight:800;color:#0B1F4B">Umur Hot FU dari hari ini · total FU ' + f'{_nfu_:,}</div>'
                                  + ''.join(f'<div class="dlg"><span class="dlgd" style="background:{c_}"></span><span class="dlgn">{l_}</span><span class="dlgv">{n_:,}</span><span class="dlgp">{(n_ / _nfu_ * 100.0 if _nfu_ else 0.0):.0f}%</span></div>' for l_, n_, c_ in _bk_)
                                  + '<div style="font-size:11px;color:#64748B;line-height:1.3;margin-top:2px">umur = hari ini − tanggal input · 0–3 hari = kurang dari 3 hari</div></div>')
                        pie_ = bsg_chart_donut('Status Hot Prospect', '', [('FU', _cnt_['FU'], '#2563EB'), ('Reject by Leasing', _cnt_['Reject by Leasing'], '#F59E0B'), ('STU', _cnt_['STU'], '#12A150'), ('Batal', _cnt_['Batal'], '#DC2626')], 'HOT', parts=True, keep_zero=True, foot_html=_foot_, foot_h=112)
                        return [bar_, pie_]
                    except Exception as _e_hc:
                        st.caption(f'⚠️ Grafik Hot Prospect tidak dapat ditampilkan ({type(_e_hc).__name__}: {str(_e_hc)[:80]}).')
                        return []
                def _jb_growth_chart(df_x):
                    rws = []
                    for _, r_ in df_x.iterrows():
                        stu_, lm_, v_ = int(r_['STU']), int(r_['STU LM']), r_['_lm_val']
                        _at_ = f"{int(r_['STU']):,} | {int(r_['NOTA']):,} | {int(r_['TODAY']):,}"
                        if lm_ > 0:
                            g_ = v_ - 100.0
                            rws.append({'name': str(r_[kol_nm_jb]), 'val': v_, 'a': stu_, 'a_txt': _at_, 'b': lm_, 'label': f'{g_:+.1f}%', 'extra': f'{lm_:,}→{stu_:,}', 'tip': f"<b>{_esc(str(r_[kol_nm_jb]))}</b><br>STU {stu_:,} vs bulan lalu {lm_:,}<br>Selisih <b>{stu_ - lm_:+,}</b> unit<br>Kenaikan <b>{g_:+.1f}%</b>"})
                        else:
                            rws.append({'name': str(r_[kol_nm_jb]), 'val': 0.0, 'a': stu_, 'a_txt': _at_, 'b': 0, 'label': 'n/a', 'extra': f'0→{stu_:,}', 'tip': f"<b>{_esc(str(r_[kol_nm_jb]))}</b><br>STU {stu_:,} · tidak ada pembanding bulan lalu"})
                    tg_rws = []
                    for _, r_ in df_x.iterrows():
                        tg_ = int(r_['TARGET'])
                        if tg_ <= 0: continue
                        pc_ = float(r_['_pct'])
                        tg_rws.append({'name': str(r_[kol_nm_jb]), 'val': pc_, 'a': int(r_['STU']), 'a_txt': f"{int(r_['STU']):,} | {int(r_['NOTA']):,} | {int(r_['TODAY']):,}", 'b': tg_, 'label': f'{pc_:.1f}%', 'tip': f"<b>{_esc(str(r_[kol_nm_jb]))}</b><br>STU <b>{int(r_['STU']):,}</b> / Target {tg_:,}<br>Ideal {int(r_['IDEAL']):,} → <b>{int(r_['STU']) - int(r_['IDEAL']):+,}</b><br>Pencapaian <b>{pc_:.1f}%</b>"})
                    _tot_stu = int(r_tot_jb['STU']); _tot_pct = float(r_tot_jb['_pct'])
                    _tot_lm = (r_tot_jb['STU'] / r_tot_jb['STU LM'] * 100.0) if r_tot_jb['STU LM'] > 0 else 100.0
                    _idl = float(target_persen_harian)
                    _at_tot = f"{_tot_stu:,} | {int(r_tot_jb['NOTA']):,} | {int(r_tot_jb['TODAY']):,}"
                    c_tg = bsg_chart_rank('STU vs Target', '', tg_rws, ideal=_idl, parts=True, ascending=False, split='target', split_total=(_tot_stu, int(r_tot_jb['TARGET'])), split_a_txt=_at_tot, total=f'{_tot_pct:.1f}%', total_color=bsg_stat_color(_tot_pct, _idl, _idl * 0.85))
                    c_lm = bsg_chart_rank('STU vs Bulan Lalu', '', rws, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, ascending=False, split='lm', split_total=(_tot_stu, int(r_tot_jb['STU LM'])), split_a_txt=_at_tot, scale_max=max([r_['val'] for r_ in rws] + [115.0]), total=f'{_tot_lm - 100.0:+.1f}%', total_color=bsg_stat_color(_tot_lm, 100.0, 85.0))
                    _r4 = [c_ for c_ in ([c_tg, c_lm] + _jb_hot_cards(int(r_tot_jb['TARGET']))) if c_]   # kiri → kanan: STU vs Target | STU vs Bulan Lalu | Hot Prospect harian | Status Hot Prospect
                    return _r4
                def _jb_pies():
                    _fk_ = df_faktur_kontribusi if df_faktur_kontribusi is not None else df_faktur_all   # SEMUA dealer: hanya untuk menghitung kontribusi MDS
                    fa_ = _fk_[(_fk_['bulan'] == current_month) & (_fk_['tahun'] == current_year) & (_fk_['hari'] <= tanggal_akhir)]
                    fl_ = _fk_[(_fk_['bulan'] == last_month) & (_fk_['tahun'] == last_month_year) & (_fk_['hari'] <= tanggal_akhir_lm)]   # periode sama bulan lalu
                    fa_, fl_ = _dd_apply(fa_, 'Nama Dealer'), _dd_apply(fl_, 'Nama Dealer')
                    if COL_STATUS not in fa_.columns: return []
                    def _pie(df_x, df_p, ttl, sub, ctr):
                        n_m = int((df_x[COL_STATUS] == 'MDS').sum()); n_o = int(len(df_x)) - n_m
                        p_m = int((df_p[COL_STATUS] == 'MDS').sum()) if (df_p is not None and COL_STATUS in df_p.columns) else 0
                        p_o = (int(len(df_p)) - p_m) if (df_p is not None and COL_STATUS in df_p.columns) else 0
                        return bsg_chart_donut(ttl, sub, [('MDS', n_m, '#2563EB'), ('DEALER', n_o, '#12A150')], ctr, parts=True, prev={'MDS': p_m, 'DEALER': p_o}, prev_note=f'bulan lalu (1 s.d {tanggal_akhir_lm})', share='MDS')
                    pies_ = [_pie(fa_, fl_, 'MDS vs Total Penjualan', 'Kontribusi STU MDS terhadap seluruh penjualan', 'Total STU')]
                    for kt_ in ['JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI']:
                        pies_.append(_pie(fa_[fa_[COL_KOTA] == kt_], (fl_[fl_[COL_KOTA] == kt_] if COL_KOTA in fl_.columns else None), f'MDS — Kota {kt_.title()}', f'Kontribusi MDS terhadap total {kt_.title()}', 'STU'))
                    return [{'group': [c_ for c_ in pies_ if c_], 'cols': 5}]
                def _jb_bottom():   # DASHBOARD DEALER: Kurva Pencapaian STU (target ideal vs realisasi + Forc Nota/7/3) satu baris penuh DI BAWAH 4 kotak (STU vs Target · STU vs LM · Hot Prospect harian · Status Hot Prospect); pie kontribusi MDS hanya utk level dealer / Jember
                    out_ = []
                    c_cv = bsg_chart_curve(f'STU Kumulatif Harian — {_dd_lbl}', '', jb_f_c, bsg_num(r_tot_jb['TARGET']), tanggal_akhir, max_day_in_month, forc=None, df_lm=jb_f_l_full, extra=[('Forc 3', r_tot_jb.get('FORC 3'), '#DC2626', '8 3 2 3')], h=260, parts=True)   # kurva 3 item: STU, Target, Forc 3
                    if c_cv: out_.append(c_cv)
                    return out_
                bsg_panel_table(df_jb, df_jb_full, kol_pj_jb, kol_nm_jb, '_pct', 'Jember_Penjualan_SIP_SENTRAL', jdl_jb, _jb_growth_chart, (df_jb,), layout='stackmd', cap_header=_cap_jb, bottom_fn=_jb_bottom, bottom_cols='minmax(0,1fr)', chart_cols='repeat(4,minmax(0,1fr))', no_table=True, bottom_nocap=True)   # (kurva disembunyikan saat Copy/Download HD) baris 1: STU vs Target | STU vs LM | Hot Prospect harian | Status Hot Prospect · baris 2: Kurva STU (lebar penuh)
                if _dd_lvl == 'dealer':   # pie kontribusi MDS (level Sub Area / semua dealer) dipindah ke bawah panel
                    _pie_g = _jb_pies()
                    if _pie_g: bsg_panel_charts('Kontribusi MDS', _pie_g[0]['group'], 'Jember_Kontribusi_MDS', chart_cols='repeat(5,minmax(0,1fr))')
                if _dd_lvl == 'dealer':   # Penjualan per Koordinator & Counter (lintas dealer pada tabel di atas) — jenis grafik sama dengan penjualan per dealer
                    _jb_sep(f'1B. PENJUALAN PER KOORDINATOR & COUNTER — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})')
                    def _kc_rows(is_cnt):
                        ents_ = set()
                        for d_x in (jb_f_c, jb_f_l):
                            if d_x is not None and not d_x.empty and 'Koor' in d_x.columns: ents_ |= {clean_str(v_) for v_ in d_x['Koor'].dropna().unique()}
                        ents_ |= {clean_str(v_) for v_ in _dd_ent}   # + semua Koordinator / Counter di Sub Area yang punya data Database / SPK / Faktur (termasuk yang belum ada STU bulan ini maupun bulan lalu)
                        ents_ = sorted(e_ for e_ in ents_ if e_ and e_ not in ('NAN', 'NONE', 'LAIN-LAIN') and not is_hidden_koor(e_) and e_.startswith('COUNTER') == is_cnt)
                        def _e(df_x, e_): return df_x[df_x['Koor'] == e_] if (df_x is not None and not df_x.empty and 'Koor' in df_x.columns) else pd.DataFrame()
                        out_ = []
                        for e_ in ents_:
                            r_ = calc_sales_row(e_, kol_nm_jb, master_kpi_stu_target(e_), _e(jb_f_c, e_), _e(jb_f_l, e_), _e(jb_n_c, e_), _e(jb_n_t, e_))
                            if r_['TARGET'] == 0 and r_['STU'] == 0 and r_['STU LM'] == 0: continue
                            out_.append(r_)
                        return out_
                    def _kc_charts(rows_, lbl_):
                        if not rows_: return []
                        idl_ = float(target_persen_harian)
                        tg_r = [{'name': r_[kol_nm_jb], 'val': float(r_['_pct']), 'label': f"{r_['_pct']:.1f}%", 'a': int(r_['STU']), 'a_txt': f"{int(r_['STU']):,} | {int(r_['NOTA']):,} | {int(r_['TODAY']):,}", 'b': int(r_['TARGET']), 'extra': f"{int(r_['STU']):,}/{int(r_['TARGET']):,}", 'tip': f"<b>{_esc(r_[kol_nm_jb])}</b><br>STU <b>{int(r_['STU']):,}</b> / Target {int(r_['TARGET']):,}<br>Ideal {int(r_['IDEAL']):,} → <b>{int(r_['STU']) - int(r_['IDEAL']):+,}</b><br>Pencapaian <b>{r_['_pct']:.1f}%</b>"} for r_ in rows_ if r_['TARGET'] > 0]
                        lm_r = [{'name': r_[kol_nm_jb], 'val': (r_['STU'] / r_['STU LM'] * 100.0) if r_['STU LM'] > 0 else 0.0, 'label': (f"{r_['STU'] / r_['STU LM'] * 100.0 - 100.0:+.1f}%" if r_['STU LM'] > 0 else 'n/a'), 'a': int(r_['STU']), 'a_txt': f"{int(r_['STU']):,} | {int(r_['NOTA']):,} | {int(r_['TODAY']):,}", 'b': int(r_['STU LM']), 'extra': f"{int(r_['STU LM']):,}→{int(r_['STU']):,}", 'tip': f"<b>{_esc(r_[kol_nm_jb])}</b><br>STU {int(r_['STU']):,} vs bulan lalu {int(r_['STU LM']):,}<br>Selisih <b>{int(r_['STU']) - int(r_['STU LM']):+,}</b> unit"} for r_ in rows_]
                        s_t, s_l, t_t = sum(int(r_['STU']) for r_ in rows_), sum(int(r_['STU LM']) for r_ in rows_), sum(int(r_['TARGET']) for r_ in rows_)
                        p_t = (s_t / t_t * 100.0) if t_t > 0 else 0.0; p_l = (s_t / s_l * 100.0) if s_l > 0 else 100.0
                        _at_s = f"{s_t:,} | {sum(int(r_['NOTA']) for r_ in rows_):,} | {sum(int(r_['TODAY']) for r_ in rows_):,}"
                        return [bsg_chart_rank(f'STU {lbl_} vs Target', '', tg_r, ideal=idl_, parts=True, split='target', split_total=(s_t, t_t), split_a_txt=_at_s, total=f'{p_t:.1f}%', total_color=bsg_stat_color(p_t, idl_, idl_ * 0.85)) if tg_r else None,
                                bsg_chart_rank(f'STU {lbl_} vs LM', '', lm_r, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(s_t, s_l), split_a_txt=_at_s, scale_max=max([r_['val'] for r_ in lm_r] + [115.0]), total=f'{p_l - 100.0:+.1f}%', total_color=bsg_stat_color(p_l, 100.0, 85.0))]
                    bsg_panel_charts(f'Penjualan per Koordinator & Counter — {_dd_scope}', _kc_charts(_kc_rows(False), 'Koordinator') + _kc_charts(_kc_rows(True), 'Counter'), 'Jember_Penjualan_Koor_Counter', chart_cols='repeat(4,minmax(0,1fr))')

            with jt_pr:
                # ---- 2. TABEL PROSES KERJA DEALER (tepat di bawah panel pie kontribusi) ----
                jdl_jb_pr = f'2. TABEL PROSES KERJA DEALER — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
                _jb_sep(jdl_jb_pr)
                kol_pr_jb = _NM_COL
                _jb_db = df_database_alldlr.copy() if (df_database_alldlr is not None and not df_database_alldlr.empty and 'Nama_Dealer_Clean' in df_database_alldlr.columns and 'hari' in df_database_alldlr.columns) else pd.DataFrame()
                if not _jb_db.empty: _jb_db = _jb_db[(_jb_db['bulan'] == current_month) & (_jb_db['tahun'] == current_year) & (_jb_db['hari'] <= tanggal_akhir)]
                _jb_db = _dd_apply(_jb_db, 'Nama_Dealer_Clean')   # Dashboard Dealer: ikuti pilihan dropdown
                _jb_sp = df_spk_alldlr.copy() if (df_spk_alldlr is not None and not df_spk_alldlr.empty and 'Nama_Dealer_SPK' in df_spk_alldlr.columns and 'hari' in df_spk_alldlr.columns) else pd.DataFrame()
                if not _jb_sp.empty: _jb_sp = _jb_sp[(_jb_sp['bulan'] == current_month) & (_jb_sp['tahun'] == current_year) & (_jb_sp['hari'] <= tanggal_akhir)]
                _jb_sp = _dd_apply(_jb_sp, 'Nama_Dealer_SPK')
                if not _jb_db.empty: _jb_db['_jbk'] = _dd_key(_jb_db, 'Nama_Dealer_Clean')
                if not _jb_sp.empty: _jb_sp['_jbk'] = _dd_key(_jb_sp, 'Nama_Dealer_SPK')
                def _jb_pr_row(label, db_s, sp_s, stu_n):
                    db_n = len(db_s); sp_n = len(sp_s)
                    hot_n = int((db_s['Data_Type_Clean'] == 'DEAL PROSPECT').sum()) if (db_n and 'Data_Type_Clean' in db_s.columns) else 0
                    acc_n = int((sp_s['Status_SPK_Clean'] == 'DISETUJUI').sum()) if (sp_n and 'Status_SPK_Clean' in sp_s.columns) else 0
                    rej_n = int((sp_s['Status_SPK_Clean'] == 'DITOLAK').sum()) if (sp_n and 'Status_SPK_Clean' in sp_s.columns) else 0
                    open_n = int((sp_s['Status_SPK_Clean'] == 'TERBUKA').sum()) if (sp_n and 'Status_SPK_Clean' in sp_s.columns) else 0
                    mp_n = int(db_s['Salesman_Clean'].dropna().nunique()) if (db_n and 'Salesman_Clean' in db_s.columns) else 0   # MP = orang yang mengisi database
                    spk3_n = open_n + acc_n + rej_n   # SPK = TERBUKA + DISETUJUI + DITOLAK
                    _den = (mp_n * hari_aktif) if mp_n > 0 else 0
                    avg_db_ = (db_n / _den) if _den else 0.0; avg_hot_ = (hot_n / _den) if _den else 0.0; avg_spk_ = (spk3_n / _den) if _den else 0.0
                    dbq_ = (hot_n / db_n * 100.0) if db_n > 0 else 0.0; acc_p_ = (acc_n / (acc_n + rej_n) * 100.0) if (acc_n + rej_n) > 0 else 0.0; stu_p_ = (stu_n / db_n * 100.0) if db_n > 0 else 0.0
                    return {kol_pr_jb: label, 'MP': mp_n, 'AVG DB': f'{avg_db_:.2f}', 'DATABASE': db_n, 'HOT PROSPEK': hot_n, 'AVG HOT': f'{avg_hot_:.2f}', 'SPK': sp_n, 'AVG SPK': f'{avg_spk_:.2f}', 'STU': int(stu_n), 'DB Q': f'{dbq_:.2f}%', 'ACC%': f'{acc_p_:.2f}%', 'STU%': f'{stu_p_:.2f}%', '_stu_pct': stu_p_, '_dbq': dbq_, '_acc': acc_p_, '_open': open_n}
                _jb_names = [str(r_[kol_nm_jb]) for _, r_ in df_jb.iterrows()]
                rows_pr_jb = [_jb_pr_row(r_[kol_nm_jb], (_jb_db[_jb_db['_jbk'] == str(r_[kol_nm_jb]).strip().upper()] if not _jb_db.empty else pd.DataFrame()), (_jb_sp[_jb_sp['_jbk'] == str(r_[kol_nm_jb]).strip().upper()] if not _jb_sp.empty else pd.DataFrame()), r_['STU']) for _, r_ in df_jb.iterrows()]
                _nk_tg = {}   # dealer tanpa koordinator: baris LAIN-LAIN diganti daftar salesman dealer tsb (STU, target) di tabel Proses Kerja
                if _dd_nokoor and _dd_lvl == 'koor':
                    _LL = 'LAIN-LAIN'
                    _ok_f = bool(jb_f_c is not None and not jb_f_c.empty and {'_jb', 'Salesman_Clean'}.issubset(jb_f_c.columns))
                    _ok_d = bool(not _jb_db.empty and 'Salesman_Clean' in _jb_db.columns)
                    _ok_s = bool(not _jb_sp.empty and 'Salesman_Clean' in _jb_sp.columns)
                    _sm_nk = set()
                    if _ok_d: _sm_nk |= {clean_str(v_) for v_ in _jb_db.loc[_jb_db['_jbk'] == _LL, 'Salesman_Clean'].dropna().unique()}
                    if _ok_f: _sm_nk |= {clean_str(v_) for v_ in jb_f_c.loc[jb_f_c['_jb'] == _LL, 'Salesman_Clean'].dropna().unique()}
                    _sm_nk = sorted(x_ for x_ in _sm_nk if x_ and x_ not in ('NAN', 'NONE', 'TOTAL'))
                    if _sm_nk:
                        _rows_nk = []
                        for x_ in _sm_nk:
                            _dbs = _jb_db[(_jb_db['_jbk'] == _LL) & (_jb_db['Salesman_Clean'] == x_)] if _ok_d else pd.DataFrame()
                            _sps = _jb_sp[(_jb_sp['_jbk'] == _LL) & (_jb_sp['Salesman_Clean'] == x_)] if _ok_s else pd.DataFrame()
                            _stn = int(((jb_f_c['_jb'] == _LL) & (jb_f_c['Salesman_Clean'] == x_)).sum()) if _ok_f else 0
                            _rows_nk.append(_jb_pr_row(x_, _dbs, _sps, _stn))
                            _nk_tg[x_.strip().upper()] = (_stn, safe_int(get_auto_sales_target(x_)))
                        _rp_new = []
                        for r_ in rows_pr_jb: _rp_new += (_rows_nk if str(r_[kol_pr_jb]).strip().upper() == _LL else [r_])
                        rows_pr_jb = _rp_new
                _jb_up = {n_.strip().upper() for n_ in _jb_names}
                tot_pr_jb = _jb_pr_row(_dd_tot, (_jb_db[_jb_db['_jbk'].isin(_jb_up)] if not _jb_db.empty else pd.DataFrame()), (_jb_sp[_jb_sp['_jbk'].isin(_jb_up)] if not _jb_sp.empty else pd.DataFrame()), int(df_jb['STU'].sum()))
                df_pr_jb_i = pd.DataFrame(rows_pr_jb)
                df_pr_jb_f = pd.concat([df_pr_jb_i, pd.DataFrame([tot_pr_jb])], ignore_index=True)
                def _jb_review_card():
                    """Matriks ulasan per Salesman (atau Koordinator / Counter): NAMA - ACHIEVEMENT IDEAL - STU RATIO - DB RATIO - DB VOLUME - TREATMENT (+ baris TOTAL).
                    ACHIEVEMENT IDEAL = STU vs target ideal hari ini (target x ideal%): hijau >= 85% | oranye 60-85% | merah < 60%. Achievement TINGGI = >= 85%.
                    STU RATIO: 0-4 rendah (merah) | 4-8 sedang (oranye) | 8+ tinggi (hijau). DB RATIO (DB Quality = HOT / DB): 0-10 merah | 11-20 oranye | 21+ hijau.
                    AVG DB DAILY = rata-rata DB per orang per hari aktif vs DB ideal (Salesman 3 DB/hari, Counter 5 DB/hari). DB TINGGI = >= 100% ideal.
                    TREATMENT mengikuti matriks Achievement x DB Volume (Condition -> Treatment)."""
                    ent_ = 'Salesman' if _dd_lvl == 'sales' else ('Salesman / Counter' if _nk_tg else 'Koordinator / Counter')
                    nm_hdr_ = 'NAMA SALESMAN' if _dd_lvl == 'sales' else ('NAMA SALESMAN / COUNTER' if _nk_tg else 'NAMA KOOR / COUNTER')
                    tg_map_ = {str(r_[kol_nm_jb]).strip().upper(): (safe_int(r_['STU']), safe_int(r_['TARGET'])) for _, r_ in df_jb.iterrows()}
                    tg_map_.update(_nk_tg)
                    idl_ = float(target_persen_harian) if target_persen_harian else 100.0
                    GRN_, ORG_, RED_, GRY_ = '#12A150', '#F97316', '#DC2626', '#94A3B8'
                    IDEAL_DB_SM, IDEAL_DB_CTR = 3, 5   # DB ideal per hari: Salesman 3 | Counter 5
                    lv_stu = lambda v_: 0 if v_ < 4.0 else (1 if v_ < 8.0 else 2)          # 0 rendah | 1 sedang | 2 tinggi
                    lv_dbq = lambda v_: 0 if round(v_) <= 10 else (1 if round(v_) <= 20 else 2)
                    lv_vol = lambda r_: 0 if r_ < 0.70 else (1 if r_ < 1.0 else 2)         # DB Volume vs ideal: merah < 70% | oranye 70-99% | hijau >= 100%
                    col_lv = lambda l_: (RED_, ORG_, GRN_)[l_]
                    # Matriks TREATMENT: (achievement tinggi?, DB tinggi?) -> (treatment, warna kotak, warna teks, kondisi)
                    TRT_ = {(True, False): ('MAINTENANCE + MOTIVATION', '#FFFF00', '#1F2937', 'Achievement tinggi, DB rendah (kualitas DB tinggi, STU ratio tinggi)'),
                            (True, True): ('MAINTENANCE + CLOSING SKILL UPGRADING', '#00B050', '#FFFFFF', 'Achievement tinggi, DB tinggi (kualitas DB tinggi, STU ratio rendah)'),
                            (False, False): ('PUSH DATABASE OR MOVE TO AGENT + REPLACE', '#FF0000', '#FFFFFF', 'Achievement rendah, DB rendah (kualitas DB rendah, STU ratio tinggi)'),
                            (False, True): ('MOTIVATION + COMMUNICATION SKILL', '#7030A0', '#FFFFFF', 'Achievement rendah, DB tinggi (kualitas DB rendah, STU ratio rendah)')}
                    def lv_res(stu_n_, tg_n_):   # Result STU vs target IDEAL hari ini (target x ideal%): hijau >= 85% | oranye 60-85% | merah < 60%; -1 = target kosong
                        if tg_n_ <= 0: return -1, 0.0
                        iu_ = tg_n_ * idl_ / 100.0; r_ = (stu_n_ / iu_) if iu_ > 0 else 9.9
                        return (2 if r_ >= 0.85 else (1 if r_ >= 0.60 else 0)), r_
                    dot_ = lambda c_, v_: f'<span class="rv-d" style="background:{c_}"></span><span class="rv-val">{v_}</span>'
                    _fmt_idl = lambda x_: ('%.1f' % x_).rstrip('0').rstrip('.')   # angka ideal 1 desimal (tanpa .0)
                    def _db_ideal(nm_, mp_n_):
                        """(DB ideal per hari, jumlah orang): Salesman 3/hari, Counter 5/hari; baris Koordinator = 3 x jumlah MP, baris Counter = 5."""
                        u_ = str(nm_).strip().upper()
                        if _dd_lvl == 'sales' or u_ in _nk_tg:
                            return (IDEAL_DB_CTR if is_counter_row_name(clean_str(nm_), _jb_db, _jb_sp) else IDEAL_DB_SM), 1
                        if u_.startswith('COUNTER'): return IDEAL_DB_CTR, 1
                        return IDEAL_DB_SM, max(1, int(mp_n_))
                    def _eval(dbq_, stup_, db_n_, stu_n_, tg_n_, avg_db_, per_day_):
                        lr_, rr_ = lv_res(stu_n_, tg_n_); c_r = GRY_ if lr_ < 0 else col_lv(lr_)
                        v_r = f'{int(stu_n_):,} | {int(math.ceil(tg_n_ * idl_ / 100.0 - 1e-9)):,}' if tg_n_ > 0 else f'{int(stu_n_):,} | 0'   # (tanpa target/jabatan: tampil STU | 0, treatment CEK TARGET) STU IDEAL = STU hari ini | STU ideal (target x ideal% hari ini, dibulatkan ke atas)
                        vr_ = (avg_db_ / per_day_) if per_day_ > 0 else 0.0; lvv_ = lv_vol(vr_)
                        c_v = col_lv(lvv_); v_v = f'{avg_db_:.2f}'   # tampil angka saja; warna mengikuti % terhadap ideal (3 salesman / 5 counter)
                        if db_n_ > 0: c_s, c_d, v_s, v_d = col_lv(lv_stu(stup_)), col_lv(lv_dbq(dbq_)), f'{stup_:.1f}%', f'{dbq_:.1f}%'
                        else: c_s, c_d, v_s, v_d = GRY_, GRY_, '-', '-'
                        if lr_ < 0: txt_, bg_, fg_, cond_ = 'CEK TARGET', ORG_, '#FFFFFF', 'Target STU belum diisi, achievement belum bisa dinilai'
                        else: txt_, bg_, fg_, cond_ = TRT_[(lr_ == 2, lvv_ == 2)]
                        return c_s, c_d, v_s, v_d, c_r, v_r, c_v, v_v, txt_, bg_, fg_, cond_
                    def _row(nm_, dbq_, stup_, db_n_, stu_n_, tg_n_, units_, per_day_, total=False):
                        c_s, c_d, v_s, v_d, c_r, v_r, c_v, v_v, txt_, bg_, fg_, cond_ = _eval(dbq_, stup_, db_n_, stu_n_, tg_n_, (db_n_ / (units_ * hari_aktif)) if units_ > 0 else 0.0, per_day_)
                        _av_ = (db_n_ / (units_ * hari_aktif)) if units_ > 0 else 0.0
                        jn_ = '' if total else get_join_date_txt(nm_)
                        tip_ = (f'<b>{_esc(nm_)}</b><br>STU hari ini | STU ideal {v_r}' + (f' (ideal tepatnya {tg_n_ * idl_ / 100.0:.1f}, target sebulan {int(tg_n_):,})' if tg_n_ > 0 else ' (target belum diisi)')
                                + f'<br>STU Ratio {v_s} · DB Ratio {v_d}<br>AVG DB Daily {v_v} (DB {int(db_n_):,} ÷ {int(units_):,} orang ÷ {hari_aktif} hari aktif) · ideal {_fmt_idl(per_day_)} DB/hari = {(_av_ / per_day_ * 100.0) if per_day_ > 0 else 0.0:.0f}%'
                                + ('' if total else f'<br>Start {jn_}<br><b style="color:{bg_ if bg_ != "#FFFF00" else "#B45309"}">{_esc(txt_)}</b> — {_esc(cond_)}'))
                        return (f'<div class="rv-g rv-i{" rv-tot" if total else ""}" data-tip="{_esc(tip_)}"><div class="rv-n{" rv-nt" if total else ""}">{_esc(nm_)}</div>'
                                f'<div class="rv-c">{dot_(c_r, v_r)}</div><div class="rv-c">{dot_(c_s, v_s)}</div><div class="rv-c">{dot_(c_d, v_d)}</div><div class="rv-c">{dot_(c_v, v_v)}</div>'
                                f'<div class="rv-x">' + ('' if total else f'<span class="rv-t" style="background:{bg_};color:{fg_}">{_esc(txt_)}</span>') + '</div>'
                                + ('<div class="rv-c"></div>' if total else f'<div class="rv-c"><span class="rv-val">{_esc(jn_)}</span></div>') + '</div>')
                    its_ = []; sum_db_, sum_idl_db_, sum_un_ = 0, 0.0, 0
                    for r_ in rows_pr_jb:
                        if is_hidden_koor(str(r_[kol_pr_jb])): continue   # Shop Manager tidak ditampilkan di tabel Ulasan
                        if int(r_['DATABASE']) <= 0: continue   # hanya nama yang mengisi database yang ditampilkan di listing Ulasan
                        stu_n_, tg_n_ = tg_map_.get(str(r_[kol_pr_jb]).strip().upper(), (0, 0))
                        pd_, un_ = _db_ideal(r_[kol_pr_jb], r_['MP'])
                        sum_db_ += int(r_['DATABASE']); sum_idl_db_ += pd_ * un_; sum_un_ += un_
                        its_.append((r_['_stu_pct'], _row(str(r_[kol_pr_jb]), r_['_dbq'], r_['_stu_pct'], r_['DATABASE'], stu_n_, tg_n_, un_, pd_)))
                    its_.sort(key=lambda t_: -t_[0])
                    tot_row_ = _row(_dd_tot, tot_pr_jb['_dbq'], tot_pr_jb['_stu_pct'], sum_db_, int(df_jb['STU'].sum()), int(_tg_tot_jb), sum_un_, (sum_idl_db_ / sum_un_) if sum_un_ > 0 else float(IDEAL_DB_SM), total=True)   # TOTAL: AVG DB Daily = rata-rata per orang dari baris yang tampil, ideal = rata-rata tertimbang
                    css_ = _RANK_CSS + ('.rv-g{display:grid;grid-template-columns:19% 10% 8% 9% 9% 1fr 9%;align-items:center;gap:8px}.rv-i{height:34px;border-bottom:1px dashed #D5DDF5;padding:0 4px}'
                                        '.rv-h{height:30px;border-bottom:2px solid #C7D3F7;margin-bottom:2px;font-size:11.5px;font-weight:900;color:#0B2A5B;letter-spacing:.4px;padding:0 4px;line-height:1.1}'
                                        '.rv-n{background:#2563EB;color:#fff;font-size:11.5px;font-weight:800;border-radius:7px;padding:4px 8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}'
                                        '.rv-nt{background:#1E1B8F}.rv-tot{height:40px;border-top:2px solid #C7D3F7;border-bottom:none;background:#F3F6FF;border-radius:0 0 8px 8px;margin-top:4px}'
                                        '.rv-c{display:flex;align-items:center;white-space:nowrap}.rv-d{flex:none;width:14px;height:14px;border-radius:50%;margin-right:7px;box-shadow:0 0 0 2px rgba(0,0,0,.06)}.rv-val{font-size:13px;font-weight:800;color:#1E3A8A}'
                                        '.rv-x{min-width:0}.rv-t{display:inline-block;max-width:100%;box-sizing:border-box;font-size:10px;font-weight:800;border-radius:7px;padding:5px 7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;vertical-align:middle;box-shadow:0 0 0 1px rgba(0,0,0,.08)}'
                                        '.rv-hd{display:flex;align-items:center;justify-content:space-between;gap:10px}.rv-act{display:flex;align-items:center;gap:8px}.rv-act .btn{padding:4px 10px;font-size:12px}.rv-st{font-size:12px;font-weight:600}'
                                        '.rv-l{font-size:11.5px;color:#64748B;margin:3px 0 8px;line-height:1.4}.rv-l .rv-d{width:9px;height:9px;margin:0 4px 0 8px;vertical-align:baseline;box-shadow:none}')
                    leg_ = (f'<div class="rv-l"><b>STU Ideal</b> (STU hari ini | ideal dibulatkan ke atas · warna: STU vs target × ideal%)<span class="rv-d" style="background:{RED_}"></span>&lt;60% <span class="rv-d" style="background:{ORG_}"></span>60-85% <span class="rv-d" style="background:{GRN_}"></span>85%+ &nbsp;·&nbsp; '
                            f'<b>STU Ratio</b><span class="rv-d" style="background:{RED_}"></span>0-4 <span class="rv-d" style="background:{ORG_}"></span>4-8 <span class="rv-d" style="background:{GRN_}"></span>8+ &nbsp;·&nbsp; '
                            f'<b>DB Quality</b><span class="rv-d" style="background:{RED_}"></span>0-10 <span class="rv-d" style="background:{ORG_}"></span>11-20 <span class="rv-d" style="background:{GRN_}"></span>21+ &nbsp;·&nbsp; '
                            f'<b>AVG DB Daily</b> (ideal Salesman 3/hari · Counter 5/hari)<span class="rv-d" style="background:{RED_}"></span>&lt;70% <span class="rv-d" style="background:{ORG_}"></span>70-99% <span class="rv-d" style="background:{GRN_}"></span>100%+</div>')
                    hdr_ = f'<div class="rv-g rv-h"><div>{nm_hdr_}</div><div>STU IDEAL</div><div>STU RATIO</div><div>DB QUALITY</div><div>AVG DB DAILY</div><div>TREATMENT</div><div>START</div></div>'
                    btn_ = '<div class="nocap rv-act"><button class="btn" onclick="pnCapCard(\'copy\',this)">📸 Copy (HD)</button><button class="btn" onclick="pnCapCard(\'jpg\',this)">📥 JPG</button><span class="rv-st"></span></div>'   # tombol milik tabel Ulasan sendiri (tidak ikut tertangkap Copy panel)
                    inner_ = f'<div class="card"><div class="rv-hd"><div class="ttl-r"><div class="ttl">Ulasan per {ent_}</div></div>{btn_}</div>{leg_}{hdr_}' + ''.join(h_ for _, h_ in its_) + tot_row_ + '</div>'
                    return (inner_, css_, 146 + 36 * len(its_) + 44) if its_ else None
                def _jb_kota_bottom():
                    """3 grafik batang MDS per 4 kota: DB Quality, Approval Ratio (ACC%), STU Ratio (STU%)."""
                    if _dd_lvl != 'dealer':   # Dashboard Dealer: DB Q, Approval Ratio, Open SPK & STU Ratio per Koordinator / Counter (atau Salesman) dari dealer terpilih
                        return [_jb_review_card()]   # Database Quality & STU Ratio sudah menyatu di matriks Ulasan (kolom STU RATIO / DB QUALITY + baris TOTAL)
                    kota_rows = []
                    for kt_ in ['JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI']:
                        nms_ = [n_ for n_ in _jb_names if mapping_dealer_kota.get(_nrm_dlr(n_)) == kt_ and (mapping_dealer_status.get(_nrm_dlr(n_)) or 'MDS') == 'MDS']
                        if not nms_: continue
                        up_ = {n_.strip().upper() for n_ in nms_}
                        r_k = _jb_pr_row(f'MDS {kt_.title()}', (_jb_db[_jb_db['_jbk'].isin(up_)] if not _jb_db.empty else pd.DataFrame()), (_jb_sp[_jb_sp['_jbk'].isin(up_)] if not _jb_sp.empty else pd.DataFrame()), int(df_jb[df_jb[kol_nm_jb].isin(nms_)]['STU'].sum()))
                        r_k['_n'] = len(nms_); kota_rows.append(r_k)
                    if not kota_rows: return []
                    _all_n = [n_ for n_ in _jb_names if mapping_dealer_kota.get(_nrm_dlr(n_)) in ('JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI') and (mapping_dealer_status.get(_nrm_dlr(n_)) or 'MDS') == 'MDS']
                    _all_up = {n_.strip().upper() for n_ in _all_n}
                    r_all = _jb_pr_row('MDS', (_jb_db[_jb_db['_jbk'].isin(_all_up)] if not _jb_db.empty else pd.DataFrame()), (_jb_sp[_jb_sp['_jbk'].isin(_all_up)] if not _jb_sp.empty else pd.DataFrame()), int(df_jb[df_jb[kol_nm_jb].isin(_all_n)]['STU'].sum()))
                    _tc = lambda v_, i_: bsg_stat_color(v_, i_, i_ * 0.85)
                    def _rk(key, lab_fn):
                        return [{'name': r_[_NM_COL], 'val': r_[key], 'label': f"{r_[key]:.1f}%", 'tip': lab_fn(r_)} for r_ in kota_rows]
                    return [bsg_chart_rank('Database Quality (DB Q) — MDS 4 Kota', 'HOT ÷ DB · garis merah = ideal 30%', _rk('_dbq', lambda r_: f"<b>{_esc(r_[_NM_COL])}</b> ({r_['_n']} dealer)<br>DB Q <b>{r_['_dbq']:.2f}%</b><br>HOT {r_['HOT PROSPEK']:,} / DB {r_['DATABASE']:,}"), ideal=30.0, parts=True, total=f"{r_all['_dbq']:.1f}%", total_color=_tc(r_all['_dbq'], 30.0)),
                            bsg_chart_rank('Approval Ratio (ACC%) — MDS 4 Kota', 'Disetujui ÷ (disetujui + ditolak) · garis merah = ideal 50%', _rk('_acc', lambda r_: f"<b>{_esc(r_[_NM_COL])}</b> ({r_['_n']} dealer)<br>ACC% <b>{r_['_acc']:.2f}%</b><br>SPK {r_['SPK']:,}"), ideal=50.0, parts=True, total=f"{r_all['_acc']:.1f}%", total_color=_tc(r_all['_acc'], 50.0)),
                            bsg_chart_rank('Open SPK — MDS 4 Kota', 'Jumlah SPK berstatus terbuka (belum disetujui / ditolak)', [{'name': r_[_NM_COL], 'val': float(r_['_open']), 'label': f"{int(r_['_open']):,}", 'tip': f"<b>{_esc(r_[_NM_COL])}</b> ({r_['_n']} dealer)<br>SPK terbuka <b>{int(r_['_open']):,}</b><br>dari total SPK {r_['SPK']:,}"} for r_ in kota_rows], unit='', fixed_color='#F97316', parts=True, total=f"{int(sum(r_['_open'] for r_ in kota_rows)):,}", total_color='#F97316'),
                            bsg_chart_rank('STU Ratio (STU%) — MDS 4 Kota', 'STU ÷ DB · garis merah = ideal 10%', _rk('_stu_pct', lambda r_: f"<b>{_esc(r_[_NM_COL])}</b> ({r_['_n']} dealer)<br>STU% <b>{r_['_stu_pct']:.2f}%</b><br>STU {r_['STU']:,} / DB {r_['DATABASE']:,}"), ideal=10.0, parts=True, total=f"{r_all['_stu_pct']:.1f}%", total_color=_tc(r_all['_stu_pct'], 10.0))]
                def _jb_proc_charts():
                    """Pengganti tabel: 5 grafik per dealer (AVG DB, AVG HOT, AVG SPK, ACC%, STU%) + angka total Jember di judul."""
                    num = lambda v_: float(str(v_).replace('%', '') or 0)
                    def _mk(title, sub, key, fmt, tip_fn, ideal=None, color=None, warn=None):
                        rws = [{'name': str(r_[kol_pr_jb]), 'val': num(r_[key]), 'label': fmt.format(num(r_[key])), 'tip': tip_fn(r_, num(r_[key]))} for _, r_ in df_pr_jb_i.iterrows()]
                        tv_ = num(tot_pr_jb[key])
                        tc_ = color if color else bsg_stat_color(tv_, ideal, ideal * 0.85)
                        c_ = bsg_chart_rank(title, sub, rws, ideal=ideal, unit='%' if ideal else '', fixed_color=color, parts=True, total=fmt.format(tv_), total_color=tc_)
                        return (c_[0], c_[1], 62 + 17 * len(rws) + (22 if ideal else 0)) if c_ else None
                    _t = lambda lab, extra: (lambda r_, v_: f"<b>{_esc(str(r_[kol_pr_jb]))}</b><br>{lab} <b>{v_:.2f}</b>{extra(r_)}")
                    _c5 = [_mk('AVG DB', 'DB ÷ MP ÷ hari aktif', 'AVG DB', '{:.2f}', _t('AVG DB', lambda r_: f"<br>DB {int(r_['DATABASE']):,} · {int(r_['MP'])} MP"), color='#2563EB'),
                            _mk('AVG HOT', 'HOT ÷ MP ÷ hari aktif', 'AVG HOT', '{:.2f}', _t('AVG HOT', lambda r_: f"<br>HOT {int(r_['HOT PROSPEK']):,} · {int(r_['MP'])} MP"), color='#F97316'),
                            _mk('AVG SPK', 'SPK ÷ MP ÷ hari aktif', 'AVG SPK', '{:.2f}', _t('AVG SPK', lambda r_: f"<br>SPK {int(r_['SPK']):,} · {int(r_['MP'])} MP"), color='#12A150'),
                            _mk('ACC%', 'Disetujui ÷ (disetujui + ditolak)', '_acc', '{:.1f}%', lambda r_, v_: f"<b>{_esc(str(r_[kol_pr_jb]))}</b><br>ACC% <b>{v_:.2f}%</b><br>SPK {int(r_['SPK']):,} · Terbuka {int(r_['_open']):,}", ideal=50.0),
                            _mk('STU%', 'STU ÷ DB', '_stu_pct', '{:.1f}%', lambda r_, v_: f"<b>{_esc(str(r_[kol_pr_jb]))}</b><br>STU% <b>{v_:.2f}%</b><br>STU {int(r_['STU']):,} / DB {int(r_['DATABASE']):,}", ideal=10.0)]
                    if _dd_lvl != 'dealer':   # Dashboard Dealer: AVG DB - AVG HOT - AVG SPK - Approval Ratio - OPEN SPK (STU% pindah ke baris bawah sebagai STU Ratio)
                        _acc_c = _mk('Approval Ratio', 'Disetujui ÷ (disetujui + ditolak)', '_acc', '{:.1f}%', lambda r_, v_: f"<b>{_esc(str(r_[kol_pr_jb]))}</b><br>ACC% <b>{v_:.2f}%</b><br>SPK {int(r_['SPK']):,} · Terbuka {int(r_['_open']):,}", ideal=50.0)
                        _rw_o = [{'name': str(r_[kol_pr_jb]), 'val': float(r_['_open']), 'label': f"{int(r_['_open']):,}", 'tip': f"<b>{_esc(str(r_[kol_pr_jb]))}</b><br>SPK terbuka <b>{int(r_['_open']):,}</b><br>dari total SPK {int(r_['SPK']):,}"} for _, r_ in df_pr_jb_i.iterrows()]
                        _op_c = bsg_chart_rank('Open SPK', 'SPK berstatus terbuka', _rw_o, unit='', fixed_color='#F97316', parts=True, total=f"{int(tot_pr_jb['_open']):,}", total_color='#F97316')
                        _op_c = (_op_c[0], _op_c[1], 62 + 17 * len(_rw_o)) if _op_c else None
                        return [_c5[0], _c5[1], _c5[2], _acc_c, _op_c]
                    return _c5
                def _jb_daily3():   # 3 grafik harian (1 baris): Kualitas Database, Approval Ratio, STU Ratio — digabung ke panel yang sama dgn kotak informasi (1 tombol Copy/Download)
                    try:
                        def _by_day(df_, mask=None):
                            if df_ is None or not hasattr(df_, 'empty') or df_.empty or 'hari' not in df_.columns: return {}
                            x_ = df_ if mask is None else df_[mask]
                            return {int(k_): int(v_) for k_, v_ in x_['hari'].dropna().astype(int).value_counts().items()}
                        _d_db = _by_day(_jb_db)
                        _d_hot = _by_day(_jb_db, _jb_db['Data_Type_Clean'] == 'DEAL PROSPECT') if (not _jb_db.empty and 'Data_Type_Clean' in _jb_db.columns) else {}
                        _has_st = (not _jb_sp.empty and 'Status_SPK_Clean' in _jb_sp.columns)
                        _d_acc = _by_day(_jb_sp, _jb_sp['Status_SPK_Clean'] == 'DISETUJUI') if _has_st else {}
                        _d_rej = _by_day(_jb_sp, _jb_sp['Status_SPK_Clean'] == 'DITOLAK') if _has_st else {}
                        _d_dec = {k_: _d_acc.get(k_, 0) + _d_rej.get(k_, 0) for k_ in set(_d_acc) | set(_d_rej)}
                        _d_stu = _by_day(jb_f_c)
                        return [bsg_chart_daily_ratio('Kualitas Database Harian', 'DB Q', _d_hot, _d_db, 30.0, tanggal_akhir, max_day_in_month, 'dbq'),
                                bsg_chart_daily_ratio('Approval Ratio Harian', 'ACC%', _d_acc, _d_dec, 50.0, tanggal_akhir, max_day_in_month, 'acc'),
                                bsg_chart_daily_ratio('STU Ratio Harian', 'STU%', _d_stu, _d_db, 10.0, tanggal_akhir, max_day_in_month, 'stu')]
                    except Exception as _e_h3:
                        st.caption(f'⚠️ Grafik harian proses tidak dapat ditampilkan ({type(_e_h3).__name__}: {str(_e_h3)[:80]}).')
                        return []
                def _jb_pr_bottom():
                    g1 = [c_ for c_ in (_jb_kota_bottom() or []) if c_]; g2 = [c_ for c_ in _jb_daily3() if c_]
                    return [{'group': g, 'cols': len(g)} for g in (g1, g2) if g]   # baris 1: grafik per koordinator/counter (atau 4 kota) · baris 2: 3 grafik harian
                bsg_panel_table(df_pr_jb_i, df_pr_jb_f, [kol_pr_jb, 'MP', 'AVG DB', 'DATABASE', 'HOT PROSPEK', 'AVG HOT', 'SPK', 'AVG SPK', 'STU', 'DB Q', 'ACC%', 'STU%'], kol_pr_jb, '_stu_pct', 'Jember_Proses_Kerja_Dealer', jdl_jb_pr, _jb_proc_charts, (), layout='stackm', bottom_fn=_jb_pr_bottom, bottom_cols='minmax(0,1fr)', chart_cols='repeat(5,minmax(0,1fr))', no_table=True)

                # ---- Pilih Salesman + tabel DAILY DATABASE salesman (per aktifitas / Prospect Type) ----
                st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)
                def _render_hot_prospect(_mp_sales):   # _mp_sales None = semua salesman (dengan kolom SALESMAN, urut nama salesman)
                    import hashlib
                    _hot_all = _jb_db[(_jb_db['_jbk'].isin(_jb_up)) & (_jb_db['Data_Type_Clean'] == 'DEAL PROSPECT')] if (not _jb_db.empty and {'_jbk', 'Data_Type_Clean', 'Salesman_Clean'}.issubset(_jb_db.columns)) else pd.DataFrame()   # seluruh Hot Prospect koordinator / counter terpilih
                    _cn_c = next((c_ for c_ in _hot_all.columns if alnum_str(c_) == 'CUSTOMERNAME'), None) if not _hot_all.empty else None
                    _im_c = (next((c_ for c_ in _hot_all.columns if alnum_str(c_) == 'INTERESTMOTOR'), (_hot_all.columns[11] if _hot_all.shape[1] > 11 else None))) if not _hot_all.empty else None
                    _subc = [c_ for c_ in _hot_all.columns if alnum_str(c_).startswith('SUBPROSPECT')] or ([_hot_all.columns[7]] if _hot_all.shape[1] > 7 else [])
                    def _hot_recs(df_h):
                        out_ = []; seen_ = set()   # baris kembar (data sama persis) dilewati: tidak dobel di tabel/pie dan kunci widget tidak bentrok
                        for _, r_ in df_h.sort_values(['Salesman_Clean', 'hari']).iterrows():
                            tp_ = r_['Tanggal_Parsed'] if 'Tanggal_Parsed' in df_h.columns else None
                            tg_ = tp_.strftime('%d/%m/%Y') if (tp_ is not None and not pd.isna(tp_)) else f"{int(r_['hari']):02d}/{current_month:02d}/{current_year}"
                            nm_ = (clean_str(r_[_cn_c]) if _cn_c else '') or '-'; mn_ = (clean_str(r_[_im_c]) if _im_c else '') or '-'
                            k_ = '|'.join([str(_dd_dealer), clean_str(r_['Salesman_Clean']), nm_, tg_, mn_])
                            if k_ in seen_: continue
                            seen_.add(k_)
                            sb_ = re.sub(r'\s+', ' ', clean_str(r_[_subc[0]])).strip() if (_subc and _subc[0] in df_h.columns) else ''
                            out_.append({'sm': clean_str(r_['Salesman_Clean']) or '-', 'inv': ((clean_str(r_['STU']) == 'STU') if 'STU' in df_h.columns else False), 'key': k_, 'wid': 'hot_res_' + hashlib.md5((str(_mp_sales) + '#' + k_).encode('utf-8')).hexdigest()[:14], 'nm': nm_, 'sub': sb_ or '(KOSONG)', 'tg': tg_, 'mn': mn_})
                        return out_
                    _store = load_json(HOT_HASIL_FILE)
                    _st_of = lambda k_: _store.get(k_) if _store.get(k_) in HOT_HASIL_OPTS else 'FU'
                    _st_r = lambda r_: 'STU' if r_.get('inv') else _st_of(r_['key'])   # sudah muncul di file Faktur (KTP cocok) = STU, tidak lagi berstatus FU
                    _sm_on = _mp_sales is None   # semua salesman → tambah kolom SALESMAN
                    _hot = _hot_all[_hot_all['Salesman_Clean'] == _mp_sales] if (not _hot_all.empty and _mp_sales) else _hot_all
                    _jb_sep(f'HOT PROSPECT — {_mp_sales or _dd_koor or _dd_dealer}')
                    _hl, _hr = st.columns([3.3, 1.2])   # kiri: tabel hot prospect (compact) · kanan: diagram pie hasil
                    with _hl:
                        if _hot.empty: st.info('Belum ada konsumen berstatus Hot Prospect pada periode ini.')
                        else:
                            _recs = _hot_recs(_hot)
                            _fu = [r_ for r_ in _recs if _st_r(r_) == 'FU']
                            with st.container(border=True):
                                st.markdown('<style>[data-testid="stForm"]{background:#FFFFFF !important;border:1px solid #9DB2E8 !important;border-radius:8px !important;padding:6px !important}'
                                            '[data-testid="stForm"] [data-testid="stHorizontalBlock"],[data-testid="stForm"] [data-testid="stVerticalBlock"]{gap:0 !important}'
                                            '[data-testid="stForm"] [data-testid="stSelectbox"]{margin:0 !important;padding:0 !important}'
                                            '[data-testid="stForm"] div[data-baseweb="select"]>div{background:#FFFFFF !important;border:1px solid #9DB2E8 !important;border-radius:0 !important;min-height:24px !important;height:26px !important;font-size:11.5px !important;padding:0 !important}'
                                            '[data-testid="stForm"] div[data-baseweb="select"] *{color:#111827 !important}[data-testid="stForm"] div[data-baseweb="select"] svg{width:14px !important;height:14px !important}'
                                            '[data-testid="stForm"] button{padding:2px 10px !important;min-height:28px !important;font-size:12px !important}</style>', unsafe_allow_html=True)
                                _TB = 'width:100%;border-collapse:collapse;table-layout:fixed;margin:0;border:1px solid #9DB2E8'
                                _TD = 'border:1px solid #9DB2E8 !important;padding:3px 6px;color:#111827;font-size:12px;line-height:1.2;word-break:break-word;vertical-align:middle;text-align:left;background:#FFFFFF'
                                _TH = 'border:1px solid #9DB2E8 !important;padding:3px 6px;color:#0B1F4B;font-size:11.5px;font-weight:800;text-align:left;background:#E8EEFF'
                                _wd = [8.0, 2.0]
                                def _cols():
                                    try: return st.columns(_wd, vertical_alignment='center')
                                    except TypeError: return st.columns(_wd)   # Streamlit versi lama tanpa vertical_alignment
                                _cg = ('<colgroup><col style="width:4%"><col style="width:15%"><col style="width:20%"><col style="width:23%"><col style="width:13%"><col style="width:25%"></colgroup>' if _sm_on else '<colgroup><col style="width:5%"><col style="width:23%"><col style="width:30%"><col style="width:15%"><col style="width:27%"></colgroup>')
                                if not _fu: st.success('✅ Semua Hot Prospect salesman ini sudah ada hasil akhirnya (STU / Reject by Leasing / Batal). Tidak ada yang berstatus FU.')
                                else:
                                    with st.form(f'frm_hot_{_dd_dealer}_{_mp_sales}'.replace(' ', '_')):
                                        _h1, _h2 = _cols()
                                        _h1.markdown(f'<table style="{_TB}">{_cg}<tr>' + ''.join(f'<th style="{_TH}">{t_}</th>' for t_ in (['NO', 'SALESMAN', 'NAMA KONSUMEN', 'SUB PROSPECT TYPE', 'TANGGAL DB', 'MINAT MOTOR'] if _sm_on else ['NO', 'NAMA KONSUMEN', 'SUB PROSPECT TYPE', 'TANGGAL DB', 'MINAT MOTOR'])) + '</tr></table>', unsafe_allow_html=True)
                                        _h2.markdown(f'<table style="{_TB}"><tr><th style="{_TH}">HASIL</th></tr></table>', unsafe_allow_html=True)
                                        for i_, r_ in enumerate(_fu, 1):
                                            _c1, _c2 = _cols()
                                            _c1.markdown(f'<table style="{_TB}">{_cg}<tr>' + ''.join(f'<td style="{_TD}">{_esc(v_)}</td>' for v_ in ([str(i_), r_['sm'], r_['nm'], r_['sub'], r_['tg'], r_['mn']] if _sm_on else [str(i_), r_['nm'], r_['sub'], r_['tg'], r_['mn']])) + '</tr></table>', unsafe_allow_html=True)
                                            _c2.selectbox('Hasil', HOT_HASIL_OPTS, index=0, key=r_['wid'], label_visibility='collapsed')
                                        _saved = st.form_submit_button('💾 Simpan')
                                    if _saved:
                                        for r_ in _fu: _store[r_['key']] = st.session_state.get(r_['wid'], 'FU')
                                        save_json(_store, HOT_HASIL_FILE); st.rerun()   # setelah disimpan, yang tampil hanya yang masih FU
                                    st.caption(f'{len(_fu):,} Hot Prospect masih **FU**. Pilih hasil lalu **Simpan** — STU / Reject by Leasing / Batal hilang dari daftar dan tercatat pada diagram di kanan.')
                            _done = [r_ for r_ in _recs if (not r_['inv']) and _st_of(r_['key']) != 'FU']
                            if _done:
                                with st.expander(f'Sudah ada hasil akhir ({len(_done)}) — STU / Reject by Leasing / Batal'):
                                    st.dataframe(pd.DataFrame([{'SALESMAN': r_['sm'], 'NAMA KONSUMEN': r_['nm'], 'MINAT MOTOR': r_['mn'], 'TANGGAL DB': r_['tg'], 'HASIL': _st_of(r_['key'])} for r_ in _done]), hide_index=True, use_container_width=True)
                                    _lbl = {f"{r_['nm']} — {r_['mn']} ({r_['tg']})": r_['key'] for r_ in _done}
                                    _back = st.multiselect('Kembalikan ke FU:', list(_lbl.keys()), key=f'hot_back_{_dd_dealer}_{_mp_sales}')
                                    if st.button('↩️ Kembalikan ke FU', key=f'hot_back_btn_{_dd_dealer}_{_mp_sales}') and _back:
                                        for l_ in _back: _store[_lbl[l_]] = 'FU'
                                        save_json(_store, HOT_HASIL_FILE); st.rerun()
                    with _hr:
                        # ---- Diagram pie: total Hot KOORDINATOR / COUNTER (seluruh salesmannya) vs STU / FU / Reject by Leasing / Batal ----
                        _recs_k = _hot_recs(_hot_all) if not _hot_all.empty else []
                        _cnt = {o_: sum(1 for r_ in _recs_k if _st_r(r_) == o_) for o_ in HOT_HASIL_OPTS}
                        _dn = bsg_chart_donut(f'Hasil Hot Prospect — {_dd_koor or _dd_dealer}', '', [('STU', _cnt['STU'], '#12A150'), ('FU', _cnt['FU'], '#2563EB'), ('Reject by Leasing', _cnt['Reject by Leasing'], '#F59E0B'), ('Batal', _cnt['Batal'], '#DC2626')], 'HOT', keep_zero=True)
                        if _dn: components.html(_dn[0], height=int(_dn[1]) + 10)
                        st.caption(f'Total Hot Prospect **{_dd_koor or _dd_dealer}** (seluruh salesman) **{len(_recs_k):,}** = STU {_cnt["STU"]:,} · FU {_cnt["FU"]:,} · Reject by Leasing {_cnt["Reject by Leasing"]:,} · Batal {_cnt["Batal"]:,}.')
                _dd_scope_key = f'{_dd_dealer}|{_dd_grp}|{_dd_koor}'   # daftar salesman ikut dropdown Dealer / Koordinator; pilihan klik hanya berlaku di scope yang sama
                _pk_sm = st.session_state.get('dd_pick_sm')
                _mp_sales = _pk_sm[1] if (_pk_sm and _pk_sm[0] == _dd_scope_key) else None
                if _mp_sales and (_jb_db.empty or not {'_jbk', 'Salesman_Clean'}.issubset(_jb_db.columns) or not ((_jb_db['_jbk'].isin(_jb_up)) & (_jb_db['Salesman_Clean'] == _mp_sales)).any()): _mp_sales = None
                if _mp_sales:
                    if st.button(f'⬅️ {_mp_sales} — klik untuk kembali ke daftar semua salesman', key=f'dd_back_{_dd_scope_key}', use_container_width=True):
                        st.session_state.pop('dd_pick_sm', None); st.session_state['dd_tbl_ver'] = st.session_state.get('dd_tbl_ver', 0) + 1; st.rerun()
                    _dsm = _jb_db[(_jb_db['_jbk'].isin(_jb_up)) & (_jb_db['Salesman_Clean'] == _mp_sales)].copy() if (not _jb_db.empty and '_jbk' in _jb_db.columns and 'Salesman_Clean' in _jb_db.columns) else pd.DataFrame()
                    _jb_sep(f'DAILY DATABASE — {_mp_sales} (1 s.d {tanggal_akhir} {periode_bulan_tahun})')
                    _ptc = detect_prospect_type_cols(_dsm) if not _dsm.empty else []
                    if _dsm.empty or 'hari' not in _dsm.columns: st.info('Belum ada Database untuk salesman ini pada periode berjalan.')
                    elif not _ptc: st.info('Kolom Prospect Type tidak ditemukan pada file Database.')
                    else:
                        _dsm = _dsm[_dsm['hari'].notna()].copy(); _dsm['hari'] = _dsm['hari'].astype(int)
                        _dsm['_pt'] = _dsm[_ptc[0]].apply(lambda v_: re.sub(r'\s+', ' ', clean_str(v_)).strip() or '(KOSONG)')
                        _subc = [c_ for c_ in _dsm.columns if alnum_str(c_).startswith('SUBPROSPECT')] or ([_dsm.columns[7]] if _dsm.shape[1] > 7 else [])
                        _dsm['_sub'] = _dsm[_subc[0]].apply(lambda v_: re.sub(r'\s+', ' ', clean_str(v_)).strip() or '(KOSONG)') if _subc else '(KOSONG)'
                        _is_ev = _dsm['_pt'].map(lambda v_: alnum_str(v_) == 'EVENT')
                        _nd = pycal.monthrange(current_year, current_month)[1]; _days = list(range(1, _nd + 1))
                        def _dv(d_x): return [int((d_x['hari'] == d_).sum()) for d_ in _days]   # jumlah baris Database per tanggal
                        _rws = [('tot', 'DATABASE HARIAN', _dv(_dsm))]
                        _ev_d = _dsm[_is_ev].copy(); _ne_d = _dsm[~_is_ev]
                        _evc = globals().get('_ev_cluster') or (lambda v_: v_)   # pengelompokan yang sama dengan tabel Sub Prospect di tab AKTIFITAS
                        _ev_d['_sub'] = _ev_d['_sub'].map(_evc)
                        _rws.append(('grp', 'Event', _dv(_ev_d)))
                        _rws += [('sub', k_, _dv(_ev_d[_ev_d['_sub'] == k_])) for k_ in sorted(_ev_d['_sub'].unique()) if alnum_str(k_) != alnum_str('Event')]   # 1 type prospect = 1 baris (tidak dobel dengan baris grup)
                        _rws.append(('grp', 'Event non NACS', _dv(_ne_d)))
                        _rws += [('sub', k_, _dv(_ne_d[_ne_d['_pt'] == k_])) for k_ in sorted(_ne_d['_pt'].unique()) if alnum_str(k_) != alnum_str('Event non NACS')]   # tipe bernama sama dengan baris grup tidak ditampilkan lagi
                        _css = ('<style>.dd-w{overflow-x:auto;border:1px solid #9DB2E8;border-radius:8px;background:#FFFFFF}.dd-t{border-collapse:collapse;table-layout:fixed;width:100%;margin:0}'
                                '.dd-t th{background:#E8EEFF;color:#0B1F4B;font-size:13.5px;font-weight:800;padding:7px 1px;border:1px solid #9DB2E8;text-align:center}'
                                '.dd-t th:first-child{text-align:left;padding-left:6px;font-size:14px}'
                                '.dd-t td{padding:7px 1px;border:1px solid #9DB2E8;text-align:center;background:#FFFFFF;color:#0B1F4B;font-weight:800;font-size:14.5px;line-height:1.2}'
                                '.dd-t td.l{position:sticky;left:0;text-align:left;padding:7px 6px;color:#111827;font-weight:600;font-size:14.5px;word-break:break-word}'
                                '.dd-t tr.s td.l{padding-left:20px;font-weight:400}'
                                '.dd-t td.z{color:#DC2626;font-weight:400}'
                                '.dd-t tr.g td{background:#E8EEFF}.dd-t tr.g td.l{font-weight:800;color:#0B1F4B}'
                                '.dd-t tr.t td{background:#CFE5F3}.dd-t tr.t td.l{font-weight:900;color:#0B1F4B}'
                                '.dd-t td.tt{font-weight:900;background:#E8EEFF;color:#0B1F4B}.dd-t tr.t td.tt{background:#CFE5F3}</style>')
                        _wdy2 = (100.0 - 22.0 - 6.0) / len(_days)
                        _cgx = '<colgroup><col style="width:22%">' + ''.join(f'<col style="width:{_wdy2:.3f}%">' for _ in _days) + '<col style="width:6%"></colgroup>'
                        _h = '<tr><th>TYPE PROSPECT</th>' + ''.join(f'<th>{d_}</th>' for d_ in _days) + '<th>TOTAL</th></tr>'
                        _tb = ''
                        for kd_, lb_, vs_ in _rws:
                            _cells = ''.join((f'<td class="z">{v_}</td>' if v_ == 0 else f'<td>{v_}</td>') for v_ in vs_)
                            _rc = {'tot': 't', 'grp': 'g'}.get(kd_, 's')
                            _tb += f'<tr class="{_rc}"><td class="l">{_esc(lb_)}</td>{_cells}<td class="tt">{sum(vs_)}</td></tr>'
                        st.markdown(_css + f'<div class="dd-w"><table class="dd-t">{_cgx}{_h}{_tb}</table></div><div style="height:14px"></div>', unsafe_allow_html=True)
                        st.caption(f'Database harian **{_mp_sales}** per aktifitas. Event = Prospect Type EVENT (dirinci per kelompok Sub Prospect: Pos Tenda, Expo Mall, Carfun, Dealer Attack, dst); Event non NACS = Prospect Type lainnya. Total {sum(_rws[0][2]):,} database.')
                        with st.expander('🔎 Diagnosa data salesman ini (per tahap)'):   # DIAGNOSA: tampilkan jumlah baris di tiap tahap pemrosesan
                            try:
                                _dg_all = df_database_unfiltered
                                if _dg_all is None or _dg_all.empty or 'Salesman_Clean' not in _dg_all.columns: st.write('Data database kosong.')
                                else:
                                    _dg = _dg_all[_dg_all['Salesman_Clean'] == _mp_sales]
                                    st.write(f'**Tahap 1** — semua baris salesman ini setelah file dibaca (sebelum filter dealer/bulan): **{len(_dg):,}** baris')
                                    if not _dg.empty:
                                        _dg_cols = [c_ for c_ in ('File_Database', 'Nama_Dealer_Clean', 'Koor', 'bulan', 'hari') if c_ in _dg.columns]
                                        st.dataframe(_dg.groupby(_dg_cols, dropna=False).size().reset_index(name='JUMLAH'), hide_index=True, use_container_width=True)
                                    _dg2 = df_database_alldlr[df_database_alldlr['Salesman_Clean'] == _mp_sales] if (df_database_alldlr is not None and not df_database_alldlr.empty) else pd.DataFrame()
                                    st.write(f'**Tahap 2** — setelah filter dealer MDS: **{len(_dg2):,}** baris')
                                    st.write(f'**Tahap 3** — setelah filter bulan/tanggal & pilihan dealer/koordinator di dashboard (dipakai tabel di atas): **{len(_dsm):,}** baris')
                                    st.write('File database aktif: ' + (', '.join(os.path.basename(p_) for p_ in paths_database) if paths_database else '(tidak ada)') + f' · baris dobel antar-file yang dibuang: {DB_DEDUP_REMOVED:,}')
                            except Exception as e_dg: st.write(f'Diagnosa gagal: {e_dg}')
                        _render_hot_prospect(_mp_sales)
                else:   # tampilan awal: SEMUA salesman (ikut dropdown Dealer / Koordinator) × database harian tgl 1..akhir bulan; klik salesman → rincian Type Prospect
                    _dsm_all = _jb_db[_jb_db['_jbk'].isin(_jb_up)].copy() if (not _jb_db.empty and {'_jbk', 'Salesman_Clean', 'hari'}.issubset(_jb_db.columns)) else pd.DataFrame()
                    if not _dsm_all.empty:
                        _dsm_all = _dsm_all[_dsm_all['hari'].notna() & _dsm_all['Salesman_Clean'].notna()].copy()
                        _dsm_all['Salesman_Clean'] = _dsm_all['Salesman_Clean'].map(clean_str); _dsm_all = _dsm_all[_dsm_all['Salesman_Clean'] != '']
                    _dd_lbl = _dd_koor or (_dd_dealer if _dd_dealer != 'SEMUA DEALER' else (_dd_grp or 'SEMUA DEALER'))
                    _jb_sep(f'DAILY DATABASE — {_dd_lbl} (1 s.d {tanggal_akhir} {periode_bulan_tahun})')
                    if _dsm_all.empty: st.info('Belum ada Database pada periode berjalan.')
                    else:
                        _dsm_all['hari'] = _dsm_all['hari'].astype(int)
                        _nd = pycal.monthrange(current_year, current_month)[1]; _days = list(range(1, _nd + 1))
                        _pv = _dsm_all.groupby(['Salesman_Clean', 'hari']).size().unstack(fill_value=0).reindex(columns=_days, fill_value=0)
                        _pv['TOTAL'] = _pv.sum(axis=1)
                        _pv = _pv.reset_index().sort_values(['TOTAL', 'Salesman_Clean'], ascending=[False, True]).reset_index(drop=True)
                        _nds = len(_days); _wn, _wt = 20.0, 6.0; _wdy = (100.0 - _wn - _wt) / _nds
                        _cgd = f'<colgroup><col style="width:{_wn}%">' + ''.join(f'<col style="width:{_wdy:.3f}%">' for _ in _days) + f'<col style="width:{_wt}%"></colgroup>'
                        _TBd = 'width:100%;border-collapse:collapse;table-layout:fixed;margin:0;border:1px solid #9DB2E8'   # format sama dengan tabel Hot Prospect
                        _THd = 'border:1px solid #9DB2E8 !important;padding:7px 1px;color:#0B1F4B;font-size:13.5px;font-weight:800;text-align:center;background:#E8EEFF'
                        _TDd = 'border:1px solid #9DB2E8 !important;padding:7px 1px;font-size:14.5px;line-height:1.2;vertical-align:middle;text-align:center;background:#FFFFFF'
                        def _ddc():
                            try: return st.columns([0.45, 9.55], vertical_alignment='center')
                            except TypeError: return st.columns([0.45, 9.55])   # Streamlit versi lama tanpa vertical_alignment
                        _sel_i = None
                        with st.container(border=True):
                            st.markdown('<span class="dd-mark"></span><style>[data-testid="stVerticalBlockBorderWrapper"]:has(.dd-mark){background:#FFFFFF !important;border:1px solid #9DB2E8 !important;border-radius:8px !important;padding:6px !important}'
                                        '[data-testid="stVerticalBlockBorderWrapper"]:has(.dd-mark) [data-testid="stVerticalBlock"],[data-testid="stVerticalBlockBorderWrapper"]:has(.dd-mark) [data-testid="stHorizontalBlock"]{gap:0 !important}'
                                        '[data-testid="stVerticalBlockBorderWrapper"]:has(.dd-mark) [data-testid="stCheckbox"]{margin:0 !important;padding:0 !important;min-height:0 !important}</style>', unsafe_allow_html=True)
                            _hc1, _hc2 = _ddc()
                            _hc2.markdown(f'<table style="{_TBd}">{_cgd}<tr><th style="{_THd};text-align:left;padding-left:6px;font-size:14px">SALESMAN</th>' + ''.join(f'<th style="{_THd}">{d_}</th>' for d_ in _days) + f'<th style="{_THd}">TOTAL</th></tr></table>', unsafe_allow_html=True)
                            for i_, r_ in _pv.iterrows():
                                _nm_r = r_['Salesman_Clean']
                                _rc1, _rc2 = _ddc()
                                if _rc1.checkbox(f'Pilih {_nm_r}', key='dd_chk_' + hashlib.md5(f'{_dd_scope_key}|{_nm_r}'.encode('utf-8')).hexdigest()[:12] + f"_{st.session_state.get('dd_tbl_ver', 0)}", label_visibility='collapsed'): _sel_i = i_
                                _cl = ''.join((f'<td style="{_TDd};color:#DC2626">0</td>' if int(r_[d_]) == 0 else f'<td style="{_TDd};color:#0B1F4B;font-weight:800">{int(r_[d_])}</td>') for d_ in _days)
                                _rc2.markdown(f'<table style="{_TBd};border-top:0">{_cgd}<tr><td style="{_TDd};text-align:left;padding:7px 6px;color:#111827;font-size:14.5px;font-weight:700;word-break:break-word">{_esc(_nm_r)}</td>{_cl}<td style="{_TDd};background:#E8EEFF;color:#0B1F4B;font-weight:900">{int(r_["TOTAL"])}</td></tr></table>', unsafe_allow_html=True)
                        if _sel_i is not None:
                            st.session_state['dd_pick_sm'] = (_dd_scope_key, _pv['Salesman_Clean'].iloc[int(_sel_i)]); st.rerun()
                        st.markdown('<div style="height:12px"></div>', unsafe_allow_html=True)
                        st.caption(f'{len(_pv):,} salesman · total {int(_pv["TOTAL"].sum()):,} database. Centang kotak di kiri nama salesman untuk melihat rincian Type Prospect-nya.')
                    if _dd_dealer != 'SEMUA DEALER' or _dd_koor:   # dealer tanpa koordinator / semua salesman → seluruh Hot Prospect (belum faktur) + kolom salesman
                        _render_hot_prospect(None)

            with jt_ak:
                # ---- 3. TABEL ACTIVITY (Prospect Type) + grafik DB Q, kontribusi HOT, STU% : total & per kota ----
                jdl_jb_act = f'3. TABEL ACTIVITY — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
                _jb_sep(jdl_jb_act)
                _jb_dbx = _jb_db[_jb_db['_jbk'].isin(_jb_up)].copy() if (not _jb_db.empty and '_jbk' in _jb_db.columns) else pd.DataFrame()
                _pt_cols_jb = detect_prospect_type_cols(_jb_dbx) if not _jb_dbx.empty else []
                def _jb_act_panel(d_src, grp, first_col, jdl, label, total_label):
                    """Satu panel: tabel (kolom pertama = grp) + 3 baris grafik (DB Q, kontribusi HOT, STU%) untuk Total & 4 kota."""
                    d_x0 = d_src.copy(); d_x0['_pt'] = list(grp)
                    d_x0['_kt'] = d_x0['_jbk'] if _dd_lvl != 'dealer' else d_x0['_jbk'].map({n_.strip().upper(): mapping_dealer_kota.get(_nrm_dlr(n_)) for n_ in _jb_names})
                    def _av(d_x):
                        n_db = len(d_x)
                        n_hot = int((d_x['Data_Type_Clean'] == 'DEAL PROSPECT').sum()) if (n_db and 'Data_Type_Clean' in d_x.columns) else 0
                        _sc_ = 'STU_AKT' if 'STU_AKT' in d_x.columns else 'STU'   # sub menu aktifitas: lookup KTP + nama konsumen
                        n_stu = int((d_x[_sc_] == 'STU').sum()) if (n_db and _sc_ in d_x.columns) else 0
                        return {'db': n_db, 'hot': n_hot, 'dbq': (n_hot / n_db * 100.0 if n_db else 0.0), 'stu': n_stu, 'stup': (n_stu / n_db * 100.0 if n_db else 0.0)}
                    order_ = list(d_x0['_pt'].value_counts().index)   # urut DB terbanyak
                    col_ = {p_: BSG_PAL[k_ % len(BSG_PAL)] for k_, p_ in enumerate(order_)}
                    rows_ = []
                    for p_ in order_:
                        v_ = _av(d_x0[d_x0['_pt'] == p_])
                        rows_.append({first_col: p_, 'DB': v_['db'], 'HOT': v_['hot'], 'DB Q': f"{v_['dbq']:.2f}%", 'STU': v_['stu'], 'STU%': f"{v_['stup']:.2f}%", '_stu_pct': v_['stup']})
                    vt_ = _av(d_x0)
                    df_i_ = pd.DataFrame(rows_)
                    df_f_ = pd.concat([df_i_, pd.DataFrame([{first_col: total_label, 'DB': vt_['db'], 'HOT': vt_['hot'], 'DB Q': f"{vt_['dbq']:.2f}%", 'STU': vt_['stu'], 'STU%': f"{vt_['stup']:.2f}%", '_stu_pct': vt_['stup']}])], ignore_index=True)
                    areas_ = [('Total', d_x0)]   # Total + 4 kota (yang punya data)
                    for kt_ in (list(dict.fromkeys(d_x0['_kt'].dropna())) if _dd_lvl != 'dealer' else ['JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI']):
                        d_k = d_x0[d_x0['_kt'] == kt_]
                        if not d_k.empty and not is_hidden_koor(kt_): areas_.append((kt_.title(), d_k))
                    tcol_ = lambda v_, i_: bsg_stat_color(v_, i_, i_ * 0.85)
                    def _rank(metric, ttl_, ideal_):
                        out_ = []
                        for nm_, d_a in areas_:
                            rws_ = []
                            for p_ in order_:
                                d_p = d_a[d_a['_pt'] == p_]
                                if d_p.empty: continue
                                v_ = _av(d_p)
                                rws_.append({'name': p_, 'val': v_[metric], 'label': f'{v_[metric]:.1f}%', 'tip': f"<b>{_esc(p_)}</b> · {_esc(nm_)}<br>{ttl_} <b>{v_[metric]:.2f}%</b><br>DB {v_['db']:,} · HOT {v_['hot']:,} · STU {v_['stu']:,}"})
                            tv_ = _av(d_a)[metric]
                            c_ = bsg_chart_rank(f'{ttl_} {nm_}', '', rws_, ideal=ideal_, unit='%', parts=True, total=f'{tv_:.1f}%', total_color=tcol_(tv_, ideal_))
                            if c_: out_.append((c_[0], c_[1], 62 + 17 * len(rws_) + 22))
                        return out_
                    pies_ = []
                    if 'Data_Type_Clean' in d_x0.columns:
                        for nm_, d_a in areas_:
                            its_ = [(p_, float(((d_a['_pt'] == p_) & (d_a['Data_Type_Clean'] == 'DEAL PROSPECT')).sum()), col_[p_]) for p_ in order_]
                            its_ = [t_ for t_ in its_ if t_[1] > 0]
                            if its_: pies_.append(bsg_chart_donut(f'Kontribusi HOT {nm_}', '', its_, 'HOT', parts=True))
                    bt_ = [{'group': g_, 'cols': 5} for g_ in (_rank('dbq', 'DB Q', 30.0), [c_ for c_ in pies_ if c_], _rank('stup', 'STU%', 10.0)) if g_]
                    tbl_ = build_compact_html_string(df_i_, df_f_, [first_col, 'DB', 'HOT', 'DB Q', 'STU', 'STU%'], first_col, '_stu_pct', 'PN_' + label, ultra_compact=True, title_text=None, highlight_names=None, wrap_first=False)
                    doc_, h_ = bsg_panel(tbl_, [], 'stackm', jdl, label, n_rows=len(df_f_), bottom=bt_, bottom_cols='minmax(0,1fr)')   # 1 panel = tabel + 3 baris grafik, 1 tombol Copy/Download
                    components.html(doc_, height=h_, scrolling=False)
                if _jb_dbx.empty or not _pt_cols_jb:
                    st.info('ℹ️ Belum ada data Database / Prospect Type pada periode ini.')
                else:
                    _jb_act_panel(_jb_dbx, _jb_dbx[_pt_cols_jb[0]].apply(lambda v_: clean_str(v_) or '(KOSONG)'), 'PROSPECT TYPE', jdl_jb_act, 'Jember_Activity', _dd_tot)

                # ---- 4. TABEL ACTIVITY — SUB PROSPECT TYPE khusus EVENT (dikelompokkan jadi kategori umum) ----
                jdl_jb_sub = f'4. TABEL ACTIVITY SUB PROSPECT — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
                _jb_sep(jdl_jb_sub)
                # aturan pengelompokan: urutan penting (cocok pertama dipakai). Ubah/tambah kata kunci di sini bila perlu.
                _EV_CLUSTER = [
                    ('DEALER ATTACK', [r'ATTACK', r'ATTAK', r'\bDA\b']),   # paling atas: 'Dealer Attack Pos Tenda' dll tetap masuk Dealer Attack
                    ('POS TENDA', [r'POS\s*TENDA', r'TENDA', r'\bPOS\b']),
                    ('CARFUN', [r'CAR\s*FUN']),
                    ('CAR FREE DAY', [r'CAR\s*FREE', r'\bCFD\b']),
                    ('EXPO MALL', [r'EXPO', r'\bMALL?\b', r'PAMERAN', r'PLAZA', r'BAZ+AR']),
                    ('ROADSHOW', [r'ROAD\s*SHOW']),
                    ('TEST RIDE', [r'TEST\s*(RIDE|DRIVE)']),
                    ('KOMUNITAS', [r'KOMUNITAS', r'COMMUNITY', r'\bCLUB\b', r'TOURING', r'GATHERING']),
                    ('SEKOLAH / KAMPUS', [r'SEKOLAH', r'\bSM[AKP]\b', r'KAMPUS', r'UNIV', r'MAHASISWA']),
                    ('PASAR', [r'PASAR']),
                    ('INSTANSI / KANTOR', [r'INSTANSI', r'KANTOR', r'PERUSAHAAN', r'PABRIK']),
                    ('SPBU', [r'SPBU', r'POM\s*BENSIN']),
                ]
                def _ev_cluster(v_):
                    t_ = re.sub(r'\s+', ' ', strip_sub_code(v_) or '').strip().upper()   # tanpa kode di depan
                    if not t_: return '(KOSONG)'
                    for nm_, pats_ in _EV_CLUSTER:
                        if any(re.search(p_, t_) for p_ in pats_): return nm_
                    return t_   # tidak bisa digeneralisir -> apa adanya
                _sub_cols_jb = [c_ for c_ in _jb_dbx.columns if alnum_str(c_).startswith('SUBPROSPECT')] or ([_jb_dbx.columns[7]] if _jb_dbx.shape[1] > 7 else [])
                if _jb_dbx.empty or not _pt_cols_jb or not _sub_cols_jb:
                    st.info('ℹ️ Belum ada data Sub Prospect Type pada periode ini.')
                else:
                    _pt_all = _jb_dbx[_pt_cols_jb[0]].apply(lambda v_: clean_str(v_) or '(KOSONG)')
                    _pt_opts = ['SEMUA'] + sorted(set(_pt_all.unique()))
                    _sf1, _sf2 = st.columns([1, 3])
                    with _sf1: jb_sub_sel = st.selectbox('Filter Prospect Type', _pt_opts, index=next((i_ for i_, o_ in enumerate(_pt_opts) if alnum_str(o_) == 'EVENT'), 0), key='jb_sub_pt_filter', help='SEMUA = seluruh Prospect Type. Pilih salah satu untuk melihat Sub Prospect Type dari Prospect Type tersebut saja.')
                    _jb_ev = _jb_dbx if jb_sub_sel == 'SEMUA' else _jb_dbx[_pt_all == jb_sub_sel]
                    if _jb_ev.empty:
                        st.info(f'ℹ️ Belum ada data Prospect Type {jb_sub_sel} pada periode ini.')
                    else:
                        _ev_raw = _jb_ev[_sub_cols_jb[0]].apply(lambda v_: re.sub(r'\s+', ' ', strip_sub_code(v_) or '(KOSONG)').strip().upper())
                        _ev_grp = _jb_ev[_sub_cols_jb[0]].apply(_ev_cluster)
                        _jb_act_panel(_jb_ev, _ev_grp, 'SUB PROSPECT TYPE', jdl_jb_sub, 'Jember_Activity_Sub_Event', 'TOTAL SUB PROSPECT' if jb_sub_sel == 'SEMUA' else f'TOTAL {jb_sub_sel}')
                        with st.expander('🔎 Cek pengelompokan Sub Prospect (asli → kelompok)'):
                            _map_df = pd.DataFrame({'SUB PROSPECT (ASLI)': _ev_raw.values, 'KELOMPOK': _ev_grp.values}).groupby(['KELOMPOK', 'SUB PROSPECT (ASLI)']).size().reset_index(name='JUMLAH DB').sort_values(['KELOMPOK', 'JUMLAH DB'], ascending=[True, False])
                            st.dataframe(_map_df, hide_index=True, use_container_width=True)
                            st.caption('Nama yang tidak cocok aturan ditampilkan apa adanya (tanpa kode di depan). Aturan ada di variabel _EV_CLUSTER pada app.py.')

            with jt_sl:
                # ---- 5. ANALISA SPK DAN LEASING (paling bawah Dashboard Dealer) — tabel dihapus, diganti kartu STU vs LM per leasing ----
                jb_f_c_sl, _sl_src_nota = jb_f_c, False   # STU bulan ini untuk panel SPK & Leasing: dealer grup SIP dari NOTA, dealer lain tetap dari FAKTUR; bulan lalu tetap FAKTUR
                try:
                    _NG_ = {d_.strip().upper() for d_ in _nota_grp_dealers()}
                    if jb_n_c is not None and not jb_n_c.empty and {'Leasing_Faktur_Clean', '_dlr0', '_jb'}.issubset(jb_n_c.columns):
                        _nt_ = jb_n_c[jb_n_c['_dlr0'].isin(_NG_)]
                        if not _nt_.empty:
                            _fk_ = jb_f_c[~jb_f_c['_dlr0'].isin(_NG_)] if (jb_f_c is not None and not jb_f_c.empty and '_dlr0' in jb_f_c.columns) else (jb_f_c.iloc[0:0] if jb_f_c is not None else pd.DataFrame())
                            jb_f_c_sl, _sl_src_nota = pd.concat([_fk_, _nt_], ignore_index=True, sort=False), True
                except Exception: jb_f_c_sl, _sl_src_nota = jb_f_c, False
                jdl_jb_sl = f'5. ANALISA SPK DAN LEASING — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
                _jb_sep(jdl_jb_sl)
                _jb_sl_l = df_spk_alldlr.copy() if (df_spk_alldlr is not None and not df_spk_alldlr.empty and 'Nama_Dealer_SPK' in df_spk_alldlr.columns and 'hari' in df_spk_alldlr.columns) else pd.DataFrame()
                if not _jb_sl_l.empty:
                    _jb_sl_l = _jb_sl_l[(_jb_sl_l['bulan'] == last_month) & (_jb_sl_l['tahun'] == last_month_year) & (_jb_sl_l['hari'] <= tanggal_akhir_lm)]   # periode sama bulan lalu
                    _jb_sl_l = _dd_apply(_jb_sl_l, 'Nama_Dealer_SPK')
                    _jb_sl_l['_jbk'] = _dd_key(_jb_sl_l, 'Nama_Dealer_SPK')
                def _jb_sl_row(label, s_c, s_l, f_c):
                    _ok = lambda d_, c_: (d_ is not None and not d_.empty and c_ in d_.columns)
                    _cnt = lambda st_: int((s_c['Status_SPK_Clean'] == st_).sum()) if _ok(s_c, 'Status_SPK_Clean') else 0
                    acc_n, rej_n, opn_n = _cnt('DISETUJUI'), _cnt('DITOLAK'), _cnt('TERBUKA')
                    spk_n, spk_lm = (len(s_c) if s_c is not None else 0), (len(s_l) if s_l is not None else 0)
                    grw_ = (spk_n / spk_lm * 100.0) if spk_lm > 0 else 0.0   # sama dgn kolom GROWTH di tabel SPK & Leasing (SPK ÷ SPK LM)
                    acc_p_ = (acc_n / (acc_n + rej_n) * 100.0) if (acc_n + rej_n) > 0 else 0.0
                    _spk_l = lambda l_: int((s_c['Leasing_SPK_Clean'] == l_).sum()) if _ok(s_c, 'Leasing_SPK_Clean') else 0
                    _stu_l = lambda l_: int((f_c['Leasing_Faktur_Clean'] == l_).sum()) if _ok(f_c, 'Leasing_Faktur_Clean') else 0
                    kredit_n = int(sum(v_ for k_, v_ in f_c['Leasing_Faktur_Clean'].value_counts().items() if k_ not in ('CASH', '', None))) if _ok(f_c, 'Leasing_Faktur_Clean') else 0   # STU KREDIT = faktur non-cash
                    return {_NM_COL: label, 'SPK': spk_n, 'SPK LM': spk_lm, 'GRW': f'{grw_:.2f}%', 'OPEN SPK': opn_n, 'ACC %': f'{acc_p_:.2f}%', 'ACC': acc_n, 'STU KREDIT': kredit_n,
                            'SPK BAF': _spk_l('BAF'), 'STU BAF': _stu_l('BAF'), 'SPK ADIRA': _spk_l('ADIRA'), 'STU ADIRA': _stu_l('ADIRA'), 'SPK SOF': _spk_l('SOF'), 'FAKTUR SOF': _stu_l('SOF'), '_acc_val': acc_p_}
                def _jb_sl_sub(d_x, nm_x, col_x): return d_x[d_x[col_x] == nm_x] if (d_x is not None and not d_x.empty and col_x in d_x.columns) else pd.DataFrame()
                rows_sl_jb = [_jb_sl_row(n_, _jb_sl_sub(_jb_sp, n_.strip().upper(), '_jbk'), _jb_sl_sub(_jb_sl_l, n_.strip().upper(), '_jbk'), _jb_sl_sub(jb_f_c_sl, n_.strip().upper(), '_jb')) for n_ in _jb_names]
                tot_sl_jb = _jb_sl_row(_dd_tot, (_jb_sp[_jb_sp['_jbk'].isin(_jb_up)] if not _jb_sp.empty else pd.DataFrame()), (_jb_sl_l[_jb_sl_l['_jbk'].isin(_jb_up)] if not _jb_sl_l.empty else pd.DataFrame()), (jb_f_c_sl[jb_f_c_sl['_jb'].isin(_jb_up)] if (jb_f_c_sl is not None and not jb_f_c_sl.empty and '_jb' in jb_f_c_sl.columns) else pd.DataFrame()))
                df_sl_jb_i = pd.DataFrame(rows_sl_jb)
                df_sl_jb_f = pd.concat([df_sl_jb_i, pd.DataFrame([tot_sl_jb])], ignore_index=True)
                kol_sl_jb = [_NM_COL, 'SPK', 'SPK LM', 'GRW', 'OPEN SPK', 'ACC %', 'ACC', 'STU KREDIT', 'SPK BAF', 'STU BAF', 'SPK ADIRA', 'STU ADIRA', 'SPK SOF', 'FAKTUR SOF']
                _jb_sl_grp = [('TOTAL AREA', _jb_up)]   # Total area + MDS per kota (aturan sama dengan grafik MDS 4 kota di Tabel Proses Kerja)
                for kt_ in ['JEMBER', 'BONDOWOSO', 'SITUBONDO', 'BANYUWANGI']:
                    _jb_sl_grp.append((f'MDS {kt_.title()}', {n_.strip().upper() for n_ in _jb_names if mapping_dealer_kota.get(_nrm_dlr(n_)) == kt_ and (mapping_dealer_status.get(_nrm_dlr(n_)) or 'MDS') == 'MDS'}))
                if _dd_lvl != 'dealer': _jb_sl_grp = [('TOTAL AREA', _jb_up)] + [(n_.strip().title() if len(n_) > 0 else n_, {n_.strip().upper()}) for n_ in _jb_names if not is_hidden_koor(n_)]   # Total + masing-masing Koor/Counter atau Salesman
                _JB_LSG = [('BAF', '#2563EB'), ('ADIRA', '#12A150'), ('SOF', '#F97316'), ('IMFI', '#DC2626')]
                def _jb_sl_g(up_):
                    s_c_ = _jb_sp[_jb_sp['_jbk'].isin(up_)] if (not _jb_sp.empty and up_) else pd.DataFrame()
                    s_l_ = _jb_sl_l[_jb_sl_l['_jbk'].isin(up_)] if (not _jb_sl_l.empty and up_) else pd.DataFrame()
                    return s_c_, s_l_
                def _jb_sl_cnt(d_, l_, st_=None):
                    if d_ is None or d_.empty or 'Leasing_SPK_Clean' not in d_.columns: return 0
                    m_ = (d_['Leasing_SPK_Clean'] == l_)
                    if st_ is not None: m_ = m_ & ((d_['Status_SPK_Clean'] == st_) if 'Status_SPK_Clean' in d_.columns else False)
                    return int(m_.sum())
                def _jb_sl_pies():
                    """Donut kontribusi leasing terhadap total SPK: Total Area + MDS 4 kota (format sama dengan donut MDS di atas)."""
                    out_ = []
                    for lb_, up_ in _jb_sl_grp:
                        s_c_, s_l_ = _jb_sl_g(up_)
                        its_ = [(l_, _jb_sl_cnt(s_c_, l_), c_) for l_, c_ in _JB_LSG]
                        pv_ = {l_: _jb_sl_cnt(s_l_, l_) for l_, _ in _JB_LSG}
                        ln_, ln_l = max(0, len(s_c_) - sum(v_ for _, v_, _ in its_)), max(0, len(s_l_) - sum(pv_.values()))
                        if ln_ > 0 or ln_l > 0: its_.append(('LAINNYA', ln_, '#94A3B8')); pv_['LAINNYA'] = ln_l
                        out_.append(bsg_chart_donut('Kontribusi Leasing — Total SPK' if lb_ == 'TOTAL AREA' else f'Kontribusi Leasing — {lb_}', 'Porsi SPK per leasing', its_, 'SPK', parts=True, keep_zero=True, prev=pv_, prev_note=f'bulan lalu (1 s.d {tanggal_akhir_lm})'))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                def _jb_sl_acc():
                    """Grafik ACC% per leasing (BAF, ADIRA, SOF, IMFI): Total Area + MDS 4 kota."""
                    out_ = []
                    for lb_, up_ in _jb_sl_grp:
                        s_c_, _x = _jb_sl_g(up_)
                        rows_ = []
                        for l_, _c in _JB_LSG:
                            a_, r_, o_ = _jb_sl_cnt(s_c_, l_, 'DISETUJUI'), _jb_sl_cnt(s_c_, l_, 'DITOLAK'), _jb_sl_cnt(s_c_, l_, 'TERBUKA')
                            p_ = (a_ / (a_ + r_) * 100.0) if (a_ + r_) > 0 else 0.0
                            rows_.append({'name': l_, 'val': p_, 'label': f'{p_:.1f}%', 'tip': f"<b>{l_}</b> — {_esc(lb_)}<br>ACC% <b>{p_:.2f}%</b><br>Disetujui {a_:,} · Ditolak {r_:,} · Terbuka {o_:,}<br>SPK {_jb_sl_cnt(s_c_, l_):,}"})
                        ta_ = int((s_c_['Status_SPK_Clean'] == 'DISETUJUI').sum()) if (not s_c_.empty and 'Status_SPK_Clean' in s_c_.columns) else 0
                        tr_ = int((s_c_['Status_SPK_Clean'] == 'DITOLAK').sum()) if (not s_c_.empty and 'Status_SPK_Clean' in s_c_.columns) else 0
                        tp_ = (ta_ / (ta_ + tr_) * 100.0) if (ta_ + tr_) > 0 else 0.0
                        out_.append(bsg_chart_rank(f'ACC% per Leasing — {_dd_totname}' if lb_ == 'TOTAL AREA' else f'ACC% per Leasing — {lb_}', 'Disetujui ÷ (disetujui + ditolak)', rows_, ideal=50.0, parts=True, total=f'{tp_:.1f}%', total_color=bsg_stat_color(tp_, 50.0, 42.5)))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                def _jb_sl_gf(up_):
                    f_c_ = jb_f_c_sl[jb_f_c_sl['_jb'].isin(up_)] if (jb_f_c_sl is not None and not jb_f_c_sl.empty and up_) else pd.DataFrame()
                    f_l_ = jb_f_l[jb_f_l['_jb'].isin(up_)] if (jb_f_l is not None and not jb_f_l.empty and up_) else pd.DataFrame()
                    return f_c_, f_l_
                def _jb_sl_kredit(d_):   # faktur kredit = leasing bukan CASH / kosong
                    if d_ is None or d_.empty or 'Leasing_Faktur_Clean' not in d_.columns: return pd.DataFrame()
                    return d_[~d_['Leasing_Faktur_Clean'].isin(['CASH', '', 'NAN', 'NONE', '-'])]
                def _jb_sl_stu_pies():
                    """Donut kontribusi leasing dalam STU KREDIT: Total Area + MDS 4 kota."""
                    out_ = []
                    for lb_, up_ in _jb_sl_grp:
                        f_c_, f_l_ = [_jb_sl_kredit(x_) for x_ in _jb_sl_gf(up_)]
                        vc_c = f_c_['Leasing_Faktur_Clean'].value_counts() if not f_c_.empty else pd.Series(dtype='int64')
                        vc_l = f_l_['Leasing_Faktur_Clean'].value_counts() if not f_l_.empty else pd.Series(dtype='int64')
                        its_ = [(l_, int(vc_c.get(l_, 0)), c_) for l_, c_ in _JB_LSG]
                        pv_ = {l_: int(vc_l.get(l_, 0)) for l_, _ in _JB_LSG}
                        ln_, ln_l = int(vc_c.sum()) - sum(v_ for _, v_, _ in its_), int(vc_l.sum()) - sum(pv_.values())
                        if ln_ > 0 or ln_l > 0: its_.append(('LAINNYA', ln_, '#94A3B8')); pv_['LAINNYA'] = ln_l
                        out_.append(bsg_chart_donut('Kontribusi Leasing STU Kredit — Total' if lb_ == 'TOTAL AREA' else f'Kontribusi Leasing STU Kredit — {lb_}', 'Porsi STU kredit per leasing', its_, 'STU kredit', parts=True, keep_zero=True, prev=pv_, prev_note=f'bulan lalu (1 s.d {tanggal_akhir_lm})', legend_unit='STU'))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                def _jb_sl_stu_charts():
                    """5 grafik STU vs bulan lalu (batang terbelah LM : STU, format sama dengan STU AT PREM / CLASSY / AT LPM): STU BAF | STU ADIRA | STU SOF | STU KREDIT | STU TOTAL per dealer (atau koordinator / counter / salesman). Diurut terbaik → terburuk."""
                    def _n(d_, k_):
                        if d_ is None or d_.empty: return 0
                        if k_ == 'TOTAL': return int(len(d_))
                        if k_ == 'KREDIT': return int(len(_jb_sl_kredit(d_)))
                        return int((d_['Leasing_Faktur_Clean'] == k_).sum()) if 'Leasing_Faktur_Clean' in d_.columns else 0
                    names_ = [n_ for n_ in _jb_names if not is_hidden_koor(n_)]
                    fc_all, fl_all = _jb_sl_gf(_jb_up); out_ = []
                    for k_, ttl_ in [('BAF', 'STU BAF'), ('ADIRA', 'STU ADIRA'), ('SOF', 'STU SOF'), ('KREDIT', 'STU KREDIT'), ('TOTAL', 'STU TOTAL')]:
                        r_lm = []
                        for n_ in names_:
                            u_ = n_.strip().upper(); s_ = _n(_jb_sl_sub(jb_f_c_sl, u_, '_jb'), k_); l_ = _n(_jb_sl_sub(jb_f_l, u_, '_jb'), k_)
                            if l_ > 0: r_lm.append({'name': n_, 'val': s_ / l_ * 100.0, 'a': s_, 'b': l_, 'label': f'{s_ / l_ * 100.0 - 100.0:+.1f}%', 'extra': f'{l_:,}→{s_:,}', 'tip': f"<b>{_esc(n_)}</b><br>{ttl_}: {s_:,} vs bulan lalu {l_:,}<br>Selisih <b>{s_ - l_:+,}</b> unit<br>Kenaikan <b>{s_ / l_ * 100.0 - 100.0:+.1f}%</b>"})
                            else: r_lm.append({'name': n_, 'val': -1.0, 'a': s_, 'b': 0, 'label': 'n/a', 'extra': f'0→{s_:,}', 'tip': f"<b>{_esc(n_)}</b><br>{ttl_}: {s_:,} · tidak ada pembanding bulan lalu"})
                        tot_s, tot_l = _n(fc_all, k_), _n(fl_all, k_); lm_p = (tot_s / tot_l * 100.0) if tot_l > 0 else 100.0
                        out_.append(bsg_chart_rank(ttl_, '', r_lm, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(tot_s, tot_l), scale_max=max([r_['val'] for r_ in r_lm] + [115.0]), total=f'{lm_p - 100.0:+.1f}%', total_color=bsg_stat_color(lm_p, 100.0, 85.0)))
                    return [c_ for c_ in out_ if c_]
                def _jb_sl_acc_pct(d_, l_=None):   # (ACC%, disetujui, ditolak) dari df SPK; l_=None → semua leasing
                    if d_ is None or d_.empty or 'Status_SPK_Clean' not in d_.columns: return 0.0, 0, 0
                    if l_ is not None: d_ = d_[d_['Leasing_SPK_Clean'] == l_] if 'Leasing_SPK_Clean' in d_.columns else d_.iloc[0:0]
                    a_, r_ = int((d_['Status_SPK_Clean'] == 'DISETUJUI').sum()), int((d_['Status_SPK_Clean'] == 'DITOLAK').sum())
                    return ((a_ / (a_ + r_) * 100.0) if (a_ + r_) > 0 else 0.0), a_, r_
                def _jb_sl_spk_lm():
                    """5 grafik SPK vs bulan lalu (batang terbelah LM : SPK, format sama dgn kartu STU): SPK BAF | ADIRA | SOF | IMFI | TOTAL per dealer (atau koordinator / counter / salesman)."""
                    names_ = [n_ for n_ in _jb_names if not is_hidden_koor(n_)]
                    sc_all, sl_all = _jb_sl_g(_jb_up); out_ = []
                    _cn = lambda d_, k_: (0 if (d_ is None or d_.empty) else (int(len(d_)) if k_ == 'TOTAL' else _jb_sl_cnt(d_, k_)))
                    for k_, ttl_ in [('BAF', 'SPK BAF'), ('ADIRA', 'SPK ADIRA'), ('SOF', 'SPK SOF'), ('IMFI', 'SPK IMFI'), ('TOTAL', 'SPK TOTAL')]:
                        r_lm = []
                        for n_ in names_:
                            u_ = n_.strip().upper(); s_ = _cn(_jb_sl_sub(_jb_sp, u_, '_jbk'), k_); l_ = _cn(_jb_sl_sub(_jb_sl_l, u_, '_jbk'), k_)
                            if l_ > 0: r_lm.append({'name': n_, 'val': s_ / l_ * 100.0, 'a': s_, 'b': l_, 'label': f'{s_ / l_ * 100.0 - 100.0:+.1f}%', 'extra': f'{l_:,}→{s_:,}', 'tip': f"<b>{_esc(n_)}</b><br>{ttl_}: {s_:,} vs bulan lalu {l_:,}<br>Selisih <b>{s_ - l_:+,}</b> SPK<br>Kenaikan <b>{s_ / l_ * 100.0 - 100.0:+.1f}%</b>"})
                            else: r_lm.append({'name': n_, 'val': -1.0, 'a': s_, 'b': 0, 'label': 'n/a', 'extra': f'0→{s_:,}', 'tip': f"<b>{_esc(n_)}</b><br>{ttl_}: {s_:,} · tidak ada pembanding bulan lalu"})
                        tot_s, tot_l = _cn(sc_all, k_), _cn(sl_all, k_); lm_p = (tot_s / tot_l * 100.0) if tot_l > 0 else 100.0
                        out_.append(bsg_chart_rank(ttl_, '', r_lm, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(tot_s, tot_l), scale_max=max([r_['val'] for r_ in r_lm] + [115.0]), total=f'{lm_p - 100.0:+.1f}%', total_color=bsg_stat_color(lm_p, 100.0, 85.0)))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                def _jb_sl_acc_lm():
                    """5 grafik ACC% vs bulan lalu (kiri = ACC% bulan ini, kanan = ACC% bulan lalu; angka tengah = ACC% ÷ ACC% LM): ACC% BAF | ADIRA | SOF | IMFI | TOTAL per dealer."""
                    names_ = [n_ for n_ in _jb_names if not is_hidden_koor(n_)]
                    sc_all, sl_all = _jb_sl_g(_jb_up); out_ = []
                    for k_, ttl_ in [('BAF', 'ACC% BAF'), ('ADIRA', 'ACC% ADIRA'), ('SOF', 'ACC% SOF'), ('IMFI', 'ACC% IMFI'), ('TOTAL', 'ACC% TOTAL')]:
                        lg_ = None if k_ == 'TOTAL' else k_; r_lm = []
                        for n_ in names_:
                            u_ = n_.strip().upper()
                            p_c, a_c, r_c = _jb_sl_acc_pct(_jb_sl_sub(_jb_sp, u_, '_jbk'), lg_); p_l, a_l, r_l = _jb_sl_acc_pct(_jb_sl_sub(_jb_sl_l, u_, '_jbk'), lg_)
                            has_l = (a_l + r_l) > 0
                            _d_o = _jb_sl_sub(_jb_sp, u_, '_jbk'); _d_o = _d_o if (lg_ is None or _d_o.empty or 'Leasing_SPK_Clean' not in _d_o.columns) else _d_o[_d_o['Leasing_SPK_Clean'] == lg_]
                            open_n_ = int((_d_o['Status_SPK_Clean'] == 'TERBUKA').sum()) if (not _d_o.empty and 'Status_SPK_Clean' in _d_o.columns) else 0
                            r_lm.append({'name': n_, 'open': open_n_, 'val': (p_c / p_l * 100.0) if p_l > 0 else (-1.0 if not has_l else 0.0), 'a': p_c, 'b': p_l, 'a_txt': f'{p_c:.1f}%', 'b_txt': f'{p_l:.1f}%',
                                         'label': (f'{p_c - p_l:+.1f} pt' if has_l else 'n/a'), 'extra': f'{p_l:.1f}%→{p_c:.1f}%',
                                         'tip': f"<b>{_esc(n_)}</b> — {ttl_}<br>Bulan ini <b>{p_c:.2f}%</b> (Disetujui {a_c:,} · Ditolak {r_c:,})<br>Bulan lalu <b>{p_l:.2f}%</b> (Disetujui {a_l:,} · Ditolak {r_l:,})<br>Terbuka <b>{open_n_:,}</b><br>Selisih <b>{p_c - p_l:+.1f} pt</b>"})
                        t_c, _a, _r = _jb_sl_acc_pct(sc_all, lg_); t_l, _a2, _r2 = _jb_sl_acc_pct(sl_all, lg_)
                        out_.append(bsg_chart_rank(ttl_, '', r_lm, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(t_c, t_l), split_a_txt=f'{t_c:.1f}%', split_b_txt=f'{t_l:.1f}%', scale_max=max([r_['val'] for r_ in r_lm] + [115.0]), total=f'{t_c - t_l:+.1f} pt', total_color=(BSG_GRN if t_c >= t_l else BSG_RED)))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                _dg_n = len(_jb_sp[_jb_sp['_jbk'].isin(_jb_up)]) if (not _jb_sp.empty and '_jbk' in _jb_sp.columns) else 0
                if _dg_n == 0:   # diagnosa bertahap: di langkah mana data SPK hilang
                    try:
                        _r0 = df_spk_alldlr if (df_spk_alldlr is not None) else pd.DataFrame()
                        _fl = FILTER_SM_LOG.get('SPK')
                        _t1 = f'① file SPK terbaca & lolos filter MDS/status = {len(_r0):,} baris' + (f" (filter salesman-Database: {_fl[0]:,} → {_fl[1]:,} baris; salesman dibuang: {sorted(_fl[2])[:10]})" if _fl else ' (filter salesman-Database tidak aktif)')
                        if len(_r0) and 'bulan' in _r0.columns:
                            _bt = _r0.groupby(['bulan', 'tahun']).size().sort_index(ascending=False).head(4)
                            _t2 = '② bulan-tahun di data: ' + ', '.join(f'{int(b_)}/{int(t_)}={n_:,}' for (b_, t_), n_ in _bt.items()) + f' (dashboard memakai {current_month}/{current_year}, tgl ≤ {tanggal_akhir})'
                            _m1 = _r0[(_r0['bulan'] == current_month) & (_r0['tahun'] == current_year) & (_r0['hari'] <= tanggal_akhir)]
                            _t3 = f'③ setelah filter bulan & tanggal = {len(_m1):,}'
                            _dl = sorted({str(x_) for x_ in _m1['Nama_Dealer_SPK'].unique()})[:8] if len(_m1) else sorted({str(x_) for x_ in _r0['Nama_Dealer_SPK'].unique()})[:8]
                            _t4 = f"④ dealer terpilih = '{_dd_dealer}', nama dealer di data SPK: {_dl}"
                        else: _t2 = _t3 = _t4 = '② kolom tanggal (bulan/hari) tidak terbentuk di data SPK — cek kolom F file SPK'
                        st.caption('⚠️ Diagnosa SPK (level ' + _dd_lvl + '): ' + ' → '.join([_t1, _t2, _t3, _t4]))
                    except Exception as _e_dg: st.caption(f'⚠️ Diagnosa SPK gagal: {type(_e_dg).__name__}: {_e_dg}')
                def _jb_sl_cap_btn():
                    """Baris tombol Copy / Download HD: memotret HANYA judul + kartu STU + SPK + ACC% (semua yang berada di atas tombol ini)."""
                    h_ = ('<div class="tb pn-btnrow"><button class="btn" onclick="pnCap(\'copy\',1)">📸 Copy STU · SPK · ACC% (HD)</button>'
                          '<button class="btn" onclick="pnCap(\'jpg\',1)">📥 Download JPG</button><span id="st2"></span></div>')
                    return (h_, '.cap .pn-btnrow{display:none}', 44)
                bsg_panel_table(df_sl_jb_i, df_sl_jb_f, kol_sl_jb, _NM_COL, '_acc_val', 'Jember_Analisa_SPK_Leasing', jdl_jb_sl, _jb_sl_stu_charts, (), layout='stackm', chart_cols='repeat(5,minmax(0,1fr))', bottom_fn=lambda: [_jb_sl_spk_lm(), _jb_sl_acc_lm(), _jb_sl_cap_btn(), _jb_sl_stu_pies(), _jb_sl_pies(), _jb_sl_acc()], bottom_cols='minmax(0,1fr)', no_table=True)   # tabel dihapus → 5 kartu STU vs LM → donut kontribusi leasing → ACC% per leasing → donut STU kredit
                st.caption('ℹ️ STU BAF / ADIRA / SOF / KREDIT / TOTAL = jumlah faktur bulan ini vs bulan lalu pada periode yang sama (1 s.d ' + str(tanggal_akhir) + '); angka di tengah = persen STU ÷ STU bulan lalu, judul kartu = pertumbuhan total. STU KREDIT = faktur non-cash; STU TOTAL = semua faktur. ACC % = Disetujui ÷ (Disetujui + Ditolak). SPK per leasing dari file SPK; STU per leasing dari file Faktur' + ('; khusus bulan ini, dealer grup SIP (SIP* + Sentral Yamaha Jember) diambil dari file Nota (1 baris Nota = 1 STU), bulan lalu tetap Faktur.' if _sl_src_nota else '.'))

                # ---- 6. FILTER LEASING → DONUT ACC BY DP & STU KREDIT BY TYPE ----
                _JB_LSG_OPT = ['ALL LEASING', 'BAF', 'ADIRA', 'SOF', 'IMFI']
                _jb_sep('6. ACC BY DP, STU KREDIT BY TYPE & REJECT REASON — PER LEASING')
                _jb_f1, _jb_f2 = st.columns([1, 3])
                with _jb_f1: jb_lsg_sel = st.selectbox('Filter Leasing', _JB_LSG_OPT, index=0, key='jb_lsg_filter', help='Berlaku untuk donut ACC by DP dan STU Kredit by Type di bawahnya.')
                def _jb_lsg_apply(d_, col_l, col_k=None):
                    if d_ is None or d_.empty or jb_lsg_sel == 'ALL LEASING': return d_
                    return d_[d_[col_l] == jb_lsg_sel] if col_l in d_.columns else d_.iloc[0:0]
                def _jb_num(v_):
                    if v_ is None or (isinstance(v_, float) and pd.isna(v_)): return None
                    if isinstance(v_, (int, float)): return float(v_)
                    t_ = re.sub(r'[^\d.,-]', '', str(v_))
                    if not t_ or t_ in ('-', '.', ','): return None
                    if ',' in t_ and '.' in t_:
                        dec_ = ',' if t_.rfind(',') > t_.rfind('.') else '.'
                        t_ = t_.replace('.' if dec_ == ',' else ',', '').replace(dec_, '.')
                    else:
                        for sp_ in (',', '.'):
                            if sp_ in t_:
                                t_ = t_.replace(sp_, '') if (t_.count(sp_) > 1 or len(t_.split(sp_)[-1]) == 3) else t_.replace(sp_, '.')
                    try: return float(t_)
                    except Exception: return None
                _JB_DP_IDX = 15   # DP Pricelist = file SPK kolom P (A=0 … P=15)
                if not _jb_sp.empty and _jb_sp.shape[1] > _JB_DP_IDX: st.caption(f'DP Pricelist = file SPK kolom P (header: **{_jb_sp.columns[_JB_DP_IDX]}**), SPK bulan ini berstatus DISETUJUI.')
                def _jb_dp_series(d_):
                    if d_ is None or d_.empty or d_.shape[1] <= _JB_DP_IDX: return pd.Series(dtype='object')
                    col_ = d_.iloc[:, _JB_DP_IDX]
                    return col_.apply(_jb_num), col_
                _JB_DP_CL = [('DP < 5 JT', '#2563EB'), ('DP 5 – 10 JT', '#12A150'), ('DP ≥ 10 JT', '#F97316')]
                def _jb_dp_cl(v_):   # cluster DP pricelist: < 5 jt | 5 jt s.d < 10 jt | ≥ 10 jt
                    if v_ is None or pd.isna(v_): return 'TANPA DP'
                    return _JB_DP_CL[0][0] if v_ < 5e6 else (_JB_DP_CL[1][0] if v_ < 10e6 else _JB_DP_CL[2][0])
                def _jb_dp_counts(d_):
                    """→ dict cluster → jumlah SPK disetujui (kolom P file SPK)."""
                    r_ = _jb_dp_series(d_)
                    if isinstance(r_, pd.Series) or d_ is None or d_.empty: return {}
                    nums_, _raw = r_
                    return nums_.apply(_jb_dp_cl).value_counts().to_dict()
                def _jb_acc_spk(up_):   # SPK bulan ini berstatus DISETUJUI milik grup dealer, sesuai filter leasing
                    s_c_ = _jb_sl_g(up_)[0]
                    if s_c_.empty or 'Status_SPK_Clean' not in s_c_.columns: return pd.DataFrame()
                    return _jb_lsg_apply(s_c_[s_c_['Status_SPK_Clean'] == 'DISETUJUI'], 'Leasing_SPK_Clean', '_jbk')
                def _jb_dp_pies():
                    out_ = []
                    for lb_, up_ in _jb_sl_grp:
                        cc_ = _jb_dp_counts(_jb_acc_spk(up_))
                        its_ = [(l_, int(cc_.get(l_, 0)), c_) for l_, c_ in _JB_DP_CL]
                        if int(cc_.get('TANPA DP', 0)) > 0: its_.append(('TANPA DP', int(cc_['TANPA DP']), '#CBD5E1'))
                        out_.append(bsg_chart_donut(f'ACC by DP — {_dd_totname}' if lb_ == 'TOTAL AREA' else f'ACC by DP — {lb_}', 'Porsi SPK disetujui per cluster DP pricelist', its_, 'ACC', parts=True, keep_zero=True))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                _TYPE_PAL = {'AT PREMIUM': '#2563EB', 'AT CLASSY ENTRY': '#12A150', 'AT CLASSY MID': '#0891B2', 'AT LPM': '#F97316', 'MOPED': '#DC2626', 'OTHERS': '#94A3B8'}
                def _jb_type_grp(d_):
                    if d_ is None or d_.empty: return pd.Series(dtype='object')
                    if 'Type_Clean' not in d_.columns: return pd.Series(['OTHERS'] * len(d_), index=d_.index)
                    return d_['Type_Clean'].where(d_['Type_Clean'].isin(['AT PREMIUM', 'AT CLASSY ENTRY', 'AT CLASSY MID', 'AT LPM', 'MOPED']), 'OTHERS')
                def _jb_type_pies():
                    out_ = []
                    for lb_, up_ in _jb_sl_grp:
                        f_c_, f_l_ = [_jb_lsg_apply(_jb_sl_kredit(x_), 'Leasing_Faktur_Clean', '_jb') for x_ in _jb_sl_gf(up_)]
                        vc_c, vc_l = _jb_type_grp(f_c_).value_counts(), _jb_type_grp(f_l_).value_counts()
                        its_ = [(t_, int(vc_c.get(t_, 0)), c_) for t_, c_ in _TYPE_PAL.items()]
                        pv_ = {t_: int(vc_l.get(t_, 0)) for t_ in _TYPE_PAL}
                        out_.append(bsg_chart_donut(f'STU Kredit by Type — {_dd_totname}' if lb_ == 'TOTAL AREA' else f'STU Kredit by Type — {lb_}', 'Porsi STU kredit per type', its_, 'STU kredit', parts=True, keep_zero=True, prev=pv_, prev_note=f'bulan lalu (1 s.d {tanggal_akhir_lm})'))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                def _jb_rej_df(d_):   # SPK berstatus DITOLAK (+ filter leasing); alasan = file SPK kolom S (Alasan_Reject_Clean)
                    if d_ is None or d_.empty or 'Status_SPK_Clean' not in d_.columns or 'Alasan_Reject_Clean' not in d_.columns: return pd.DataFrame()
                    return _jb_lsg_apply(d_[d_['Status_SPK_Clean'] == 'DITOLAK'], 'Leasing_SPK_Clean')
                def _jb_rej_pies():
                    """Donut Reject Reason: Total Area + MDS 4 kota. Urutan & warna alasan sama di kelima pie."""
                    dat_ = [(lb_, _jb_rej_df(_jb_sl_g(up_)[0]), _jb_rej_df(_jb_sl_g(up_)[1])) for lb_, up_ in _jb_sl_grp]
                    tot_ = {}
                    for _lb, d_c, _dl in dat_:
                        if not d_c.empty:
                            for k_, v_ in d_c['Alasan_Reject_Clean'].value_counts().items(): tot_[str(k_)] = tot_.get(str(k_), 0) + int(v_)
                    pal_ = {k_: BSG_PAL[i_ % len(BSG_PAL)] for i_, (k_, _v) in enumerate(sorted(tot_.items(), key=lambda t_: -t_[1]))}
                    out_ = []
                    for lb_, d_c, d_l in dat_:
                        ttl_ = f'Reject Reason — {_dd_totname}' if lb_ == 'TOTAL AREA' else f'Reject Reason — {lb_}'
                        if d_c.empty: out_.append(bsg_chart_donut(ttl_, '', [('Tidak ada reject', 0, '#64748B')], 'Reject', parts=True, keep_zero=True)); continue
                        vc_ = d_c['Alasan_Reject_Clean'].value_counts()
                        pv_ = {str(k_): int(v_) for k_, v_ in d_l['Alasan_Reject_Clean'].value_counts().items()} if not d_l.empty else {}
                        out_.append(bsg_chart_donut(ttl_, '', [(str(k_), int(v_), pal_.get(str(k_), '#64748B')) for k_, v_ in vc_.items()], 'Reject', parts=True, prev=pv_, prev_note=f'bulan lalu (1 s.d {tanggal_akhir_lm})'))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                bsg_panel_table(pd.DataFrame({'x': [1]}), pd.DataFrame({'x': [1]}), ['x'], 'x', 'x', 'Jember_ACC_DP_STU_Type', f'ACC BY DP, STU KREDIT BY TYPE & REJECT REASON — {jb_lsg_sel} (1 s.d {tanggal_akhir} {periode_bulan_tahun})', None, (), layout='stack', no_table=True, bottom_fn=lambda: [_jb_dp_pies(), _jb_type_pies(), _jb_rej_pies()], bottom_cols='minmax(0,1fr)')
                st.caption('ℹ️ ACC by DP = SPK bulan ini berstatus DISETUJUI per cluster DP pricelist (< 5 jt, 5 jt s.d < 10 jt, ≥ 10 jt). STU Kredit by Type = faktur non-cash per kelompok type. Reject Reason = alasan pada file SPK kolom S untuk SPK berstatus DITOLAK. SPK tunai dan batal tidak dihitung.')

            with jt_ty:   # sub-menu sendiri setelah SPK & LEASING (key panel 'Jember_Penjualan_By_Type' tetap → CREATE PPT tidak terpengaruh)
                # ---- 7. TABEL PENJUALAN BY TYPE (STU per dealer per kelompok type) ----
                jdl_jb_ty = f'7. PENJUALAN BY TYPE — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
                _jb_sep(jdl_jb_ty)
                _JB_TY = ['AT PREMIUM', 'AT CLASSY ENTRY', 'AT CLASSY MID', 'AT LPM', 'OTHERS']   # MOPED dan type lain masuk OTHERS agar jumlah baris = total STU dealer
                def _jb_ty_row(label, f_x):
                    if f_x is not None and not f_x.empty and 'Type_Clean' in f_x.columns: tg_ = f_x['Type_Clean'].where(f_x['Type_Clean'].isin(['AT PREMIUM', 'AT CLASSY ENTRY', 'AT CLASSY MID', 'AT LPM']), 'OTHERS')
                    else: tg_ = pd.Series(['OTHERS'] * (0 if (f_x is None or f_x.empty) else len(f_x)), dtype='object')
                    r_ = {_NM_COL: label}
                    for t_ in _JB_TY: r_[f'STU {t_}'] = int((tg_ == t_).sum())
                    r_['_tot'] = sum(r_[f'STU {t_}'] for t_ in _JB_TY)
                    return r_
                _jb_fk = lambda n_x: jb_f_c_sl[jb_f_c_sl['_jb'] == n_x.strip().upper()] if (jb_f_c_sl is not None and not jb_f_c_sl.empty and '_jb' in jb_f_c_sl.columns) else pd.DataFrame()
                df_ty_jb_i = pd.DataFrame([_jb_ty_row(n_, _jb_fk(n_)) for n_ in _jb_names])
                _jb_fk_t = jb_f_c_sl[jb_f_c_sl['_jb'].isin(_jb_up)] if (jb_f_c_sl is not None and not jb_f_c_sl.empty and '_jb' in jb_f_c_sl.columns) else pd.DataFrame()
                df_ty_jb_f = pd.concat([df_ty_jb_i, pd.DataFrame([_jb_ty_row(_dd_tot, _jb_fk_t)])], ignore_index=True)
                kol_ty_jb = [_NM_COL] + [f'STU {t_}' for t_ in _JB_TY]
                _jb_fl_ty = lambda n_x: jb_f_l[jb_f_l['_jb'] == n_x.strip().upper()] if (jb_f_l is not None and not jb_f_l.empty and '_jb' in jb_f_l.columns) else pd.DataFrame()
                df_ty_lm_jb = pd.DataFrame([_jb_ty_row(n_, _jb_fl_ty(n_)) for n_ in _jb_names])   # STU bulan lalu (periode sama) per dealer per type
                _ty_tot_lm = _jb_ty_row(_dd_tot, jb_f_l[jb_f_l['_jb'].isin(_jb_up)] if (jb_f_l is not None and not jb_f_l.empty and '_jb' in jb_f_l.columns) else pd.DataFrame())
                _TY_COPY_BTN = '<div class="rw-bar"><button class="btn" onclick="pnCapRow(\'copy\',this)">📸 Copy HD</button><span class="rw-st"></span></div>'   # tombol di dasar kartu STU
                _TY_ORDER = {}   # urutan baris per type (mengikuti kartu STU: vs LM terbaik → terburuk) → dipakai SEMUA kartu agar nama cukup ditulis sekali di kiri
                def _ty_reg(nm_t, r_lm):
                    _TY_ORDER[nm_t] = {r_['name']: i_ for i_, r_ in enumerate(sorted(r_lm, key=lambda x_: x_['val'], reverse=True))}
                    for r_ in r_lm: r_['n_w'] = 120   # nama hanya di kartu ini → kolom nama dilebarkan
                    return r_lm
                def _ty_ord(nm_t, r_lm):
                    o_ = _TY_ORDER.get(nm_t, {}); r_lm.sort(key=lambda x_: o_.get(x_['name'], 10 ** 6)); return r_lm
                def _jb_ty_charts():
                    """3 grafik (STU AT PREM | STU CLASSY | STU AT LPM): batang terbelah LM : STU per koordinator / counter. Diurut terbaik → terburuk."""
                    out_ = []
                    _jb_nk_ = lambda n_x: jb_n_c[jb_n_c['_jb'] == n_x.strip().upper()] if (jb_n_c is not None and not jb_n_c.empty and '_jb' in jb_n_c.columns) else pd.DataFrame()
                    df_ty_nt_i = pd.DataFrame([_jb_ty_row(n_, _jb_nk_(n_)) for n_ in _jb_names])   # NOTA per dealer/koor/salesman per type (periode sama dengan STU)
                    _nt_ty_ = _jb_ty_row(_dd_tot, jb_n_c[jb_n_c['_jb'].isin(_jb_up)] if (jb_n_c is not None and not jb_n_c.empty and '_jb' in jb_n_c.columns) else pd.DataFrame())   # total NOTA per type: periode 1 s.d tanggal akhir, dealer & kelompok type sama dengan STU
                    for t_, nm_t in FOKUS_TYPE_4:
                        k_ = f'STU {t_}'
                        r_lm = []
                        for i_ in range(len(df_ty_jb_i)):
                            nm_ = str(df_ty_jb_i.loc[i_, _NM_COL]); s_ = int(df_ty_jb_i.loc[i_, k_]); l_ = int(df_ty_lm_jb.loc[i_, k_])
                            if l_ > 0: r_lm.append({'name': nm_, 'val': s_ / l_ * 100.0, 'a': s_, 'b': l_, 'label': f'{s_ / l_ * 100.0 - 100.0:+.1f}%', 'extra': f'{l_:,}→{s_:,}', 'tip': f"<b>{_esc(nm_)}</b><br>{t_}: {s_:,} vs bulan lalu {l_:,}<br>Selisih <b>{s_ - l_:+,}</b> unit<br>Kenaikan <b>{s_ / l_ * 100.0 - 100.0:+.1f}%</b>"})
                            else: r_lm.append({'name': nm_, 'val': -1.0, 'a': s_, 'b': 0, 'label': 'n/a', 'extra': f'0→{s_:,}', 'tip': f"<b>{_esc(nm_)}</b><br>{t_}: {s_:,} · tidak ada pembanding bulan lalu"})
                        _nm_nt_ = {str(df_ty_jb_i.loc[i_, _NM_COL]): int(df_ty_nt_i.loc[i_, k_]) for i_ in range(len(df_ty_jb_i))}
                        for r_ in r_lm: r_['a_txt'] = f"{int(r_['a']):,} | {_nm_nt_.get(r_['name'], 0):,}"   # format STU | Nota
                        tot_s = int(df_ty_jb_f.iloc[-1][k_]); tot_l = int(_ty_tot_lm[k_]); lm_p = (tot_s / tot_l * 100.0) if tot_l > 0 else 100.0
                        out_.append((lambda c_: c_)(bsg_chart_rank(f'STU {nm_t}', '', _ty_reg(nm_t, r_lm), hide_names='first', foot_html=_TY_COPY_BTN, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(tot_s, tot_l), split_a_txt=f'{tot_s:,} | {int(_nt_ty_[k_]):,}', scale_max=max([r_['val'] for r_ in r_lm] + [115.0]), total=f'{lm_p - 100.0:+.1f}%', total_color=bsg_stat_color(lm_p, 100.0, 85.0))))
                    return out_
                def _jb_ty_dbq_df(up_):   # database bulan ini milik grup dealer
                    return _jb_db[_jb_db['_jbk'].isin(up_)] if (not _jb_db.empty and up_) else pd.DataFrame()
                # ---- Database BULAN LALU (periode sama, ikut pilihan Dealer / Koor / Salesman) ----
                _jb_db_lm = df_database_lm_alldlr.copy() if (df_database_lm_alldlr is not None and not df_database_lm_alldlr.empty and {'Nama_Dealer_Clean', 'hari', 'bulan', 'tahun'}.issubset(df_database_lm_alldlr.columns)) else pd.DataFrame()
                if not _jb_db_lm.empty:
                    _jb_db_lm = _jb_db_lm[(_jb_db_lm['bulan'] == last_month) & (_jb_db_lm['tahun'] == last_month_year) & (_jb_db_lm['hari'] <= tanggal_akhir_lm)]
                    _jb_db_lm = _dd_apply(_jb_db_lm, 'Nama_Dealer_Clean')
                    if _jb_db_lm is not None and not _jb_db_lm.empty: _jb_db_lm['_jbk'] = _dd_key(_jb_db_lm, 'Nama_Dealer_Clean')
                    else: _jb_db_lm = pd.DataFrame()
                _JB_TY3 = list(FOKUS_TYPE_4)   # sama dengan grafik STU per type (4 fokus)
                def _ty_dbsub(d_, keys_):   # database milik dealer / koor / salesman (keys_ = set kunci huruf besar)
                    return d_[d_['_jbk'].isin(keys_)] if (d_ is not None and not d_.empty and '_jbk' in d_.columns) else pd.DataFrame()
                def _ty_dbcnt(d_, t_):   # (jumlah DB, jumlah HOT) untuk type t_
                    if d_ is None or d_.empty: return 0, 0
                    m_ = (_jb_type_grp(d_) == t_)
                    hot_ = (d_['Data_Type_Clean'] == 'DEAL PROSPECT') if 'Data_Type_Clean' in d_.columns else pd.Series(False, index=d_.index)
                    return int(m_.sum()), int((m_ & hot_).sum())
                def _jb_ty_db_bars():
                    """3 grafik (DB AT PREM | DB CLASSY | DB AT LPM): batang terbelah LM : DB per dealer / koordinator / salesman (format sama dengan STU per type). Diurut terbaik → terburuk."""
                    out_ = []
                    for t_, nm_t in _JB_TY3:
                        r_lm = []
                        for nm_ in _jb_names:
                            u_ = {nm_.strip().upper()}
                            s_, _h = _ty_dbcnt(_ty_dbsub(_jb_db, u_), t_); l_, _h2 = _ty_dbcnt(_ty_dbsub(_jb_db_lm, u_), t_)
                            if l_ > 0: r_lm.append({'name': nm_, 'val': s_ / l_ * 100.0, 'a': s_, 'b': l_, 'label': f'{s_ / l_ * 100.0 - 100.0:+.1f}%', 'extra': f'{l_:,}→{s_:,}', 'tip': f"<b>{_esc(nm_)}</b><br>DB {t_}: {s_:,} vs bulan lalu {l_:,}<br>Selisih <b>{s_ - l_:+,}</b> DB<br>Kenaikan <b>{s_ / l_ * 100.0 - 100.0:+.1f}%</b>"})
                            else: r_lm.append({'name': nm_, 'val': -1.0, 'a': s_, 'b': 0, 'label': 'n/a', 'extra': f'0→{s_:,}', 'tip': f"<b>{_esc(nm_)}</b><br>DB {t_}: {s_:,} · tidak ada pembanding bulan lalu"})
                        tot_s, _th = _ty_dbcnt(_ty_dbsub(_jb_db, _jb_up), t_); tot_l, _th2 = _ty_dbcnt(_ty_dbsub(_jb_db_lm, _jb_up), t_); lm_p = (tot_s / tot_l * 100.0) if tot_l > 0 else 100.0
                        out_.append(bsg_chart_rank(f'DB {nm_t}', '', _ty_ord(nm_t, r_lm), keep_order=True, hide_names=True, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(tot_s, tot_l), scale_max=max([r_['val'] for r_ in r_lm] + [115.0]), total=f'{lm_p - 100.0:+.1f}%', total_color=bsg_stat_color(lm_p, 100.0, 85.0)))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 3}
                def _jb_ty_dbq_bars():
                    """3 grafik (DB Quality AT PREM | CLASSY | AT LPM): kiri = DB Quality bulan ini, kanan = bulan lalu (HOT PROSPECT ÷ Database type tsb); angka tengah = selisih poin / persentase vs LM."""
                    out_ = []
                    for t_, nm_t in _JB_TY3:
                        r_lm = []
                        for nm_ in _jb_names:
                            u_ = {nm_.strip().upper()}
                            n_c, h_c = _ty_dbcnt(_ty_dbsub(_jb_db, u_), t_); n_l, h_l = _ty_dbcnt(_ty_dbsub(_jb_db_lm, u_), t_)
                            p_c = (h_c / n_c * 100.0) if n_c else 0.0; p_l = (h_l / n_l * 100.0) if n_l else 0.0; has_l = n_l > 0
                            r_lm.append({'name': nm_, 'val': (p_c / p_l * 100.0) if p_l > 0 else (-1.0 if not has_l else 0.0), 'a': p_c, 'b': p_l, 'a_txt': f'{p_c:.1f}%', 'b_txt': f'{p_l:.1f}%',
                                         'label': (f'{p_c - p_l:+.1f} pt' if has_l else 'n/a'), 'extra': f'{p_l:.1f}%→{p_c:.1f}%',
                                         'tip': f"<b>{_esc(nm_)}</b> — DB Quality {t_}<br>Bulan ini <b>{p_c:.2f}%</b> (HOT {h_c:,} ÷ DB {n_c:,})<br>Bulan lalu <b>{p_l:.2f}%</b> (HOT {h_l:,} ÷ DB {n_l:,})<br>Selisih <b>{p_c - p_l:+.1f} pt</b>"})
                        n_c, h_c = _ty_dbcnt(_ty_dbsub(_jb_db, _jb_up), t_); n_l, h_l = _ty_dbcnt(_ty_dbsub(_jb_db_lm, _jb_up), t_)
                        t_c = (h_c / n_c * 100.0) if n_c else 0.0; t_l = (h_l / n_l * 100.0) if n_l else 0.0
                        out_.append(bsg_chart_rank(f'DB Quality {nm_t}', '', _ty_ord(nm_t, r_lm), keep_order=True, hide_names=True, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(t_c, t_l), split_a_txt=f'{t_c:.1f}%', split_b_txt=f'{t_l:.1f}%', scale_max=max([r_['val'] for r_ in r_lm] + [115.0]), total=f'{t_c - t_l:+.1f} pt', total_color=(BSG_GRN if t_c >= t_l else BSG_RED)))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 3}
                if df_database_lm_alldlr is None or df_database_lm_alldlr.empty: st.info('ℹ️ Database bulan lalu belum diunggah (menu 📁 UPLOAD FILE › Data Operasional Dealer › Database Bulan Lalu). Grafik DB & DB Quality per type tampil "n/a" untuk pembanding bulan lalu.')
                def _jb_ty_spk_charts():
                    """3 grafik (SPK AT PREM | SPK CLASSY | SPK AT LPM): batang terbelah LM : SPK per dealer / koordinator / salesman (format sama dengan STU & DB per type). Diurut terbaik → terburuk."""
                    _gc = {nm_: _jb_sl_g({nm_.strip().upper()}) for nm_ in _jb_names}
                    _gc = {nm_: (_jb_type_grp(c_), _jb_type_grp(l_)) for nm_, (c_, l_) in _gc.items()}
                    _tc, _tl = _jb_sl_g(_jb_up); _tgc, _tgl = _jb_type_grp(_tc), _jb_type_grp(_tl)
                    out_ = []
                    for t_, nm_t in _JB_TY3:
                        r_lm = []
                        for nm_ in _jb_names:
                            gc_, gl_ = _gc[nm_]; s_, l_ = int((gc_ == t_).sum()), int((gl_ == t_).sum())
                            if l_ > 0: r_lm.append({'name': nm_, 'val': s_ / l_ * 100.0, 'a': s_, 'b': l_, 'label': f'{s_ / l_ * 100.0 - 100.0:+.1f}%', 'extra': f'{l_:,}→{s_:,}', 'tip': f"<b>{_esc(nm_)}</b><br>SPK {t_}: {s_:,} vs bulan lalu {l_:,}<br>Selisih <b>{s_ - l_:+,}</b> SPK<br>Kenaikan <b>{s_ / l_ * 100.0 - 100.0:+.1f}%</b>"})
                            else: r_lm.append({'name': nm_, 'val': -1.0, 'a': s_, 'b': 0, 'label': 'n/a', 'extra': f'0→{s_:,}', 'tip': f"<b>{_esc(nm_)}</b><br>SPK {t_}: {s_:,} · tidak ada pembanding bulan lalu"})
                        tot_s, tot_l = int((_tgc == t_).sum()), int((_tgl == t_).sum()); lm_p = (tot_s / tot_l * 100.0) if tot_l > 0 else 100.0
                        out_.append(bsg_chart_rank(f'SPK {nm_t}', '', _ty_ord(nm_t, r_lm), keep_order=True, hide_names=True, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=(tot_s, tot_l), scale_max=max([r_['val'] for r_ in r_lm] + [115.0]), total=f'{lm_p - 100.0:+.1f}%', total_color=bsg_stat_color(lm_p, 100.0, 85.0)))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 3}
                def _jb_ty_acc_charts():
                    """3 grafik (ACC% AT PREM | CLASSY | AT LPM): kiri = ACC% bulan ini, kanan = ACC% bulan lalu (periode sama), ACC% = disetujui ÷ (disetujui + ditolak) per dealer / koordinator (kapos) / salesman; angka kanan label = selisih poin vs LM (format sama dengan DB Quality per type)."""
                    def _acc_cnt(d_, g_, t_):
                        if d_ is None or d_.empty or 'Status_SPK_Clean' not in d_.columns: return 0, 0, 0
                        m_ = (g_ == t_); st_ = d_['Status_SPK_Clean']
                        return int((m_ & (st_ == 'DISETUJUI')).sum()), int((m_ & (st_ == 'DITOLAK')).sum()), int((m_ & (st_ == 'TERBUKA')).sum())
                    def _pc(a_, r_): return (a_ / (a_ + r_) * 100.0) if (a_ + r_) > 0 else None
                    _fx = lambda v_: 'n/a' if v_ is None else f'{v_:.1f}%'
                    _gs = {}
                    for nm_ in _jb_names:
                        c_, l_ = _jb_sl_g({nm_.strip().upper()}); _gs[nm_] = (c_, _jb_type_grp(c_), l_, _jb_type_grp(l_))
                    _tc, _tl = _jb_sl_g(_jb_up); _tgc, _tgl = _jb_type_grp(_tc), _jb_type_grp(_tl)
                    out_ = []
                    for t_, nm_t in _JB_TY3:
                        r_lm = []
                        for nm_ in _jb_names:
                            sc_, gc_, sl_, gl_ = _gs[nm_]
                            a_, r_, o_ = _acc_cnt(sc_, gc_, t_); a0, r0, o0 = _acc_cnt(sl_, gl_, t_)
                            p_c, p_l = _pc(a_, r_), _pc(a0, r0)
                            tip_ = (f"<b>{_esc(nm_)}</b> — ACC% {t_}<br>Bulan ini <b>{_fx(p_c)}</b> (Disetujui {a_:,} · Ditolak {r_:,} · Terbuka {o_:,})<br>Bulan lalu <b>{_fx(p_l)}</b> (Disetujui {a0:,} · Ditolak {r0:,})<br>Ideal 50%"
                                    + (f"<br>Selisih <b>{p_c - p_l:+.1f} pt</b>" if (p_c is not None and p_l is not None) else ''))
                            if p_c is not None and p_l is not None:
                                r_lm.append({'name': nm_, 'val': 100.0 + (p_c - p_l), 'a': p_c, 'b': p_l, 'a_txt': _fx(p_c), 'b_txt': _fx(p_l), 'label': f'{p_c - p_l:+.1f} pt', 'extra': f'{p_l:.1f}%→{p_c:.1f}%', 'tip': tip_})
                            else:   # salah satu periode tanpa keputusan SPK (disetujui + ditolak = 0) → abu-abu n/a
                                r_lm.append({'name': nm_, 'val': -1.0, 'a': 0, 'b': 0, 'a_txt': _fx(p_c), 'b_txt': _fx(p_l), 'label': 'n/a', 'extra': f'{_fx(p_l)}→{_fx(p_c)}', 'tip': tip_})
                        ta_, tr_, _o = _acc_cnt(_tc, _tgc, t_); la_, lr_, _o2 = _acc_cnt(_tl, _tgl, t_)
                        t_c, t_l = _pc(ta_, tr_), _pc(la_, lr_)
                        both_ = (t_c is not None and t_l is not None)
                        out_.append(bsg_chart_rank(f'ACC% {nm_t}', '', _ty_ord(nm_t, r_lm), keep_order=True, hide_names=True, ideal=100.0, ideal_label='Sama dgn bln lalu', parts=True, split='lm', split_total=((t_c if both_ else 0.0), (t_l if both_ else 0.0)), split_a_txt=_fx(t_c), split_b_txt=_fx(t_l), scale_max=max([r_['val'] for r_ in r_lm] + [115.0]),
                                                   total=(f'{t_c - t_l:+.1f} pt' if both_ else _fx(t_c)), total_color=((BSG_GRN if t_c >= t_l else BSG_RED) if both_ else '#64748B')))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 3}
                def _jb_ty_grid():
                    """Susunan per type: baris 1 = AT PREMIUM, baris 2 = AT CLASSY ENTRY, baris 3 = AT CLASSY MID, baris 4 = AT LPM; tiap baris urut dari kiri: STU vs LM | DB vs LM | DB Q vs LM | SPK vs LM | ACC% vs LM."""
                    cols_ = [_jb_ty_charts(), _jb_ty_db_bars()['group'], _jb_ty_dbq_bars()['group'], _jb_ty_spk_charts()['group'], _jb_ty_acc_charts()['group']]
                    cols_ = [[c_ for c_ in col_ if c_] for col_ in cols_]
                    n_ = max([len(c_) for c_ in cols_] + [0])
                    if n_ == 0 or any(len(c_) != n_ for c_ in cols_): return {'group': [c_ for col_ in cols_ for c_ in col_], 'cols': 5, 'fixed': True}   # jaga-jaga bila ada grafik kosong
                    return {'group': [cols_[k_][r_] for r_ in range(n_) for k_ in range(5)], 'cols': 5, 'fixed': True, 'tpl': 'minmax(0,1.3fr) repeat(4,minmax(0,1fr))', 'row_labels': ([t_ for t_, _n in _JB_TY3] if n_ == len(_JB_TY3) else [])}
                bsg_panel_table(df_ty_jb_i, df_ty_jb_f, kol_ty_jb, _NM_COL, '_tot', 'Jember_Penjualan_By_Type', jdl_jb_ty, None, (), layout='stackm', bottom_fn=lambda: [_jb_ty_grid()], bottom_cols='minmax(0,1fr)', no_table=True)   # tabel dihapus; 4 baris type (AT PREMIUM, AT CLASSY ENTRY, AT CLASSY MID, AT LPM) x 5 kolom (STU, DB, DB Q, SPK, ACC% — semuanya vs bulan lalu)
                _jb_sep(f'PRODUK NAIK / TURUN vs BULAN LALU — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})')
                try:
                    _pdt_sel = lambda d_, t_: d_[d_['Type_Clean'] == t_] if (d_ is not None and not d_.empty and 'Type_Clean' in d_.columns) else pd.DataFrame()
                    _pdt_g = [(t_, c_, produk_naik_turun(_pdt_sel(jb_f_c, t_), _pdt_sel(jb_f_l, t_), df_faktur_all)) for t_, c_ in (('AT PREMIUM', '#2563EB'), ('AT CLASSY ENTRY', '#12A150'), ('AT CLASSY MID', '#0891B2'), ('AT LPM', '#F97316'))]
                    _pdt_ok = next((r_ for _, _, r_ in _pdt_g if r_ is not None), None)
                    if _pdt_ok is None: st.info('ℹ️ File Faktur tidak punya kolom AF (produk), sehingga perbandingan per produk tidak bisa dibuat.')
                    else:
                        _pdt_doc, _pdt_h = bsg_produk_panel(_pdt_g, f'PRODUK NAIK / TURUN vs BULAN LALU — {_dd_scope} (1 s.d {tanggal_akhir} {periode_bulan_tahun})', f'Produk_Naik_Turun_{_dd_scope}_Tgl_{tanggal_akhir}')
                        components.html(_pdt_doc, height=_pdt_h, scrolling=False)
                        st.caption(f'ℹ️ Produk = kolom AF file Faktur (judul "{_pdt_ok["h_produk"]}"), dikelompokkan per type. LM = jumlah faktur bulan lalu pada periode yang sama · STU = jumlah faktur bulan ini (1 s.d {tanggal_akhir}) · NAIK / TURUN = selisih STU − LM (hijau ▲ naik, merah ▼ turun). Klik baris produk untuk melihat warna (kolom F Faktur, judul "{_pdt_ok["h_warna"]}") dengan angka yang sama. Tombol Copy (HD) menyalin gambar sesuai kondisi baris yang sedang dibuka.')
                except Exception as _e_pdt: st.warning(f'Tabel produk naik / turun gagal ditampilkan: {_e_pdt}')
                st.caption('ℹ️ STU = jumlah faktur (kredit + cash) periode berjalan. STU OTHERS = semua type di luar AT PREMIUM, AT CLASSY ENTRY, AT CLASSY MID, AT LPM (termasuk MOPED). Baris diurut terbaik → terburuk menurut STU vs LM (urutan sama di semua grafik; nama ditulis sekali di grafik STU; angka di batang STU = STU | Nota, Nota = jumlah baris file Nota pada type & periode yang sama); vs LM = STU ÷ STU bulan lalu periode sama. DB per type & DB Quality per type = per dealer / koordinator / salesman vs Database bulan lalu (periode tanggal sama, dari file Database Bulan Lalu di menu UPLOAD FILE); DB Quality = Database HOT PROSPECT (Data Type DEAL PROSPECT) ÷ total Database type tsb. SPK per type = jumlah SPK bulan ini vs SPK bulan lalu (periode tanggal sama). ACC% per type = SPK disetujui ÷ (disetujui + ditolak) dari file SPK, bulan ini vs bulan lalu (selisih dalam poin; ideal 50%). Semua grafik per dealer / koordinator / salesman sesuai pilihan.')
                for _el_lb, _el_n, _el_nm in _EMP_DROP_LOG: st.caption(f'ℹ️ {_el_lb}: {_el_n:,} baris dibuang dari perhitungan karena nama salesman tidak ada di file Employee — ' + ', '.join(_el_nm[:8]) + (f' (+{len(_el_nm) - 8} lainnya)' if len(_el_nm) > 8 else ''))   # paling bawah sub menu Penjualan (di luar panel → tidak ikut tombol copy)

            with jt_mp:
                # ---- 8. TABEL MAN POWER MDS JEMBER + grafik MP Health / Prod Health + pie grading ----
                _dd_mp_ttl = (_dd_scope if _dd_lvl == 'dealer' else _dd_scope)
                jdl_jb_mp = f'MAN POWER {_dd_mp_ttl} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'
                _jb_sep(jdl_jb_mp)
                kol_mp_jb = [_NM_COL, 'TARGET DEALER', 'RESULT STU', 'JUMLAH MP', 'PRODUCTIVITY', 'TARGET STU MP', 'MP HEALTH', 'KEKURANGAN MP', 'PROD HEALTH']
                def _jb_mp_row(label, tg_dlr, stu_n, mp_set):
                    n_mp = len(mp_set)
                    tg_mp = int(sum(safe_int(get_auto_sales_target(sm_)) for sm_ in mp_set))   # Target STU MP = total target semua salesman (MP) dealer tsb
                    prod_ = (stu_n / n_mp) if n_mp > 0 else 0.0                                   # Productivity = Result STU / Jumlah MP
                    tg_per_mp = (tg_mp / n_mp) if n_mp > 0 else 0.0                               # target rata-rata per MP
                    mph_ = (tg_mp / tg_dlr * 100.0) if tg_dlr > 0 else 0.0                        # MP Health = Target STU MP / Target Dealer
                    prh_ = (prod_ / tg_per_mp * 100.0) if tg_per_mp > 0 else 0.0                  # Productivity Health = Productivity / (Target STU MP / Jumlah MP)
                    kur_ = int(math.ceil((tg_dlr * 1.20 - tg_mp) / 2.0)) if (tg_dlr * 1.20 - tg_mp) > 0 else 0
                    if str(label).strip().upper().startswith('COUNTER'): kur_ = 0   # semua COUNTER: Kekurangan MP selalu 0 (total di baris bawah ikut menyesuaikan)
                    # Kekurangan MP = (Target Dealer x 120% - Target STU MP) / 2, dibulatkan ke atas (sama dgn Ringkasan Perform: Man Power)
                    return {_NM_COL: label, 'TARGET DEALER': int(tg_dlr), 'RESULT STU': int(stu_n), 'JUMLAH MP': n_mp, 'PRODUCTIVITY': f'{prod_:.2f}', 'TARGET STU MP': tg_mp, 'MP HEALTH': f'{mph_:.2f}%', 'KEKURANGAN MP': kur_, 'PROD HEALTH': f'{prh_:.2f}%', '_mph': mph_, '_prh': prh_, '_prod': prod_}
                def _jb_mp_set(up_):   # MP = salesman unik yang mengisi database (sama dgn kolom MP di Tabel Proses Kerja)
                    d_ = _jb_db[_jb_db['_jbk'].isin(up_)] if (not _jb_db.empty and up_ and 'Salesman_Clean' in _jb_db.columns) else pd.DataFrame()
                    return set(str(v_) for v_ in d_['Salesman_Clean'].dropna().unique() if str(v_).strip() and str(v_).strip().upper() not in ('NAN', 'NONE', 'TOTAL')) if not d_.empty else set()
                _tg_by_dlr = {str(r_[kol_nm_jb]).strip().upper(): safe_int(r_['TARGET']) for _, r_ in df_jb.iterrows()}
                _stu_by_dlr = {str(r_[kol_nm_jb]).strip().upper(): safe_int(r_['STU']) for _, r_ in df_jb.iterrows()}
                df_mp_jb_i = pd.DataFrame([_jb_mp_row(n_, _tg_by_dlr.get(n_.strip().upper(), 0), _stu_by_dlr.get(n_.strip().upper(), 0), _jb_mp_set({n_.strip().upper()})) for n_ in _jb_names])
                df_mp_jb_f = pd.concat([df_mp_jb_i, pd.DataFrame([_jb_mp_row(_dd_tot, int(df_mp_jb_i['TARGET DEALER'].sum()), int(df_mp_jb_i['RESULT STU'].sum()), _jb_mp_set(_jb_up))])], ignore_index=True)
                df_mp_jb_f.loc[df_mp_jb_f.index[-1], 'KEKURANGAN MP'] = int(df_mp_jb_i['KEKURANGAN MP'].sum())   # total = jumlah kekurangan MP seluruh koordinator / counter (ditotal ke bawah)
                _mp_koor_lvl = bool(_dd_lvl == 'sales' and _dd_koor)   # level Koordinator terpilih: target hanya di baris total (angka MASTER TARGET koordinator)
                if _mp_koor_lvl:
                    _tr_ = _jb_mp_row(_dd_tot, int(master_kpi_stu_target(_dd_koor)), int(df_mp_jb_i['RESULT STU'].sum()), _jb_mp_set(_jb_up))
                    for k_, v_ in _tr_.items(): df_mp_jb_f.loc[df_mp_jb_f.index[-1], k_] = v_   # baris total memakai target koordinator dari MASTER TARGET
                    for c_ in ('TARGET DEALER', 'MP HEALTH', 'KEKURANGAN MP'):   # baris salesman: kolom ini dikosongkan
                        df_mp_jb_i[c_] = ''
                        df_mp_jb_f[c_] = df_mp_jb_f[c_].astype(object); df_mp_jb_f.loc[df_mp_jb_f.index[:-1], c_] = ''
                def _jb_mp_charts():
                    """Grafik di kanan tabel: MP Health (ideal 120%) | Productivity Health (ideal 80%). Diurut terbaik → terburuk."""
                    out_ = []
                    _mini_mp = lambda c_, n_: (c_[0], c_[1], 62 + 17 * n_ + 22 + 40) if c_ else None
                    tot_ = df_mp_jb_f.iloc[-1]
                    for ttl_, key_, ideal_, note_, tip_ in [('MP Health', '_mph', 120.0, 'Rumus: Target STU MP ÷ Target Dealer × 100%', lambda r_: f"Target STU MP {int(r_['TARGET STU MP']):,} ÷ Target Dealer {int(r_['TARGET DEALER']):,}"),
                                                     ('Productivity Health', '_prh', 80.0, 'Rumus: Productivity ÷ (Target STU MP ÷ Jumlah MP) × 100%; Productivity = Result STU ÷ Jumlah MP', lambda r_: f"Productivity {r_['PRODUCTIVITY']} ÷ Target/MP ({int(r_['TARGET STU MP']):,} ÷ {int(r_['JUMLAH MP'])} MP)")]:
                        if _mp_koor_lvl and key_ == '_mph': continue   # level Koordinator: MP Health per salesman tidak relevan (target hanya di baris total)
                        rws_ = [{'name': str(r_[_NM_COL]), 'val': float(r_[key_]), 'label': f'{float(r_[key_]):.1f}%', 'tip': f"<b>{_esc(str(r_[_NM_COL]))}</b><br>{ttl_} <b>{float(r_[key_]):.2f}%</b><br>{tip_(r_)}"} for _, r_ in df_mp_jb_i.iterrows()]
                        tv_ = float(tot_[key_])
                        out_.append(_mini_mp(bsg_chart_rank(ttl_, '', rws_, ideal=ideal_, note=note_, parts=True, total=f'{tv_:.1f}%', total_color=bsg_stat_color(tv_, ideal_, ideal_ * 0.85)), len(rws_)))
                    return out_
                _EMP_GRD = [('PLATINUM', '#2563EB'), ('GOLD', '#F59E0B'), ('TRAINING', '#94A3B8')]
                def _jb_emp_grade_map():
                    """Grading salesman dari file Master Employee (kolom C = Nama, kolom F = Posisi: PLATINUM / GOLD / TRAINING)."""
                    m_ = {}
                    try:
                        if path_employee and os.path.exists(path_employee):
                            df_e_ = xl_any(path_employee, header=None)
                            if df_e_.shape[1] >= 6:
                                for nm_, pos_ in zip((clean_str(v__) for v__ in df_e_.iloc[:, 2].tolist()), (clean_str(v__) for v__ in df_e_.iloc[:, 5].tolist())):
                                    g_ = next((g__ for g__, _c in _EMP_GRD if g__ in pos_), None)
                                    if nm_ and g_: m_[alnum_str(nm_)] = g_
                    except Exception: pass
                    return m_
                def _jb_mp_grade_pies():
                    """Pie kontribusi grading MP (counter tidak dihitung): Total Area + MDS 4 kota."""
                    gm_ = _jb_emp_grade_map(); out_ = []
                    for lb_, up_ in _jb_sl_grp:
                        cnt_ = {g_: 0 for g_, _c in _EMP_GRD}
                        for sm_ in _jb_mp_set(up_):
                            if is_counter_personnel(sm_): continue
                            g_ = gm_.get(alnum_str(clean_str(sm_)))
                            if g_: cnt_[g_] += 1
                        out_.append(bsg_chart_donut(f'Grading MP — {_dd_totname}' if lb_ == 'TOTAL AREA' else f'Grading MP — {lb_}', '', [(g_, cnt_[g_], c_) for g_, c_ in _EMP_GRD], 'MP', parts=True, keep_zero=True))
                    return {'group': [c_ for c_ in out_ if c_], 'cols': 5}
                _mp_note_html = ''   # note Man Power (sama dgn item Man Power di badge Ringkasan Perform Dealer) — hanya dealer yang punya koordinator
                if _dd_lvl == 'koor' and _mp_note_box.get('b5') and any(not str(n_).strip().upper().startswith('COUNTER') for n_ in df_mp_jb_i[_NM_COL]):
                    _mp_note_html = f'<div style="background:#FFFFFF;border:1px solid #8FA8F0;border-left:4px solid {_mp_note_box["c5"]};border-radius:8px;padding:6px 10px;font-size:12px;color:#1E3A8A;line-height:1.4;">'\
                                    f'<span style="font-weight:800;color:{_mp_note_box["c5"]};">👷 Man Power</span>&nbsp; {_mp_note_box["b5"]}</div>'
                bsg_panel_table(df_mp_jb_i, df_mp_jb_f, kol_mp_jb, _NM_COL, '_mph', 'Jember_Man_Power_MDS', jdl_jb_mp, _jb_mp_charts, (), layout='sidecmx', chart_cols=('repeat(1,minmax(0,1fr))' if _mp_koor_lvl else 'repeat(2,minmax(0,1fr))'), grid_cols='max-content minmax(0,1fr)', bottom_fn=lambda: [_jb_mp_grade_pies()], bottom_cols='minmax(0,1fr)', note_html=_mp_note_html)
                st.caption('ℹ️ Result STU = STU dealer periode berjalan. Productivity = Result STU ÷ Jumlah MP. MP Health = Target STU MP ÷ Target Dealer (ideal 120%). Productivity Health = Productivity ÷ (Target STU MP ÷ Jumlah MP) (ideal 80%). Grading MP dari file Master Employee kolom Posisi (PLATINUM / GOLD / TRAINING); counter tidak dihitung dan MP yang posisinya bukan ketiga grade itu tidak masuk pie.')
            if jt_rt is not None:   # ⭐ DEALER RATING: My Yamaha Dealer Rating (MYDR) — registrasi rating konsumen faktur (dipindah dari tabel Analisa/Detail Salesman)
                with jt_rt:
                    st.markdown('<div class="section-title">⭐ Y ON DEALER RATING &amp; GOOGLE REVIEW DEALER</div>', unsafe_allow_html=True)   # satu judul untuk seluruh sub menu
                    jdl_rev_unreg = f'TABEL KONSUMEN BELUM REGISTRASI RATING (MYDR) — {_dd_lbl} (1 s.d {tanggal_akhir} {periode_bulan_tahun})'   # tetap dipakai sebagai judul internal tabel
                    if not jb_f_c.empty and 'Status_Registrasi_Rating' in jb_f_c.columns:
                        tot_stu_dlr = len(jb_f_c)
                        df_sudah_reg = jb_f_c[jb_f_c['Status_Registrasi_Rating'] == 'SUDAH REGISTRASI'].copy()
                        df_belum_reg = jb_f_c[jb_f_c['Status_Registrasi_Rating'] == 'BELUM REGISTRASI'].copy()
                        jml_sudah, jml_belum = len(df_sudah_reg), len(df_belum_reg)
                        pct_reg_dlr = (jml_sudah / tot_stu_dlr * 100.0) if tot_stu_dlr > 0 else 0.0
                        st.markdown(f'''<div class="unmapped-sales-box" style="border-left-color:#0891B2; background:linear-gradient(90deg, rgba(0,229,255,0.10) 0%, #1E3A8A 100%); margin-bottom:10px;">
                        📊 <b>Rekapitulasi Status Registrasi Rating (MYDR) — {_dd_lbl}:</b> Total Faktur (STU): <b>{tot_stu_dlr} Konsumen</b> &nbsp;|&nbsp;
                        <span style="color:#12A150;font-weight:800;">✅ Sudah Registrasi: {jml_sudah} Konsumen ({pct_reg_dlr:.1f}%)</span> &nbsp;|&nbsp;
                        <span style="color:#E0115F;font-weight:800;">⚠️ Belum Registrasi: {jml_belum} Konsumen ({100.0 - pct_reg_dlr:.1f}%)</span>
                    </div>''', unsafe_allow_html=True)
                        try: _rt_c = _dd_apply(df_rating, 'Nama_Dealer_Clean')   # baris file Rating pada scope yang sama (untuk Y On Daily Rating)
                        except Exception: _rt_c = None
                        if _dd_lvl == 'dealer':   # Sub Area dipilih → daftar per DEALER + batang Google Review vs Target
                            _gv_ = []
                            for _dn_ in df_jb[kol_nm_jb].astype(str).tolist():
                                _rw_ = get_dealer_master_row(_dn_)
                                if not (_rw_.get('T. G REV') or _rw_.get('R. G REV')):
                                    _mk_ = next((k_ for k_ in _kpi_dealers() if _nrm_dlr(k_) == _nrm_dlr(_dn_)), None)
                                    _rw_ = get_dealer_master_row(_mk_) if _mk_ else _rw_
                                _gv_.append((_dn_, safe_int(_rw_.get('T. G REV')), safe_int(_rw_.get('R. G REV'))))
                            _my_ = []
                            _sz_ = jb_f_c.groupby('_jb').size().to_dict(); _sd_ = jb_f_c[jb_f_c['Status_Registrasi_Rating'] == 'SUDAH REGISTRASI'].groupby('_jb').size().to_dict()
                            for _dn_ in df_jb[kol_nm_jb].astype(str).tolist():
                                _k_ = str(_dn_).strip().upper(); _rw_ = get_dealer_master_row(_dn_)
                                _t_my = safe_int(_rw_.get('T. MYDR')) or int(round(_sz_.get(_k_, 0) * 0.40))   # target MYDR = 40% STU bila belum ada di MASTER KPI
                                _my_.append((_dn_, _t_my, int(_sd_.get(_k_, 0))))
                            bsg_safe(bsg_render_reg_panel, jml_sudah, jml_belum, jb_f_c, _dd_lbl, by_col='_jb', by_label='Dealer', max_rows=max(1, int(jb_f_c['_jb'].nunique())), grev=_gv_, mydr=_my_, rt_c=_rt_c, label="Grafik registrasi")
                        else:   # dealer tertentu dipilih → tambah batang Google Review dealer tsb vs target
                            _dn1_ = str(_dd_dealer or '').strip(); _gv1_ = None
                            if _dn1_ and _dn1_ != 'SEMUA DEALER':
                                _rw1_ = get_dealer_master_row(_dn1_)
                                if not (_rw1_.get('T. G REV') or _rw1_.get('R. G REV')):
                                    _mk1_ = next((k_ for k_ in _kpi_dealers() if _nrm_dlr(k_) == _nrm_dlr(_dn1_)), None)
                                    _rw1_ = get_dealer_master_row(_mk1_) if _mk1_ else _rw1_
                                _gv1_ = [(_dn1_, safe_int(_rw1_.get('T. G REV')), safe_int(_rw1_.get('R. G REV')))]
                            _rk_kw = dict(by_col='Salesman_Clean', by_label='Salesman', max_rows=max(1, min(12, int(jb_f_c['Salesman_Clean'].nunique())))) if (_dd_nokoor and 'Salesman_Clean' in jb_f_c.columns) else {}   # dealer TANPA koordinator → kotak 'Y On Dealer Rating' menampilkan nama-nama salesman
                            bsg_safe(bsg_render_reg_panel, jml_sudah, jml_belum, jb_f_c, _dd_lbl, grev=_gv1_, rt_c=_rt_c, label="Grafik registrasi", **_rk_kw)

                        if not df_belum_reg.empty:
                            _kr_nm = lambda x_: clean_str(x_) or '-'
                            _kr_cnt = df_belum_reg['Koor'].map(_kr_nm).value_counts() if 'Koor' in df_belum_reg.columns else pd.Series(dtype=int)
                            _kr_all = 'SEMUA KOORDINATOR / COUNTER'
                            _kr_opts = [_kr_all] + sorted(_kr_cnt.index.tolist())
                            _kr_sel = st.selectbox('👤 Pilih Koordinator / Counter:', _kr_opts, key=f'rt_koor_sel_{_dd_dealer}_{_dd_grp}_{_dd_lvl}', format_func=lambda x_: x_ if x_ == _kr_all else f'{x_} — {int(_kr_cnt.get(x_, 0))} belum registrasi')
                            _jb_f_view = jb_f_c
                            if _kr_sel != _kr_all and 'Koor' in df_belum_reg.columns:
                                df_belum_reg = df_belum_reg[df_belum_reg['Koor'].map(_kr_nm) == _kr_sel].copy()
                                _jb_f_view = jb_f_c[jb_f_c['Koor'].map(_kr_nm) == _kr_sel]
                            df_belum_reg = df_belum_reg.sort_values(by=['Tanggal_Parsed', 'Salesman_Clean', 'Nama_Konsumen_Clean'], ascending=[True, True, True]).reset_index(drop=True)
                            rows_unreg = []
                            for idx_u, r_u in df_belum_reg.iterrows():
                                tgl_str = r_u['Tanggal_Parsed'].strftime('%d/%m/%Y') if (pd.notna(r_u.get('Tanggal_Parsed')) and hasattr(r_u.get('Tanggal_Parsed'), 'strftime')) else '-'
                                nm_kons = clean_str(r_u.get('Nama_Konsumen_Clean', '')) or '-'
                                no_hp = clean_str(r_u.get('No_HP_Clean', '')) or '-'
                                tp_unit = clean_str(r_u.get('Tipe_Unit_Display', '')) or clean_str(r_u.get('Type_Clean', '')) or '-'
                                lsg_u = clean_str(r_u.get('Leasing_Faktur_Clean', '')) or '-'
                                sm_u = clean_str(r_u.get('Salesman_Clean', '')) or '-'
                                kr_u = clean_str(r_u.get('Koor', '')) or '-'
                                st_u = clean_str(r_u.get('Status_Registrasi_Rating', 'BELUM REGISTRASI'))
                                rows_unreg.append({
                                    'NO': idx_u + 1,
                                    'TGL FAKTUR': tgl_str,
                                    'NAMA KONSUMEN': nm_kons,
                                    'NO. HP': no_hp,
                                    'TIPE UNIT': tp_unit,
                                    'PEMBAYARAN': lsg_u,
                                    'NAMA SALESMAN': sm_u,
                                    'KOORDINATOR': kr_u,
                                    'STATUS REGISTRASI': st_u,
                                    '_sort_val': 0.0
                                })
                            df_unreg_items = pd.DataFrame(rows_unreg)
                            tot_unreg_row = {
                                'NO': 'TOTAL',
                                '_summary': f'TOTAL STU: {tot_stu_dlr} KONSUMEN &nbsp;|&nbsp; SUDAH REGISTRASI: {jml_sudah} &nbsp;|&nbsp; BELUM REGISTRASI: {jml_belum} &nbsp;|&nbsp; CAPAIAN: {pct_reg_dlr:.1f}%' + ('' if _kr_sel == _kr_all else f' &nbsp;|&nbsp; DITAMPILKAN: {_kr_sel} ({len(df_unreg_items)} KONSUMEN BELUM REGISTRASI)'),
                                '_sort_val': 0.0
                            }
                            kol_unreg = ['NO', 'TGL FAKTUR', 'NAMA KONSUMEN', 'NO. HP', 'TIPE UNIT', 'PEMBAYARAN', 'NAMA SALESMAN', 'KOORDINATOR', 'STATUS REGISTRASI']
                            df_unreg_full = pd.concat([df_unreg_items, pd.DataFrame([tot_unreg_row])], ignore_index=True)
                            render_compact_html_table(df_unreg_items, df_unreg_full, kol_unreg, 'NO', '_sort_val', key_suffix=f'Review_6_Belum_Registrasi_{_dd_lbl}', title_text=jdl_rev_unreg, wrap_first='all')

                            with st.expander(f"📋 Lihat Seluruh Data Faktur ({tot_stu_dlr} Konsumen: Sudah & Belum Registrasi) — {_dd_lbl}"):
                                all_f_rows = []
                                for idx_a, r_a in _jb_f_view.sort_values(by=['Status_Registrasi_Rating', 'Tanggal_Parsed', 'Nama_Konsumen_Clean']).reset_index(drop=True).iterrows():
                                    tgl_a = r_a['Tanggal_Parsed'].strftime('%d/%m/%Y') if (pd.notna(r_a.get('Tanggal_Parsed')) and hasattr(r_a.get('Tanggal_Parsed'), 'strftime')) else '-'
                                    all_f_rows.append({
                                        'NO': idx_a + 1,
                                        'TGL FAKTUR': tgl_a,
                                        'NAMA KONSUMEN': clean_str(r_a.get('Nama_Konsumen_Clean', '')) or '-',
                                        'NO. HP': clean_str(r_a.get('No_HP_Clean', '')) or '-',
                                        'TIPE UNIT': clean_str(r_a.get('Tipe_Unit_Display', '')) or '-',
                                        'PEMBAYARAN': clean_str(r_a.get('Leasing_Faktur_Clean', '')) or '-',
                                        'NAMA SALESMAN': clean_str(r_a.get('Salesman_Clean', '')) or '-',
                                        'KOORDINATOR': clean_str(r_a.get('Koor', '')) or '-',
                                        'STATUS REGISTRASI': clean_str(r_a.get('Status_Registrasi_Rating', ''))
                                    })
                                st.dataframe(pd.DataFrame(all_f_rows), hide_index=True, use_container_width=True)
                        else:
                            st.success(f'🎉 Luar Biasa! Seluruh konsumen faktur ({tot_stu_dlr} konsumen) di {_dd_lbl} SUDAH melakukan registrasi rating (MYDR).')
                    else:
                        st.info(f'ℹ️ Belum ada data Faktur untuk dealer {_dd_lbl} pada periode ini.')

bsg_ppt_job_step()   # CREATE PPT: simpan panel tahap ini & lanjut ke tahap berikut (rerun) / siapkan tombol UNDUH
if menu_pilihan == DEALER_TAB and jt_mkt is not None:   # sub menu Market Overview & Digital Content: hanya untuk 7 dealer SIP terdaftar (DEALER_LOKASI), tampil setelah dealer dipilih
    _mk_ok = bool(_dd_picked and _dd_dealer != 'SEMUA DEALER' and _lokasi_dealer(_dd_dealer))
    for _mk_tab, _mk_fn, _mk_nm in ((jt_mkt, render_market_overview, 'Market Overview'), (jt_dc, render_digital_content, 'Digital Content')):
        with _mk_tab:
            if _mk_ok:
                try: _mk_fn(_dd_dealer)
                except Exception as _mk_e: st.warning(f'⚠️ {_mk_nm} belum bisa ditampilkan ({type(_mk_e).__name__}: {_mk_e}).')
_an_inline = bool(menu_pilihan == DEALER_TAB and IS_SPV and jt_an_tab is not None)   # Analisa dirender langsung di dalam tab Dashboard Dealer (tanpa halaman perantara)
if _an_inline and not (_dd_picked and _dd_dealer != 'SEMUA DEALER'):   # belum ada dealer dipilih → jangan render analisa (hemat proses, tidak menghitung semua dealer)
    with jt_an_tab: st.info('ℹ️ Pilih nama dealer pada drop box **🏢 Pilih Dealer** di atas untuk menampilkan Analisa Problem & Perbaikan.')
    _an_inline = False
if _an_inline:   # Analisa Problem & Perbaikan (kode akses SPV); pilihan diambil langsung dari dropdown Dashboard Dealer
    _an_cm = jt_an_tab; _an_cm.__enter__()
    dlr_pil, dlr_list, koor_pil, sales_pil = _dd_dealer, [_dd_dealer], _dd_koor, _dd_sales
    if koor_pil: dlr_pil = f'{dlr_pil} — {koor_pil}'   # label judul tabel, key widget & cache AI ikut berubah per koordinator/counter
    if sales_pil: dlr_pil = f'{dlr_pil} — {sales_pil}'   # idem untuk salesman terpilih

    saved_td, saved_tk = load_json(TARGET_DEALER_FILE), load_json(TARGET_KOOR_FILE)
    for _d_t in dlr_list:   # dealer di luar 7 SIP inti (mis. SENTRAL YAMAHA): target = T. STU di MASTER KPI
        if not safe_int(saved_td.get(_d_t, 0)):
            try: saved_td[_d_t] = master_kpi_dealer_target(_d_t)
            except Exception: pass
    cd_nota = 'Nama Dealer' if (df_nota is not None and 'Nama Dealer' in df_nota.columns) else 'Dealer'

    f_all = df_faktur[df_faktur['Nama Dealer'].isin(dlr_list)] if (df_faktur is not None and 'Nama Dealer' in df_faktur.columns) else pd.DataFrame()
    f_c = df_fak_curr_g[df_fak_curr_g['Nama Dealer'].isin(dlr_list)] if not df_fak_curr_g.empty else pd.DataFrame()
    f_l = df_fak_lm_g[df_fak_lm_g['Nama Dealer'].isin(dlr_list)] if not df_fak_lm_g.empty else pd.DataFrame()
    n_all = df_nota[df_nota[cd_nota].isin(dlr_list)] if (df_nota is not None and cd_nota in df_nota.columns) else pd.DataFrame()
    n_c = df_nota_curr_g[df_nota_curr_g[cd_nota].isin(dlr_list)] if not df_nota_curr_g.empty else pd.DataFrame()
    n_t = df_nota_tod_g[df_nota_tod_g[cd_nota].isin(dlr_list)] if not df_nota_tod_g.empty else pd.DataFrame()
    db_all = df_database[df_database['Nama_Dealer_Clean'].isin(dlr_list)] if (df_database is not None and 'Nama_Dealer_Clean' in df_database.columns) else pd.DataFrame()
    db_c = df_db_curr_g[df_db_curr_g['Nama_Dealer_Clean'].isin(dlr_list)] if not df_db_curr_g.empty else pd.DataFrame()
    s_all = df_spk[df_spk['Nama_Dealer_SPK'].isin(dlr_list)] if (df_spk is not None and 'Nama_Dealer_SPK' in df_spk.columns) else pd.DataFrame()
    s_c = df_spk_curr_g[df_spk_curr_g['Nama_Dealer_SPK'].isin(dlr_list)] if not df_spk_curr_g.empty else pd.DataFrame()
    s_l = df_spk_lm_g[df_spk_lm_g['Nama_Dealer_SPK'].isin(dlr_list)] if not df_spk_lm_g.empty else pd.DataFrame()

    if koor_pil:   # filter seluruh data tab STU hanya untuk Koordinator / Counter terpilih
        def _kfilt(df_x, col_x): return df_x[df_x[col_x] == koor_pil] if (df_x is not None and not df_x.empty and col_x in df_x.columns) else (df_x if df_x is None else df_x.iloc[0:0])
        f_all, f_c, f_l = _kfilt(f_all, 'Koor'), _kfilt(f_c, 'Koor'), _kfilt(f_l, 'Koor')
        n_all, n_c, n_t = _kfilt(n_all, 'Koor'), _kfilt(n_c, 'Koor'), _kfilt(n_t, 'Koor')
        db_all, db_c = _kfilt(db_all, 'Koor'), _kfilt(db_c, 'Koor')
        s_all, s_c, s_l = _kfilt(s_all, 'Koor_SPK'), _kfilt(s_c, 'Koor_SPK'), _kfilt(s_l, 'Koor_SPK')
    if sales_pil:   # filter lanjutan: seluruh data tab STU hanya untuk salesman terpilih (target = target salesman)
        def _sfilt(df_x): return df_x[df_x['Salesman_Clean'] == sales_pil] if (df_x is not None and not df_x.empty and 'Salesman_Clean' in df_x.columns) else (df_x if df_x is None else df_x.iloc[0:0])
        f_all, f_c, f_l = _sfilt(f_all), _sfilt(f_c), _sfilt(f_l)
        n_all, n_c, n_t = _sfilt(n_all), _sfilt(n_c), _sfilt(n_t)
        db_all, db_c = _sfilt(db_all), _sfilt(db_c)
        s_all, s_c, s_l = _sfilt(s_all), _sfilt(s_c), _sfilt(s_l)

    ent_dlr = set()
    for ds, ck in [(f_all, 'Koor'), (n_all, 'Koor'), (db_all, 'Koor'), (s_all, 'Koor_SPK')]:
        if not ds.empty and ck in ds.columns: ent_dlr.update(clean_str(v) for v in ds[ck].dropna().unique() if clean_str(v) and clean_str(v) not in ['NAN', 'NONE', 'LAIN-LAIN'])
    gab_ent, lbl_tot, kol_nm = sorted(e_ for e_ in ent_dlr if not is_hidden_koor(e_)), f'TOTAL ({dlr_pil})', 'KOOR / COUNTER / DEALER'

    r_tot_p = calc_sales_row(lbl_tot, kol_nm, (get_auto_sales_target(sales_pil) if sales_pil else get_koor_or_counter_target(koor_pil, saved_tk) if koor_pil else sum(safe_int(saved_td.get(d_t, 0)) for d_t in dlr_list)), f_c, f_l, n_c, n_t)
    r_tot_pr = calc_proses_row(lbl_tot, kol_nm, db_c, len(f_c), n_c)
    r_tot_s = calc_leasing_row(lbl_tot, s_c, s_l, kol_nm)

    rp_all = [calc_sales_row(e, kol_nm, (get_auto_sales_target(sales_pil) if sales_pil else get_koor_or_counter_target(e, saved_tk)), f_c[f_c['Koor'] == e] if not f_c.empty else pd.DataFrame(), f_l[f_l['Koor'] == e] if not f_l.empty else pd.DataFrame(), n_c[n_c['Koor'] == e] if not n_c.empty else pd.DataFrame(), n_t[n_t['Koor'] == e] if not n_t.empty else pd.DataFrame()) for e in gab_ent]
    df_p_it = pd.DataFrame(rp_all).sort_values(by=['_pct', 'STU'], ascending=[True, True]).reset_index(drop=True) if rp_all else pd.DataFrame()

    rpr_all = [calc_proses_row(e, kol_nm, db_c[db_c['Koor'] == e] if not db_c.empty else pd.DataFrame(), len(f_c[f_c['Koor'] == e]) if not f_c.empty else 0, (n_c[n_c['Koor'] == e] if not n_c.empty else pd.DataFrame())) for e in gab_ent]
    df_pr_it = pd.DataFrame(rpr_all).sort_values(by=['_stu_pct', 'STU'], ascending=[True, True]).reset_index(drop=True) if rpr_all else pd.DataFrame()

    rs_all = [calc_leasing_row(e, s_c[s_c['Koor_SPK'] == e] if not s_c.empty else pd.DataFrame(), s_l[s_l['Koor_SPK'] == e] if not s_l.empty else pd.DataFrame(), kol_nm) for e in gab_ent]
    df_s_it = pd.DataFrame(rs_all).sort_values(by=['_acc_val', '_spk_val'], ascending=[True, True]).reset_index(drop=True) if rs_all else pd.DataFrame()
    sm_set = set()
    for ds in [f_c, n_c, db_c, s_c]:
        if not ds.empty and 'Salesman_Clean' in ds.columns: sm_set.update(clean_str(v) for v in ds['Salesman_Clean'].dropna().unique() if clean_str(v) and clean_str(v) not in ['NAN', 'NONE', 'TOTAL'])
    if not sm_set:
        for ds in [f_all, n_all, db_all, s_all]:
            if not ds.empty and 'Salesman_Clean' in ds.columns: sm_set.update(clean_str(v) for v in ds['Salesman_Clean'].dropna().unique() if clean_str(v) and clean_str(v) not in ['NAN', 'NONE', 'TOTAL'])

    _act_sm = set()   # acuan file Database: salesman yang sudah tidak ada di Database (resign) tidak ditampilkan walau masih ada di Master Employee / Faktur / SPK
    if df_database is not None and not df_database.empty and 'Salesman_Clean' in df_database.columns:
        _act_sm = set(clean_str(v) for v in df_database['Salesman_Clean'].dropna().unique() if clean_str(v))
    if _act_sm: sm_set = {m for m in sm_set if m in _act_sm}

    r_sm = []
    for sm in sorted(list(sm_set)):
        targ, stu = get_auto_sales_target(sm), (len(f_c[f_c['Salesman_Clean'] == sm]) if (not f_c.empty and 'Salesman_Clean' in f_c.columns) else 0)
        pct_sm = (stu / targ * 100.0) if targ > 0 else 0.0
        sdb = db_c[db_c['Salesman_Clean'] == sm] if (not db_c.empty and 'Salesman_Clean' in db_c.columns) else pd.DataFrame()
        db_v, hot_v = len(sdb), (len(sdb[sdb['Data_Type_Clean'] == 'DEAL PROSPECT']) if (not sdb.empty and 'Data_Type_Clean' in sdb.columns) else 0)
        sspk = s_c[s_c['Salesman_Clean'] == sm] if (not s_c.empty and 'Salesman_Clean' in s_c.columns) else pd.DataFrame()
        spk_v, acc_v, rej_v = len(sspk), (len(sspk[sspk['Status_SPK_Clean'] == 'DISETUJUI']) if (not sspk.empty and 'Status_SPK_Clean' in sspk.columns) else 0), (len(sspk[sspk['Status_SPK_Clean'] == 'DITOLAK']) if (not sspk.empty and 'Status_SPK_Clean' in sspk.columns) else 0)
        dbq_v, stup_v, acc_p_v = (hot_v / db_v * 100.0 if db_v > 0 else 0.0), (stu / db_v * 100.0 if db_v > 0 else 0.0), (acc_v / (acc_v + rej_v) * 100.0 if (acc_v + rej_v) > 0 else 0.0)
        lm_v = len(f_l[f_l['Salesman_Clean'] == sm]) if (not f_l.empty and 'Salesman_Clean' in f_l.columns) else 0
        r_sm.append({'NAMA SALESMAN': sm, 'TARGET': targ, 'STU': stu, col_name_pct: f'{pct_sm:.2f}%', 'AVG DB': f'{(db_v/hari_aktif):.2f}', 'DB': db_v, 'HOT': hot_v, 'DB Q': f'{dbq_v:.2f}%', 'SPK': spk_v, 'ACC%': f'{acc_p_v:.2f}%', 'STU%': f'{stup_v:.2f}%', 'LM': lm_v, '_lm_val': lm_v, '_gap_lm': stu - lm_v, '_stu_val': stu, '_db_val': db_v, '_pct_val': pct_sm, '_dbq_val': dbq_v, '_stup_val': stup_v, '_acc_val': acc_p_v})

    avg3_v = nota_metrics(n_c)['avg3']

    df_koor_only, df_cnt_only = pd.DataFrame(), pd.DataFrame()
    if not df_p_it.empty:
        df_koor_only = df_p_it[~df_p_it[kol_nm].str.upper().str.startswith('COUNTER')].copy()
        df_cnt_only = df_p_it[df_p_it[kol_nm].str.upper().str.startswith('COUNTER')].sort_values(by=['_pct', 'STU'], ascending=[True, True]).copy()

    _tbl_counter = [0]
    def nxt_no():
        _tbl_counter[0] += 1
        return _tbl_counter[0]

    # ---- Penjualan per type (acuan analisa): TARGET = % dari target dealer ----
    TYPE_TGT_PCT = {'AT PREMIUM': 60, 'AT CLASSY': 25, 'AT LPM': 10, 'MOPED': 3, 'OTHERS': 2}
    def _grp_type(d_x):
        if d_x is None or d_x.empty or 'Type_Clean' not in d_x.columns: return d_x
        d_x = d_x.copy(); _tc_ = merge_classy(d_x['Type_Clean']); d_x['Type_Grp'] = _tc_.where(_tc_.isin(['AT PREMIUM', 'AT CLASSY', 'AT LPM', 'MOPED']), 'OTHERS')
        return d_x
    df_td_i, _, _ = build_type_table(_grp_type(f_c), _grp_type(f_l), _grp_type(db_c), _grp_type(s_c), [(k, 'Type_Grp', 'Type_Grp', 'Type_Grp') for k in TYPE_TGT_PCT], 'TYPE', tot_label=lbl_tot, sort_by_growth=True)
    if df_td_i is not None and not df_td_i.empty:
        df_td_i = df_td_i.copy(); _tgt_total = safe_int(r_tot_p['TARGET'])
        df_td_i['TARGET'] = [_tgt_total if str(v) == lbl_tot else int(round(_tgt_total * TYPE_TGT_PCT.get(str(v), 0) / 100.0)) for v in df_td_i['TYPE']]
        df_td_i['ACHIEV'] = [f'{(safe_int(a) / t * 100.0):.2f}%' if t > 0 else '0.00%' for a, t in zip(df_td_i['STU'], df_td_i['TARGET'])]
        df_td_i['LM'] = df_td_i['STU LM']

    bsg_admin_running_text_editor()
    tgl_sasaran = 30 if tanggal_akhir > 21 else min(30, tanggal_akhir + 7)
    sisa_hari = max(1, sum(1 for d_n in range(tanggal_akhir + 1, min(tgl_sasaran, max_day_in_month) + 1) if is_workday_day(d_n)))
    horizon_lbl = f"Optimalisasi Closing s.d Tgl 30 {periode_bulan_tahun} ({sisa_hari} Hari Kerja)" if tanggal_akhir > 21 else f"Akselerasi 7 Hari ke Depan s.d Tgl {tgl_sasaran} {periode_bulan_tahun} ({sisa_hari} Hari Kerja)"

    jdl_rev_6 = f'{nxt_no()}. TABEL ANALISA & ACTION PLAN — {dlr_pil} ({horizon_lbl})'
    st.markdown(f'<div class="section-title">{jdl_rev_6}</div>', unsafe_allow_html=True)

    dlr_targ, dlr_ideal, dlr_stu, dlr_nota, dlr_stulm = safe_int(r_tot_p.get('TARGET', 0)), safe_int(r_tot_p.get('IDEAL', 0)), safe_int(r_tot_p.get('STU', 0)), safe_int(r_tot_p.get('NOTA', 0)), safe_int(r_tot_p.get('STU LM', 0))
    dlr_pct, dlr_gap_ideal, dlr_gap_lm = safe_float(r_tot_p.get('_pct', 0.0)), dlr_stu - dlr_ideal, dlr_stu - dlr_stulm
    cur_mp, cur_db, cur_hot = (safe_int(r_tot_pr.get('JML MP', 0)) or max(1, len(r_sm))), safe_int(r_tot_pr.get('DB', 0)), safe_int(r_tot_pr.get('HOT', 0))
    cur_avg_db, cur_dbq, cur_stup = ((cur_db / cur_mp / hari_aktif) if cur_mp > 0 else 0.0), ((cur_hot / cur_db * 100.0) if cur_db > 0 else 0.0), ((dlr_stu / cur_db * 100.0) if cur_db > 0 else 0.0)
    cur_spk, cur_spk_lm, cur_open_spk, cur_acc_pct = safe_int(r_tot_s.get('SPK', 0)), safe_int(r_tot_s.get('SPK LM', 0)), safe_int(r_tot_s.get('TERBUKA', 0)), safe_float(r_tot_s.get('_acc_val', 0.0))

    pct_sasaran = tabel_target_harian.get(tgl_sasaran, 100.0) / 100.0
    def _avg3_ent(ent_nm):   # AVG 3 (nota per hari kerja, 3 hari kerja terakhir) milik koordinator / counter tertentu
        try: return nota_metrics(n_c[n_c['Koor'] == ent_nm])['avg3'] if (n_c is not None and not n_c.empty and 'Koor' in n_c.columns) else None
        except Exception: return None
    tambahan_stu_wajib, stu_sasaran_rasional = calc_rational_7d_addition(dlr_stu, dlr_targ, tanggal_akhir, tgl_sasaran, persen_desimal, pct_sasaran, active_mp=cur_mp, avg3=avg3_v, workdays=sisa_hari)
    target_stu_per_hari = tambahan_stu_wajib / sisa_hari

    fak_kredit_curr = {l_k: (len(f_c[f_c['Leasing_Faktur_Clean'] == l_k]) if (not f_c.empty and 'Leasing_Faktur_Clean' in f_c.columns) else 0) for l_k in ['BAF', 'ADIRA', 'SOF']}
    tot_fak_kredit_curr = sum(fak_kredit_curr.values())
    lsg_stats = [(l_nm, safe_int(r_tot_s.get(l_nm, 0)), safe_float(r_tot_s.get(f'%{l_nm}', 0.0))) for l_nm in ['BAF', 'ADIRA', 'SOF', 'IMFI']]
    lsg_active = [x for x in lsg_stats if x[1] > 0]
    best_lsg, best_fak_lsg = (max(lsg_active, key=lambda x: (x[2], x[1])) if lsg_active else ('BAF', 0, 0.0)), max(['BAF', 'ADIRA', 'SOF'], key=lambda k: fak_kredit_curr[k])

    df_rej_dlr = s_c[s_c['Status_SPK_Clean'] == 'DITOLAK'] if (not s_c.empty and 'Status_SPK_Clean' in s_c.columns) else pd.DataFrame()
    top_rej_reasons_str, top_1_reason = "Belum ada SPK ditolak", "Kapasitas/SLIK"
    if not df_rej_dlr.empty and 'Alasan_Reject_Clean' in df_rej_dlr.columns:
        vc_rej = df_rej_dlr['Alasan_Reject_Clean'].value_counts()
        if not vc_rej.empty: top_1_reason, top_rej_reasons_str = str(vc_rej.index[0]), ", ".join([f"{k} ({v} SPK)" for k, v in vc_rej.head(4).items()])

    eff_acc_rate = 0.50 if cur_acc_pct >= 99.9 else (max(IDEAL_ACC_PCT, cur_acc_pct) / 100.0)
    potensi_stu_open = min(tambahan_stu_wajib, round(cur_open_spk * eff_acc_rate))
    kebutuhan_spk_baru = max(2, round(max(1, tambahan_stu_wajib - round(potensi_stu_open * 0.5)) / eff_acc_rate))
    target_db_baru_total = max(round(tambahan_stu_wajib / (IDEAL_STU_PCT / 100.0)), int(cur_mp * 3 * sisa_hari))
    target_db_per_mp_hari = min(5.0, max(3.0, round((target_db_baru_total / sisa_hari) / cur_mp, 1))) if cur_mp > 0 else 3.5
    tot_db_plan_dlr = round(target_db_per_mp_hari * cur_mp * sisa_hari)

    default_cond_dealer = limit_words(f"STU {dlr_stu} unit ({dlr_pct:.1f}% dari target {dlr_targ}), gap ideal {dlr_gap_ideal:+d} unit, vs LM {dlr_gap_lm:+d} unit. Input {cur_avg_db:.1f} DB/MP/hari ({cur_db} DB), DB Q {cur_dbq:.1f}% (ideal 30%), STU% {cur_stup:.1f}% (ideal 10%).")
    default_plan_dealer = limit_words(f"Target sesuai forecast AVG 3 ({avg3_v:.2f}/hari): +{tambahan_stu_wajib} STU s.d tgl {tgl_sasaran} (menjadi {stu_sasaran_rasional} unit, {target_stu_per_hari:.1f} STU/hari). Caranya: input {target_db_per_mp_hari:.1f} DB/MP/hari dan follow-up HOT setiap hari TANPA MENURUNKAN KUALITAS DATABASE.")

    default_cond_type, default_plan_type, wt_rational_str = "Data type belum tersedia.", "Belum ada rencana aksi per type.", ""
    wt_name, wt_stu, wt_lm, wt_db, wt_hot, wt_spk, wt_stu_add, wt_spk_add, wt_db_add = "AT PREMIUM", 0, 0, 0, 0, 0, 2, 4, 20
    _df_td_focus = df_td_i[df_td_i['TYPE'].isin(FOKUS_KATEGORI_TYPE)] if not df_td_i.empty else df_td_i   # analisa tetap fokus AT Premium/Classy/LPM
    if not _df_td_focus.empty:
        wt_row = _df_td_focus.iloc[0]
        wt_name, wt_stu, wt_lm, wt_db, wt_hot, wt_spk = str(wt_row['TYPE']), safe_int(wt_row['STU']), safe_int(wt_row['STU LM']), safe_int(wt_row['DB']), safe_int(wt_row['HOT']), safe_int(wt_row['SPK'])
        default_cond_type = limit_words(f"Segmen terendah {wt_name}: STU {wt_stu} vs LM {wt_lm} ({wt_stu - wt_lm:+d} unit, Growth {wt_row['GROWTH']}). Input {wt_db} DB, {wt_hot} HOT (DB Q {wt_row['DB Q']} vs 30%), {wt_spk} SPK (ACC% {wt_row['ACC%']}), STU% {wt_row['STU%']}.")
        wt_stu_add = max(2, min(round(tambahan_stu_wajib * 0.45), max(3, round((wt_stu / hari_aktif) * sisa_hari * 1.8) + 2)))
        wt_stu_add = max(1, min(wt_stu_add, tambahan_stu_wajib))   # target segmen tidak boleh melebihi target dealer (forecast AVG 3)
        wt_spk_add, wt_db_add = max(wt_stu_add + 1, round(wt_stu_add / 0.5)), max(round(wt_stu_add / 0.10), sisa_hari * cur_mp)
        wt_rational_str = f"Segmen terburuk {wt_name}: target rasional +{wt_stu_add} STU (menjadi {wt_stu + wt_stu_add} unit), +{wt_spk_add} SPK, +{wt_db_add} DB."
        default_plan_type = limit_words(f"Fokus {wt_name}: kejar +{wt_stu_add} STU (menjadi {wt_stu + wt_stu_add} unit) dan +{wt_spk_add} SPK (ACC% >=50%). Tambah +{wt_db_add} DB {wt_name} TANPA MENURUNKAN KUALITAS DATABASE (DB Q >=30%, STU% >=10%).")

    default_cond_leasing = limit_words(f"Total {cur_spk} SPK (vs LM {cur_spk_lm}), ACC% 100% belum valid karena {cur_open_spk} SPK masih Terbuka. Faktur kredit cair {tot_fak_kredit_curr} unit (BAF {fak_kredit_curr['BAF']}, ADIRA {fak_kredit_curr['ADIRA']}, SOF {fak_kredit_curr['SOF']}).") if cur_acc_pct >= 99.9 else limit_words(f"Total {cur_spk} SPK (vs LM {cur_spk_lm}), ACC% {cur_acc_pct:.1f}% (ideal 50%), {cur_open_spk} SPK Terbuka, reject tertinggi: {top_1_reason}. Faktur kredit {tot_fak_kredit_curr} unit (terkuat {best_lsg[0]}).")
    default_plan_leasing = limit_words(f"Eksekusi {cur_open_spk} SPK Terbuka dalam 1x24 jam (target cair +{potensi_stu_open} STU) dan tambah +{kebutuhan_spk_baru} SPK baru. Prioritaskan 60% aplikasi ke {best_fak_lsg} serta perketat screening {top_1_reason} agar ACC% >=50%.")

    default_cond_koor, default_plan_koor, wk_rational_str = "Belum ada data Koordinator.", "Belum ada rencana aksi Koordinator.", ""
    wk_nm, wk_t, wk_s, wk_add, wk_goal_rasional, wk_spk_need, wk_db_per_sm, wk_mp = "-", 0, 0, 2, 2, 4, 4, 1
    if not df_koor_only.empty:
        wk = df_koor_only.sort_values(by=['_pct', 'STU'], ascending=[True, True]).iloc[0]
        wk_nm, wk_t, wk_i, wk_s, wk_pct = str(wk[kol_nm]), safe_int(wk['TARGET']), safe_int(wk['IDEAL']), safe_int(wk['STU']), safe_float(wk['_pct'])
        wk_pr = df_pr_it[df_pr_it[kol_nm] == wk_nm].iloc[0] if (not df_pr_it.empty and wk_nm in df_pr_it[kol_nm].values) else {}
        wk_sp = df_s_it[df_s_it[kol_nm] == wk_nm].iloc[0] if (not df_s_it.empty and wk_nm in df_s_it[kol_nm].values) else {}
        wk_mp = max(1, safe_int(wk_pr.get('JML MP', 1)))
        default_cond_koor = limit_words(f"Koordinator terendah {wk_nm}: STU {wk_s}/{wk_t} unit ({wk_pct:.1f}%, gap ideal {wk_s - wk_i:+d}). Input {wk_pr.get('AVG DB', '0')} DB/MP/hari, DB Q {wk_pr.get('DB Q', '0%')} (ideal 30%), STU% {wk_pr.get('STU%', '0%')}, ACC% {wk_sp.get('ACC%', '0%')} .")
        wk_add, wk_goal_rasional = calc_rational_7d_addition(wk_s, wk_t, tanggal_akhir, tgl_sasaran, persen_desimal, pct_sasaran, active_mp=wk_mp, avg3=_avg3_ent(wk_nm), workdays=sisa_hari)
        wk_spk_need, wk_db_per_sm = max(wk_add + 1, round(wk_add / 0.5)), min(5, max(3, round((wk_add / 0.10) / max(1, wk_mp * sisa_hari))))
        wk_rational_str = f"Koordinator terburuk {wk_nm} (STU saat ini {wk_s} dari target {wk_t}): target rasional 7 hari adalah +{wk_add} STU (menjadi {wk_goal_rasional} unit), +{wk_spk_need} SPK, {wk_db_per_sm} DB/MP/hari."
        default_plan_koor = limit_words(f"Tim {wk_nm} kejar target rasional +{wk_add} STU (menjadi {wk_goal_rasional} unit) dan +{wk_spk_need} SPK baru. Disiplinkan {wk_mp} MP input {wk_db_per_sm} DB/hari TANPA MENURUNKAN KUALITAS DATABASE (DB Q >=30%, STU% >=10%).")

    default_cond_counter, default_plan_counter, wc_rational_str = "Belum ada data Counter.", "Belum ada rencana aksi Counter.", ""
    wc_nm, wc_t, wc_s, wc_add, wc_goal_rasional, wc_spk_need, wc_db_hari = "-", 0, 0, 2, 2, 4, 4
    if not df_cnt_only.empty:
        wc = df_cnt_only.iloc[0]
        wc_nm, wc_t, wc_i, wc_s, wc_pct = str(wc[kol_nm]), safe_int(wc['TARGET']), safe_int(wc['IDEAL']), safe_int(wc['STU']), safe_float(wc['_pct'])
        wc_pr = df_pr_it[df_pr_it[kol_nm] == wc_nm].iloc[0] if (not df_pr_it.empty and wc_nm in df_pr_it[kol_nm].values) else {}
        wc_sp = df_s_it[df_s_it[kol_nm] == wc_nm].iloc[0] if (not df_s_it.empty and wc_nm in df_s_it[kol_nm].values) else {}
        default_cond_counter = limit_words(f"Counter terendah {wc_nm}: STU {wc_s}/{wc_t} unit ({wc_pct:.1f}%, gap ideal {wc_s - wc_i:+d}). Prospek {wc_pr.get('DB', 0)} DB, DB Q {wc_pr.get('DB Q', '0%')} (ideal 30%), STU% {wc_pr.get('STU%', '0%')}, ACC% {wc_sp.get('ACC%', '0%')} .")
        wc_add, wc_goal_rasional = calc_rational_7d_addition(wc_s, wc_t, tanggal_akhir, tgl_sasaran, persen_desimal, pct_sasaran, active_mp=1, avg3=_avg3_ent(wc_nm), workdays=sisa_hari)
        wc_spk_need, wc_db_hari = max(wc_add + 1, round(wc_add / 0.5)), min(6, max(4, round((wc_add / 0.10) / sisa_hari)))
        wc_rational_str = f"Counter terburuk {wc_nm} (STU saat ini {wc_s} dari target {wc_t}): target rasional 7 hari adalah +{wc_add} STU (menjadi {wc_goal_rasional} unit), +{wc_spk_need} SPK, {wc_db_hari} DB/hari."
        default_plan_counter = limit_words(f"{wc_nm} kejar target rasional +{wc_add} STU (menjadi {wc_goal_rasional} unit), cairkan {safe_int(wc_sp.get('TERBUKA', 0))} SPK Terbuka, cetak +{wc_spk_need} SPK. Input {wc_db_hari} DB/hari TANPA MENURUNKAN KUALITAS DATABASE (DB Q >=30%).")

    default_cond_mp = "Seluruh Salesman lapangan aktif sudah di zona aman."
    default_plan_mp = "Pertahankan input database harian TANPA MENURUNKAN KUALITAS DATABASE sesuai standar DB Q 30%, STU% 10%, ACC% 50%."
    top_bad_raw_str, names_kritis, cnt_kritis = "Tidak ada salesman aktif di zona kritis.", "-", 0
    if r_sm:
        df_sm_eval = pd.DataFrame(r_sm)
        min_p_tbl, max_p_tbl = float(df_sm_eval['_pct_val'].min()), float(df_sm_eval['_pct_val'].max())
        def is_zona_kritis(row_s):
            v_p, t_g, s_u = safe_float(row_s['_pct_val']), safe_int(row_s['TARGET']), safe_int(row_s['STU'])
            idl = round(t_g * persen_desimal)
            if (s_u >= idl and idl > 0) or (v_p >= target_persen_harian and target_persen_harian > 0): return False
            ratio_c = ((v_p - min_p_tbl) / (max_p_tbl - min_p_tbl)) if max_p_tbl > min_p_tbl else 0.0
            return (ratio_c <= 0.15) or (v_p < target_persen_harian)
        df_sm_non_cnt = df_sm_eval[(~df_sm_eval['NAMA SALESMAN'].apply(is_counter_personnel)) & (df_sm_eval['_db_val'] >= 2)].copy()
        df_kritis_with_target = df_sm_non_cnt[(df_sm_non_cnt['TARGET'] > 0) & (df_sm_non_cnt.apply(is_zona_kritis, axis=1))].sort_values(by=['TARGET', '_pct_val', '_stu_val', '_db_val'], ascending=[False, True, True, True])
        if not df_kritis_with_target.empty:
            max_kritis_target = int(df_kritis_with_target['TARGET'].max())
            top_bad = df_kritis_with_target[df_kritis_with_target['TARGET'] == max_kritis_target].head(4)
            if len(top_bad) < 3: top_bad = df_kritis_with_target.head(4)
        else: top_bad = df_sm_non_cnt[df_sm_non_cnt.apply(is_zona_kritis, axis=1)].sort_values(by=['TARGET', '_pct_val', '_stu_val', '_db_val'], ascending=[False, True, True, True]).head(4)
        if not top_bad.empty:
            cnt_kritis = len(top_bad)
            names_kritis = ", ".join([f"{rb['NAMA SALESMAN']} (STU {safe_int(rb['STU'])}/{safe_int(rb['TARGET'])}, DB {safe_int(rb['DB'])}, SPK {safe_int(rb['SPK'])})" for _, rb in top_bad.iterrows()])
            top_bad_raw_str = "; ".join([f"{rb['NAMA SALESMAN']}: Target {rb['TARGET']}, STU {rb['STU']} ({rb[col_name_pct]}), DB {rb['DB']} (AVG {rb['AVG DB']}), HOT {rb['HOT']} (DB Q {rb['DB Q']}), SPK {rb['SPK']} (ACC% {rb['ACC%']}), STU% {rb['STU%']} -> Target Rasional 7 Hari: +1 s.d +2 STU" for _, rb in top_bad.iterrows()])
            default_cond_mp = limit_words(f"{cnt_kritis} Salesman aktif zona kritis: {names_kritis}. Rata-rata DB Quality dan konversi STU% masih di bawah standar ideal 30% dan 10%.")
            default_plan_mp = limit_words(f"Kawal joint canvassing {cnt_kritis} MP kritis untuk kejar target rasional +1 s.d +2 STU dan +3 SPK/orang. Wajib input 4 DB/hari/MP TANPA MENURUNKAN KUALITAS DATABASE (DB Q >=30%).")

    def _prospect_stats(db_df, kws, exact=False):
        if db_df is None or db_df.empty or db_df.shape[1] < 8: return None
        m_p = db_df.iloc[:, 6].apply(alnum_str).apply(lambda v: (v in kws) if exact else any(k_w in v for k_w in kws))
        d_p = db_df[m_p]
        if d_p.empty: return None
        n_p, h_p, q_p, s_p, sp_p = _act_vals(d_p)
        sub_nm = d_p.iloc[:, 7].apply(lambda v: strip_sub_code(v) or '(KOSONG)')
        subs = []
        for g_v in sub_nm.unique():
            v_s = _act_vals(d_p[sub_nm == g_v]); subs.append((g_v, v_s[0], v_s[1], v_s[2], v_s[3], v_s[4]))
        subs.sort(key=lambda x: -x[1])
        weak = sorted([x for x in subs if x[1] >= 3] or subs, key=lambda x: (x[5], x[3], -x[1]))
        return {'n': n_p, 'hot': h_p, 'dbq': q_p, 'stu': s_p, 'stup': sp_p, 'share': (n_p / len(db_df) * 100.0 if len(db_df) else 0.0), 'subs': subs, 'weak': weak[0] if weak else None}
    def _md_texts(label, st_p, with_sub):
        if not st_p:
            return (f'Belum ada database {label} pada periode ini (1 s.d {tanggal_akhir}).', f'Aktifkan kegiatan {label} dan wajib input database tiap kegiatan TANPA MENURUNKAN KUALITAS DATABASE.')
        top = st_p['subs'][0]
        if with_sub and st_p['weak']:   # Aktifitas MD: khusus prospect EVENT -> sub terlemah
            w = st_p['weak']
            cond = f"Event total {st_p['n']} DB (STU {st_p['stu']}, STU% {st_p['stup']:.1f}%). Sub terlemah {w[0]}: {w[1]} DB, HOT {w[2]} (DB Q {w[3]:.1f}% vs 30%), STU {w[4]} (STU% {w[5]:.1f}% vs 10%)."
            need_w = max(0, math.ceil(w[1] * IDEAL_STU_PCT / 100.0) - w[4])
            plan = (f"Evaluasi event {w[0]}: follow-up {w[2]} HOT 1x24 jam, kejar +{need_w} STU (STU% 10%), perketat penjaringan agar DB Q >=30% TANPA MENURUNKAN KUALITAS DATABASE." if need_w > 0
                    else f"Pertahankan konversi {w[0]} di atas 10% dan replikasi pola terbaiknya ke sub Event lain TANPA MENURUNKAN KUALITAS DATABASE.")
            return cond, plan
        cond = f"{label} {st_p['n']} DB ({st_p['share']:.1f}% dari total DB), HOT {st_p['hot']} (DB Q {st_p['dbq']:.1f}% vs 30%), STU {st_p['stu']} (STU% {st_p['stup']:.1f}% vs 10%). Sub terbesar {top[0]} ({top[1]} DB, STU% {top[5]:.1f}%)."
        need = max(0, math.ceil(st_p['n'] * IDEAL_STU_PCT / 100.0) - st_p['stu'])
        plan = (f"Fokus {top[0]}: follow-up {st_p['hot']} HOT 1x24 jam, kejar +{need} STU agar STU% mencapai 10%" if need > 0 else f"Pertahankan STU% {label} di atas 10%, perluas {top[0]}") + ", saring data agar DB Q >=30% TANPA MENURUNKAN KUALITAS DATABASE."
        return cond, plan
    _st_event, _st_sosmed = _prospect_stats(db_c, ['EVENT'], exact=True), _prospect_stats(db_c, ['MEDIASOSIAL', 'SOSMED'])
    default_cond_md, default_plan_md = _md_texts('Event', _st_event, True)
    default_cond_sosmed, default_plan_sosmed = _md_texts('Media Sosial', _st_sosmed, False)

    def build_smart_dynamic_narrative():
        v_idx = random.randint(0, 2)
        b_dlr = "kualitas prospek DB Q rendah" if cur_dbq < 25 else "konversi closing HOT ke STU macet"
        c_dlr = [
            f"Bottleneck {dlr_pil} pada {b_dlr} (DB Q {cur_dbq:.1f}% vs 30%, STU% {cur_stup:.1f}% vs 10%), memicu defisit ideal {dlr_gap_ideal:+d} unit (STU {dlr_stu}/{dlr_targ}, vs LM {dlr_gap_lm:+d}).",
            f"Capaian {dlr_pil} baru {dlr_stu} unit ({dlr_pct:.1f}%), tertahan {b_dlr}: dari {cur_db} DB hanya jadi {cur_hot} HOT ({cur_dbq:.1f}%) dan {dlr_stu} STU ({cur_stup:.1f}%).",
            f"Realisasi {dlr_stu}/{dlr_targ} unit (gap ideal {dlr_gap_ideal:+d}) akibat lemahnya filter prospek ({cur_avg_db:.1f} DB/MP/hr, DB Q {cur_dbq:.1f}%, STU% {cur_stup:.1f}%)."
        ][v_idx]
        p_dlr = [
            f"Akselerasi s.d tgl {tgl_sasaran}: kunci +{tambahan_stu_wajib} STU (total {stu_sasaran_rasional} unit / {target_stu_per_hari:.1f} STU/hr) dan {target_db_per_mp_hari:.1f} DB/MP/hr (+{tot_db_plan_dlr} DB) TANPA MENURUNKAN KUALITAS DATABASE.",
            f"Kejar kuota rasional +{tambahan_stu_wajib} STU ({target_stu_per_hari:.1f} unit/hr) lewat bedah {cur_hot} HOT prospek serta disiplin {target_db_per_mp_hari:.1f} DB/MP/hr TANPA MENURUNKAN KUALITAS DATABASE.",
            f"Wajib tambah +{tambahan_stu_wajib} STU (menjadi {stu_sasaran_rasional} unit) dan +{tot_db_plan_dlr} DB baru (DB Q >=30%, STU% >=10%) TANPA MENURUNKAN KUALITAS DATABASE."
        ][v_idx]
        c_tp = f"Kontraksi terdalam di {wt_name} (STU {wt_stu} vs LM {wt_lm}); dari {wt_db} DB hanya menghasilkan {wt_hot} HOT dan {wt_spk} SPK sehingga konversi terhambat." if not df_td_i.empty else default_cond_type
        p_tp = f"Genjot segmen {wt_name}: sasar +{wt_stu_add} STU (menjadi {wt_stu + wt_stu_add} unit), +{wt_spk_add} SPK, dan +{wt_db_add} DB tertarget TANPA MENURUNKAN KUALITAS DATABASE." if not df_td_i.empty else default_plan_type
        c_lsg = f"Dari {cur_spk} SPK (LM {cur_spk_lm}), faktur kredit cair {tot_fak_kredit_curr} unit; tertahan {cur_open_spk} SPK Terbuka dan reject dominan karena {top_1_reason} (ACC% {cur_acc_pct:.1f}%)."
        p_lsg = f"Selesaikan {cur_open_spk} SPK Terbuka dalam 1x24 jam (cair +{potensi_stu_open} STU), cetak +{kebutuhan_spk_baru} SPK baru, alihkan aplikasi ke {best_fak_lsg} & perketat pra-screening {top_1_reason}."
        c_kr = f"Tim {wk_nm} di zona kritis (STU {wk_s}/{wk_t}); produktivitas DB lapangan dan rasio konversi HOT ke STU masih di bawah standar 30% & 10%." if not df_koor_only.empty else default_cond_koor
        p_kr = f"Tim {wk_nm} wajib amankan +{wk_add} STU (menjadi {wk_goal_rasional} unit), +{wk_spk_need} SPK, dan {wk_db_per_sm} DB/MP/hr TANPA MENURUNKAN KUALITAS DATABASE." if not df_koor_only.empty else default_plan_koor
        c_cn = f"Konversi walk-in/leads digital {wc_nm} belum optimal (STU {wc_s}/{wc_t}), dipicu rendahnya follow-up HOT prospek ke pengajuan SPK." if not df_cnt_only.empty else default_cond_counter
        p_cn = f"Fokus {wc_nm} kejar +{wc_add} STU (total {wc_goal_rasional} unit), cetak +{wc_spk_need} SPK, serta input {wc_db_hari} DB/hr TANPA MENURUNKAN KUALITAS DATABASE." if not df_cnt_only.empty else default_plan_counter
        c_mp = f"Terdeteksi {cnt_kritis} salesman zona kritis ({names_kritis}) dengan target besar namun minim konversi SPK dan rendah DB Quality." if cnt_kritis > 0 else default_cond_mp
        p_mp = f"Supervisi harian {cnt_kritis} MP kritis untuk mengunci +1 s.d +2 STU, +3 SPK, dan 4-5 DB/hr/orang TANPA MENURUNKAN KUALITAS DATABASE." if cnt_kritis > 0 else default_plan_mp
        _res_smart = {'cond_dealer': c_dlr, 'plan_dealer': p_dlr, 'cond_type': c_tp, 'plan_type': p_tp, 'cond_leasing': c_lsg, 'plan_leasing': p_lsg, 'cond_koor': c_kr, 'plan_koor': p_kr, 'cond_counter': c_cn, 'plan_counter': p_cn, 'cond_mp': c_mp, 'plan_mp': p_mp, 'cond_md': default_cond_md, 'plan_md': default_plan_md, 'cond_sosmed': default_cond_sosmed, 'plan_sosmed': default_plan_sosmed}
        _res_smart.update(default_plan_merged)   # Action Plan + How To menyatu
        return {k: limit_words(v, MAX_PLAN_WORDS if k.startswith('plan_') else MAX_NARRATIVE_WORDS) for k, v in _res_smart.items()}

    # ---- default HOW TO berbasis angka data (dipakai bila AI belum di-generate / gagal) ----
    def _sf(fn, fb):
        try: return fn()
        except Exception: return fb
    default_plan_merged = {
        'plan_dealer': _sf(lambda: f"Target sesuai forecast AVG 3 ({avg3_v:.2f}/hari): +{tambahan_stu_wajib} STU s.d tgl {tgl_sasaran} (jadi {stu_sasaran_rasional} unit). Caranya: bagi {tot_db_plan_dlr} DB ke {cur_mp} MP ({target_db_per_mp_hari:.1f} DB/MP/hari), follow-up {cur_hot} HOT hari ini, ajukan SPK di hari yang sama TANPA MENURUNKAN KUALITAS DATABASE.", default_plan_dealer),
        'plan_type': _sf(lambda: (f"Genjot {wt_name} +{wt_stu_add} STU dan +{wt_spk_add} SPK: siapkan unit demo dan cicilan ringan, tawarkan ke konsumen lama serta HOT segmen ini (+{wt_db_add} DB), ajukan SPK maksimal 1x24 jam setelah test ride." if not df_td_i.empty else default_plan_type), default_plan_type),
        'plan_leasing': _sf(lambda: f"Cairkan {cur_open_spk} SPK Terbuka dalam 1x24 jam (+{potensi_stu_open} STU): hubungi konsumen hari ini, lengkapi dokumen, pre-screening {top_1_reason}, dan arahkan aplikasi ke {best_fak_lsg} lebih dulu.", default_plan_leasing),
        'plan_koor': _sf(lambda: (f"Tim {wk_nm} target +{wk_add} STU (pace AVG 3) dengan {wk_db_per_sm} DB/MP/hari. Caranya: koordinator cek input DB siang dan sore, dampingi MP terendah ke lapangan, dan jadwalkan kunjungan besok untuk setiap HOT yang belum SPK." if wk_nm != '-' else default_plan_koor), default_plan_koor),
        'plan_counter': _sf(lambda: (f"{wc_nm} target +{wc_add} STU (pace AVG 3) lewat {wc_db_hari} DB/hari. Caranya: catat semua walk-in dan leads digital hari itu juga, hubungi balik maksimal 1 jam untuk jadwal test ride, lalu serahkan HOT ke sales lapangan." if wc_nm != '-' else default_plan_counter), default_plan_counter),
        'plan_mp': _sf(lambda: (f"{cnt_kritis} salesman zona kritis kejar +1 s.d +2 STU dan 4-5 DB/hari: koordinator mendampingi kunjungan 1-2 prospek/hari ke lingkungan sekitar dan konsumen lama, review HOT dan SPK tiap sore." if cnt_kritis > 0 else default_plan_mp), default_plan_mp),
        'plan_md': "Pilih lokasi event paling ramai, catat setiap pengunjung sebagai DB, dan follow-up semua HOT maksimal H+1 dengan tawaran test ride untuk mengejar STU% 10% TANPA MENURUNKAN KUALITAS DATABASE.",
        'plan_sosmed': "Balas leads media sosial maksimal 1 jam, pindahkan ke WhatsApp untuk kualifikasi budget, lalu jadwalkan test ride dan update status HOT harian demi mengejar STU% 10%.",
    }
    _lok_now = _lokasi_dealer(dlr_pil); _intel_now = lokal_intel_get(dlr_pil); _nar_lok = None
    if _intel_now.get('text'):
        _nar_lok = lokal_intel_narasi(dlr_pil, _intel_now.get('text', ''))
        if _nar_lok: default_cond_lokal = _nar_lok[0]
        else: default_cond_lokal = f"Intel lokal ring 1 ({_lok_now[0] if _lok_now else '-'}) tersimpan {_intel_now.get('ts', '')}. Klik Generate AI untuk merangkum menjadi peluang dan langkah aksi."
    elif _lok_now:
        default_cond_lokal = f"Belum ada intel lokal ring 1 {_lok_now[0]}. Buka panel Intel Lokal Ring 1, jalankan prompt di Deep Research Gemini, lalu tempel hasilnya."
    else:
        default_cond_lokal = "Intel lokal hanya tersedia per dealer (bukan TOTAL)."
    if _lok_now and _intel_now.get('text'):
        default_cond_konten, default_plan_konten = lokal_intel_konten_narasi(dlr_pil, _intel_now.get('text', ''))
        if not default_cond_konten: default_cond_konten = 'Intel belum memuat profil pembeli, model populer, format viral, hook, tagar, dan kalender 7 hari. Jalankan ulang prompt Deep Research terbaru (sudah mencakup konten & live), lalu tempel hasilnya.'
    elif _lok_now:
        default_cond_konten, default_plan_konten = 'Belum ada intel konten & FYP untuk dealer ini. Jalankan prompt Deep Research di panel Intel Lokal Ring 1, lalu tempel hasilnya.', lokal_intel_konten_narasi(dlr_pil, '')[1]
    else:
        default_cond_konten, default_plan_konten = 'Intel konten hanya tersedia per dealer (bukan TOTAL).', 'Pilih satu dealer.'
    default_plan_lokal = _nar_lok[1] if (_intel_now.get('text') and _lok_now and _nar_lok) else "Belum ada rencana aksi lokal."

    active_api_key = resolve_gemini_api_key()
    cache_key = f"ai_tbl6_v13_40w_{dlr_pil}_{tanggal_akhir}_{dlr_stu}_{cur_db}_{cur_spk}"

    with st.expander('🌐 Intel Lokal Ring 1 — Deep Research Gemini (SEMUA dealer, cukup 1x seminggu)', expanded=False):
        _ver = st.session_state.get('lokal_ver', 0)
        _all_now = lokal_intel_all_get()
        if st.session_state.get('lokal_flash'): st.success(st.session_state.pop('lokal_flash'))
        st.caption('📍 Satu prompt untuk semua dealer terdaftar: ' + ', '.join(f'{n_} ({k_[0]})' for n_, k_ in DEALER_LOKASI.items()) + ' (ubah di DEALER_LOKASI).')
        st.markdown('**Langkah 1** — Salin prompt di bawah, buka Gemini, pilih **Deep Research**, tempel lalu jalankan. Cukup **seminggu sekali**.')
        st.code(build_deep_research_prompt_all(tanggal_akhir, periode_bulan_tahun), language=None)
        st.markdown('<a href="https://gemini.google.com/app" target="_blank" style="display:inline-block;padding:6px 12px;background:#EAF0FF;color:#0891B2;border:1px solid #8FA8F0;border-radius:6px;text-decoration:none;font-size:12.5px;font-weight:700;">🔎 Buka Gemini (Deep Research)</a>', unsafe_allow_html=True)
        st.markdown('**Langkah 2** — Tempel seluruh laporan (semua dealer sekaligus) ke kotak ini lalu simpan. Sistem otomatis memisahkan bagian tiap dealer, lalu klik **Generate Narasi** di dealer mana pun.')
        _ta_key = f'lokal_ta_all_{_ver}'
        st.text_area('Hasil Deep Research (semua dealer)', value=_all_now.get('text', ''), height=260, key=_ta_key, label_visibility='collapsed', placeholder='Tempel hasil Deep Research semua dealer di sini...')
        _c_a, _c_b = st.columns(2)
        with _c_a:
            if st.button('💾 Simpan Intel Lokal (Semua Dealer)', use_container_width=True, key='lokal_save_all'):
                lokal_intel_all_set(st.session_state.get(_ta_key, ''))
                st.session_state['lokal_flash'] = '✅ Intel lokal disimpan & tabel Market Overview & Konten/Live sudah diperbarui.'
                st.rerun()
        with _c_b:
            if st.button('🗑️ Hapus Intel Lokal', use_container_width=True, key='lokal_del_all'):
                lokal_intel_all_set(''); st.session_state['lokal_ver'] = _ver + 1; st.rerun()
        if _all_now.get('ts'):
            _age = (_wib_now().replace(tzinfo=None) - datetime.datetime.strptime(_all_now['ts'], '%Y-%m-%d %H:%M')).days
            st.caption(f"Tersimpan: {_all_now['ts']} WIB" + (f" — sudah {_age} hari, jalankan Deep Research lagi." if _age >= 7 else ' — masih berlaku (maks 7 hari).'))
            _secs = lokal_intel_split(_all_now.get('text', ''))
            _cek = []
            for _n in DEALER_LOKASI:
                _ok = any(v_ and (k_ == _n or k_ in _n or _n in k_) for k_, v_ in _secs.items())
                _cek.append(('✅ ' if _ok else '⚠️ ') + _n)
            st.caption('Bagian per dealer terbaca: ' + ' | '.join(_cek) + ('' if all(c_.startswith('✅') for c_ in _cek) else '  — ⚠️ = header "DEALER: NAMA" tidak ditemukan.'))
        else:
            st.caption('Belum ada intel lokal tersimpan.')
        if _lok_now:
            if _intel_now.get('text'): st.markdown(f'**Bagian untuk {dlr_pil}:**'); st.code(_intel_now['text'][:8000], language=None)
            else: st.caption(f'Belum ada bagian untuk {dlr_pil} pada laporan tersimpan.')
        else:
            st.caption('Pilih satu dealer (bukan TOTAL) di tabel analisa untuk memakai intel ini pada narasinya.')

    col_btn1, col_btn2 = st.columns([1, 2])
    with col_btn1: gen_ai_clicked = st.button('✨ Generate Narasi Dinamis dengan AI (Gemini)', type='primary', use_container_width=True)
    with col_btn2:
        with st.expander('🤖 Pengaturan / Generate API Key Share GitHub (Klik untuk buka)'):
            st.caption('💡 Untuk memanggil server Gemini secara langsung, gunakan API Key gratis dari Google AI Studio (diawali **`AIzaSy...`**). Jika menggunakan token lain, sistem otomatis memakai *Smart Dynamic Analyzer*:')
            inp_api_key = st.text_input('Masukkan / Ganti Gemini API Key (Format AIzaSy...):', value=active_api_key, type='password')
            c_k1, c_k2 = st.columns(2)
            with c_k1:
                if st.button('💾 Terapkan & Simpan API Key', use_container_width=True):
                    clean_inp = inp_api_key.strip() or DEFAULT_SHARED_API_KEY
                    st.session_state['shared_gemini_api_key'] = clean_inp
                    save_json({'gemini_api_key': clean_inp}, AI_CONFIG_FILE)
                    active_api_key = clean_inp
                    st.success('✅ API Key disimpan & aktif!')
            with c_k2:
                st.markdown('<a href="https://aistudio.google.com/app/apikey" target="_blank" style="display:inline-block;text-align:center;width:100%;padding:6px 10px;background:#EAF0FF;color:#0891B2;border:1px solid #8FA8F0;border-radius:6px;text-decoration:none;font-size:12.5px;font-weight:700;">🔑 Ambil Key AIzaSy Gratis (Google AI Studio)</a>', unsafe_allow_html=True)
            st.code('GEMINI_API_KEY = "AIzaSy...isi-key-Anda..."', language='toml'); st.caption('🔒 Simpan key di .streamlit/secrets.toml (atau env GEMINI_API_KEY), jangan ditulis di kode.')

    if gen_ai_clicked:
        with st.spinner(f'🤖 Sedang membedah data mentah & menyusun Target Rasional 7 Hari ke depan untuk {dlr_pil} (Maks 35 kata/sel)...'):
            raw_t1 = df_p_it[[kol_nm, 'TARGET', 'IDEAL', 'STU', 'NOTA', col_name_pct, 'STU LM', '% LM']].to_string(index=False) if not df_p_it.empty else "Kosong"
            raw_t2 = df_pr_it[[kol_nm, 'JML MP', 'AVG DB', 'DB', 'HOT', 'DB Q', 'STU', 'STU%']].to_string(index=False) if not df_pr_it.empty else "Kosong"
            raw_t3 = df_s_it[[kol_nm, 'SPK', 'SPK LM', 'GROWTH', 'ACC%', 'TERBUKA', 'BAF', '%BAF', 'ADIRA', '%ADIRA', 'SOF', '%SOF', 'IMFI', '%IMFI']].to_string(index=False) if not df_s_it.empty else "Kosong"
            raw_t4 = df_td_i[['TYPE', 'STU', 'STU LM', 'GROWTH', 'DB', 'HOT', 'DB Q', 'SPK', 'ACC%', 'STU%']].to_string(index=False) if not df_td_i.empty else "Kosong"
            raw_context_for_ai = (
                f"Dealer: {dlr_pil} | Periode: 1 s.d {tanggal_akhir} {periode_bulan_tahun} | Horizon Action Plan: {horizon_lbl}.\n"
                f"ACUAN TARGET RASIONAL 7 HARI KE DEPAN (WAJIB DIPAKAI AI AGAR TARGET MASUK AKAL & MENANTANG):\n"
                f"- Dealer {dlr_pil} (STU saat ini {dlr_stu} dari target bulanan {dlr_targ}, Ideal tgl {tanggal_akhir}={dlr_ideal}): Target s.d tgl {tgl_sasaran} (disesuaikan forecast AVG 3 = {avg3_v:.2f} nota/hari x {sisa_hari} hari kerja, achievable) adalah tambahan +{tambahan_stu_wajib} STU (sehingga total mencapai {stu_sasaran_rasional} unit, atau {target_stu_per_hari:.1f} STU/hari), input {target_db_per_mp_hari:.1f} DB/MP/hari.\n"
                f"- {wt_rational_str}\n- {wk_rational_str}\n- {wc_rational_str}\n"
                f"TOTAL LEASING & FAKTUR KREDIT: Total SPK={cur_spk} (LM={cur_spk_lm}), ACC%={cur_acc_pct:.1f}%, SPK Terbuka={cur_open_spk} (target cair rasional +{potensi_stu_open} STU, tambah +{kebutuhan_spk_baru} SPK baru). Faktur Kredit Cair={tot_fak_kredit_curr} unit (BAF={fak_kredit_curr['BAF']}, ADIRA={fak_kredit_curr['ADIRA']}, SOF={fak_kredit_curr['SOF']}). Alasan Reject SPK Tertinggi: {top_rej_reasons_str}.\n"
                f"--- DATA TABEL 1 (PENJUALAN KOOR/COUNTER) ---\n{raw_t1}\n--- DATA TABEL 2 (PROSES KERJA KOOR/COUNTER) ---\n{raw_t2}\n--- DATA TABEL 3 (LEASING KOOR/COUNTER) ---\n{raw_t3}\n--- DATA TABEL 4 (PER TYPE) ---\n{raw_t4}\n--- DATA SALESMAN AKTIF ZONA KRITIS (NON-COUNTER, DB>=2) ---\n{top_bad_raw_str}"
            )
            raw_context_for_ai += f"\n--- AKTIFITAS MD: SUB PROSPECT TYPE EVENT ---\n{default_cond_md}\n--- PROSPECT MEDIA SOSIAL ---\n{default_cond_sosmed}"
            raw_context_for_ai += (f"\n--- INTEL LOKAL RING 1 + PROFIL PEMBELI + MODEL POPULER + FORMAT VIRAL + FYP + HOOK + KEYWORD/TAGAR + STRATEGI LIVE + KALENDER 7 HARI (lokasi: Kecamatan {_lok_now[0]}, Kab. {_lok_now[1]}; hasil Deep Research tersimpan {_intel_now.get('ts', '-')}) ---\n{str(_intel_now.get('text', ''))[:12000]}" if (_lok_now and _intel_now.get('text')) else "\n--- INTEL LOKAL RING 1 ---\n(KOSONG — belum ada intel lokal untuk dealer ini)")
            try:
                st.session_state[cache_key] = call_gemini_ai_table(active_api_key, raw_context_for_ai)
                st.success('✅ Narasi Dinamis AI Gemini dengan Target Rasional (Maks 35 kata per kotak) berhasil dibuat!')
            except Exception:
                st.session_state[cache_key] = build_smart_dynamic_narrative()
                st.success('✅ Narasi Dinamis berbasis Analisa Silang Tabel 1–5 berhasil diperbarui! (Tips: Gunakan key berawalan `AIzaSy...` dari Google AI Studio pada menu pengaturan di kanan atas jika ingin terhubung ke Cloud LLM).')

    ai_res = st.session_state.get(cache_key, {})
    analisa_rows_data = [
        ('🏢 STU Dealer', limit_words(ai_res.get('cond_dealer', default_cond_dealer)), limit_words(ai_res.get('plan_dealer') or default_plan_merged['plan_dealer'], MAX_PLAN_WORDS)),
        ('🏍️ STU Per Type', limit_words(ai_res.get('cond_type', default_cond_type)), limit_words(ai_res.get('plan_type') or default_plan_merged['plan_type'], MAX_PLAN_WORDS)),
        ('💼 Leasing', limit_words(ai_res.get('cond_leasing', default_cond_leasing)), limit_words(ai_res.get('plan_leasing') or default_plan_merged['plan_leasing'], MAX_PLAN_WORDS)),
        ('👔 STU Koordinator', limit_words(ai_res.get('cond_koor', default_cond_koor)), limit_words(ai_res.get('plan_koor') or default_plan_merged['plan_koor'], MAX_PLAN_WORDS)),
        ('🏪 STU Counter', limit_words(ai_res.get('cond_counter', default_cond_counter)), limit_words(ai_res.get('plan_counter') or default_plan_merged['plan_counter'], MAX_PLAN_WORDS)),
        ('👥 STU Man Power', limit_words(ai_res.get('cond_mp', default_cond_mp)), limit_words(ai_res.get('plan_mp') or default_plan_merged['plan_mp'], MAX_PLAN_WORDS)),
        ('📣 Aktifitas MD (Event)', limit_words(ai_res.get('cond_md', default_cond_md)), limit_words(ai_res.get('plan_md') or default_plan_merged['plan_md'], MAX_PLAN_WORDS)),
        ('📱 Media Sosial', limit_words(ai_res.get('cond_sosmed', default_cond_sosmed)), limit_words(ai_res.get('plan_sosmed') or default_plan_merged['plan_sosmed'], MAX_PLAN_WORDS)),
    ]

    analisa_rows_data.append(('🌾 Market Overview', str(ai_res.get('cond_lokal') or default_cond_lokal), str(ai_res.get('plan_lokal') or default_plan_lokal)))   # TANPA batas kata
    analisa_rows_data.append(('🎬 Konten & Live', str(ai_res.get('cond_konten') or default_cond_konten), str(ai_res.get('plan_konten') or default_plan_konten)))   # TANPA batas kata

    rows_html_list, copy_texts_dict = [], {}
    for idx_r, (item_lbl, c_txt, p_txt) in enumerate(analisa_rows_data):
        cid, pid = f"cond_txt_{idx_r}", f"plan_txt_{idx_r}"
        copy_texts_dict[cid], copy_texts_dict[pid] = c_txt, p_txt
        _btn = lambda i_, lb_: f'<div class="cell-btn-wrap no-capture"><button class="cell-copy-btn" onclick="copyCellText(\'{i_}\', this)">{lb_}</button></div>'
        if 'Market Overview' in item_lbl or 'Konten & Live' in item_lbl: _hc, _hp = format_full_html(c_txt), format_full_html(p_txt)
        else: _hc, _hp = format_paragraphs_html(c_txt), format_paragraphs_html(p_txt, MAX_PLAN_WORDS)
        rows_html_list.append(f'<tr><td class="item-col">{item_lbl}</td><td class="cond-col">{_hc}{_btn(cid, "📋 Copy Condition")}</td><td class="plan-col">{_hp}{_btn(pid, "📋 Copy Action Plan & How To")}</td></tr>')

    tabel_analisa_dom_id = f"Capture_Analisa_{re.sub(r'[^a-zA-Z0-9]', '_', dlr_pil)}"
    copy_payload_json, safe_dlr_fname = json.dumps(copy_texts_dict), re.sub(r'[^a-zA-Z0-9_-]', '_', f"Analisa_ActionPlan_{dlr_pil}_Tgl_{tanggal_akhir}")

    components.html(f"""<html><head><script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script><style>
    body {{ margin: 0; padding: 0; background: transparent; font-family: 'Source Sans Pro', sans-serif; color: #1E3A8A; }}
    .compact-table-wrap {{ width: 100%; overflow-x: auto; border-radius: 8px; border: 1px solid #8FA8F0; background-color: #FFFFFF; }}
    .cap-title-banner {{ background: linear-gradient(90deg, #4318FF 0%, #3B6BFF 100%); color: #FFFFFF !important; font-family: 'Source Sans Pro', sans-serif; font-size: 15px; font-weight: 800; padding: 9px 14px; border-bottom: 2px solid #3B18FF; letter-spacing: 0.4px; text-align: left; }}
    table.narrative-tbl {{ width: 100%; border-collapse: collapse; font-family: 'Source Sans Pro', sans-serif; font-size: 13.5px; background-color: #FFFFFF; }}
    table.narrative-tbl th {{ background-color: #4318FF; color: #FFFFFF; font-weight: 700; padding: 10px 14px; border: 1px solid #8FA8F0; text-align: left; font-size: 13.5px; }}
    table.narrative-tbl td {{ padding: 10px 14px; border: 1px solid #8FA8F0; text-align: left; vertical-align: top; color: #1E3A8A; line-height: 1.55; font-weight: 400; }}
    table.narrative-tbl td.item-col {{ width: 12%; color: #1E3A8A; text-align: left; background-color: #EAF0FF; white-space: nowrap; font-weight: 600; }}
    table.narrative-tbl td.cond-col {{ width: 34%; background-color: #FFFFFF; }}
    table.narrative-tbl td.plan-col {{ width: 54%; background-color: #FFFFFF; border-left: 3px solid #0891B2; }}
    p.nar-p {{ margin: 0 0 6px 0; padding: 0; color: #1E3A8A; font-weight: 400; line-height: 1.55; text-align: left; }}
    p.nar-p:last-of-type {{ margin-bottom: 4px; }}
    .cell-btn-wrap {{ display: flex; justify-content: flex-end; margin-top: 4px; }}
    .cell-copy-btn {{ background-color: #EAF0FF; color: #1E3A8A; border: 1px solid #8FA8F0; border-radius: 5px; padding: 3px 9px; font-size: 11.5px; font-weight: 600; cursor: pointer; transition: all 0.15s; }}
    .cell-copy-btn:hover {{ background-color: #4318FF; color: #FFFFFF; border-color: #4318FF; }}
    .bottom-toolbar {{ display: flex; align-items: center; gap: 10px; margin-top: 10px; padding-bottom: 6px; flex-wrap: wrap; }}
    .act-btn {{ background-color: #EAF0FF; color: #1E3A8A; border: 1px solid #8FA8F0; border-radius: 6px; padding: 6px 13px; font-size: 12.5px; font-weight: 600; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; transition: all 0.15s; }}
    .act-btn:hover {{ background-color: #4318FF; color: #FFFFFF; border-color: #4318FF; }}
    .print-btn {{ background-color: #4318FF; color: #FFFFFF; border: 1px solid #4318FF; }}
    .print-btn:hover {{ background-color: #3311CC; }}
    #status_analisa {{ font-size: 12.5px; color: #12A150; font-weight: 600; }}
</style></head><body>
<div id="{tabel_analisa_dom_id}" class="compact-table-wrap">
    <div class="cap-title-banner capture-only-banner" style="display:none;">🐺 {jdl_rev_6}</div>
    <table class="narrative-tbl">
        <thead><tr><th style="width:12%;">ITEM</th><th style="width:34%;">CONDITION (ANALISA SINGKAT MAKS 35 KATA — IDEAL: DB Q 30% | STU% 10% | ACC% 50%)</th><th style="width:54%;">ACTION PLAN &amp; HOW TO (TARGET + CARA MENCAPAINYA, MAKS 40 KATA — {horizon_lbl.upper()})</th></tr></thead>
        <tbody>{''.join(rows_html_list)}</tbody>
    </table>
</div>
<div class="bottom-toolbar">
    <button class="act-btn" onclick="captureAnalisaTbl('copy')">📸 Copy Tabel (Gambar)</button>
    <button class="act-btn" onclick="captureAnalisaTbl('jpg')">📥 Download JPG</button>
    <button class="act-btn print-btn" onclick="printAnalisaTbl()">🖨️ Print / Print Preview Tabel Analisa</button>
    <span id="status_analisa"></span>
</div>
<script>
{_H2C_JS}
    const cellTexts = {copy_payload_json};
function fallbackCopyText(text) {{
    const ta = document.createElement('textarea'); ta.value = text; ta.style.position = 'fixed'; ta.style.left = '-9999px';
    document.body.appendChild(ta); ta.select(); document.execCommand('copy'); document.body.removeChild(ta);
}}
async function copyCellText(keyId, btnEl) {{
    const txt = cellTexts[keyId] || ''; const origLabel = btnEl.innerText;
    try {{ await navigator.clipboard.writeText(txt); }} catch (e) {{ fallbackCopyText(txt); }}
    btnEl.innerText = '✅ Tersalin!'; btnEl.style.backgroundColor = '#12A150'; btnEl.style.color = '#FFFFFF';
    setTimeout(() => {{ btnEl.innerText = origLabel; btnEl.style.backgroundColor = ''; btnEl.style.color = ''; }}, 2000);
}}
async function captureAnalisaTbl(mode) {{
    const msg = document.getElementById('status_analisa'); msg.style.color = '#D68A00'; msg.innerText = 'Memproses gambar tabel analisa...';
    const tblEl = document.getElementById('{tabel_analisa_dom_id}');
    const btns = tblEl.querySelectorAll('.no-capture');
    const bannerEl = tblEl.querySelector('.capture-only-banner');
    btns.forEach(b => b.style.display = 'none');
    if (bannerEl) bannerEl.style.display = 'block';
    try {{
        const canvas = await html2canvas(tblEl,h2cO(tblEl));
        btns.forEach(b => b.style.display = 'flex');
        if (bannerEl) bannerEl.style.display = 'none';
        if (mode === 'copy') {{
            canvas.toBlob(async (blob) => {{
                try {{
                    await navigator.clipboard.write([new ClipboardItem({{ 'image/png': blob }})]);
                    msg.style.color = '#12A150'; msg.innerText = '✅ Gambar Tabel Analisa + Judul disalin ke Clipboard! (Siap Ctrl+V di WA/Word/Excel)';
                }} catch (err) {{
                    const a = document.createElement('a'); a.href = canvas.toDataURL('image/jpeg', 0.95); a.download = '{safe_dlr_fname}.jpg'; a.click();
                    msg.style.color = '#0891B2'; msg.innerText = '📥 Gambar otomatis diunduh sebagai JPG.';
                }}
                setTimeout(() => msg.innerText = '', 4500);
            }}, 'image/png');
        }} else {{
            const a = document.createElement('a'); a.href = canvas.toDataURL('image/jpeg', 0.95); a.download = '{safe_dlr_fname}.jpg'; a.click();
            msg.style.color = '#12A150'; msg.innerText = '✅ File {safe_dlr_fname}.jpg berhasil diunduh!';
            setTimeout(() => msg.innerText = '', 4000);
        }}
    }} catch (e) {{
        btns.forEach(b => b.style.display = 'flex');
        if (bannerEl) bannerEl.style.display = 'none';
        msg.style.color = '#E0115F'; msg.innerText = 'Gagal: ' + e.message;
    }}
}}
function printAnalisaTbl() {{
    const tblClone = document.getElementById('{tabel_analisa_dom_id}').cloneNode(true);
    tblClone.querySelectorAll('.no-capture').forEach(el => el.remove());
    tblClone.querySelectorAll('.capture-only-banner').forEach(el => el.remove());
    const w = window.open('', '_blank', 'width=1100,height=800');
    w.document.write(`
        <html><head><title>Print Review Analisa — DEALER {dlr_pil} (1 s.d {tanggal_akhir} {periode_bulan_tahun})</title>
        <style>
            @page {{ size: A4 landscape; margin: 12mm; }}
            body {{ font-family: Arial, sans-serif; color: #111827; background: #FFFFFF; margin: 0; padding: 10px; }}
            h2 {{ color: #1E3A8A; margin: 0 0 4px 0; font-size: 18px; }}
            .sub {{ color: #4B5563; font-size: 12.5px; margin-bottom: 12px; font-weight: 600; }}
            table.narrative-tbl {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
            table.narrative-tbl th {{ background-color: #1E3A8A !important; color: #FFFFFF !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; padding: 8px 10px; border: 1px solid #1F2937; text-align: left; }}
            table.narrative-tbl td {{ padding: 8px 10px; border: 1px solid #8FA8F0; vertical-align: top; text-align: left; line-height: 1.5; color: #111827; }}
            table.narrative-tbl td.item-col {{ font-weight: bold; width: 14%; background-color: #F3F4F6 !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; text-align: left; white-space: nowrap; }}
            p.nar-p {{ margin: 0; }}
            .no-print-bar {{ margin-bottom: 12px; padding: 8px 12px; background: #EEF2FF; border: 1px solid #4318FF; border-radius: 6px; display: flex; justify-content: space-between; align-items: center; }}
            .no-print-bar button {{ background: #4318FF; color: #fff; border: none; padding: 6px 14px; border-radius: 5px; font-weight: bold; cursor: pointer; }}
            @media print {{ .no-print-bar {{ display: none !important; }} }}
        </style></head><body>
        <div class="no-print-bar">
            <span><strong>🖨️ Print Preview:</strong> Gunakan pengaturan <em>Landscape</em> pada dialog printer untuk hasil cetak terbaik.</span>
            <button onclick="window.print()">🖨️ Cetak Sekarang / Simpan PDF</button>
        </div>
        <h2>TABEL ANALISA & ACTION PLAN — DEALER {dlr_pil}</h2>
        <div class="sub">Periode Analisa: 1 s.d {tanggal_akhir} {periode_bulan_tahun} | Fokus Horizon: {horizon_lbl} | Acuan Ideal: DB Quality 30%, STU% 10%, ACC% 50%</div>
        ` + tblClone.innerHTML + `
        <script>setTimeout(() => window.print(), 400);<\\/script></body></html>
    `);
    w.document.close();
}}
</script></body></html>""", height=780, scrolling=True)

    st.divider()
    bsg_render_stu_per_leasing_faktur()
if _an_inline: _an_cm.__exit__(None, None, None)

# ══ Pemantau memori + pelepasan memori bekas pakai (akhir setiap run halaman) ══
# Tiap run mengolah DataFrame besar; Python/pandas sering tidak mengembalikan memori bekas ke sistem sehingga RSS naik pelan-pelan sampai
# "app has gone over its resource limits". gc.collect() + malloc_trim(0) membantu mengembalikannya, dan baris "[MEM]" di log (Manage app)
# menunjukkan menu mana yang paling berat. Seluruh blok dibungkus try agar tidak pernah mengganggu aplikasi.
try:
    import gc as _gc_, ctypes as _ct_, logging as _lg_
    @st.cache_resource(show_spinner=False)
    def _mem_state(): return {'t': 0.0, 'peak': 0.0}
    def _rss_mb():
        with open('/proc/self/status') as f_:
            for ln_ in f_:
                if ln_.startswith('VmRSS:'): return int(ln_.split()[1]) / 1024.0
        return -1.0
    _ms_ = _mem_state(); _r0_ = _rss_mb()
    if time.time() - _ms_['t'] > 20:   # paling sering tiap 20 detik agar tidak membebani
        _ms_['t'] = time.time(); _gc_.collect()
        try: _ct_.CDLL('libc.so.6').malloc_trim(0)
        except Exception: pass
    _r1_ = _rss_mb(); _ms_['peak'] = max(_ms_['peak'], _r0_)
    print(f"[MEM] menu={globals().get('menu_pilihan', '?')} rss_akhir_run={_r0_:.0f}MB setelah_bersih={_r1_:.0f}MB puncak_sejak_start={_ms_['peak']:.0f}MB", flush=True)
    for _n_ in list(_lg_.root.manager.loggerDict):   # peringatan deprecation st.components (ribuan baris/hari) memenuhi log 10.000 baris → log krisis ikut terpotong
        if _n_.startswith('streamlit') and 'deprecat' in _n_.lower(): _lg_.getLogger(_n_).setLevel(_lg_.ERROR)
except Exception: pass
