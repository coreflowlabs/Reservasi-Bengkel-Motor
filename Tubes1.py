import base64
import html
import os
import sqlite3
from contextlib import closing
from datetime import date

import streamlit as st
import streamlit.components.v1 as components

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "bengkel.db")
BG_IMAGE = "ilustrasi bengkel.jpg"

STATUS_VALID = ["Menunggu", "Diproses", "Selesai"]
DAFTAR_SERVIS = [
    "Servis Ringan / Tune Up",
    "Ganti Oli",
    "Servis CVT / Rantai",
    "Ganti Kampas Rem",
    "Servis Besar",
    "Perbaikan Kelistrikan",
]


def _muat_layer_background(nama_file: str) -> str:
    path_gambar = os.path.join(BASE_DIR, nama_file)
    if not os.path.exists(path_gambar):
        return "radial-gradient(circle at 20% 20%, #3b4f6e 0%, #1c2434 55%, #0e131d 100%)"
    ekstensi = os.path.splitext(nama_file)[1].lower().lstrip(".")
    tipe_mime = "jpeg" if ekstensi in ("jpg", "jpeg") else ekstensi
    with open(path_gambar, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return (
        "linear-gradient(180deg, rgba(10, 12, 18, 0.08) 0%, rgba(10, 12, 18, 0.18) 100%), "
        f'url("data:image/{tipe_mime};base64,{encoded}")'
    )


def terapkan_tema_liquid_glass(nama_file: str) -> None:
    if not os.path.exists(os.path.join(BASE_DIR, nama_file)):
        st.warning(f"File background '{nama_file}' belum ditemukan di folder proyek ({BASE_DIR}).")

    bg_layer = _muat_layer_background(nama_file)
    css = """
    <style>
    :root { --lg-bg: rgba(255,255,255,.08); --lg-bg-hi: rgba(255,255,255,.14); --lg-pop: rgba(22,26,34,.58); --lg-bd: rgba(255,255,255,.22); --lg-bd-hi: rgba(255,255,255,.50); --lg-sh: 0 18px 44px rgba(0,0,0,.40), inset 0 1px 0 rgba(255,255,255,.28); }
    .stApp, .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp input, .stApp button, #macos-titlebar, #macos-dock { font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", "Segoe UI", sans-serif !important; }
    .stApp { background-image: __BG_LAYER__ !important; background-size: cover !important; background-position: center !important; background-attachment: fixed !important; }
    [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; overflow-x: hidden !important; }
    [data-testid="stMain"] { display: block !important; overflow-y: auto !important; }
    [data-testid="stHeader"] { background: transparent !important; pointer-events: none !important; }
    [data-testid="stAppDeployButton"], [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stHeaderActionElements"], #MainMenu, footer { display: none !important; }
    .element-container:has(iframe[height="0"]), [data-testid="stElementContainer"]:has(iframe[height="0"]), [data-testid="stCustomComponentV1"]:has(iframe[height="0"]) { position: fixed !important; width: 0 !important; height: 0 !important; margin: 0 !important; padding: 0 !important; border: 0 !important; overflow: hidden !important; opacity: 0 !important; pointer-events: none !important; }

    @keyframes macOpenAnim { 0% { opacity: 0; transform: translateY(22px) scale(.92); } 100% { opacity: 1; transform: translateY(0) scale(1); } }
    @keyframes macPop { from { opacity: 0; transform: translateY(-8px) scale(.97); filter: blur(6px); } to { opacity: 1; transform: none; filter: blur(0); } }
    @keyframes macL { from { opacity: 0; transform: translateX(-22px) scale(.985); filter: blur(6px); } to { opacity: 1; transform: none; filter: blur(0); } }
    @keyframes macR { from { opacity: 0; transform: translateX(22px) scale(.985); filter: blur(6px); } to { opacity: 1; transform: none; filter: blur(0); } }
    .st-key-panel_form { animation: macL .42s cubic-bezier(.22,1,.36,1) both; will-change: transform, opacity, filter; }
    .st-key-panel_daftar { animation: macR .42s cubic-bezier(.22,1,.36,1) both; will-change: transform, opacity, filter; }

    [data-testid="stMainBlockContainer"], div.block-container { display: block !important; flex: none !important; position: relative !important; width: calc(100% - 2rem) !important; max-width: 820px !important; height: auto !important; min-height: 0 !important; max-height: none !important; box-sizing: border-box !important; overflow: visible !important; margin: 1.5rem auto 6.5rem auto !important; padding: 4.8rem 2.2rem 3.0rem 2.2rem !important; border-radius: 26px !important; background: linear-gradient(150deg, rgba(255,255,255,.20) 0%, rgba(28,32,42,.42) 48%, rgba(18,22,32,.50) 100%) !important; backdrop-filter: blur(28px) saturate(195%) brightness(1.06) !important; -webkit-backdrop-filter: blur(28px) saturate(195%) brightness(1.06) !important; border: 1px solid rgba(255,255,255,.30) !important; border-top-color: rgba(255,255,255,.52) !important; border-left-color: rgba(255,255,255,.38) !important; box-shadow: 0 32px 72px rgba(0,0,0,.44), 0 8px 24px rgba(0,0,0,.24), inset 0 1px .5px rgba(255,255,255,.52), inset 0 -1px .5px rgba(255,255,255,.12) !important; transform-origin: center bottom !important; transition: max-width .4s cubic-bezier(.22,1,.36,1), width .4s cubic-bezier(.22,1,.36,1), transform .46s cubic-bezier(.22,1,.36,1), opacity .34s ease !important; }
    [data-testid="stMainBlockContainer"].mac-opening, div.block-container.mac-opening { animation: macOpenAnim .48s cubic-bezier(.16,1,.3,1) forwards !important; }
    [data-testid="stMainBlockContainer"].mac-minimized, div.block-container.mac-minimized { transform: translateY(52vh) scale(.12) perspective(900px) rotateX(22deg) !important; opacity: 0 !important; pointer-events: none !important; }
    [data-testid="stMainBlockContainer"].mac-closed, div.block-container.mac-closed { transform-origin: center center !important; transform: translateY(16px) scale(.86) !important; opacity: 0 !important; pointer-events: none !important; }
    [data-testid="stMainBlockContainer"].mac-maximized, div.block-container.mac-maximized { width: min(96vw, 1400px) !important; max-width: min(96vw, 1400px) !important; height: auto !important; min-height: calc(100vh - 1.5rem) !important; max-height: none !important; margin: .75rem auto !important; padding: 4.6rem 2.4rem 6.8rem 2.4rem !important; border-radius: 22px !important; }
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"], [data-testid="stForm"], [data-testid="stForm"] > div, [data-testid="stForm"] [data-testid="stVerticalBlock"] { height: auto !important; min-height: 0 !important; max-height: none !important; flex: none !important; overflow: visible !important; }

    #macos-titlebar { position: absolute; top: 0; left: 0; right: 0; height: 48px; padding: 0 18px; box-sizing: border-box; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; background: linear-gradient(180deg, rgba(255,255,255,.16) 0%, rgba(255,255,255,.04) 100%); border-bottom: 1px solid rgba(255,255,255,.18); border-radius: 26px 26px 0 0; user-select: none; z-index: 9998; pointer-events: auto !important; cursor: default; }
    .mac-maximized #macos-titlebar { border-radius: 22px 22px 0 0; }
    #macos-traffic-lights { display: inline-flex; align-items: center; gap: 8px; width: fit-content; pointer-events: auto !important; }
    .mac-dot { width: 13px; height: 13px; border-radius: 50%; border: .5px solid rgba(0,0,0,.24); padding: 0; margin: 0; display: inline-flex; align-items: center; justify-content: center; cursor: pointer !important; pointer-events: auto !important; outline: none; position: relative; box-shadow: inset 0 1px 1px rgba(255,255,255,.45), 0 1px 2px rgba(0,0,0,.25); transition: transform .14s ease, filter .14s ease; }
    .mac-dot:active { transform: scale(.88); filter: brightness(.88); }
    #btn-mac-close { background: radial-gradient(circle at 35% 30%, #ff857e 0%, #ff5f57 62%, #e0463e 100%); }
    #btn-mac-min { background: radial-gradient(circle at 35% 30%, #ffd56e 0%, #febc2e 62%, #df9d16 100%); }
    #btn-mac-max { background: radial-gradient(circle at 35% 30%, #6ee07e 0%, #28c840 62%, #1ca430 100%); }
    .mac-dot svg { width: 8px; height: 8px; opacity: 0; stroke: rgba(35,18,10,.78); stroke-width: 1.8; stroke-linecap: round; transition: opacity .14s ease; pointer-events: none; }
    #macos-traffic-lights:hover .mac-dot svg { opacity: 1; }
    #macos-title-text { font-size: 13px; font-weight: 600; letter-spacing: .01em; color: rgba(255,255,255,.88); text-shadow: 0 1px 6px rgba(0,0,0,.28); white-space: nowrap; }
    #macos-title-spacer { display: flex; justify-content: flex-end; }
    .macos-status-chip { font-size: 11px; font-weight: 500; color: rgba(255,255,255,.76); padding: 3px 10px; border-radius: 999px; background: rgba(255,255,255,.10); border: 1px solid rgba(255,255,255,.18); }

    .lg-hero { margin: .1rem 0 1.05rem 0; }
    .lg-hero-title { font-size: 1.9rem; font-weight: 700; letter-spacing: -.028em; line-height: 1.18; color: #fff; text-shadow: 0 2px 12px rgba(0,0,0,.30); margin: 0; }
    .lg-hero-sub { font-size: .9rem; color: rgba(255,255,255,.74); margin: .32rem 0 0 0; }
    .lg-section-title { font-size: 1.18rem; font-weight: 650; letter-spacing: -.015em; color: rgba(255,255,255,.96); margin: .55rem 0 .75rem 0; }

    [data-testid="stButtonGroup"] { background: rgba(255,255,255,.11) !important; backdrop-filter: blur(20px) saturate(165%) !important; -webkit-backdrop-filter: blur(20px) saturate(165%) !important; border: 1px solid rgba(255,255,255,.24) !important; border-radius: 999px !important; padding: 4px !important; gap: 4px !important; width: fit-content !important; display: inline-flex !important; box-shadow: inset 0 1px 0 rgba(255,255,255,.24), 0 6px 18px rgba(0,0,0,.20) !important; }
    [data-testid="stButtonGroup"] button, button[kind="segmented_control"], [data-testid="stBaseButton-segmented_control"] { background: transparent !important; border: 1px solid transparent !important; border-radius: 999px !important; color: rgba(255,255,255,.76) !important; padding: .42rem 1.25rem !important; min-height: 0 !important; height: auto !important; font-size: .88rem !important; font-weight: 500 !important; box-shadow: none !important; transition: all .22s cubic-bezier(.22,1,.36,1) !important; outline: none !important; }
    [data-testid="stButtonGroup"] button p, button[kind="segmented_control"] p, button[kind="segmented_controlActive"] p { color: inherit !important; font-size: .88rem !important; font-weight: inherit !important; margin: 0 !important; }
    [data-testid="stButtonGroup"] button:hover, button[kind="segmented_control"]:hover { color: #fff !important; background: rgba(255,255,255,.12) !important; }
    [data-testid="stButtonGroup"] button[kind="segmented_controlActive"], [data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"], [data-testid="stButtonGroup"] button[aria-pressed="true"], [data-testid="stButtonGroup"] button[aria-checked="true"], button[kind="segmented_controlActive"], [data-testid="stBaseButton-segmented_controlActive"] { background: linear-gradient(180deg, rgba(255,255,255,.34) 0%, rgba(255,255,255,.18) 100%) !important; border: 1px solid rgba(255,255,255,.44) !important; color: #fff !important; font-weight: 600 !important; box-shadow: 0 4px 14px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.56) !important; }

    [data-testid="stForm"] { display: block !important; box-sizing: border-box !important; background: linear-gradient(165deg, rgba(255,255,255,.12) 0%, rgba(18,22,32,.32) 100%) !important; border: 1px solid rgba(255,255,255,.24) !important; border-top-color: rgba(255,255,255,.38) !important; border-radius: 20px !important; padding: 1.35rem 1.45rem 1.55rem 1.45rem !important; margin-bottom: .4rem !important; box-shadow: inset 0 1px 0 rgba(255,255,255,.28), 0 12px 30px rgba(0,0,0,.20) !important; }
    [data-testid="stWidgetLabel"] p { color: rgba(255,255,255,.90) !important; font-size: .85rem !important; font-weight: 500 !important; letter-spacing: .005em !important; }

    /* Semua input, selectbox, date input — Liquid Glass bebas pink */
    [data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div, [data-testid="stDateInput"] [data-baseweb="input"], [data-testid="stNumberInput"] > div { background: var(--lg-bg) !important; border: 1px solid var(--lg-bd) !important; border-radius: 13px !important; backdrop-filter: blur(18px) saturate(165%) !important; -webkit-backdrop-filter: blur(18px) saturate(165%) !important; color: #fff !important; box-shadow: inset 0 1px 0 rgba(255,255,255,.16) !important; transition: all .2s ease !important; }
    [data-baseweb="input"]:hover, [data-baseweb="textarea"]:hover, [data-baseweb="select"] > div:hover, [data-testid="stDateInput"] [data-baseweb="input"]:hover { background: rgba(255,255,255,.12) !important; border-color: rgba(255,255,255,.34) !important; }
    [data-baseweb="input"]:focus-within, [data-baseweb="textarea"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="select"] > div[aria-expanded="true"], [data-testid="stDateInput"] [data-baseweb="input"]:focus-within { background: var(--lg-bg-hi) !important; border-color: var(--lg-bd-hi) !important; outline: none !important; box-shadow: 0 0 0 3px rgba(255,255,255,.13), inset 0 1px 0 rgba(255,255,255,.34) !important; }
    [data-baseweb="base-input"], [data-baseweb="input"] input, [data-baseweb="textarea"] textarea, [data-baseweb="select"] input { background: transparent !important; border: none !important; box-shadow: none !important; color: #fff !important; caret-color: #fff !important; }
    [data-baseweb="input"] input::placeholder, [data-baseweb="textarea"] textarea::placeholder { color: rgba(255,255,255,.48) !important; }
    [data-baseweb="select"] svg, [data-testid="stDateInput"] svg { color: rgba(255,255,255,.82) !important; fill: rgba(255,255,255,.82) !important; }
    [data-testid="stButton"] button:focus, [data-testid="stFormSubmitButton"] button:focus, [data-testid="stButtonGroup"] button:focus { outline: none !important; box-shadow: 0 0 0 3px rgba(255,255,255,.16) !important; }

    /* Portal Kalender & Dropdown (tanpa scope .stApp) — Liquid Glass bebas pink */
    [data-baseweb="popover"] { background: transparent !important; box-shadow: none !important; }
    [data-baseweb="popover"] > div { background: var(--lg-pop) !important; backdrop-filter: blur(28px) saturate(190%) !important; -webkit-backdrop-filter: blur(28px) saturate(190%) !important; border: 1px solid var(--lg-bd) !important; border-radius: 18px !important; box-shadow: var(--lg-sh) !important; }
    [data-baseweb="calendar"], [data-baseweb="calendar"] *, [data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] [role="listbox"], [data-baseweb="popover"] ul { background: transparent !important; border: none !important; box-shadow: none !important; }
    [data-baseweb="calendar"] button { color: rgba(255,255,255,.92) !important; }
    [data-baseweb="calendar"] [aria-selected="true"]::before, [data-baseweb="calendar"] [aria-selected="true"]::after { background: transparent !important; border-color: transparent !important; box-shadow: none !important; }
    [data-baseweb="calendar"] [aria-selected="true"] { background: rgba(255,255,255,.24) !important; border: 1px solid rgba(255,255,255,.52) !important; border-radius: 11px !important; color: #fff !important; font-weight: 700 !important; box-shadow: inset 0 1px 0 rgba(255,255,255,.45), 0 4px 12px rgba(0,0,0,.25) !important; }
    [data-baseweb="calendar"] [role="gridcell"]:hover:not([aria-selected="true"]) { background: rgba(255,255,255,.15) !important; border-radius: 10px !important; }
    ul[role="listbox"] li[role="option"] { color: rgba(255,255,255,.92) !important; border-radius: 10px !important; margin: 2px 6px !important; transition: background .15s ease !important; }
    ul[role="listbox"] li[role="option"]:hover, ul[role="listbox"] li[aria-selected="true"] { background: rgba(255,255,255,.18) !important; color: #fff !important; }

    /* Tombol utama Liquid Glass Blue */
    [data-testid="stFormSubmitButton"] { display: block !important; height: auto !important; margin: .45rem 0 0 0 !important; }
    button[kind="primary"], [data-testid="stFormSubmitButton"] button, [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] { background: linear-gradient(180deg, rgba(72,166,255,.95) 0%, rgba(10,132,255,.92) 100%) !important; color: #fff !important; border: 1px solid rgba(255,255,255,.34) !important; border-radius: 999px !important; font-weight: 600 !important; font-size: .9rem !important; padding: .5rem 1.75rem !important; box-shadow: 0 6px 20px rgba(10,132,255,.38), inset 0 1px 0 rgba(255,255,255,.46) !important; transition: transform .16s ease, filter .16s ease, box-shadow .16s ease !important; }
    button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] button:hover, [data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover { filter: brightness(1.08) !important; transform: translateY(-1px) !important; box-shadow: 0 10px 24px rgba(10,132,255,.48), inset 0 1px 0 rgba(255,255,255,.55) !important; }
    button[kind="primary"]:active, [data-testid="stFormSubmitButton"] button:active, [data-testid="stBaseButton-primary"]:active, [data-testid="stBaseButton-primaryFormSubmit"]:active { transform: scale(.97) !important; }

    /* Stat pills, tabel, badge & toast Liquid Glass */
    .lg-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin: .4rem 0 1rem 0; }
    .lg-stat-card { background: linear-gradient(160deg, rgba(255,255,255,.14) 0%, rgba(255,255,255,.05) 100%); border: 1px solid rgba(255,255,255,.22); border-radius: 14px; padding: .65rem .85rem; box-shadow: inset 0 1px 0 rgba(255,255,255,.28); }
    .lg-stat-label { font-size: .72rem; color: rgba(255,255,255,.68); text-transform: uppercase; letter-spacing: .05em; }
    .lg-stat-val { font-size: 1.32rem; font-weight: 700; color: #fff; margin-top: 2px; font-variant-numeric: tabular-nums; }
    .lg-table-wrap { width: 100%; overflow-x: auto; border-radius: 18px; background: rgba(14,18,28,.36); border: 1px solid rgba(255,255,255,.20); box-shadow: inset 0 1px 0 rgba(255,255,255,.20), 0 10px 26px rgba(0,0,0,.22); margin: .35rem 0 1.2rem 0; }
    .lg-table { width: 100%; border-collapse: collapse; font-size: .86rem; color: rgba(255,255,255,.92); }
    .lg-table thead th { text-align: left; font-size: .74rem; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; color: rgba(255,255,255,.70); padding: .78rem .95rem; background: rgba(255,255,255,.07); border-bottom: 1px solid rgba(255,255,255,.14); white-space: nowrap; }
    .lg-table tbody td { padding: .74rem .95rem; border-bottom: 1px solid rgba(255,255,255,.08); font-variant-numeric: tabular-nums; vertical-align: middle; }
    .lg-table tbody tr:last-child td { border-bottom: none; }
    .lg-table tbody tr:hover td { background: rgba(255,255,255,.06); }
    .lg-plate { display: inline-block; padding: 2px 9px; border-radius: 7px; font-size: .8rem; font-weight: 600; letter-spacing: .04em; background: rgba(255,255,255,.11); border: 1px solid rgba(255,255,255,.20); color: #fff; white-space: nowrap; }
    .lg-badge { display: inline-flex; align-items: center; gap: 7px; padding: 3.5px 11px; border-radius: 999px; font-size: .78rem; font-weight: 500; letter-spacing: .01em; white-space: nowrap; background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.16); color: rgba(245,245,247,.92); box-shadow: inset 0 1px 0 rgba(255,255,255,.12); }
    .lg-badge-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
    .lg-menunggu .lg-badge-dot { background: #E5A93C; box-shadow: 0 0 0 2px rgba(229,169,60,.18); }
    .lg-diproses .lg-badge-dot { background: #7D94B5; box-shadow: 0 0 0 2px rgba(125,148,181,.20); }
    .lg-selesai .lg-badge-dot { background: #6BA884; box-shadow: 0 0 0 2px rgba(107,168,132,.20); }

    /* Popup .lg-toast & st.alert menjadi full Liquid Glass tanpa garis kiri solid */
    .lg-toast, [data-testid="stAlert"], [data-testid="stToast"] { display: flex; align-items: center; gap: 11px; padding: .76rem 1.05rem; border-radius: 16px !important; margin: .75rem 0 .25rem 0; font-size: .86rem; font-weight: 500; letter-spacing: .005em; color: #f8fafc !important; border: 1px solid var(--lg-bd) !important; backdrop-filter: blur(26px) saturate(190%) !important; -webkit-backdrop-filter: blur(26px) saturate(190%) !important; box-shadow: var(--lg-sh) !important; animation: macPop .36s cubic-bezier(.22,1,.36,1) both; }
    .lg-toast-success, [data-testid="stAlert"] { background: linear-gradient(135deg, rgba(107,168,132,.20), rgba(255,255,255,.08)) !important; }
    .lg-toast-warning { background: linear-gradient(135deg, rgba(229,169,60,.20), rgba(255,255,255,.08)) !important; }
    .lg-toast-error { background: linear-gradient(135deg, rgba(217,107,107,.20), rgba(255,255,255,.08)) !important; }
    .lg-toast-info { background: linear-gradient(135deg, rgba(125,148,181,.20), rgba(255,255,255,.08)) !important; }
    .lg-toast-icon { width: 22px; height: 22px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; flex-shrink: 0; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.28); color: #fff; box-shadow: inset 0 1px 0 rgba(255,255,255,.35); }
    [data-testid="stAlert"] > div { background: transparent !important; border: none !important; }

    /* macOS Liquid Glass Dock */
    #macos-dock { position: fixed; bottom: 14px; left: 50%; transform: translateX(-50%); display: inline-flex; align-items: center; gap: 10px; padding: 8px 14px; border-radius: 22px; background: linear-gradient(180deg, rgba(255,255,255,.24) 0%, rgba(30,34,46,.42) 100%); backdrop-filter: blur(26px) saturate(190%); -webkit-backdrop-filter: blur(26px) saturate(190%); border: 1px solid rgba(255,255,255,.34); box-shadow: 0 16px 40px rgba(0,0,0,.42), inset 0 1px 0 rgba(255,255,255,.48); z-index: 9999; pointer-events: auto !important; }
    #macos-dock-item { position: relative; width: 46px; height: 46px; border-radius: 13px; border: 1px solid rgba(255,255,255,.38); background: linear-gradient(155deg, #54a8ff 0%, #0a84ff 55%, #0055c9 100%); display: flex; align-items: center; justify-content: center; cursor: pointer !important; pointer-events: auto !important; box-shadow: 0 6px 16px rgba(0,0,0,.34), inset 0 1px 1px rgba(255,255,255,.55); transition: transform .22s cubic-bezier(.22,1,.36,1); }
    #macos-dock-item:hover { transform: translateY(-8px) scale(1.14); }
    #macos-dock-item:active { transform: translateY(-4px) scale(1.04); }
    #macos-dock-item svg { width: 24px; height: 24px; stroke: #fff; }
    #macos-dock-dot { position: absolute; bottom: -6px; left: 50%; transform: translateX(-50%); width: 5px; height: 5px; border-radius: 50%; background: rgba(255,255,255,.92); box-shadow: 0 0 6px rgba(255,255,255,.75); transition: opacity .2s ease, transform .2s ease; }
    #macos-dock-dot.dock-hidden { opacity: 0; transform: translateX(-50%) scale(0); }
    #macos-dock-tooltip { position: absolute; bottom: 58px; left: 50%; transform: translateX(-50%) translateY(6px); padding: 4px 10px; border-radius: 8px; font-size: 11.5px; font-weight: 500; color: #fff; white-space: nowrap; background: rgba(24,28,38,.84); backdrop-filter: blur(14px); border: 1px solid rgba(255,255,255,.22); opacity: 0; pointer-events: none; transition: opacity .16s ease, transform .16s ease; }
    #macos-dock-item:hover #macos-dock-tooltip { opacity: 1; transform: translateX(-50%) translateY(0); }
    .mac-dock-hint { font-size: 11.5px; color: rgba(255,255,255,.84); padding-right: 4px; user-select: none; }

    @media (max-width: 640px) { .lg-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); } [data-testid="stMainBlockContainer"], div.block-container { padding: 4.5rem 1.2rem 2.5rem 1.2rem !important; } }
    </style>
    """
    st.markdown(css.replace("__BG_LAYER__", bg_layer), unsafe_allow_html=True)


def pasang_kontrol_macos() -> None:
    components.html(
        """
        <script>
        (function () {
          function initMacControls() {
            try {
              const pWin = window.parent, pDoc = pWin && pWin.document;
              if (!pDoc) return;
              const getContainer = () => pDoc.querySelector('[data-testid="stMainBlockContainer"]') || pDoc.querySelector("div.block-container");
              const container = getContainer();
              if (!container) return;
              if (!pWin.__macState) { pWin.__macState = "open"; pWin.__macMax = false; }

              const ICON_EXPAND = '<svg viewBox="0 0 10 10" fill="none"><path d="M2.2 7.8L7.8 2.2M7.8 2.2H4.3M7.8 2.2V5.7" stroke="currentColor"/></svg>';
              const ICON_SHRINK = '<svg viewBox="0 0 10 10" fill="none"><path d="M8 2L5.2 4.8M5.2 4.8H7.8M5.2 4.8V2.2M2 8L4.8 5.2M4.8 5.2H2.2M4.8 5.2V7.8" stroke="currentColor"/></svg>';

              function updateVisualState() {
                const c = getContainer();
                if (!c) return;
                const dot = pDoc.getElementById("macos-dock-dot");
                const tip = pDoc.getElementById("macos-dock-tooltip");
                const hint = pDoc.getElementById("macos-dock-hint-text");
                const maxBtn = pDoc.getElementById("btn-mac-max");
                c.classList.remove("mac-minimized", "mac-closed", "mac-maximized");
                if (pWin.__macMax && pWin.__macState === "open") c.classList.add("mac-maximized");
                if (pWin.__macState === "minimized") c.classList.add("mac-minimized");
                else if (pWin.__macState === "closed") c.classList.add("mac-closed");
                if (maxBtn) { maxBtn.innerHTML = pWin.__macMax ? ICON_SHRINK : ICON_EXPAND; maxBtn.title = pWin.__macMax ? "Ukuran Normal" : "Perbesar Jendela"; }
                if (dot) dot.classList.toggle("dock-hidden", pWin.__macState === "closed");
                if (tip) tip.textContent = pWin.__macState === "closed" ? "Buka Sistem Reservasi" : pWin.__macState === "minimized" ? "Pulihkan Jendela" : "Sembunyikan ke Dock";
                if (hint) hint.textContent = pWin.__macState === "closed" ? "Klik ikon untuk membuka" : pWin.__macState === "minimized" ? "Jendela di-minimize" : "Sistem Reservasi Aktif";
              }

              function playOpenAnim() {
                const c = getContainer();
                if (!c) return;
                c.classList.remove("mac-opening");
                void c.offsetWidth;
                c.classList.add("mac-opening");
                pWin.setTimeout(() => { const cc = getContainer(); if (cc) cc.classList.remove("mac-opening"); }, 520);
              }

              if (!pWin.__macInitialAnimDone) { pWin.__macInitialAnimDone = true; playOpenAnim(); }

              let bar = pDoc.getElementById("macos-titlebar");
              if (!bar) {
                bar = pDoc.createElement("div");
                bar.id = "macos-titlebar";
                bar.innerHTML =
                  '<div id="macos-traffic-lights">' +
                    '<button type="button" class="mac-dot" id="btn-mac-close" title="Tutup Jendela"><svg viewBox="0 0 10 10" fill="none"><path d="M2.2 2.2L7.8 7.8M7.8 2.2L2.2 7.8"/></svg></button>' +
                    '<button type="button" class="mac-dot" id="btn-mac-min" title="Minimize ke Dock"><svg viewBox="0 0 10 10" fill="none"><path d="M1.8 5H8.2"/></svg></button>' +
                    '<button type="button" class="mac-dot" id="btn-mac-max" title="Perbesar Jendela">' + ICON_EXPAND + '</button>' +
                  '</div>' +
                  '<div id="macos-title-text">Sistem Reservasi Bengkel Motor</div>' +
                  '<div id="macos-title-spacer"><span class="macos-status-chip">SQLite Connected</span></div>';
              }
              if (bar.parentElement !== container) container.appendChild(bar);

              const btnClose = pDoc.getElementById("btn-mac-close"), btnMin = pDoc.getElementById("btn-mac-min"), btnMax = pDoc.getElementById("btn-mac-max");
              const toggleMaximize = () => { if (pWin.__macState !== "open") return; pWin.__macMax = !pWin.__macMax; updateVisualState(); };
              if (btnClose) btnClose.onclick = (e) => { e.stopPropagation(); pWin.__macState = "closed"; pWin.__macMax = false; updateVisualState(); };
              if (btnMin) btnMin.onclick = (e) => { e.stopPropagation(); pWin.__macState = "minimized"; updateVisualState(); };
              if (btnMax) btnMax.onclick = (e) => { e.stopPropagation(); toggleMaximize(); };
              bar.ondblclick = (e) => { if (!e.target.closest("#macos-traffic-lights")) toggleMaximize(); };

              let dock = pDoc.getElementById("macos-dock");
              if (!dock) {
                dock = pDoc.createElement("div");
                dock.id = "macos-dock";
                dock.innerHTML =
                  '<button type="button" id="macos-dock-item" title="Sistem Reservasi Bengkel Motor">' +
                    '<span id="macos-dock-tooltip">Sembunyikan ke Dock</span>' +
                    '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>' +
                    '<span id="macos-dock-dot"></span>' +
                  '</button>' +
                  '<span class="mac-dock-hint" id="macos-dock-hint-text">Sistem Reservasi Aktif</span>';
                pDoc.body.appendChild(dock);
              }
              const dockBtn = pDoc.getElementById("macos-dock-item");
              if (dockBtn) {
                dockBtn.onclick = () => {
                  if (pWin.__macState === "closed" || pWin.__macState === "minimized") {
                    pWin.__macState = "open"; updateVisualState(); playOpenAnim();
                    const scroller = pDoc.querySelector('[data-testid="stMain"]');
                    if (scroller) scroller.scrollTo({ top: 0, behavior: "smooth" });
                    pWin.scrollTo({ top: 0, behavior: "smooth" });
                  } else { pWin.__macState = "minimized"; updateVisualState(); }
                };
              }
              updateVisualState();
            } catch (err) { console.warn("macOS controls init error:", err); }
          }
          initMacControls();
          window.setTimeout(initMacControls, 160);
        })();
        </script>
        """,
        height=0,
    )


class Reservasi:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.id_reservasi = None
        self.nama_pelanggan = self.plat_motor = self.jenis_servis = self.tanggal_booking = ""
        self.status = "Menunggu"

    def simpanReservasi(self, nama: str, plat: str, servis: str, tgl: str) -> int:
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.execute(
                "INSERT INTO reservasi (nama_pelanggan, plat_motor, jenis_servis, tanggal_booking, status) VALUES (?, ?, ?, ?, ?)",
                (nama, plat, servis, tgl, "Menunggu"),
            )
            conn.commit()
            id_baru = cursor.lastrowid
        self.id_reservasi, self.nama_pelanggan, self.plat_motor = id_baru, nama, plat
        self.jenis_servis, self.tanggal_booking, self.status = servis, tgl, "Menunggu"
        return id_baru

    def ambilSemuaData(self) -> list:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            return [dict(row) for row in conn.execute("SELECT * FROM reservasi ORDER BY id_reservasi ASC").fetchall()]

    def setStatus(self, id_reservasi: int, status_baru: str) -> int:
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.execute("UPDATE reservasi SET status = ? WHERE id_reservasi = ?", (status_baru, id_reservasi))
            conn.commit()
            return cursor.rowcount

    def getDetailReservasi(self) -> dict:
        return {"id_reservasi": self.id_reservasi, "nama_pelanggan": self.nama_pelanggan, "plat_motor": self.plat_motor, "jenis_servis": self.jenis_servis, "tanggal_booking": self.tanggal_booking, "status": self.status}


class ReservasiController:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.reservasi = Reservasi(db_path)
        self.initDatabase()

    def initDatabase(self) -> None:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS reservasi (
                    id_reservasi INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama_pelanggan TEXT NOT NULL,
                    plat_motor TEXT NOT NULL,
                    jenis_servis TEXT NOT NULL,
                    tanggal_booking TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Menunggu'
                )"""
            )
            conn.commit()

    def validasiInput(self, nama: str, plat: str, servis: str, tgl: str) -> bool:
        return all(x and str(x).strip() for x in (nama, plat, servis, tgl))

    def validasiIdDanStatus(self, id_reservasi: int, status_baru: str) -> bool:
        return isinstance(id_reservasi, int) and id_reservasi > 0 and status_baru in STATUS_VALID

    def tambahReservasi(self, nama: str, plat: str, servis: str, tgl: str) -> tuple:
        if not self.validasiInput(nama, plat, servis, tgl):
            return (False, "Lengkapi seluruh data")
        return (True, self.reservasi.simpanReservasi(nama.strip(), plat.strip().upper(), servis, str(tgl).strip()))

    def ambilSemuaReservasi(self) -> list:
        return self.reservasi.ambilSemuaData()

    def perbaruiStatus(self, id_reservasi: int, status_baru: str) -> tuple:
        if not self.validasiIdDanStatus(id_reservasi, status_baru) or self.reservasi.setStatus(id_reservasi, status_baru) == 0:
            return (False, "ID / Status tidak valid")
        return (True, self.reservasi.ambilSemuaData())


class HalamanUtamaUI:
    def __init__(self, controller: ReservasiController, halaman_aktif: str):
        self.controller = controller
        self.halaman_aktif = halaman_aktif

    def _bangun_badge_status(self, status: str) -> str:
        kelas = {"Menunggu": "lg-menunggu", "Diproses": "lg-diproses", "Selesai": "lg-selesai"}.get(status, "lg-menunggu")
        return f'<span class="lg-badge {kelas}"><span class="lg-badge-dot"></span>{html.escape(str(status))}</span>'

    def _bangun_tabel_html(self, data: list) -> str:
        baris_html = [
            f"<tr><td>#{html.escape(str(r['id_reservasi']))}</td><td>{html.escape(str(r['nama_pelanggan']))}</td>"
            f'<td><span class="lg-plate">{html.escape(str(r["plat_motor"]))}</span></td>'
            f"<td>{html.escape(str(r['jenis_servis']))}</td><td>{html.escape(str(r['tanggal_booking']))}</td>"
            f"<td>{self._bangun_badge_status(r['status'])}</td></tr>"
            for r in data
        ]
        return f'<div class="lg-table-wrap"><table class="lg-table"><thead><tr><th>ID</th><th>Nama Pelanggan</th><th>Plat Motor</th><th>Jenis Servis</th><th>Tanggal Booking</th><th>Status</th></tr></thead><tbody>{"".join(baris_html)}</tbody></table></div>'

    def tampilkanNotifikasi(self, pesan: str, tipe: str, target=None) -> None:
        wadah = target if target is not None else st
        ikon_map = {"success": ("lg-toast-success", "✓"), "warning": ("lg-toast-warning", "!"), "error": ("lg-toast-error", "✕"), "info": ("lg-toast-info", "i")}
        kelas, ikon = ikon_map.get(tipe, ("lg-toast-info", "i"))
        wadah.markdown(f'<div class="lg-toast {kelas}"><span class="lg-toast-icon">{ikon}</span><span>{html.escape(str(pesan))}</span></div>', unsafe_allow_html=True)

    def tampilkanFormReservasi(self) -> None:
        st.markdown('<div class="lg-section-title">Form Reservasi Servis</div>', unsafe_allow_html=True)
        with st.form("form_reservasi"):
            col1, col2 = st.columns(2)
            with col1:
                nama = st.text_input("Nama Pelanggan", placeholder="Contoh: Budi Santoso")
            with col2:
                plat = st.text_input("Plat Motor", placeholder="Contoh: B 1234 XYZ")
            col3, col4 = st.columns(2)
            with col3:
                servis = st.selectbox("Jenis Servis", options=DAFTAR_SERVIS)
            with col4:
                tgl = st.date_input("Tanggal Booking", value=date.today(), min_value=date.today())
            submitted = st.form_submit_button("Submit Reservasi", type="primary")
        if submitted:
            berhasil, hasil = self.controller.tambahReservasi(nama, plat, servis, str(tgl))
            if berhasil:
                self.tampilkanNotifikasi(f"Reservasi berhasil disimpan! ID Reservasi: #{hasil}", "success")
                st.markdown(self._bangun_tabel_html([self.controller.reservasi.getDetailReservasi()]), unsafe_allow_html=True)
            else:
                self.tampilkanNotifikasi(hasil, "warning")

    def tampilkanDaftarReservasi(self, data: list, target=None) -> None:
        wadah = target if target is not None else st
        if not data:
            self.tampilkanNotifikasi("Belum ada reservasi", "info", target=wadah)
            return
        kartu = [("Total", len(data)), ("Menunggu", sum(1 for r in data if r["status"] == "Menunggu")), ("Diproses", sum(1 for r in data if r["status"] == "Diproses")), ("Selesai", sum(1 for r in data if r["status"] == "Selesai"))]
        stats_html = '<div class="lg-stats">' + "".join(f'<div class="lg-stat-card"><div class="lg-stat-label">{lbl}</div><div class="lg-stat-val">{val}</div></div>' for lbl, val in kartu) + "</div>"
        wadah.markdown(stats_html + self._bangun_tabel_html(data), unsafe_allow_html=True)

    def tampilkanFormUbahStatus(self, data: list = None, table_placeholder=None) -> None:
        if not data:
            return
        st.markdown('<div class="lg-section-title">Ubah Status Servis</div>', unsafe_allow_html=True)
        with st.form("form_ubah_status"):
            opsi = {f"ID #{r['id_reservasi']} — {r['nama_pelanggan']} ({r['plat_motor']})": r["id_reservasi"] for r in data}
            col1, col2 = st.columns([1.6, 1.0])
            with col1:
                pilihan = st.selectbox("Pilih ID Reservasi", options=list(opsi.keys()))
            with col2:
                status_baru = st.selectbox("Status Baru", options=STATUS_VALID)
            submitted = st.form_submit_button("Update Status", type="primary")
        if submitted:
            berhasil, hasil = self.controller.perbaruiStatus(opsi[pilihan], status_baru)
            if berhasil:
                self.tampilkanDaftarReservasi(hasil, target=table_placeholder)
                self.tampilkanNotifikasi("Status diperbarui", "success")
            else:
                self.tampilkanNotifikasi(hasil, "error")


def main() -> None:
    st.set_page_config(page_title="Sistem Reservasi Bengkel Motor", layout="centered")
    terapkan_tema_liquid_glass(BG_IMAGE)
    pasang_kontrol_macos()
    st.markdown('<div class="lg-hero"><h1 class="lg-hero-title">Sistem Reservasi Bengkel Motor</h1><p class="lg-hero-sub">Pendaftaran jadwal servis harian dan pengelolaan status pengerjaan unit.</p></div>', unsafe_allow_html=True)
    st.session_state.setdefault("nav_widget", "Form Reservasi")
    st.session_state.setdefault("nav_terakhir", "Form Reservasi")

    def _jaga_nav() -> None:
        nilai = st.session_state.get("nav_widget")
        if nilai is None:
            st.session_state["nav_widget"] = st.session_state["nav_terakhir"]
        else:
            st.session_state["nav_terakhir"] = nilai

    halaman_aktif = st.segmented_control("Navigasi", options=["Form Reservasi", "Daftar Reservasi"], key="nav_widget", on_change=_jaga_nav, label_visibility="collapsed") or st.session_state["nav_terakhir"]
    controller = ReservasiController(DB_PATH)
    ui = HalamanUtamaUI(controller, halaman_aktif=halaman_aktif)

    if halaman_aktif == "Form Reservasi":
        with st.container(key="panel_form"):
            ui.tampilkanFormReservasi()
    else:
        with st.container(key="panel_daftar"):
            st.markdown('<div class="lg-section-title">Daftar Reservasi Servis</div>', unsafe_allow_html=True)
            data_reservasi = controller.ambilSemuaReservasi()
            table_placeholder = st.empty()
            ui.tampilkanDaftarReservasi(data_reservasi, target=table_placeholder)
            ui.tampilkanFormUbahStatus(data_reservasi, table_placeholder=table_placeholder)


if __name__ == "__main__":
    main()