"""
app.py - SeqScope start file.   Run with:  streamlit run app.py

1. shows the login / sign-up page until the user logs in
2. draws the sidebar (menu + user) and the right-hand checklist
3. runs the selected screen from the screens/ folder
"""
import html

import streamlit as st

import auth
import ui

st.set_page_config(page_title="SeqScope", page_icon="🧬", layout="wide")

# remember things between clicks
st.session_state.setdefault("user", None)
st.session_state.setdefault("dark", False)
st.session_state.setdefault("done", set())
st.session_state.setdefault("motif_text", "GAATTC")

ui.apply_css()

# ---- 1. login ---------------------------------------------------------------
if st.session_state.user is None:
    auth.show_login_page()
    st.stop()

# ---- 2. sidebar -------------------------------------------------------------
pages = [st.Page(path, title=title, icon=f":material/{icon}:", default=(title == "Home"))
         for path, title, icon in ui.SCREENS]
current = st.navigation(pages, position="hidden")      # we draw our own menu below

with st.sidebar:
    ui.md("<div class='brand'><span class='logo'>S</span>SeqScope</div>")
    for page in pages:
        if page.title == current.title:               # highlight the screen we are on
            with st.container(key="active_link"):
                st.page_link(page)
        else:
            st.page_link(page)
    ui.md(f"<div class='side-user'><div class='avatar' style='width:48px;height:48px;font-size:18px'>"
          f"{ui.initials(st.session_state.user)}</div><small>Signed in as</small>"
          f"<b>{html.escape(st.session_state.user)}</b></div>")
    if st.button("Log out", icon=":material/logout:", width="stretch"):
        st.session_state.clear()
        st.rerun()

    # when we move to a new screen, scroll the page back to the top
    if st.session_state.get("last_page") != current.title:
        st.session_state.last_page = current.title
        st.html(f"<script>/* {current.title} */ document.querySelector('[data-testid=stMain]').scrollTo(0, 0);</script>",
                unsafe_allow_javascript=True)

# ---- 3. screen + checklist ---------------------------------------------------
main, right = st.columns([3.3, 1], gap="large")
with main:
    current.run()
with right:
    ui.right_panel()
