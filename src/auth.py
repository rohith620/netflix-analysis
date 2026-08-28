import streamlit as st
import re
from src.db import get_user_by_identifier, verify_password, create_user_account

def init_session():
    """Ensure session state variables for authentication are initialized."""
    if 'authenticated' not in st.session_state:
        st.session_state['authenticated'] = False
    if 'user' not in st.session_state:
        st.session_state['user'] = None

def validate_email(email):
    """Validate email format."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return re.match(pattern, email.strip()) is not None

def validate_password(password):
    """Validate password strength (at least 6 chars)."""
    return len(password) >= 6

def login(identifier, password, required_role=None):
    """Authenticate user or admin and set session state."""
    init_session()
    
    if not identifier or not password:
        return False, "Please enter both Username/Email and Password!"
        
    user = get_user_by_identifier(identifier)
    if not user:
        return False, "Invalid credentials! User not found."
        
    if user['status'] != 'active':
        return False, "Your account has been deactivated. Please contact an administrator."
        
    if required_role and user['role'] != required_role:
        return False, f"Access Denied! This login portal requires {required_role.upper()} privileges."
        
    if verify_password(password, user['password_hash'], user['salt']):
        st.session_state['authenticated'] = True
        st.session_state['user'] = user
        return True, f"Welcome back, {user['full_name']}!"
    else:
        return False, "Invalid Password! Please try again."

def logout():
    """Log out current user and clear session state."""
    st.session_state['authenticated'] = False
    st.session_state['user'] = None
    st.rerun()

def get_current_user():
    """Get logged in user dict or None."""
    init_session()
    return st.session_state.get('user')

def is_logged_in():
    """Check if any user is logged in."""
    init_session()
    return st.session_state.get('authenticated', False)

def is_admin():
    """Check if logged in user has Admin role."""
    user = get_current_user()
    return is_logged_in() and user and user.get('role') == 'admin'
