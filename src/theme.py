import streamlit as st
import json
import os

def load_theme_config():
    """Load JSON theme tokens."""
    path = "data/theme_config.json"
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return {}

def apply_theme():
    """Inject custom CSS for Deep Navy, Dark Slate, Teal, and Soft Gold Theme."""
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&family=Space+Grotesk:wght@500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            -webkit-font-smoothing: antialiased;
        }
        
        /* Deep Navy App Canvas */
        .stApp {
            background: radial-gradient(ellipse at 50% 0%, #151F2E 0%, #0B1220 80%);
            color: #F8FAFC;
        }

        /* Hero Header Banner */
        .main-header {
            position: relative;
            background: linear-gradient(135deg, rgba(20, 184, 166, 0.22) 0%, rgba(212, 167, 44, 0.12) 50%, rgba(11, 18, 32, 0.95) 100%);
            border: 1px solid #2D3A4A;
            border-radius: 20px;
            padding: 32px 42px;
            margin-bottom: 28px;
            backdrop-filter: blur(16px);
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(248, 250, 252, 0.1);
            overflow: hidden;
        }
        
        .main-header::before {
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0; height: 4px;
            background: linear-gradient(90deg, #14B8A6, #2DD4BF, #D4A72C, #22C55E);
        }
        
        .main-title {
            color: #F8FAFC;
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.6rem;
            font-weight: 700;
            letter-spacing: -0.8px;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 14px;
        }
        
        .brand-accent {
            background: linear-gradient(90deg, #14B8A6 0%, #2DD4BF 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
        }
        
        .sub-title {
            color: #A7B0BE;
            font-size: 1.12rem;
            margin-top: 8px;
            font-weight: 400;
        }

        /* KPI Cards */
        .kpi-card {
            background: #1C2938;
            border: 1px solid #2D3A4A;
            border-radius: 18px;
            padding: 22px 16px;
            text-align: center;
            position: relative;
            overflow: hidden;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
        }

        .kpi-card:hover {
            transform: translateY(-6px) scale(1.02);
            border-color: #14B8A6;
            box-shadow: 0 16px 36px rgba(20, 184, 166, 0.3);
        }
        
        .kpi-val {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 2.3rem;
            font-weight: 700;
            margin-bottom: 4px;
            letter-spacing: -0.5px;
        }
        
        .kpi-label {
            font-size: 0.85rem;
            color: #A7B0BE;
            text-transform: uppercase;
            letter-spacing: 1px;
            font-weight: 700;
        }

        /* Auth Cards & Rec Cards */
        .auth-card, .rec-card {
            background: #1C2938;
            border: 1px solid #2D3A4A;
            border-radius: 24px;
            padding: 34px;
            margin-bottom: 24px;
            transition: all 0.3s ease;
            box-shadow: 0 16px 45px rgba(0, 0, 0, 0.5);
        }
        
        .auth-card:hover, .rec-card:hover {
            border-color: #14B8A6;
            box-shadow: 0 20px 50px rgba(20, 184, 166, 0.25);
        }

        /* Form Inputs Styling */
        .stTextInput input, .stSelectbox select, .stNumberInput input, .stTextArea textarea {
            background-color: #151F2E !important;
            border: 1px solid #2D3A4A !important;
            border-radius: 10px !important;
            color: #F8FAFC !important;
            padding: 10px 14px !important;
            font-size: 0.95rem !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }
        
        .stTextInput input:focus, .stSelectbox select:focus, .stNumberInput input:focus, .stTextArea textarea:focus {
            border-color: #14B8A6 !important;
            box-shadow: 0 0 12px rgba(20, 184, 166, 0.4) !important;
        }

        /* Buttons Styling */
        .stButton button[kind="primary"] {
            background: linear-gradient(135deg, #14B8A6 0%, #0D9488 100%) !important;
            color: #F8FAFC !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 12px 24px !important;
            font-weight: 700 !important;
            font-size: 1rem !important;
            letter-spacing: 0.3px !important;
            box-shadow: 0 6px 20px rgba(20, 184, 166, 0.35) !important;
            transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        }

        .stButton button[kind="primary"]:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 10px 25px rgba(20, 184, 166, 0.5) !important;
        }

        .stButton button[kind="secondary"] {
            background: rgba(167, 176, 190, 0.1) !important;
            color: #A7B0BE !important;
            border: 1px solid #2D3A4A !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }
        
        .stButton button[kind="secondary"]:hover {
            background: rgba(20, 184, 166, 0.18) !important;
            color: #F8FAFC !important;
            border-color: #14B8A6 !important;
        }

        /* Custom Red Logout Button */
        div.logout-btn-container button {
            background: linear-gradient(135deg, rgba(239, 68, 68, 0.18) 0%, rgba(220, 38, 38, 0.28) 100%) !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(239, 68, 68, 0.45) !important;
            border-radius: 10px !important;
            font-weight: 700 !important;
            font-size: 0.88rem !important;
            padding: 8px 14px !important;
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.2) !important;
            transition: all 0.25s ease !important;
        }

        div.logout-btn-container button:hover {
            background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%) !important;
            color: #FFFFFF !important;
            border-color: #EF4444 !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 6px 18px rgba(239, 68, 68, 0.45) !important;
        }


        /* Badges */
        .badge-match {
            background: linear-gradient(135deg, #14B8A6 0%, #0D9488 100%);
            color: #F8FAFC;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.82rem;
            font-weight: 800;
            letter-spacing: 0.3px;
            box-shadow: 0 4px 12px rgba(20, 184, 166, 0.35);
        }
        
        .badge-type {
            background: rgba(167, 176, 190, 0.15);
            color: #A7B0BE;
            border: 1px solid #2D3A4A;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 0.78rem;
            font-weight: 700;
        }
        
        .badge-rating {
            background: rgba(212, 167, 44, 0.15);
            border: 1px solid rgba(212, 167, 44, 0.4);
            color: #D4A72C;
            padding: 4px 10px;
            border-radius: 8px;
            font-size: 0.78rem;
            font-weight: 700;
        }

        .admin-badge {
            background: linear-gradient(135deg, #14B8A6 0%, #0D9488 100%);
            color: #F8FAFC;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 800;
        }

        .user-badge {
            background: rgba(167, 176, 190, 0.2);
            color: #A7B0BE;
            border: 1px solid #2D3A4A;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: 700;
        }

        /* Navigation Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            background-color: #151F2E;
            padding: 8px 12px;
            border-radius: 14px;
            border: 1px solid #2D3A4A;
        }

        .stTabs [data-baseweb="tab"] {
            border-radius: 10px;
            color: #A7B0BE;
            font-weight: 600;
            padding: 10px 18px;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #14B8A6 0%, #0D9488 100%) !important;
            color: #F8FAFC !important;
            font-weight: 700 !important;
            box-shadow: 0 4px 15px rgba(20, 184, 166, 0.4);
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
