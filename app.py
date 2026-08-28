import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os

from src.db import init_db, get_movies_dataframe
from src.data_processor import load_data, get_kpis, get_exploded_series
from src.recommender import ContentRecommender
from src.theme import apply_theme
from src.auth import (
    init_session, login, logout, get_current_user,
    is_logged_in, is_admin, validate_email, validate_password
)
from src.db import create_user_account
from src.admin_views import render_admin_dashboard

# Page Configuration
st.set_page_config(
    page_title="Netflix Analytics & Authentication Portal",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Database & Apply Deep Navy & Teal Theme
init_db()
apply_theme()
init_session()

# Load Data from DB/CSV
DATA_PATH = "data/netflix_titles.csv"

@st.cache_data
def get_dataset():
    if os.path.exists(DATA_PATH):
        return load_data(DATA_PATH)
    return get_movies_dataframe()

df_raw = get_dataset()

# Initialize ML Recommender
@st.cache_resource
def load_recommender(df):
    rec = ContentRecommender()
    rec.fit(df)
    return rec

recommender = load_recommender(df_raw)

# Current Session User
current_user = get_current_user()

# =====================================================================
# VIEW 1: LANDING & AUTHENTICATION PORTAL (NOT LOGGED IN)
# =====================================================================
if not is_logged_in():
    st.markdown("""
    <div class="main-header">
        <div class="main-title">
            <span>🎬 <span class="brand-accent">NETFLIX</span> Movie Analysis & Intelligence</span>
        </div>
        <div class="sub-title">
            Secure Authentication Portal • User & Admin Access
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col_hero, col_auth = st.columns([1.1, 1.2])
    
    with col_hero:
        st.markdown("""
        <div style="padding:10px 10px 20px 10px;">
            <h2 style="font-family:'Space Grotesk', sans-serif; font-size:2.2rem; color:#F8FAFC; margin-bottom:16px;">
                Advanced Content Analytics & AI Movie Recommendations
            </h2>
            <p style="color:#A7B0BE; font-size:1.1rem; line-height:1.6; margin-bottom:20px;">
                Access 1,200+ Netflix titles, interactive visualizations, market distribution trends, and Natural Language AI recommendation engines.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<h4 style='margin:0 0 10px 0; color:#14B8A6;'>⚡ Quick Instant Sign In</h4>", unsafe_allow_html=True)
        c_hero_admin, c_hero_user = st.columns(2)
        with c_hero_admin:
            if st.button("👑 1-Click Login as Admin", type="primary", use_container_width=True):
                login("admin@gmail.com", "AdminPassword123!", required_role="admin")
                st.rerun()

        with c_hero_user:
            if st.button("👤 1-Click Login as User", type="secondary", use_container_width=True):
                login("demouser", "UserPassword123!", required_role="user")
                st.rerun()
                
        st.markdown("""
        <div style="background: #1C2938; border: 1px solid #2D3A4A; padding: 16px; border-radius: 16px; margin-top:20px;">
            <p style="margin:2px 0; color:#F8FAFC; font-size:0.9rem;"><b>👤 User:</b> <code style="color:#22C55E;">demouser</code> | Password: <code style="color:#22C55E;">UserPassword123!</code></p>
            <p style="margin:2px 0; color:#F8FAFC; font-size:0.9rem;"><b>👑 Admin:</b> <code style="color:#14B8A6;">admin@gmail.com</code> | Password: <code style="color:#14B8A6;">AdminPassword123!</code></p>
        </div>
        """, unsafe_allow_html=True)

        
    with col_auth:
        auth_mode = st.radio(
            "Select Authentication Mode:",
            ["👤 User Login", "👑 Admin Login", "📝 Create Account"],
            horizontal=True
        )
        
        # Initialize autofill session values
        if 'u_identifier_val' not in st.session_state:
            st.session_state['u_identifier_val'] = ""
        if 'u_password_val' not in st.session_state:
            st.session_state['u_password_val'] = ""
        if 'a_identifier_val' not in st.session_state:
            st.session_state['a_identifier_val'] = ""
        if 'a_password_val' not in st.session_state:
            st.session_state['a_password_val'] = ""

        # -------------------------------------------------------------
        # USER LOGIN FORM
        # -------------------------------------------------------------
        if auth_mode == "👤 User Login":
            st.markdown('<div class="auth-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-top:0; color:#F8FAFC; font-family:Space Grotesk;'>👤 User Sign In</h3>", unsafe_allow_html=True)
            
            # Quick 1-Click Autofill Button
            if st.button("⚡ 1-Click Autofill Demo User Credentials", type="secondary", use_container_width=True):
                st.session_state['u_identifier_val'] = "demouser"
                st.session_state['u_password_val'] = "UserPassword123!"
                st.rerun()
                
            show_u_pwd = st.checkbox("👁️ Show Password", key="show_u_pwd")
            u_pwd_type = "default" if show_u_pwd else "password"

            with st.form("user_login_form"):
                u_identifier = st.text_input("Email Address or Username*", value=st.session_state.get('u_identifier_val', ''), placeholder="Enter username or email")
                u_password = st.text_input("Password*", value=st.session_state.get('u_password_val', ''), type=u_pwd_type, placeholder="Enter password")
                
                c_rem, c_forgot = st.columns([1, 1])
                with c_rem:
                    st.checkbox("Remember Me", value=True)
                with c_forgot:
                    st.caption("Forgot Password? Contact Admin")
                    
                sub_u_login = st.form_submit_button("Sign In to Dashboard", type="primary", use_container_width=True)
                
                if sub_u_login:
                    success, msg = login(u_identifier, u_password, required_role="user")
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            st.markdown('</div>', unsafe_allow_html=True)

        # -------------------------------------------------------------
        # ADMIN LOGIN FORM
        # -------------------------------------------------------------
        elif auth_mode == "👑 Admin Login":
            st.markdown('<div class="auth-card" style="border-color: #14B8A6;">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-top:0; color:#14B8A6; font-family:Space Grotesk;'>👑 Admin Portal Sign In</h3>", unsafe_allow_html=True)
            
            # Quick 1-Click Autofill Button
            if st.button("⚡ 1-Click Autofill Admin Credentials", type="secondary", use_container_width=True):
                st.session_state['a_identifier_val'] = "admin@gmail.com"
                st.session_state['a_password_val'] = "AdminPassword123!"
                st.rerun()

                
            show_a_pwd = st.checkbox("👁️ Show Password", key="show_a_pwd")
            a_pwd_type = "default" if show_a_pwd else "password"

            with st.form("admin_login_form"):
                a_identifier = st.text_input("Admin Username / Email*", value=st.session_state.get('a_identifier_val', ''), placeholder="Enter admin username")
                a_password = st.text_input("Admin Password*", value=st.session_state.get('a_password_val', ''), type=a_pwd_type, placeholder="Enter admin password")
                
                sub_a_login = st.form_submit_button("Authenticate Admin Portal", type="primary", use_container_width=True)
                
                if sub_a_login:
                    success, msg = login(a_identifier, a_password, required_role="admin")
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            st.markdown('</div>', unsafe_allow_html=True)

        # -------------------------------------------------------------
        # USER REGISTRATION FORM
        # -------------------------------------------------------------
        elif auth_mode == "📝 Create Account":
            st.markdown('<div class="auth-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-top:0; color:#F8FAFC; font-family:Space Grotesk;'>📝 Register New Account</h3>", unsafe_allow_html=True)
            
            show_r_pwd = st.checkbox("👁️ Show Password", key="show_r_pwd")
            r_pwd_type = "default" if show_r_pwd else "password"

            with st.form("register_form"):
                r_fullname = st.text_input("Full Name*", placeholder="e.g. John Doe")
                r_email = st.text_input("Email Address*", placeholder="name@example.com")
                r_username = st.text_input("Choose Username*", placeholder="johndoe")
                r_pwd1 = st.text_input("Password* (Min 6 chars)", type=r_pwd_type)
                r_pwd2 = st.text_input("Confirm Password*", type=r_pwd_type)
                
                sub_reg = st.form_submit_button("Create My Account", type="primary", use_container_width=True)
                
                if sub_reg:
                    if not r_fullname or not r_email or not r_username or not r_pwd1:
                        st.error("Please fill in all required fields!")
                    elif not validate_email(r_email):
                        st.error("Invalid email address format!")
                    elif not validate_password(r_pwd1):
                        st.error("Password must be at least 6 characters long!")
                    elif r_pwd1 != r_pwd2:
                        st.error("Passwords do not match!")
                    else:
                        success, msg = create_user_account(r_username, r_email, r_pwd1, r_fullname, role="user")
                        if success:
                            st.success(msg + " You can now sign in.")
                        else:
                            st.error(msg)
            st.markdown('</div>', unsafe_allow_html=True)
            
    st.stop()


# =====================================================================
# NAVIGATION BAR FOR LOGGED IN USERS
# =====================================================================
c_user_info, c_logout = st.sidebar.columns([1.8, 1.2])

with c_user_info:
    role_badge = '<span class="admin-badge">ADMIN</span>' if is_admin() else '<span class="user-badge">USER</span>'
    st.markdown(f"**{current_user['full_name']}** {role_badge}", unsafe_allow_html=True)
    st.caption(f"Logged in as: {current_user['email']}")

with c_logout:
    st.markdown('<div class="logout-btn-container">', unsafe_allow_html=True)
    if st.button("🚪🚶‍♂️ Log Out", key="sidebar_logout_btn"):
        logout()
    st.markdown('</div>', unsafe_allow_html=True)



# Sidebar Filters
st.sidebar.markdown("---")
st.sidebar.markdown("<h3 style='color:#14B8A6;'>🍿 Filter Controls</h3>", unsafe_allow_html=True)

content_type = st.sidebar.radio("Content Category", ["All", "Movie", "TV Show"], index=0)

min_year = int(df_raw['release_year'].min())
max_year = int(df_raw['release_year'].max())

year_range = st.sidebar.slider("Release Year Range", min_value=min_year, max_value=max_year, value=(min_year, max_year))

all_genres = sorted(list(set(get_exploded_series(df_raw, 'listed_in'))))
selected_genre = st.sidebar.selectbox("Filter by Genre", ["All Genres"] + all_genres)

all_ratings = sorted(list(df_raw['rating'].unique()))
selected_rating = st.sidebar.selectbox("Filter by Content Rating", ["All Ratings"] + all_ratings)

# Apply Filtered Dataset
df_filtered = df_raw.copy()
if content_type != "All":
    df_filtered = df_filtered[df_filtered['type'] == content_type]

df_filtered = df_filtered[
    (df_filtered['release_year'] >= year_range[0]) & 
    (df_filtered['release_year'] <= year_range[1])
]

if selected_genre != "All Genres":
    df_filtered = df_filtered[df_filtered['listed_in'].str.contains(selected_genre, case=False, na=False)]

if selected_rating != "All Ratings":
    df_filtered = df_filtered[df_filtered['rating'] == selected_rating]

# =====================================================================
# VIEW 2: ADMIN PORTAL (ADMIN ROLE ONLY)
# =====================================================================
if is_admin():
    main_admin_tab, main_user_preview_tab, profile_tab = st.tabs([
        "👑 Admin Management Center",
        "🍿 Movie Analytics Portal",
        "👤 Admin Profile"
    ])
    
    with main_admin_tab:
        render_admin_dashboard()
        
    with profile_tab:
        st.markdown("### 👤 Admin Profile Details")
        st.write(f"**Username:** {current_user['username']}")
        st.write(f"**Email:** {current_user['email']}")
        st.write(f"**Full Name:** {current_user['full_name']}")
        st.write(f"**Role:** {current_user['role']}")
        st.write(f"**Account Status:** {current_user['status']}")
        st.write(f"**Created At:** {current_user['created_at']}")
        
    with main_user_preview_tab:
        pass # Renders movie analytics portal below

# =====================================================================
# VIEW 3: USER MOVIE ANALYSIS DASHBOARD
# =====================================================================
if not is_admin() or 'main_user_preview_tab' in locals():
    if not is_admin():
        st.markdown(f"""
        <div class="main-header">
            <div class="main-title">
                <span>🎬 <span class="brand-accent">NETFLIX</span> Movie Analysis & AI Recommender</span>
            </div>
            <div class="sub-title">
                Welcome back, <b>{current_user['full_name']}</b>! Explore content insights, trends, and AI recommendations.
            </div>
        </div>
        """, unsafe_allow_html=True)

    # KPI Summary Cards
    kpis = get_kpis(df_filtered)

    c1, c2, c3, c4, c5, c6 = st.columns(6)

    with c1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val" style="color: #F8FAFC;">{kpis['total_titles']}</div>
            <div class="kpi-label">Total Titles</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val" style="color: #14B8A6;">{kpis['movie_pct']}%</div>
            <div class="kpi-label">Movies</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val" style="color: #A7B0BE;">{kpis['tv_pct']}%</div>
            <div class="kpi-label">TV Shows</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val" style="color: #22C55E;">{kpis['avg_duration']}<span style="font-size:1.1rem;">m</span></div>
            <div class="kpi-label">Avg Runtime</div>
        </div>
        """, unsafe_allow_html=True)

    with c5:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val" style="color: #D4A72C; font-size:1.25rem; margin-top:8px;">{kpis['top_genre'][:14]}</div>
            <div class="kpi-label">Top Genre</div>
        </div>
        """, unsafe_allow_html=True)

    with c6:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-val" style="color: #14B8A6; font-size:1.25rem; margin-top:8px;">{kpis['top_country'][:14]}</div>
            <div class="kpi-label">Top Country</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Dashboard Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔥 Executive Dashboard", 
        "📊 Deep-Dive Analytics", 
        "🤖 AI Content Recommender", 
        "🔍 Data Explorer & Export",
        "👤 My Profile"
    ])

    PLOTLY_PAPER_BG = "rgba(0, 0, 0, 0)"

    # TAB 1: EXECUTIVE DASHBOARD
    with tab1:
        col_left, col_right = st.columns([1, 1.3])
        
        with col_left:
            st.markdown("### 🍩 Content Category Split")
            type_counts = df_filtered['type'].value_counts().reset_index()
            type_counts.columns = ['Type', 'Count']
            
            fig_donut = px.pie(
                type_counts, 
                values='Count', 
                names='Type', 
                hole=0.55,
                color='Type',
                color_discrete_map={'Movie': '#14B8A6', 'TV Show': '#A7B0BE'}
            )
            fig_donut.update_traces(
                textinfo='percent+label', 
                textfont=dict(size=14, color="#F8FAFC", family="Space Grotesk"),
                marker=dict(line=dict(color='#0B1220', width=3))
            )
            fig_donut.update_layout(
                paper_bgcolor=PLOTLY_PAPER_BG,
                plot_bgcolor=PLOTLY_PAPER_BG,
                font=dict(color='#A7B0BE'),
                margin=dict(t=20, b=20, l=20, r=20), 
                height=350,
                showlegend=False
            )
            st.plotly_chart(fig_donut, use_container_width=True)
            
        with col_right:
            st.markdown("### 📈 Netflix Catalog Growth Over Time")
            growth_df = df_filtered.groupby(['release_year', 'type']).size().reset_index(name='Count')
            
            fig_growth = px.area(
                growth_df,
                x='release_year',
                y='Count',
                color='type',
                color_discrete_map={'Movie': '#14B8A6', 'TV Show': '#A7B0BE'},
                labels={'release_year': 'Release Year', 'Count': 'Number of Titles'}
            )
            fig_growth.update_layout(
                paper_bgcolor=PLOTLY_PAPER_BG,
                plot_bgcolor=PLOTLY_PAPER_BG,
                font=dict(color='#A7B0BE'),
                margin=dict(t=20, b=20, l=20, r=20),
                height=350,
                hovermode="x unified",
                xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.06)")
            )
            st.plotly_chart(fig_growth, use_container_width=True)
            
        st.markdown("### 🌍 Global Content Production Heatmap")
        country_counts = get_exploded_series(df_filtered, 'country').value_counts().reset_index()
        country_counts.columns = ['Country', 'Count']
        country_counts = country_counts[country_counts['Country'] != 'Unknown Country']
        
        fig_map = px.choropleth(
            country_counts,
            locations='Country',
            locationmode='country names',
            color='Count',
            color_continuous_scale=[[0, '#151F2E'], [0.3, '#1C2938'], [0.7, '#14B8A6'], [1.0, '#D4A72C']],
            title="Content Titles Produced by Country"
        )
        fig_map.update_layout(
            paper_bgcolor=PLOTLY_PAPER_BG,
            plot_bgcolor=PLOTLY_PAPER_BG,
            font=dict(color='#A7B0BE'),
            geo=dict(bgcolor='rgba(0,0,0,0)', showcoastlines=True, coastlinecolor="rgba(255,255,255,0.2)"),
            margin=dict(t=40, b=10, l=10, r=10),
            height=430
        )
        st.plotly_chart(fig_map, use_container_width=True)

    # TAB 2: DEEP DIVE ANALYTICS
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🎭 Top 10 Genres on Netflix")
            genres_df = get_exploded_series(df_filtered, 'listed_in').value_counts().head(10).reset_index()
            genres_df.columns = ['Genre', 'Count']
            
            fig_genres = px.bar(
                genres_df,
                x='Count',
                y='Genre',
                orientation='h',
                color='Count',
                color_continuous_scale='Tealgrn',
                text='Count'
            )
            fig_genres.update_layout(
                paper_bgcolor=PLOTLY_PAPER_BG,
                plot_bgcolor=PLOTLY_PAPER_BG,
                font=dict(color='#A7B0BE'),
                yaxis=dict(autorange="reversed", gridcolor="rgba(255,255,255,0.06)"),
                xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                height=380,
                margin=dict(t=20, b=20, l=20, r=20),
                showlegend=False
            )
            st.plotly_chart(fig_genres, use_container_width=True)
            
        with col2:
            st.markdown("### 🎬 Top 10 Directors")
            directors_df = df_filtered[df_filtered['director'] != 'Unknown Director']['director'].value_counts().head(10).reset_index()
            directors_df.columns = ['Director', 'Count']
            
            fig_directors = px.bar(
                directors_df,
                x='Count',
                y='Director',
                orientation='h',
                color='Count',
                color_continuous_scale='Tealgrn',
                text='Count'
            )
            fig_directors.update_layout(
                paper_bgcolor=PLOTLY_PAPER_BG,
                plot_bgcolor=PLOTLY_PAPER_BG,
                font=dict(color='#A7B0BE'),
                yaxis=dict(autorange="reversed", gridcolor="rgba(255,255,255,0.06)"),
                xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                height=380,
                margin=dict(t=20, b=20, l=20, r=20),
                showlegend=False
            )
            st.plotly_chart(fig_directors, use_container_width=True)
            
        col3, col4 = st.columns(2)
        
        with col3:
            st.markdown("### 🔞 Audience Rating Distribution")
            rating_df = df_filtered['rating'].value_counts().reset_index()
            rating_df.columns = ['Rating', 'Count']
            
            fig_rating = px.pie(
                rating_df,
                values='Count',
                names='Rating',
                color_discrete_sequence=['#14B8A6', '#0D9488', '#D4A72C', '#A7B0BE', '#22C55E', '#2DD4BF', '#475569']
            )
            fig_rating.update_traces(marker=dict(line=dict(color='#0B1220', width=2)))
            fig_rating.update_layout(
                paper_bgcolor=PLOTLY_PAPER_BG,
                plot_bgcolor=PLOTLY_PAPER_BG,
                font=dict(color='#A7B0BE'),
                height=360, 
                margin=dict(t=20, b=20, l=20, r=20)
            )
            st.plotly_chart(fig_rating, use_container_width=True)
            
        with col4:
            st.markdown("### ⏱️ Movie Duration Histogram")
            movie_durations = df_filtered[df_filtered['type'] == 'Movie']['duration_num']
            
            if not movie_durations.empty:
                fig_dur = px.histogram(
                    movie_durations,
                    x='duration_num',
                    nbins=25,
                    color_discrete_sequence=['#14B8A6'],
                    labels={'duration_num': 'Duration (Minutes)'}
                )
                fig_dur.update_layout(
                    paper_bgcolor=PLOTLY_PAPER_BG,
                    plot_bgcolor=PLOTLY_PAPER_BG,
                    font=dict(color='#A7B0BE'),
                    xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                    yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
                    height=360, 
                    margin=dict(t=20, b=20, l=20, r=20)
                )
                st.plotly_chart(fig_dur, use_container_width=True)
            else:
                st.info("No movie data available under selected filters.")

    # TAB 3: AI CONTENT RECOMMENDER
    with tab3:
        st.markdown("""
        <div style="background: linear-gradient(135deg, rgba(20, 184, 166, 0.15) 0%, rgba(212, 167, 44, 0.12) 100%); border-left: 5px solid #14B8A6; padding: 20px; border-radius: 12px; margin-bottom: 24px;">
            <h4 style="margin:0; color:#14B8A6; font-family:'Space Grotesk', sans-serif; font-size:1.25rem;">🤖 Natural Language Content Recommendation Engine</h4>
            <p style="margin: 6px 0 0 0; color: #A7B0BE; font-size: 0.98rem;">
                Select any title below to discover top similar Netflix movies or TV shows calculated using <b>TF-IDF Natural Language Vectorization</b> and <b>Cosine Similarity</b> across genres, cast, plot summaries, and directors.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        col_sel1, col_sel2 = st.columns([2.5, 1])
        
        with col_sel1:
            titles_list = sorted(list(df_raw['title'].unique()))
            selected_title = st.selectbox("Select a Netflix Movie / TV Show:", titles_list, index=0)
            
        with col_sel2:
            top_n = st.slider("Number of Recommendations:", min_value=3, max_value=8, value=4)
            
        if selected_title:
            query_row = df_raw[df_raw['title'] == selected_title].iloc[0]
            
            st.markdown(f"""
            <div style="background: #1C2938; border: 1px solid #2D3A4A; border-radius: 16px; padding: 24px; margin-bottom: 28px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.5);">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <h3 style="margin:0; color:#F8FAFC; font-family:'Space Grotesk', sans-serif; font-size:1.5rem;">{query_row['title']}</h3>
                    <div>
                        <span class="badge-type">{query_row['type']}</span>
                        <span class="badge-rating">{query_row['rating']}</span>
                        <span style="color:#D4A72C; font-weight:800; margin-left:10px; font-size:1.05rem;">★ {query_row['imdb_score']}</span>
                    </div>
                </div>
                <p style="color:#A7B0BE; margin: 10px 0 12px 0; font-size:0.95rem;"><b>Genres:</b> <span style="color:#14B8A6;">{query_row['listed_in']}</span> &nbsp;|&nbsp; <b>Director:</b> {query_row['director']} &nbsp;|&nbsp; <b>Year:</b> {query_row['release_year']}</p>
                <p style="color:#F8FAFC; font-size:1rem; margin:0; line-height:1.5;"><i>"{query_row['description']}"</i></p>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<h3 style='font-family: Space Grotesk;'>✨ Top Recommended Matches</h3>", unsafe_allow_html=True)
            recs = recommender.get_recommendations(selected_title, top_n=top_n)
            
            if recs:
                grid_cols = st.columns(2)
                for idx, rec in enumerate(recs):
                    col_target = grid_cols[idx % 2]
                    with col_target:
                        st.markdown(f"""
                        <div class="rec-card">
                            <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                                <h4 style="margin:0; color:#F8FAFC; font-size:1.2rem; font-family:'Space Grotesk', sans-serif;">{rec['title']}</h4>
                                <span class="badge-match">{rec['match_score']}% Match</span>
                            </div>
                            <div style="margin-bottom:10px; display:flex; gap:8px; align-items:center;">
                                <span class="badge-type">{rec['type']}</span>
                                <span class="badge-rating">{rec['rating']}</span>
                                <span style="color:#D4A72C; font-weight:700; font-size:0.95rem; margin-left:4px;">★ {rec['imdb_score']}</span>
                                <span style="color:#A7B0BE; font-size:0.85rem;">({rec['release_year']})</span>
                            </div>
                            <p style="color:#A7B0BE; font-size:0.88rem; margin-bottom:6px;"><b>Genres:</b> <span style="color:#14B8A6;">{rec['listed_in']}</span></p>
                            <p style="color:#A7B0BE; font-size:0.88rem; margin-bottom:10px;"><b>Cast:</b> {rec['cast']}</p>
                            <p style="color:#F8FAFC; font-size:0.9rem; margin:0; line-height:1.4;">{rec['description']}</p>
                        </div>
                        """, unsafe_allow_html=True)

    # TAB 4: DATA EXPLORER & SEARCH
    with tab4:
        st.markdown("### 🔍 Search & Export Filtered Dataset")
        search_term = st.text_input("Search by Title, Director, Cast, or Description Keyword:", "")
        
        df_search = df_filtered.copy()
        if search_term:
            mask = (
                df_search['title'].str.contains(search_term, case=False, na=False) |
                df_search['director'].str.contains(search_term, case=False, na=False) |
                df_search['cast'].str.contains(search_term, case=False, na=False) |
                df_search['description'].str.contains(search_term, case=False, na=False)
            )
            df_search = df_search[mask]
            
        st.write(f"Displaying **{len(df_search)}** matching titles:")
        
        display_cols = ['title', 'type', 'release_year', 'rating', 'duration', 'listed_in', 'country', 'imdb_score', 'director']
        st.dataframe(df_search[display_cols], use_container_width=True, height=400)
        
        csv_data = df_search.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Filtered Results as CSV",
            data=csv_data,
            file_name="netflix_filtered_analysis.csv",
            mime="text/csv"
        )

    # TAB 5: MY PROFILE
    with tab5:
        st.markdown("### 👤 User Account Profile")
        st.write(f"**Username:** {current_user['username']}")
        st.write(f"**Full Name:** {current_user['full_name']}")
        st.write(f"**Email Address:** {current_user['email']}")
        st.write(f"**Account Role:** {current_user['role'].upper()}")
        st.write(f"**Status:** {current_user['status'].upper()}")
        st.write(f"**Member Since:** {current_user['created_at']}")
