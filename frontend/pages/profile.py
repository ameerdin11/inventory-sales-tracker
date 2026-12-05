from html import escape

import streamlit as st


def show_profile(user: dict):
    name = user["name"]
    email = user["email"]
    account_id = user.get("id", "—")
    name_parts = name.strip().split()
    initials = "".join(part[0] for part in name_parts[:2]).upper() or "U"

    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] {
            background: #f4f6fa;
        }
        [data-testid="stMainBlockContainer"] {
            max-width: 1420px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .st-key-profile-page {
            max-width: 1320px;
            margin: 0 auto;
        }
        .profile-page-header {
            margin: 0 0 22px;
        }
        .profile-page-eyebrow {
            margin: 0 0 6px;
            color: #647d9e;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .profile-page-header h1 {
            margin: 0;
            color: #172033;
            font-size: 2rem;
            font-weight: 700;
        }
        .profile-page-subtitle {
            margin: 4px 0 0;
            color: #707b8b;
            font-size: 0.92rem;
        }
        .st-key-profile-overview-card,
        .st-key-profile-details-card {
            margin-top: 18px;
            padding: 22px 24px;
            border: 1px solid #e4e9f1;
            border-radius: 14px;
            background: #fff;
            box-shadow: 0 5px 16px rgba(27, 45, 75, 0.06);
        }
        .st-key-profile-overview-card {
            margin-top: 0;
            padding: 26px 28px;
            background: linear-gradient(115deg, #fff 0%, #fff 62%, #f7f9fd 100%);
        }
        .profile-identity {
            display: flex;
            align-items: center;
            gap: 18px;
        }
        .profile-avatar {
            display: flex;
            width: 76px;
            height: 76px;
            flex: 0 0 76px;
            align-items: center;
            justify-content: center;
            border: 4px solid #fff;
            border-radius: 50%;
            background: linear-gradient(145deg, #f4776d, #d94f4a);
            box-shadow: 0 4px 12px rgba(217, 79, 74, 0.23);
            color: #fff;
            font-size: 1.55rem;
            font-weight: 700;
        }
        .profile-identity-label {
            margin: 0 0 4px;
            color: #647d9e;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.12em;
        }
        .profile-identity h2 {
            margin: 0;
            color: #172033;
            font-size: 1.42rem;
            font-weight: 700;
        }
        .profile-identity-email {
            margin: 4px 0 0;
            color: #707b8b;
            font-size: 0.9rem;
        }
        .profile-account-pill {
            margin-left: auto;
            padding: 8px 12px;
            border: 1px solid #e4e9f1;
            border-radius: 999px;
            background: #fff;
            color: #64748b;
            font-size: 0.76rem;
            font-weight: 600;
            white-space: nowrap;
        }
        .profile-card-title {
            margin: 0 0 16px;
            color: #172033;
            font-size: 1.08rem;
            font-weight: 700;
        }
        .profile-details-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
        }
        .profile-detail {
            min-height: 82px;
            padding: 15px 16px;
            border: 1px solid #e8ecf2;
            border-radius: 10px;
            background: #f8f9fc;
        }
        .profile-detail-label {
            display: block;
            margin-bottom: 7px;
            color: #748197;
            font-size: 0.74rem;
            font-weight: 600;
        }
        .profile-detail-value {
            display: block;
            overflow-wrap: anywhere;
            color: #202a39;
            font-size: 0.94rem;
            font-weight: 600;
        }
        @media (max-width: 760px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.3rem 1rem 2rem;
            }
            .st-key-profile-overview-card,
            .st-key-profile-details-card {
                padding: 16px 14px;
            }
            .profile-identity {
                align-items: flex-start;
                gap: 12px;
            }
            .profile-avatar {
                width: 58px;
                height: 58px;
                flex-basis: 58px;
                font-size: 1.2rem;
            }
            .profile-identity h2 {
                font-size: 1.16rem;
            }
            .profile-account-pill {
                display: none;
            }
            .profile-details-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="profile-page"):
        st.markdown(
            """
            <div class="profile-page-header">
              <p class="profile-page-eyebrow">ACCOUNT SETTINGS</p>
              <h1>Profile</h1>
              <p class="profile-page-subtitle">View your account details and personal information.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="profile-overview-card"):
            st.markdown(
                f"""
                <div class="profile-identity">
                  <div class="profile-avatar" aria-hidden="true">{escape(initials)}</div>
                  <div>
                    <p class="profile-identity-label">ACCOUNT PROFILE</p>
                    <h2>{escape(name)}</h2>
                    <p class="profile-identity-email">{escape(email)}</p>
                  </div>
                  <span class="profile-account-pill">ACCOUNT #{escape(str(account_id))}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.container(key="profile-details-card"):
            st.markdown(
                f"""
                <h2 class="profile-card-title">Personal information</h2>
                <div class="profile-details-grid">
                  <div class="profile-detail">
                    <span class="profile-detail-label">Full name</span>
                    <span class="profile-detail-value">{escape(name)}</span>
                  </div>
                  <div class="profile-detail">
                    <span class="profile-detail-label">Email address</span>
                    <span class="profile-detail-value">{escape(email)}</span>
                  </div>
                  <div class="profile-detail">
                    <span class="profile-detail-label">Account ID</span>
                    <span class="profile-detail-value">{escape(str(account_id))}</span>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )