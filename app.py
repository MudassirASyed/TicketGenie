import streamlit as st
import requests

BASE_URL = "http://localhost:8000"

# ---------------------------
# Initialize session state
# ---------------------------
if "agent_logged_in" not in st.session_state:
    st.session_state.agent_logged_in = False
if "agent_email" not in st.session_state:
    st.session_state.agent_email = None

# ---------------------------
# Hide Streamlit menu/footer
# ---------------------------
if st.session_state.agent_logged_in:
    hide_streamlit_style = """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
    """
    st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# ---------------------------
# Sidebar mode selection
# ---------------------------
mode = st.sidebar.selectbox("Select Mode", ["User", "Agent Login", "Agent Register"])

# ---------------------------
# User Mode
# ---------------------------
if mode == "User":
    st.title("AssistFlow AI — Customer Support")
    st.header("Submit a Complaint")

    user_email = st.text_input("Your Email", key="user_email")
    complaint = st.text_area("Complaint", key="user_complaint")

    if st.button("Submit"):
        if user_email and complaint:
            response = requests.post(f"{BASE_URL}/tickets", json={
                "user_email": user_email,
                "complaint": complaint
            })
            if response.status_code == 200:
                st.success("Ticket submitted successfully!")
            else:
                st.error("Error submitting ticket")

# ---------------------------
# Agent Login Mode
# ---------------------------
elif mode == "Agent Login":
    st.title("Agent Dashboard")

    # Login form
    if not st.session_state.agent_logged_in:
        st.header("Login")
        agent_email_input = st.text_input("Email", key="agent_email_input")
        agent_password = st.text_input("Password", type="password", key="agent_password")

        if st.button("Login"):
            if agent_email_input and agent_password:
                login_resp = requests.post(f"{BASE_URL}/agents/login", json={
                    "email": agent_email_input,
                    "password": agent_password
                })
                if login_resp.status_code == 200:
                    st.session_state.agent_logged_in = True
                    st.session_state.agent_email = agent_email_input
                    st.success(f"Logged in as {agent_email_input}")
                    st.rerun()
                else:
                    st.error("Invalid credentials")
    else:
        # Logout button
        if st.button("Logout"):
            st.session_state.agent_logged_in = False
            st.session_state.agent_email = None

        st.success(f"Logged in as {st.session_state.agent_email}")

        # Fetch tickets
        tickets_response = requests.get(f"{BASE_URL}/tickets")
        if tickets_response.status_code == 200:
            tickets = tickets_response.json()

            # Categorize tickets
            pending = [t for t in tickets if t['status'] == "pending"]
            replied = [t for t in tickets if t['status'] == "approved"]
            skipped = [t for t in tickets if t['status'] == "skipped"]

            tabs = st.tabs(["Pending", "Replied", "Skipped"])
            status_map = {"Pending": pending, "Replied": replied, "Skipped": skipped}

            for tab, status in zip(tabs, ["Pending", "Replied", "Skipped"]):
                with tab:
                    tab_tickets = status_map[status]
                    if not tab_tickets:
                        st.info(f"No {status.lower()} tickets")
                    for ticket in tab_tickets:
                        with st.expander(f"Ticket #{ticket['id']} - {ticket['user_email']}"):
                            st.write(f"Complaint: {ticket['complaint']}")
                            st.write(f"Status: {ticket['status']}")
                            if ticket['ai_reply']:
                                st.write(f"AI Reply: {ticket['ai_reply']}")
                                st.write(f"Approved: {ticket['agent_approved']}")

                            col1, col2, col3 = st.columns(3)
                            if col1.button(f"Generate AI Reply #{ticket['id']}", key=f"gen_{ticket['id']}"):
                                reply_resp = requests.post(f"{BASE_URL}/tickets/{ticket['id']}/generate-reply")
                                if reply_resp.status_code == 200:
                                    st.success("AI Reply Generated!")
                                    st.write(reply_resp.json()['ai_reply'])
                                else:
                                    st.error("Error generating AI reply")

                            if ticket['ai_reply']:
                                if col3.button(f"Approve #{ticket['id']}", key=f"approve_{ticket['id']}"):
                                    approve_resp = requests.post(f"{BASE_URL}/tickets/{ticket['id']}/approve",
                                                                 json={"approve": True})
                                    if approve_resp.status_code == 200:
                                        st.success("Reply approved and emailed to user")
                                    else:
                                        st.error("Error approving reply")

                            if col2.button(f"Skip #{ticket['id']}", key=f"skip_{ticket['id']}"):
                                skip_resp = requests.post(f"{BASE_URL}/tickets/{ticket['id']}/skip")  # new endpoint
                                if skip_resp.status_code == 200:
                                    
                                    st.success("Ticket marked as skipped")
                                    ticket['status'] = "skipped"  # update locally to reflect immediately
                                else:
                                    st.error("Error skipping ticket")
                                

        else:
            st.error("Error fetching tickets")

# ---------------------------
# Agent Register Mode
# ---------------------------
elif mode == "Agent Register":
    st.title("Agent Registration")
    reg_email = st.text_input("Email", key="reg_email")
    reg_password = st.text_input("Password", type="password", key="reg_password")
    reg_confirm = st.text_input("Confirm Password", type="password", key="reg_confirm")

    if st.button("Register"):
        if reg_password != reg_confirm:
            st.error("Passwords do not match")
        elif not reg_email or not reg_password:
            st.error("Email and password required")
        else:
            resp = requests.post(f"{BASE_URL}/agents/register", json={
                "email": reg_email,
                "password": reg_password
            })
            if resp.status_code == 200:
                st.success("Agent registered successfully! Please login.")
            else:
                try:
                    error_msg = resp.json().get("detail", "Registration failed")
                except requests.exceptions.JSONDecodeError:
                    error_msg = f"Server returned non-JSON response: {resp.text}"
                st.error(error_msg)