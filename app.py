import streamlit as st
from pathlib import Path
import json
import random
import string
import time

# ------------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------------
st.set_page_config(
    page_title="lena ek dena do bank | Digital Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATABASE = "database.json"

# ------------------------------------------------------------------
# CUSTOM CSS — gives the app a polished, "real product" feel
# ------------------------------------------------------------------
st.markdown("""
<style>
    #MainMenu, footer, header {visibility: hidden;}

    .stApp {
        background: radial-gradient(circle at 20% 20%, #1b2340 0%, #0d1224 45%, #05070f 100%);
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #10152b 0%, #070a15 100%);
        border-right: 1px solid rgba(255,255,255,0.06);
    }

    .hero {
        padding: 28px 32px;
        border-radius: 20px;
        background: linear-gradient(135deg, #4f5bd5 0%, #7b3fe4 45%, #962fbf 100%);
        box-shadow: 0 20px 45px rgba(90, 40, 180, 0.35);
        margin-bottom: 26px;
    }
    .hero h1 {
        color: white;
        font-size: 34px;
        margin-bottom: 4px;
        letter-spacing: -0.5px;
    }
    .hero p {
        color: rgba(255,255,255,0.85);
        font-size: 15px;
        margin: 0;
    }

    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 18px;
        padding: 24px 26px;
        backdrop-filter: blur(10px);
        margin-bottom: 18px;
    }

    .balance-card {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
        border-radius: 20px;
        padding: 26px 30px;
        color: white;
        box-shadow: 0 15px 35px rgba(0,0,0,0.4);
        margin-bottom: 20px;
    }
    .balance-label {
        font-size: 13px;
        letter-spacing: 1.5px;
        opacity: 0.7;
        text-transform: uppercase;
    }
    .balance-amount {
        font-size: 42px;
        font-weight: 700;
        margin-top: 4px;
        color: #7CFFB2;
    }
    .acc-chip {
        display:inline-block;
        margin-top:14px;
        padding:6px 14px;
        border-radius:999px;
        background: rgba(255,255,255,0.12);
        font-family: 'Courier New', monospace;
        letter-spacing: 1px;
        font-size: 13px;
    }

    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 14px 16px;
    }

    .stButton > button {
        border-radius: 12px;
        border: none;
        padding: 10px 20px;
        font-weight: 600;
        transition: transform 0.15s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
    }
    div[data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #7b3fe4, #4f5bd5);
        color: white;
        width: 100%;
    }

    .stAlert {
        border-radius: 12px;
    }

    .nav-title {
        color: rgba(255,255,255,0.55);
        font-size: 12px;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin: 10px 0 2px 4px;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# DATA LAYER (adapted from the original Bank class)
# ------------------------------------------------------------------
def load_data():
    if Path(DATABASE).exists():
        try:
            with open(DATABASE) as fs:
                return json.loads(fs.read())
        except Exception:
            return []
    return []

def save_data(data):
    with open(DATABASE, "w") as fs:
        fs.write(json.dumps(data, indent=2))

def generate_account_no():
    chars = random.choices(string.ascii_uppercase, k=4)
    digits = random.choices(string.digits, k=8)
    return "".join(chars + digits)

def find_user(data, acc_no, pin):
    matches = [u for u in data if u["accountno."] == acc_no and u["pin"] == pin]
    return matches[0] if matches else None

if "data" not in st.session_state:
    st.session_state.data = load_data()
if "logged_in_acc" not in st.session_state:
    st.session_state.logged_in_acc = None
if "last_created" not in st.session_state:
    st.session_state.last_created = None

data = st.session_state.data

# ------------------------------------------------------------------
# HERO HEADER
# ------------------------------------------------------------------
st.markdown("""
<div class="hero">
    <h1>🏦 lena ek dena do Bank</h1>
    <p>Your money, managed beautifully. Fast, simple, secure.</p>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------------------------
st.sidebar.markdown("### 👋 Welcome")
st.sidebar.markdown(f"**Accounts on file:** {len(data)}")
st.sidebar.markdown("<div class='nav-title'>Menu</div>", unsafe_allow_html=True)

menu = st.sidebar.radio(
    label="Navigate",
    options=[
        "🆕 Create Account",
        "💰 Deposit Money",
        "🏧 Withdraw Money",
        "📊 Check Details",
        "✏️ Update Details",
        "🗑️ Close Account",
    ],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit • Data stored locally in database.json")

# ------------------------------------------------------------------
# HELPER: pin/account login block used across pages
# ------------------------------------------------------------------
def auth_block(key_prefix):
    c1, c2 = st.columns(2)
    with c1:
        acc_no = st.text_input("Account Number", key=f"{key_prefix}_acc").strip().upper()
    with c2:
        pin_str = st.text_input("4-digit PIN", key=f"{key_prefix}_pin", type="password", max_chars=4)
    return acc_no, pin_str

# ==================================================================
# 1. CREATE ACCOUNT
# ==================================================================
if menu == "🆕 Create Account":
    st.markdown("## Open a New Account")
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)

    with st.form("create_account_form", clear_on_submit=False):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name")
            age = st.number_input("Age", min_value=0, max_value=120, step=1)
            mail = st.text_input("Email Address")
        with col2:
            number = st.text_input("10-digit Phone Number", max_chars=10)
            pin = st.text_input("Create a 4-digit PIN", type="password", max_chars=4)

        submitted = st.form_submit_button("🚀 Create My Account")

        if submitted:
            errors = []
            if not name.strip():
                errors.append("Name is required.")
            if age < 18:
                errors.append("You must be 18 or older to open an account.")
            if "@" not in mail:
                errors.append("Enter a valid email address.")
            if not (number.isdigit() and len(number) == 10):
                errors.append("Phone number must be exactly 10 digits.")
            if not (pin.isdigit() and len(pin) == 4):
                errors.append("PIN must be exactly 4 digits.")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                acc_no = generate_account_no()
                info = {
                    "name": name.strip(),
                    "age": int(age),
                    "mail": mail.strip(),
                    "Balance": 0,
                    "accountno.": acc_no,
                    "number": int(number),
                    "pin": int(pin),
                }
                data.append(info)
                save_data(data)
                st.session_state.last_created = info
                st.success("🎉 Account created successfully!")
                st.balloons()

    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.last_created:
        info = st.session_state.last_created
        st.markdown(f"""
        <div class="balance-card">
            <div class="balance-label">Welcome, {info['name']}</div>
            <div class="balance-amount">₹ {info['Balance']:,}</div>
            <div class="acc-chip">ACC NO. {info['accountno.']}</div>
        </div>
        """, unsafe_allow_html=True)
        st.info("Save your account number and PIN — you'll need them to log in.")

# ==================================================================
# 2. DEPOSIT MONEY
# ==================================================================
elif menu == "💰 Deposit Money":
    st.markdown("## Deposit Money")
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    acc_no, pin_str = auth_block("deposit")

    amount = st.number_input("Amount to deposit (₹)", min_value=0, step=100)
    go = st.button("💸 Deposit Now")
    st.markdown("</div>", unsafe_allow_html=True)

    if go:
        if not (pin_str.isdigit() and len(pin_str) == 4):
            st.error("Enter a valid 4-digit PIN.")
        else:
            user = find_user(data, acc_no, int(pin_str))
            if not user:
                st.error("Invalid account number or PIN.")
            elif amount <= 0 or amount > 100000:
                st.error("Deposit amount must be between ₹1 and ₹100,000.")
            else:
                user["Balance"] += amount
                save_data(data)
                st.success(f"₹{amount:,} deposited successfully!")
                st.markdown(f"""
                <div class="balance-card">
                    <div class="balance-label">New Balance</div>
                    <div class="balance-amount">₹ {user['Balance']:,}</div>
                    <div class="acc-chip">ACC NO. {user['accountno.']}</div>
                </div>
                """, unsafe_allow_html=True)
                st.snow()

# ==================================================================
# 3. WITHDRAW MONEY
# ==================================================================
elif menu == "🏧 Withdraw Money":
    st.markdown("## Withdraw Money")
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    acc_no, pin_str = auth_block("withdraw")

    amount = st.number_input("Amount to withdraw (₹)", min_value=0, step=100)
    go = st.button("🏧 Withdraw Now")
    st.markdown("</div>", unsafe_allow_html=True)

    if go:
        if not (pin_str.isdigit() and len(pin_str) == 4):
            st.error("Enter a valid 4-digit PIN.")
        else:
            user = find_user(data, acc_no, int(pin_str))
            if not user:
                st.error("Invalid account number or PIN.")
            elif amount <= 0 or amount > user["Balance"]:
                st.error("Insufficient balance or invalid amount.")
            else:
                user["Balance"] -= amount
                save_data(data)
                st.success(f"₹{amount:,} withdrawn successfully!")
                st.markdown(f"""
                <div class="balance-card">
                    <div class="balance-label">Remaining Balance</div>
                    <div class="balance-amount">₹ {user['Balance']:,}</div>
                    <div class="acc-chip">ACC NO. {user['accountno.']}</div>
                </div>
                """, unsafe_allow_html=True)

# ==================================================================
# 4. CHECK DETAILS
# ==================================================================
elif menu == "📊 Check Details":
    st.markdown("## Account Overview")
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    acc_no, pin_str = auth_block("check")
    go = st.button("🔍 View My Account")
    st.markdown("</div>", unsafe_allow_html=True)

    if go:
        if not (pin_str.isdigit() and len(pin_str) == 4):
            st.error("Enter a valid 4-digit PIN.")
        else:
            user = find_user(data, acc_no, int(pin_str))
            if not user:
                st.error("Invalid account number or PIN.")
            else:
                st.markdown(f"""
                <div class="balance-card">
                    <div class="balance-label">Available Balance</div>
                    <div class="balance-amount">₹ {user['Balance']:,}</div>
                    <div class="acc-chip">ACC NO. {user['accountno.']}</div>
                </div>
                """, unsafe_allow_html=True)

                c1, c2, c3 = st.columns(3)
                c1.metric("Name", user["name"])
                c2.metric("Age", user["age"])
                c3.metric("Phone", user["number"])
                st.metric("Email", user["mail"])

# ==================================================================
# 5. UPDATE DETAILS
# ==================================================================
elif menu == "✏️ Update Details":
    st.markdown("## Update Account Details")
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    acc_no, pin_str = auth_block("update_auth")
    fetch = st.button("🔓 Unlock Account")
    st.markdown("</div>", unsafe_allow_html=True)

    if fetch:
        if not (pin_str.isdigit() and len(pin_str) == 4):
            st.error("Enter a valid 4-digit PIN.")
        else:
            user = find_user(data, acc_no, int(pin_str))
            if not user:
                st.error("Invalid account number or PIN.")
            else:
                st.session_state.update_target = acc_no
                st.session_state.update_pin = int(pin_str)
                st.success("Account unlocked. Update the fields below.")

    if st.session_state.get("update_target"):
        user = find_user(data, st.session_state.update_target, st.session_state.update_pin)
        if user:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            with st.form("update_form"):
                new_name = st.text_input("New Name (leave blank to keep same)", value="")
                new_mail = st.text_input("New Email (leave blank to keep same)", value="")
                new_number = st.text_input("New Phone Number (leave blank to keep same)", value="")
                new_pin = st.text_input("New PIN (leave blank to keep same)", type="password", max_chars=4)
                submit_update = st.form_submit_button("💾 Save Changes")

            if submit_update:
                if new_name.strip():
                    user["name"] = new_name.strip()
                if new_mail.strip():
                    user["mail"] = new_mail.strip()
                if new_number.strip():
                    if new_number.isdigit() and len(new_number) == 10:
                        user["number"] = int(new_number)
                    else:
                        st.error("Phone number must be 10 digits — skipped.")
                if new_pin.strip():
                    if new_pin.isdigit() and len(new_pin) == 4:
                        user["pin"] = int(new_pin)
                        st.session_state.update_pin = int(new_pin)
                    else:
                        st.error("PIN must be 4 digits — skipped.")
                save_data(data)
                st.success("Details updated successfully!")
            st.markdown("</div>", unsafe_allow_html=True)

# ==================================================================
# 6. CLOSE ACCOUNT
# ==================================================================
elif menu == "🗑️ Close Account":
    st.markdown("## Close Account")
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    acc_no, pin_str = auth_block("delete")
    confirm = st.checkbox("I understand this action is permanent.")
    go = st.button("🗑️ Permanently Close Account", disabled=not confirm)
    st.markdown("</div>", unsafe_allow_html=True)

    if go:
        if not (pin_str.isdigit() and len(pin_str) == 4):
            st.error("Enter a valid 4-digit PIN.")
        else:
            user = find_user(data, acc_no, int(pin_str))
            if not user:
                st.error("Invalid account number or PIN.")
            else:
                data.remove(user)
                save_data(data)
                st.success("Account closed. Sorry to see you go!")
                time.sleep(0.5)