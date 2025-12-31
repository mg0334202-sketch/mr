import streamlit as st
import streamlit.components.v1 as components # This is for the Ads
import pandas as pd
import sqlite3
import hashlib
import re
from datetime import datetime

# --- DATABASE SETUP ---
conn = sqlite3.connect('userdata.db', check_same_thread=False)
c = conn.cursor()
c.execute('CREATE TABLE IF NOT EXISTS userstable(email TEXT UNIQUE, password TEXT, currency TEXT)')
c.execute('CREATE TABLE IF NOT EXISTS expensestable(email TEXT, item TEXT, cost REAL, date TEXT)')
conn.commit()

# --- SECURITY FUNCTIONS ---
def make_hashes(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def check_email(email):
    regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    return re.fullmatch(regex, email)

def login_user(email, password):
    c.execute('SELECT * FROM userstable WHERE email =? AND password =?', (email, password))
    return c.fetchone()

# --- UI SETUP ---
st.set_page_config(page_title="Pro Expense Hero", page_icon="💰")

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_email = ""
    st.session_state.currency = "$"

# --- GOOGLE ADS CODE ---
# This is your specific code for Google Ads
adsense_script = """
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5090333021864978"
     crossorigin="anonymous"></script>
<ins class="adsbygoogle"
     style="display:block"
     data-ad-client="ca-pub-5090333021864978"
     data-ad-slot="auto"
     data-ad-format="auto"
     data-full-width-responsive="true"></ins>
<script>
     (adsbygoogle = window.adsbygoogle || []).push({});
</script>
"""

# --- SIDEBAR (Login/Signup & Ads) ---
with st.sidebar:
    if not st.session_state.logged_in:
        st.header("Login / Register")
        choice = st.selectbox("Action", ["Login", "Register"])
        
        if choice == "Login":
            email = st.text_input("Email")
            passwd = st.text_input("Password", type='password')
            if st.button("Login"):
                result = login_user(email, make_hashes(passwd))
                if result:
                    st.session_state.logged_in = True
                    st.session_state.user_email = email
                    st.session_state.currency = result[2] if result[2] else "$"
                    st.rerun()
                else:
                    st.error("Invalid Email/Password")
        else:
            new_email = st.text_input("New Email")
            new_passwd = st.text_input("New Password", type='password')
            if st.button("Create Account"):
                if check_email(new_email):
                    try:
                        c.execute('INSERT INTO userstable(email, password, currency) VALUES (?,?,?)', 
                                  (new_email, make_hashes(new_passwd), "$"))
                        conn.commit()
                        st.success("Account created! Now Login.")
                    except:
                        st.error("Email already exists.")
                else:
                    st.error("Invalid email format.")
    else:
        st.header(f"👤 {st.session_state.user_email}")
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.rerun()

    # --- SHOW ADS IN SIDEBAR ---
    st.write("---")
    st.caption("Advertisement")
    components.html(adsense_script, height=250)

# --- MAIN PAGE ---
if st.session_state.logged_in:
    st.title(f"Fast Expense Log ({st.session_state.currency})")

    # Entry Form
    with st.form("fast_form", clear_on_submit=True):
        item = st.text_input("What did you buy?")
        price = st.number_input("Cost", min_value=0.0)
        if st.form_submit_button("Save Now"):
            if item and price > 0:
                dt = datetime.now().strftime("%Y-%m-%d")
                c.execute('INSERT INTO expensestable(email, item, cost, date) VALUES (?,?,?,?)', 
                          (st.session_state.user_email, item, price, dt))
                conn.commit()
                st.toast("Saved!")
                st.rerun()

    # History
    st.write("---")
    c.execute('SELECT item, cost, date FROM expensestable WHERE email =? ORDER BY rowid DESC', (st.session_state.user_email,))
    data = c.fetchall()
    if data:
        df = pd.DataFrame(data, columns=["Item", "Cost", "Date"])
        st.metric("Total Spent", f"{st.session_state.currency} {df['Cost'].sum():,.2f}")
        st.dataframe(df, use_container_width=True)

else:
    st.title("💰 Professional Global Expense Tracker")
    st.info("Please Login or Register from the sidebar to start tracking.")
    
    # --- SHOW ADS ON FRONT PAGE ---
    st.write("---")
    components.html(adsense_script, height=200)
