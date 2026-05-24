import streamlit as st

from database.db import (
    create_user,
    login_user
)

from utils.auth import (
    login,
    init_session,
    is_authenticated
)


# ─────────────────────────────────────────────
# AUTH PAGE
# ─────────────────────────────────────────────

def render():

    # Initialize session safely
    init_session()

    # If already logged in
    if is_authenticated():

        st.success(
            f"Already logged in as "
            f"{st.session_state.get('user_name', 'User')} 💙"
        )

        st.info(
            "Use the sidebar to navigate through the platform."
        )

        return

    # ─────────────────────────────────────────
    # PAGE HEADER
    # ─────────────────────────────────────────

    st.markdown(
        '<div class="page-title">🔐 Authentication</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-sub">'
        'Access your personal mental health intelligence platform'
        '</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        tab1, tab2 = st.tabs([
            "Login",
            "Sign Up"
        ])

        # ─────────────────────────────────────
        # LOGIN TAB
        # ─────────────────────────────────────

        with tab1:

            st.markdown(
                '<div class="glass-card">',
                unsafe_allow_html=True
            )

            st.markdown("### Welcome Back")

            email = st.text_input(
                "Email",
                key="login_email",
                placeholder="you@example.com"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_pw",
                placeholder="••••••••"
            )

            if st.button(
                "Login",
                key="login_btn",
                use_container_width=True
            ):

                if not email or not password:

                    st.warning(
                        "Please fill all fields."
                    )

                else:

                    user = login_user(
                        email,
                        password
                    )

                    if user:

                        # SAVE SESSION
                        login(user)

                        st.success(
                            f"Welcome back, {user['name']}! 💙"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Invalid email or password."
                        )

            st.markdown("---")

            st.caption(
                "Login using credentials created during signup."
            )

            st.markdown(
                '</div>',
                unsafe_allow_html=True
            )

        # ─────────────────────────────────────
        # SIGNUP TAB
        # ─────────────────────────────────────

        with tab2:

            st.markdown(
                '<div class="glass-card">',
                unsafe_allow_html=True
            )

            st.markdown("### Create Account")

            name = st.text_input(
                "Full Name",
                key="reg_name",
                placeholder="Your Name"
            )

            email2 = st.text_input(
                "Email",
                key="reg_email",
                placeholder="you@example.com"
            )

            pw2 = st.text_input(
                "Password",
                type="password",
                key="reg_pw",
                placeholder="Minimum 6 characters"
            )

            pw3 = st.text_input(
                "Confirm Password",
                type="password",
                key="reg_pw2",
                placeholder="Repeat password"
            )

            if st.button(
                "Create Account",
                key="reg_btn",
                use_container_width=True
            ):

                # ─────────────────────────
                # VALIDATION
                # ─────────────────────────

                if not all([
                    name,
                    email2,
                    pw2,
                    pw3
                ]):

                    st.warning(
                        "Please fill all fields."
                    )

                elif pw2 != pw3:

                    st.error(
                        "Passwords do not match."
                    )

                elif len(pw2) < 6:

                    st.error(
                        "Password must be at least 6 characters."
                    )

                else:

                    uid = create_user(
                        name,
                        email2,
                        pw2
                    )

                    if uid:

                        user = {
                            "id": uid,
                            "name": name,
                            "email": email2
                        }

                        # AUTO LOGIN
                        login(user)

                        st.success(
                            f"Account created! Welcome, {name}! 🎉"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Email already registered."
                        )

            st.markdown(
                '</div>',
                unsafe_allow_html=True
            )