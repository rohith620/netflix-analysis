import streamlit as st
import pandas as pd
import plotly.express as px
from src.db import (
    get_all_users, create_user_account, update_user_account, delete_user_account,
    get_movies_dataframe, add_movie_record, update_movie_record, delete_movie_record
)
from src.data_processor import get_kpis, get_exploded_series

def render_admin_dashboard():
    """Render full Admin Control Center."""
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(20, 184, 166, 0.25) 0%, rgba(212, 167, 44, 0.12) 100%); border-left: 6px solid #14B8A6; padding: 24px 32px; border-radius: 16px; margin-bottom: 24px;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <h2 style="margin:0; color:#F8FAFC; font-family:'Space Grotesk', sans-serif;">👑 Admin Control Center</h2>
                <p style="margin:4px 0 0 0; color:#A7B0BE; font-size:1.05rem;">
                    Platform Management, User Security Control, and Live Movie Dataset CRUD
                </p>
            </div>
            <span style="background:#14B8A6; color:#F8FAFC; padding:6px 14px; border-radius:20px; font-weight:800; font-size:0.85rem; letter-spacing:0.5px;">ADMIN MODE</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    admin_tab1, admin_tab2, admin_tab3, admin_tab4 = st.tabs([
        "👑 Overview & Metrics",
        "👥 User Management",
        "🎬 Movie Catalog CRUD",
        "📊 System Analytics"
    ])
    
    # -------------------------------------------------------------
    # TAB 1: OVERVIEW & METRICS
    # -------------------------------------------------------------
    with admin_tab1:
        users = get_all_users()
        total_users = len(users)
        active_users = len([u for u in users if u['status'] == 'active'])
        
        movies_df = get_movies_dataframe()
        kpis = get_kpis(movies_df)
        
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-val" style="color:#14B8A6;">{total_users}</div>
                <div class="kpi-label">Registered Users</div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-val" style="color:#22C55E;">{active_users}</div>
                <div class="kpi-label">Active Users</div>
            </div>
            """, unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-val" style="color:#F8FAFC;">{kpis['total_titles']}</div>
                <div class="kpi-label">Catalog Movies</div>
            </div>
            """, unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-val" style="color:#D4A72C;">{kpis['top_genre'][:12]}</div>
                <div class="kpi-label">Top Genre</div>
            </div>
            """, unsafe_allow_html=True)
        with c5:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-val" style="color:#A7B0BE;">100%</div>
                <div class="kpi-label">System Health</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        col_u, col_m = st.columns([1, 1.2])
        with col_u:
            st.markdown("### 👤 Recently Registered Users")
            user_summary_df = pd.DataFrame(users)[['username', 'email', 'role', 'status', 'created_at']].head(5)
            st.dataframe(user_summary_df, use_container_width=True)
            
        with col_m:
            st.markdown("### ⭐ Top Rated Titles in Catalog")
            top_rated = movies_df.sort_values(by='imdb_score', ascending=False)[['title', 'type', 'imdb_score', 'release_year']].head(5)
            st.dataframe(top_rated, use_container_width=True)

    # -------------------------------------------------------------
    # TAB 2: USER MANAGEMENT
    # -------------------------------------------------------------
    with admin_tab2:
        st.markdown("### 👥 Manage System Users")
        users = get_all_users()
        users_df = pd.DataFrame(users)
        
        search_user = st.text_input("🔍 Search user by username, email, or full name:", "")
        role_filter = st.selectbox("Filter by Role:", ["All", "user", "admin"])
        
        filtered_users_df = users_df.copy()
        if search_user:
            mask = (
                filtered_users_df['username'].str.contains(search_user, case=False, na=False) |
                filtered_users_df['email'].str.contains(search_user, case=False, na=False) |
                filtered_users_df['full_name'].str.contains(search_user, case=False, na=False)
            )
            filtered_users_df = filtered_users_df[mask]
            
        if role_filter != "All":
            filtered_users_df = filtered_users_df[filtered_users_df['role'] == role_filter]
            
        st.dataframe(filtered_users_df[['id', 'username', 'full_name', 'email', 'role', 'status', 'created_at']], use_container_width=True)
        
        st.markdown("---")
        col_add_u, col_edit_u = st.columns(2)
        
        with col_add_u:
            st.markdown("#### ➕ Add New User Account")
            with st.form("add_user_form"):
                new_uname = st.text_input("Username*")
                new_fname = st.text_input("Full Name*")
                new_email = st.text_input("Email Address*")
                new_pwd = st.text_input("Password*", type="password")
                new_role = st.selectbox("Assign Role*", ["user", "admin"])
                submit_add_user = st.form_submit_button("Create User Account")
                
                if submit_add_user:
                    if not new_uname or not new_email or not new_pwd:
                        st.error("Please fill in all required fields!")
                    else:
                        success, msg = create_user_account(new_uname, new_email, new_pwd, new_fname, new_role)
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
                            
        with col_edit_u:
            st.markdown("#### ⚙️ Edit / Modify Existing User")
            user_list = [f"{u['id']}: {u['username']} ({u['email']})" for u in users]
            selected_user_str = st.selectbox("Select User to Edit:", user_list)
            
            if selected_user_str:
                selected_id = int(selected_user_str.split(":")[0])
                target_user = [u for u in users if u['id'] == selected_id][0]
                
                with st.form("edit_user_form"):
                    edit_fname = st.text_input("Full Name", value=target_user['full_name'])
                    edit_email = st.text_input("Email", value=target_user['email'])
                    edit_role = st.selectbox("Role", ["user", "admin"], index=0 if target_user['role'] == 'user' else 1)
                    edit_status = st.selectbox("Account Status", ["active", "deactivated"], index=0 if target_user['status'] == 'active' else 1)
                    
                    c_save, c_del = st.columns(2)
                    with c_save:
                        submit_edit = st.form_submit_button("Save Changes")
                    with c_del:
                        submit_del = st.form_submit_button("Delete User", type="secondary")
                        
                    if submit_edit:
                        success, msg = update_user_account(selected_id, edit_fname, edit_email, edit_role, edit_status)
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
                            
                    if submit_del:
                        if target_user['username'] == 'admin':
                            st.error("Cannot delete primary admin account!")
                        else:
                            success, msg = delete_user_account(selected_id)
                            if success:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)

    # -------------------------------------------------------------
    # TAB 3: MOVIE CATALOG CRUD
    # -------------------------------------------------------------
    with admin_tab3:
        st.markdown("### 🎬 Manage Netflix Movie Dataset (CRUD)")
        movies_df = get_movies_dataframe()
        
        c_m_search, c_m_type = st.columns([2, 1])
        with c_m_search:
            search_movie = st.text_input("🔍 Search movies by title, director, or cast:", "")
        with c_m_type:
            type_filter = st.selectbox("Content Type:", ["All", "Movie", "TV Show"])
            
        filt_movies_df = movies_df.copy()
        if search_movie:
            mask = (
                filt_movies_df['title'].str.contains(search_movie, case=False, na=False) |
                filt_movies_df['director'].str.contains(search_movie, case=False, na=False) |
                filt_movies_df['cast'].str.contains(search_movie, case=False, na=False)
            )
            filt_movies_df = filt_movies_df[mask]
            
        if type_filter != "All":
            filt_movies_df = filt_movies_df[filt_movies_df['type'] == type_filter]
            
        st.dataframe(filt_movies_df[['show_id', 'title', 'type', 'release_year', 'rating', 'duration', 'listed_in', 'imdb_score']], use_container_width=True, height=300)
        
        st.markdown("---")
        col_add_m, col_edit_m = st.columns(2)
        
        with col_add_m:
            st.markdown("#### ➕ Add New Movie Record")
            with st.form("add_movie_form"):
                m_title = st.text_input("Title*")
                m_type = st.selectbox("Type*", ["Movie", "TV Show"])
                m_director = st.text_input("Director", value="Unknown Director")
                m_cast = st.text_input("Cast", value="Unknown Cast")
                m_country = st.text_input("Country", value="United States")
                m_year = st.number_input("Release Year", min_value=1950, max_value=2026, value=2024)
                m_rating = st.selectbox("Rating", ["PG-13", "TV-MA", "R", "PG", "TV-14", "G"])
                m_dur = st.text_input("Duration", value="110 min")
                m_genre = st.text_input("Listed In (Genres)", value="Dramas, Action")
                m_desc = st.text_area("Plot Description", value="A compelling storyline on Netflix.")
                m_score = st.number_input("IMDB Score", min_value=1.0, max_value=10.0, value=7.5, step=0.1)
                
                submit_add_m = st.form_submit_button("Add Movie Record")
                if submit_add_m:
                    if not m_title:
                        st.error("Movie Title is required!")
                    else:
                        m_dict = {
                            "type": m_type, "title": m_title, "director": m_director,
                            "cast": m_cast, "country": m_country, "release_year": m_year,
                            "rating": m_rating, "duration": m_dur, "listed_in": m_genre,
                            "description": m_desc, "imdb_score": m_score
                        }
                        success, msg = add_movie_record(m_dict)
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
                            
        with col_edit_m:
            st.markdown("#### ✏️ Edit or Delete Movie Record")
            movie_options = [f"{row['show_id']}: {row['title']} ({row['release_year']})" for _, row in movies_df.iterrows()]
            selected_m_str = st.selectbox("Select Movie to Modify:", movie_options)
            
            if selected_m_str:
                sel_show_id = selected_m_str.split(":")[0]
                target_m = movies_df[movies_df['show_id'] == sel_show_id].iloc[0]
                
                with st.form("edit_movie_form"):
                    e_title = st.text_input("Title", value=target_m['title'])
                    e_type = st.selectbox("Type", ["Movie", "TV Show"], index=0 if target_m['type']=='Movie' else 1)
                    e_director = st.text_input("Director", value=target_m['director'])
                    e_cast = st.text_input("Cast", value=target_m['cast'])
                    e_country = st.text_input("Country", value=target_m['country'])
                    e_year = st.number_input("Release Year", min_value=1950, max_value=2026, value=int(target_m['release_year']))
                    e_rating = st.text_input("Rating", value=target_m['rating'])
                    e_dur = st.text_input("Duration", value=target_m['duration'])
                    e_genre = st.text_input("Genres", value=target_m['listed_in'])
                    e_desc = st.text_area("Description", value=target_m['description'])
                    e_score = st.number_input("IMDB Score", min_value=1.0, max_value=10.0, value=float(target_m['imdb_score']), step=0.1)
                    
                    c_upd, c_del_m = st.columns(2)
                    with c_upd:
                        sub_upd = st.form_submit_button("Update Movie")
                    with c_del_m:
                        sub_del = st.form_submit_button("Delete Movie", type="secondary")
                        
                    if sub_upd:
                        m_dict = {
                            "type": e_type, "title": e_title, "director": e_director,
                            "cast": e_cast, "country": e_country, "date_added": target_m['date_added'],
                            "release_year": e_year, "rating": e_rating, "duration": e_dur,
                            "listed_in": e_genre, "description": e_desc, "imdb_score": e_score
                        }
                        success, msg = update_movie_record(sel_show_id, m_dict)
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)
                            
                    if submit_del:
                        success, msg = delete_movie_record(sel_show_id)
                        if success:
                            st.success(msg)
                            st.rerun()
                        else:
                            st.error(msg)

    # -------------------------------------------------------------
    # TAB 4: SYSTEM ANALYTICS
    # -------------------------------------------------------------
    with admin_tab4:
        st.markdown("### 📊 Admin Platform & User Analytics")
        users = get_all_users()
        users_df = pd.DataFrame(users)
        
        c_a1, c_a2 = st.columns(2)
        with c_a1:
            st.markdown("#### User Role Split")
            role_counts = users_df['role'].value_counts().reset_index()
            role_counts.columns = ['Role', 'Count']
            fig_roles = px.pie(role_counts, values='Count', names='Role', color_discrete_sequence=['#14B8A6', '#A7B0BE'])
            fig_roles.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#A7B0BE"))
            st.plotly_chart(fig_roles, use_container_width=True)
            
        with c_a2:
            st.markdown("#### User Account Status")
            status_counts = users_df['status'].value_counts().reset_index()
            status_counts.columns = ['Status', 'Count']
            fig_status = px.bar(status_counts, x='Status', y='Count', color='Status', color_discrete_map={'active': '#22C55E', 'deactivated': '#EF4444'})
            fig_status.update_layout(paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#A7B0BE"))
            st.plotly_chart(fig_status, use_container_width=True)
