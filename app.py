import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import uuid
import html
import math
from itertools import combinations


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="SubSense",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# DESIGN SYSTEM
# ==================================================

BG = "#0B0F14"
CARD = "#151C25"
GREEN = "#10B981"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
BORDER = "#263140"

st.markdown("""
<style>

.block-container {
    max-width: 1450px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #263140;
}

[data-testid="stHeader"] {
    background: #0B0F14;
}

h1 {
    font-size: 2.5rem !important;
    font-weight: 750 !important;
    letter-spacing: -1.5px;
}

h2 {
    font-weight: 650 !important;
    letter-spacing: -0.7px;
}

[data-testid="stMetric"] {
    background: #151C25;
    border: 1px solid #263140;
    border-radius: 16px;
    padding: 22px;
    min-height: 120px;
    box-sizing: border-box;
}

[data-testid="stMetricValue"] {
    font-weight: 700;
    letter-spacing: -1px;
}

[data-testid="stMetricLabel"] p {
    color: #94A3B8 !important;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 42px;
}

.brand {
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -1.5px;
    color: #F1F5F9;
}

.brand-accent {
    color: #10B981;
}

.brand-caption {
    color: #94A3B8;
    font-size: 13px;
    margin-top: 4px;
    margin-bottom: 25px;
}

.hero {
    background: linear-gradient(
        115deg, #102D26, #151C25
    );
    border: 1px solid #245344;
    border-radius: 20px;
    padding: 32px;
    margin: 12px 0 24px 0;
}

.hero-label {
    color: #A7F3D0;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.hero-value {
    font-size: 48px;
    font-weight: 800;
    color: #34D399;
    letter-spacing: -2px;
    margin: 8px 0;
    overflow-wrap: anywhere;
}

.hero-description {
    color: #CBD5E1;
    font-size: 15px;
}

.sub-icon {
    background: #263140;
    border-radius: 12px;
    width: 46px;
    height: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
}

.section-label {
    color: #94A3B8;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.8px;
    margin-top: 15px;
    margin-bottom: 10px;
}

[data-testid="stSidebar"] .st-key-personal_navigation button {
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    text-align: left !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #94A3B8 !important;
    min-height: 34px !important;
    padding: 5px 12px !important;
    margin: 0 !important;
    border-radius: 8px !important;
    font-weight: 400 !important;
    transition: background 0.15s ease;
}

[data-testid="stSidebar"] .st-key-personal_navigation button > div {
    display: flex !important;
    justify-content: flex-start !important;
    align-items: center !important;
    width: 100% !important;
    text-align: left !important;
}

[data-testid="stSidebar"] .st-key-personal_navigation button p {
    width: 100% !important;
    text-align: left !important;
    margin: 0 !important;
    font-size: 15px !important;
    font-weight: 400 !important;
}

[data-testid="stSidebar"] .st-key-personal_navigation button:hover {
    background: #1E293B !important;
    color: #F1F5F9 !important;
}

[data-testid="stSidebar"] .st-key-personal_navigation button[kind="primary"] {
    background: transparent !important;
    color: #F1F5F9 !important;
    font-weight: 700 !important;
}

[data-testid="stSidebar"] .st-key-personal_navigation button[kind="primary"] p,
[data-testid="stSidebar"] .st-key-personal_navigation button strong {
    color: #F1F5F9 !important;
    font-weight: 700 !important;
}

.st-key-personal_navigation,
.st-key-personal_navigation [data-testid="stVerticalBlock"] {
    gap: 0.25rem !important;
}

[data-testid="stSidebar"] hr {
    margin-top: 20px;
    margin-bottom: 20px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# CONSTANTS
# ==================================================

CATEGORIES = [
    "Entertainment",
    "Music",
    "Productivity",
    "Shopping",
    "Fitness",
    "Education",
    "Other"
]

ICONS = {
    "Entertainment": "🎬",
    "Music": "🎵",
    "Productivity": "💻",
    "Shopping": "🛍️",
    "Fitness": "🏋️",
    "Education": "📚",
    "Other": "💳"
}

PRIORITY_PROFILES = {
    "Balanced": [3, 3, 3, 3, 3, 3, 3],
    "Career & Education": [2, 2, 5, 2, 3, 5, 3],
    "Entertainment & Lifestyle": [5, 5, 3, 4, 3, 2, 3],
    "Health & Wellness": [2, 3, 3, 2, 5, 3, 3],
    "Custom": [3, 3, 3, 3, 3, 3, 3]
}

USAGE_OPTIONS = [
    "Never",
    "Rarely",
    "Occasionally",
    "Frequently",
    "Daily"
]

USAGE_WEIGHTS = {
    "Never": 0,
    "Rarely": 1,
    "Occasionally": 3,
    "Frequently": 6,
    "Daily": 10
}


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def money(value):
    return f"${value:,.2f}"


def create_subscription(name, cost, category):

    return {
        "id": str(uuid.uuid4()),
        "name": name,
        "cost": float(cost),
        "category": category,
        "cancel": False
    }


def demo_subscriptions():
    return [
        create_subscription("Netflix", 15.49, "Entertainment"),
        create_subscription("Spotify", 11.99, "Music"),
        create_subscription("ChatGPT Plus", 20.00, "Productivity"),
        create_subscription("Amazon Prime", 14.99, "Shopping"),
        create_subscription("Disney+", 15.99, "Entertainment"),
        create_subscription("Adobe Creative Cloud", 22.99, "Productivity"),
        create_subscription("Gym Membership", 29.99, "Fitness"),
        create_subscription("Hulu", 9.99, "Entertainment"),
        create_subscription("Duolingo Plus", 12.99, "Education"),
        create_subscription("YouTube Premium", 13.99, "Entertainment"),
    ]


def hero_card(label, value, description):

    card_html = (
        f'<div class="hero">'
        f'<div class="hero-label">{html.escape(label)}</div>'
        f'<div class="hero-value">{html.escape(value)}</div>'
        f'<div class="hero-description">'
        f'{html.escape(description)}</div>'
        f'</div>'
    )

    st.markdown(
        card_html,
        unsafe_allow_html=True
    )


def calculate_growth(monthly, annual_return, years):

    monthly_rate = (
        (1 + annual_return / 100) ** (1 / 12) - 1
    )

    balance = 0
    results = []

    for month in range(years * 12 + 1):

        if month > 0:

            balance = (
                balance * (1 + monthly_rate)
                + monthly
            )

        results.append({
            "Year": month / 12,
            "Invested": balance,
            "Cash": monthly * month
        })

    return pd.DataFrame(results)


def chart_layout(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=BG,
        plot_bgcolor=BG,

        font=dict(
            color=TEXT,
            family="Arial",
            size=13
        ),

        height=height,

        margin=dict(
            l=15,
            r=15,
            t=25,
            b=20
        ),

        legend=dict(
            orientation="h",
            y=1.12,
            x=0,
            font=dict(color=TEXT)
        )
    )

    return fig


def navigate(destination):

    st.session_state.current_page = destination

    st.rerun()


# ==================================================
# OPTIMIZATION ENGINE
# ==================================================

def optimize_subscriptions(candidates, required_cents):

    eligible = [
        sub for sub in candidates
        if not sub["protected"]
    ]

    maximum_cents = sum(
        sub["cents"]
        for sub in eligible
    )

    feasible = maximum_cents >= required_cents

    exact = len(eligible) <= 18

    if required_cents <= 0:

        return [], True, exact, maximum_cents

    if not feasible:

        return (
            eligible.copy(),
            False,
            exact,
            maximum_cents
        )

    best_plan = None
    best_score = None

    if exact:

        for size in range(len(eligible) + 1):

            for combo in combinations(
                eligible,
                size
            ):

                savings_cents = sum(
                    sub["cents"]
                    for sub in combo
                )

                if savings_cents < required_cents:

                    continue

                utility_loss = sum(
                    sub["utility"]
                    for sub in combo
                )

                excess_savings = (
                    savings_cents - required_cents
                )

                score = (
                    utility_loss,
                    len(combo),
                    excess_savings
                )

                if (
                    best_score is None
                    or score < best_score
                ):

                    best_score = score
                    best_plan = list(combo)

    else:

        ranked_candidates = sorted(
            eligible,
            key=lambda sub: (
                sub["utility"] / max(
                    sub["cents"], 1
                ),
                sub["utility"],
                -sub["cents"]
            )
        )

        best_plan = []
        accumulated_cents = 0

        for sub in ranked_candidates:

            best_plan.append(sub)

            accumulated_cents += sub["cents"]

            if accumulated_cents >= required_cents:

                break

        for sub in best_plan.copy():

            if (
                accumulated_cents - sub["cents"]
                >= required_cents
            ):

                best_plan.remove(sub)

                accumulated_cents -= sub["cents"]

    if best_plan is None:

        best_plan = []

    return (
        best_plan,
        feasible,
        exact,
        maximum_cents
    )


# ==================================================
# SESSION STATE
# ==================================================

if "subs_v3" not in st.session_state:

    st.session_state.subs_v3 = demo_subscriptions()

if "current_page" not in st.session_state:

    st.session_state.current_page = "Overview"

if st.session_state.current_page not in [
    "Overview",
    "Subscriptions",
    "Savings Optimizer"
]:

    st.session_state.current_page = "Overview"

if "optimizer_preferences" not in st.session_state:

    st.session_state.optimizer_preferences = {}

if "optimizer_priority_profile" not in st.session_state:

    st.session_state.optimizer_priority_profile = "Balanced"

if "optimizer_category_weights" not in st.session_state:

    st.session_state.optimizer_category_weights = dict(
        zip(
            CATEGORIES,
            PRIORITY_PROFILES["Balanced"]
        )
    )

if "financial_goal_settings" not in st.session_state:

    st.session_state.financial_goal_settings = {
        "goal": 25000.0,
        "years": 20,
        "return": 8.0,
        "additional": 0.0
    }

subscriptions = st.session_state.subs_v3


# ==================================================
# PRIORITY PROFILE CALLBACKS
# ==================================================

def update_priority_profile():

    profile = st.session_state.optimizer_profile_selector

    st.session_state.optimizer_priority_profile = profile

    if profile != "Custom":

        weights = dict(
            zip(
                CATEGORIES,
                PRIORITY_PROFILES[profile]
            )
        )

        st.session_state.optimizer_category_weights = weights

        for category in CATEGORIES:

            st.session_state[
                f"priority_weight_{category}"
            ] = weights[category]


def update_custom_priorities():

    weights = {}

    for category in CATEGORIES:

        weights[category] = st.session_state.get(
            f"priority_weight_{category}",
            st.session_state.optimizer_category_weights[
                category
            ]
        )

    st.session_state.optimizer_category_weights = weights

    st.session_state.optimizer_priority_profile = "Custom"

    st.session_state.optimizer_profile_selector = "Custom"


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        '<div style="display:flex;align-items:center;gap:10px;">'
        '<svg width="32" height="32" viewBox="0 0 40 40" fill="none">'
        '<rect width="40" height="40" rx="10" fill="#10B981" fill-opacity="0.12"/>'
        '<path d="M10 29V22 M20 29V17 M30 29V10" '
        'stroke="#10B981" stroke-width="4" stroke-linecap="round"/>'
        '<path d="M9 15L19 10L24 12L31 5" '
        'stroke="#34D399" stroke-width="2.5" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg>'
        '<div style="font-family:Space Grotesk,sans-serif;'
        'font-size:29px;font-weight:700;letter-spacing:-1.5px;'
        'color:#F1F5F9;">'
        'Sub<span style="color:#10B981;">Sense</span>'
        '</div>'
        '</div>'
        '<div class="brand-caption" style="margin-top:12px;">'
        'Make every dollar count.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-label">PERSONAL FINANCES</div>',
        unsafe_allow_html=True
    )

    pages = {
        "Overview": "Overview",
        "Subscriptions": "My Subscriptions",
        "Savings Optimizer": "Savings Optimizer"
    }

    with st.container(key="personal_navigation"):

        for page_name, label in pages.items():

            active = (
                st.session_state.current_page == page_name
            )

            if st.button(
                f"**{label}**" if active else label,
                key=f"nav_{page_name}",
                width="stretch",
                type="primary" if active else "secondary"
            ):

                navigate(page_name)

    st.divider()

    with st.expander("Manage data"):

        st.caption(
            "Manage your personal subscription data."
        )

        confirm_demo = st.checkbox(
            "Confirm replacing data with demo subscriptions"
        )

        if st.button(
            "Load demo subscriptions",
            width="stretch",
            disabled=not confirm_demo
        ):

            st.session_state.subs_v3 = demo_subscriptions()

            st.session_state.optimizer_preferences = {}

            st.rerun()

        st.divider()

        confirm_reset = st.checkbox(
            "Confirm reset"
        )

        if st.button(
            "Reset all subscriptions",
            width="stretch",
            disabled=not confirm_reset
        ):

            st.session_state.subs_v3 = []

            st.session_state.optimizer_preferences = {}

            st.rerun()

    st.divider()

    st.caption("SUBSENSE • VERSION 4.1")

    st.caption("FinTech Capstone Project")


# ==================================================
# FINANCIAL CALCULATIONS
# ==================================================

total_monthly = sum(
    s["cost"]
    for s in subscriptions
)

monthly_savings = sum(
    s["cost"]
    for s in subscriptions
    if s["cancel"]
)

annual_savings = monthly_savings * 12

remaining_spending = max(
    0,
    total_monthly - monthly_savings
)

remaining_subscriptions = [
    s for s in subscriptions
    if not s["cancel"]
]

savings_percentage = (
    monthly_savings / total_monthly * 100
    if total_monthly > 0
    else 0
)

page = st.session_state.current_page


# ==================================================
# OVERVIEW PAGE
# ==================================================

if page == "Overview":

    st.title("Financial Overview")

    st.caption(
        "Understand your spending. "
        "Discover your financial potential."
    )

    hero_card(
        "Potential annual savings",
        money(annual_savings),
        f"Reduce your recurring expenses by "
        f"{savings_percentage:.1f}% through "
        "your selected cancellations."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Projected monthly spending",
        money(remaining_spending),
        delta=(
            f"-{money(monthly_savings)}"
            if monthly_savings > 0
            else None
        ),
        delta_color="inverse"
    )

    c2.metric(
        "Projected annual spending",
        money(remaining_spending * 12),
        delta=(
            f"-{money(annual_savings)}"
            if annual_savings > 0
            else None
        ),
        delta_color="inverse"
    )

    c3.metric(
        "Monthly savings",
        money(monthly_savings)
    )

    c4.metric(
        "Remaining subscriptions",
        len(remaining_subscriptions)
    )

    st.write("")

    left, right = st.columns([1.2, 1])

    # PROJECTED SPENDING BREAKDOWN

    with left:

        with st.container(border=True):

            st.subheader(
                "Projected spending breakdown"
            )

            st.caption(
                "Where your money goes after "
                "selected cancellations."
            )

            if remaining_spending > 0:

                df = pd.DataFrame(
                    remaining_subscriptions
                )

                grouped = df.groupby(
                    "category",
                    as_index=False
                )["cost"].sum()

                fig = go.Figure(
                    go.Pie(
                        labels=grouped["category"],
                        values=grouped["cost"],
                        hole=0.72,
                        textinfo="percent",

                        textfont=dict(
                            color=TEXT
                        ),

                        marker=dict(
                            colors=[
                                "#10B981",
                                "#60A5FA",
                                "#A78BFA",
                                "#F59E0B",
                                "#F472B6",
                                "#64748B",
                                "#22D3EE"
                            ],

                            line=dict(
                                color=BG,
                                width=3
                            )
                        ),

                        hovertemplate=(
                            "%{label}<br>"
                            "$%{value:,.2f}"
                            "<extra></extra>"
                        )
                    )
                )

                fig.add_annotation(
                    text=money(remaining_spending),
                    x=0.5,
                    y=0.5,

                    font=dict(
                        size=23,
                        color=TEXT
                    ),

                    showarrow=False
                )

                chart_layout(fig, 340); fig.update_layout(margin=dict(l=20, r=20, t=15, b=85), legend=dict(orientation="h", yanchor="top", y=-0.08, xanchor="center", x=0.5, font=dict(size=11)))

                st.plotly_chart(
                    fig,
                    width="stretch",
                    theme=None,
                    config={
                        "displayModeBar": False
                    }
                )

            else:

                st.info(
                    "No remaining subscription expenses."
                )

    # SAVINGS COMPARISON

    with right:

        with st.container(border=True):

            st.subheader("Savings opportunity")

            st.caption(
                "Your spending before and after "
                "selected cancellations."
            )

            fig = go.Figure(
                go.Bar(
                    x=[
                        "Current",
                        "After cancellations"
                    ],

                    y=[
                        total_monthly,
                        remaining_spending
                    ],

                    marker_color=[
                        "#475569",
                        GREEN
                    ],

                    text=[
                        money(total_monthly),
                        money(remaining_spending)
                    ],

                    textposition="auto",

                    hovertemplate=(
                        "$%{y:,.2f}<extra></extra>"
                    )
                )
            )

            chart_layout(fig, 340)

            fig.update_layout(
                showlegend=False,

                yaxis=dict(
                    tickprefix="$",
                    gridcolor=BORDER,
                    rangemode="tozero"
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                theme=None,
                config={
                    "displayModeBar": False
                }
            )

    st.write("")

    # SAVINGS OPTIMIZER PREVIEW

    with st.container(border=True):

        st.subheader("Your future starts here")

        preview = calculate_growth(
            monthly_savings,
            8,
            20
        )

        projected = preview["Invested"].iloc[-1]

        a, b = st.columns([2, 1])

        with a:

            st.write(
                "Turn your recurring expenses into "
                "a personalized financial plan."
            )

            st.caption(
                "Discover which subscriptions you could "
                "cancel while preserving the things "
                "that matter most to you."
            )
            if st.button("Build your savings plan →", type="primary"):
                navigate("Savings Optimizer")
        with b:

            st.metric(
                "Potential future value",
                money(projected)
            )

            st.caption(
                "20 years at an assumed 8% annual return."
            )

       


# ==================================================
# SUBSCRIPTION MANAGER
# ==================================================

elif page == "Subscriptions":

    st.title("My Subscriptions")

    st.caption(
        "Take control of your recurring expenses."
    )
   
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Current monthly spending",
        money(total_monthly)
    )

    c2.metric(
        "Projected monthly spending",
        money(remaining_spending),

        delta=(
            f"-{money(monthly_savings)}"
            if monthly_savings > 0
            else None
        ),

        delta_color="inverse"
    )

    c3.metric(
        "Potential monthly savings",
        money(monthly_savings)
    )

    c4.metric(
        "Potential annual savings",
        money(annual_savings)
    )

    st.write("")

    # ADD SUBSCRIPTION

    with st.expander(
        "＋ Add a subscription",
        expanded=not subscriptions
    ):

        with st.form(
            "add_subscription",
            clear_on_submit=True
        ):

            a, b, c = st.columns([2, 1, 1])

            name = a.text_input(
                "Subscription name",
                placeholder="e.g. Netflix"
            )

            cost = b.number_input(
                "Monthly cost ($)",
                min_value=0.0,
                max_value=100000.0,
                step=0.01,
                format="%.2f"
            )

            category = c.selectbox(
                "Category",
                CATEGORIES
            )

            submitted = st.form_submit_button(
                "Add subscription",
                type="primary"
            )

            if submitted:

                if name.strip() and cost > 0:

                    subscriptions.append(
                        create_subscription(
                            name.strip(),
                            cost,
                            category
                        )
                    )

                    st.rerun()

                else:

                    st.error(
                        "Enter a name and a positive cost."
                    )

    # MANAGE SUBSCRIPTIONS

    st.subheader("Manage subscriptions")
    st.caption(
        "Planning a cancellation updates your financial projections. "
        "Subscriptions must be canceled directly with the service provider."
    )
    if not subscriptions:

        st.info(
            "Your subscription list is empty. "
            "Add your first subscription above."
        )

    for sub in subscriptions:

        sid = sub["id"]

        with st.container(border=True):

            a, b, c, d = st.columns(
                [0.7, 3, 2, 2]
            )

            with a:

                icon = ICONS.get(
                    sub["category"],
                    "💳"
                )

                st.markdown(
                    f'<div class="sub-icon">{icon}</div>',
                    unsafe_allow_html=True
                )

            with b:

                st.text(sub["name"])

                st.caption(sub["category"])

                if sub["cancel"]:

                    st.caption("Cancellation planned")

            with c:

                st.markdown(
                    f"**{money(sub['cost'])} / mo**"
                )

                st.caption(
                    f"{money(sub['cost'] * 12)} annually"
                )

            with d:

                cancel = st.toggle(
                    "Plan to cancel",
                    value=sub["cancel"],
                    key=f"cancel_{sid}"
                )

                if cancel != sub["cancel"]:

                    sub["cancel"] = cancel

                    st.rerun()

            # EDIT SUBSCRIPTION

            with st.expander("Edit subscription"):

                with st.form(f"edit_{sid}"):

                    new_name = st.text_input(
                        "Name",
                        value=sub["name"]
                    )

                    new_cost = st.number_input(
                        "Monthly cost",
                        min_value=0.01,
                        max_value=100000.0,
                        value=sub["cost"],
                        step=0.01,
                        format="%.2f"
                    )

                    new_category = st.selectbox(
                        "Category",
                        CATEGORIES,
                        index=CATEGORIES.index(
                            sub["category"]
                        )
                    )

                    if st.form_submit_button(
                        "Save changes"
                    ):

                        if new_name.strip():

                            sub["name"] = new_name.strip()

                            sub["cost"] = new_cost

                            sub["category"] = new_category

                            st.rerun()

                        else:

                            st.error("Enter a name.")

                if st.button(
                    "Remove subscription",
                    key=f"delete_{sid}"
                ):

                    st.session_state.subs_v3 = [
                        s for s in subscriptions
                        if s["id"] != sid
                    ]

                    st.session_state.optimizer_preferences.pop(
                        sid,
                        None
                    )

                    st.rerun()

    # SAVINGS SUMMARY

    if monthly_savings > 0:

        hero_card(
            "Your savings opportunity",
            money(annual_savings),
            "Potential annual savings from your "
            "selected cancellations."
        )

    if subscriptions:

        if st.button(
            "Optimize your subscription savings →",
            type="primary"
        ):

            navigate("Savings Optimizer")


# ==================================================
# SMART SPENDING INSIGHTS
# ==================================================

if page == "Overview":

    st.write("")

    st.subheader("Projected Spending Insights")

    st.caption(
        "Personalized financial insights based on your "
        "remaining subscriptions after simulated cancellations."
    )

    if remaining_subscriptions and remaining_spending > 0:

        most_expensive = max(
            remaining_subscriptions,
            key=lambda s: s["cost"]
        )

        average_cost = (
            remaining_spending / len(remaining_subscriptions)
        )

        category_spending = {}

        for sub in remaining_subscriptions:

            category = sub["category"]

            category_spending[category] = (
                category_spending.get(category, 0)
                + sub["cost"]
            )

        top_category = max(
            category_spending,
            key=category_spending.get
        )

        top_category_cost = category_spending[
            top_category
        ]

        category_percentage = (
            top_category_cost / remaining_spending * 100
        )

        # INSIGHT CARDS

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.caption("HIGHEST RECURRING EXPENSE")

                st.subheader(
                    most_expensive["name"]
                )

                st.markdown(
                    f"**{money(most_expensive['cost'])} "
                    f"per month**"
                )

                st.write(
                    f"This subscription costs you "
                    f"{money(most_expensive['cost'] * 12)} "
                    f"annually."
                )

                st.caption(
                    f"Represents "
                    f"{most_expensive['cost'] / remaining_spending * 100:.1f}% "
                    f"of your projected subscription spending."
                )

        with right:

            with st.container(border=True):

                st.caption("SPENDING CONCENTRATION")

                st.subheader(top_category)

                st.markdown(
                    f"**{category_percentage:.1f}% "
                    f"of projected subscription spending**"
                )

                st.progress(
                    min(category_percentage / 100, 1.0)
                )

                st.write(
                    f"Your projected monthly spending "
                    f"in this category is "
                    f"{money(top_category_cost)}."
                )

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.caption("AVERAGE SUBSCRIPTION COST")

                st.subheader(
                    money(average_cost)
                )

                st.write(
                    f"Your remaining subscriptions "
                    f"average {money(average_cost)} per month."
                )

                above_average = sum(
                    1 for sub in remaining_subscriptions
                    if sub["cost"] > average_cost
                )

                st.caption(
                    f"{above_average} of your "
                    f"{len(remaining_subscriptions)} remaining "
                    f"subscriptions cost more than your average."
                )

        with right:

            with st.container(border=True):

                st.caption("PROJECTED LONG-TERM SPENDING")

                st.subheader(
                    money(remaining_spending * 12 * 5)
                )

                st.write(
                    "Projected subscription spending "
                    "over the next five years."
                )

                st.caption(
                    "Assumes selected cancellations occur "
                    "and remaining subscription prices "
                    "stay unchanged."
                )

        # ADDITIONAL SAVINGS OPPORTUNITY

        st.write("")

        review_candidates = [
            sub for sub in remaining_subscriptions
            if not st.session_state.optimizer_preferences.get(
                sub["id"], {}
            ).get("protected", False)
        ]

        if review_candidates:

            with st.container(border=True):

                st.subheader(
                    "Additional Savings Opportunity"
                )

                candidate = max(
                    review_candidates,
                    key=lambda s: s["cost"]
                )

                additional_savings = (
                    candidate["cost"] * 12
                )

                future_value = calculate_growth(
                    candidate["cost"],
                    8,
                    20
                )["Invested"].iloc[-1]

                st.write(
                    f"Review your **{candidate['name']}** "
                    f"subscription to determine whether "
                    f"it still provides sufficient value."
                )

                a, b, c = st.columns(3)

                a.metric(
                    "Additional monthly savings",
                    money(candidate["cost"])
                )

                b.metric(
                    "Additional annual savings",
                    money(additional_savings)
                )

                c.metric(
                    "Potential investment value",
                    money(future_value)
                )

                st.caption(
                    "These savings are in addition to your "
                    "already selected cancellations."
                )

                st.caption(
                    "Investment projection assumes an "
                    "8% annual return over 20 years. "
                    "Actual returns are not guaranteed."
                )

    elif subscriptions:

        st.success(
            "All subscriptions have been selected "
            "for simulated cancellation."
        )

        a, b, c = st.columns(3)

        a.metric(
            "Projected monthly spending",
            money(0)
        )

        b.metric(
            "Potential annual savings",
            money(annual_savings)
        )

        c.metric(
            "Spending reduction",
            "100%"
        )

        st.caption(
            "These results are hypothetical. "
            "No actual subscriptions have been canceled."
        )

    else:

        st.info(
            "Add subscriptions to unlock personalized "
            "spending insights."
        )


# ==================================================
# SUBSENSE SAVINGS OPTIMIZER
# ==================================================

if page == "Savings Optimizer":

    st.title("Savings Optimizer")

    st.caption(
        "Build a personalized financial plan that balances "
        "your lifestyle today with your financial goals tomorrow."
    )

    # ==============================================
    # 01 — FINANCIAL GOAL
    # ==============================================

    st.subheader("01 — Define your financial goal")

    saved_settings = st.session_state.financial_goal_settings

    with st.container(border=True):

        a, b, c = st.columns(3)

        optimizer_goal = a.number_input(
            "Financial goal ($)",
            min_value=100.0,
            max_value=10000000.0,
            value=float(saved_settings["goal"]),
            step=1000.0,
            key="optimizer_goal"
        )

        optimizer_years = b.slider(
            "Target time horizon",
            min_value=1,
            max_value=40,
            value=int(saved_settings["years"]),
            format="%d years",
            key="optimizer_years"
        )

        optimizer_return = c.slider(
            "Assumed annual return",
            min_value=-10.0,
            max_value=20.0,
            value=float(saved_settings["return"]),
            step=0.5,
            format="%.1f%%",
            key="optimizer_return"
        )

        with st.expander(
            "Additional monthly investment (optional)",
            expanded=saved_settings["additional"] > 0
        ):

            st.caption(
                "Include money you already plan to invest "
                "each month, separate from subscription savings."
            )

            additional_monthly = st.number_input(
                "Personal monthly contribution ($)",
                min_value=0.0,
                max_value=100000.0,
                value=float(saved_settings["additional"]),
                step=10.0,
                format="%.2f",
                key="optimizer_additional"
            )

        st.caption(
            "Investment returns are illustrative assumptions, "
            "not forecasts."
        )

    st.session_state.financial_goal_settings = {
        "goal": optimizer_goal,
        "years": optimizer_years,
        "return": optimizer_return,
        "additional": additional_monthly
    }

    growth_factor = calculate_growth(
        1.0,
        optimizer_return,
        optimizer_years
    )["Invested"].iloc[-1]

    required_total_cents = math.ceil(
        optimizer_goal / growth_factor * 100
    )

    additional_cents = round(
        additional_monthly * 100
    )

    required_subscription_cents = max(
        0,
        required_total_cents - additional_cents
    )

    required_monthly = required_total_cents / 100

    required_subscription_savings = (
        required_subscription_cents / 100
    )

    hero_card(
        "Required monthly investment",
        money(required_monthly),
        f"To potentially reach {money(optimizer_goal)} "
        f"in {optimizer_years} years at an assumed "
        f"{optimizer_return:.1f}% annual return."
    )

    if additional_monthly > 0:

        st.caption(
            f"Your personal contribution covers "
            f"{money(additional_monthly)} per month. "
            f"Remaining subscription savings needed: "
            f"{money(required_subscription_savings)} per month."
        )

    # ==============================================
    # 02 — PERSONAL FINANCIAL PRIORITIES
    # ==============================================

    if subscriptions:

        st.subheader(
            "02 — Define your financial priorities"
        )

        st.caption(
            "Tell SubSense which spending categories "
            "matter most to your lifestyle."
        )

        if "optimizer_profile_selector" not in st.session_state:

            st.session_state.optimizer_profile_selector = (
                st.session_state.optimizer_priority_profile
            )

        for category in CATEGORIES:

            weight_key = f"priority_weight_{category}"

            if weight_key not in st.session_state:

                st.session_state[weight_key] = (
                    st.session_state.optimizer_category_weights[
                        category
                    ]
                )

        with st.container(border=True):

            st.selectbox(
                "Personal priority profile",
                list(PRIORITY_PROFILES.keys()),
                key="optimizer_profile_selector",
                on_change=update_priority_profile
            )

            st.caption(
                "1 = Low importance  ·  "
                "3 = Moderate importance  ·  "
                "5 = High importance"
            )

            left, right = st.columns(2)

            category_weights = {}

            for i, category in enumerate(CATEGORIES):

                column = left if i % 2 == 0 else right

                with column:

                    category_weights[category] = st.slider(
                        category,
                        min_value=1,
                        max_value=5,
                        key=f"priority_weight_{category}",
                        on_change=update_custom_priorities
                    )

            st.session_state.optimizer_category_weights = (
                category_weights.copy()
            )

        st.caption(
            "Higher-priority categories receive greater "
            "weight in your personalized savings plan."
        )

    else:

        category_weights = (
            st.session_state.optimizer_category_weights.copy()
        )

    # ==============================================
    # 03 — SUBSCRIPTION PREFERENCES
    # ==============================================

    optimizer_candidates = []

    if subscriptions:

        st.subheader("03 — Tell us what matters to you")

        st.caption(
            "Set your usage frequency and protect subscriptions "
            "you want to retain. Protected subscriptions are "
            "excluded from recommended cancellation plans."
        )

        with st.container(key="optimizer_preferences_table"):

            a, b, c, d, e = st.columns(
                [2.5, 1.6, 1.3, 2, 0.8]
            )

            for column, label in zip(
                [a, b, c, d, e],
                [
                    "Subscription",
                    "Category",
                    "Monthly cost",
                    "Usage frequency",
                    "Protect"
                ]
            ):
                column.markdown(
                    f'<div class="preference-header">{label}</div>',
                    unsafe_allow_html=True
                )

            st.markdown(
                '<div class="preference-divider"></div>',
                unsafe_allow_html=True
            )

            for sub in subscriptions:

                sid = sub["id"]

                preferences = (
                    st.session_state.optimizer_preferences.get(
                        sid,
                        {
                            "usage": "Occasionally",
                            "protected": False
                        }
                    )
                )

                icon = ICONS.get(sub["category"], "💳")

                a, b, c, d, e = st.columns(
                    [2.5, 1.6, 1.3, 2, 0.8],
                    vertical_alignment="center"
                )

                with a:

                    st.markdown(
                        '<div class="preference-identity">'
                        f'<div class="preference-icon">{icon}</div>'
                        f'<div class="preference-name">'
                        f'{html.escape(sub["name"])}'
                        '</div></div>',
                        unsafe_allow_html=True
                    )

                with b:

                    st.markdown(
                        f'<span class="preference-category">'
                        f'<span class="preference-category" data-category="{html.escape(sub["category"])}">{html.escape(sub["category"])}</span>'
                        '</span>',
                        unsafe_allow_html=True
                    )

                with c:

                    st.markdown(
                        f'<div class="preference-cost">'
                        f'{money(sub["cost"])}'
                        '</div>',
                        unsafe_allow_html=True
                    )

                with d:

                    usage = st.selectbox(
                        f'Usage frequency for {sub["name"]}',
                        USAGE_OPTIONS,
                        index=USAGE_OPTIONS.index(
                            preferences["usage"]
                        ),
                        key=f"optimizer_usage_{sid}",
                        label_visibility="collapsed"
                    )

                with e:

                    protected = st.toggle(
                        f'Protect {sub["name"]}',
                        value=preferences["protected"],
                        key=f"optimizer_protect_{sid}",
                        label_visibility="collapsed"
                    )

                st.session_state.optimizer_preferences[sid] = {
                    "usage": usage,
                    "protected": protected
                }

                optimizer_candidates.append({

                    "id": sid,

                    "name": sub["name"],

                    "cost": sub["cost"],

                    "cents": round(sub["cost"] * 100),

                    "category": sub["category"],

                    "usage": usage,

                    "utility": (
                        USAGE_WEIGHTS[usage]
                        * category_weights.get(
                            sub["category"], 3
                        )
                    ),

                    "protected": protected

                })

    else:

        st.info(
            "You have no subscriptions to optimize. "
            "You can still explore investment projections "
            "using your personal monthly contribution."
        )

        if st.button(
            "Add subscriptions →",
            key="optimizer_add_subscriptions"
        ):

            navigate("Subscriptions")

    # ==============================================
    # OPTIMIZATION CALCULATIONS
    # ==============================================

    (
        best_plan,
        goal_feasible,
        exact_optimization,
        maximum_cents
    ) = optimize_subscriptions(
        optimizer_candidates,
        required_subscription_cents
    )

    recommended_ids = {
        sub["id"]
        for sub in best_plan
    }

    recommended_monthly = sum(
        sub["cents"]
        for sub in best_plan
    ) / 100

    recommended_annual = (
        recommended_monthly * 12
    )

    total_investment = (
        recommended_monthly
        + additional_cents / 100
    )

    optimized_growth = calculate_growth(
        total_investment,
        optimizer_return,
        optimizer_years
    )

    projected_future = (
        optimized_growth["Invested"].iloc[-1]
    )

    total_contributions = (
        total_investment
        * optimizer_years
        * 12
    )

    investment_gains = (
        projected_future
        - total_contributions
    )

    goal_percentage = (
        projected_future / optimizer_goal * 100
    )

    retained_count = (
        len(subscriptions) - len(best_plan)
    )

    # ==============================================
    # LIFESTYLE PRESERVATION SCORE
    # ==============================================

    total_lifestyle_value = sum(
        sub["utility"]
        for sub in optimizer_candidates
    )

    retained_lifestyle_value = sum(
        sub["utility"]
        for sub in optimizer_candidates
        if sub["id"] not in recommended_ids
    )

    lifestyle_preservation = (
        retained_lifestyle_value
        / total_lifestyle_value * 100
        if total_lifestyle_value > 0
        else None
    )

    spending_reduction = (
        recommended_monthly / total_monthly * 100
        if total_monthly > 0
        else 0
    )

    monthly_shortfall = max(
        0,
        required_monthly - total_investment
    )

    protected_subscriptions = [
        sub for sub in optimizer_candidates
        if sub["protected"]
    ]

    eligible = [
        sub for sub in optimizer_candidates
        if not sub["protected"]
    ]

    maximum_monthly = maximum_cents / 100

    # ==============================================
    # 04 — PERSONALIZED SAVINGS PLAN
    # ==============================================

    st.write("")

    st.subheader(
        "04 — Your personalized savings plan"
    )

    if required_subscription_cents == 0:

        st.success(
            "Your personal monthly contribution is "
            "sufficient to meet your projected financial "
            "goal. No subscription cancellations are needed."
        )

    elif goal_feasible:

        st.success(
            "A personalized cancellation plan that meets "
            "your projected financial goal has been identified."
        )

    else:

        st.warning(
            "Your current contributions and eligible "
            "subscription savings are insufficient to "
            "fully reach your projected goal."
        )

    hero_card(
        "Projected future wealth",
        money(projected_future),
        f"Investing {money(total_investment)} per month "
        f"over {optimizer_years} years at an assumed "
        f"{optimizer_return:.1f}% annual return."
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "Monthly subscription savings",
        money(recommended_monthly)
    )

    b.metric(
        "Total monthly investment",
        money(total_investment)
    )

    c.metric(
        "Annual subscription savings",
        money(recommended_annual)
    )

    d.metric(
        "Subscriptions retained",
        f"{retained_count}/{len(subscriptions)}"
        if subscriptions else "N/A"
    )

    # FINANCIAL GOAL PROGRESS

    with st.container(border=True):

        left, right = st.columns([3, 1])

        with left:

            st.markdown(
                "**Projected financial goal attainment**"
            )

            st.progress(
                min(
                    max(goal_percentage / 100, 0),
                    1.0
                )
            )

            st.caption(
                f"{money(projected_future)} projected "
                f"toward your {money(optimizer_goal)} goal."
            )

        with right:

            st.subheader(
                f"{goal_percentage:.1f}%"
            )

        if goal_feasible:

            surplus = max(
                0,
                projected_future - optimizer_goal
            )

            st.caption(
                f"Projected amount above your target: "
                f"{money(surplus)}."
            )

        else:

            st.write(
                f"Additional monthly investment needed: "
                f"**{money(monthly_shortfall)}**"
            )

            st.caption(
                "Consider adjusting your financial goal, "
                "extending your investment horizon or "
                "increasing your personal contribution."
            )

    # ==============================================
    # FINANCIAL AND LIFESTYLE BALANCE
    # ==============================================

    if subscriptions:

        st.write("")

        with st.container(border=True):

            st.subheader(
                "Financial & Lifestyle Balance"
            )

            st.caption(
                "Understand how your recommended savings "
                "plan balances financial progress with "
                "your personal subscription preferences."
            )

            left, right = st.columns(2)

            with left:

                st.caption(
                    "SUBSCRIPTION SPENDING REDUCTION"
                )

                st.subheader(
                    f"{spending_reduction:.1f}%"
                )

                st.progress(
                    min(
                        max(spending_reduction / 100, 0),
                        1.0
                    )
                )

                st.write(
                    f"Reduce recurring expenses by "
                    f"**{money(recommended_monthly)} per month.**"
                )

                st.caption(
                    "Percentage of current subscription "
                    "spending eliminated by the recommended plan."
                )

            with right:

                st.caption(
                    "LIFESTYLE VALUE PRESERVED"
                )

                if lifestyle_preservation is not None:

                    st.subheader(
                        f"{lifestyle_preservation:.1f}%"
                    )

                    st.progress(
                        min(
                            max(lifestyle_preservation / 100, 0),
                            1.0
                        )
                    )

                    st.write(
                        f"Retain **{retained_lifestyle_value:,} "
                        f"of {total_lifestyle_value:,}** "
                        "weighted utility points."
                    )

                    st.caption(
                        "Percentage of your estimated personal "
                        "subscription value preserved."
                    )

                else:

                    st.subheader("N/A")

                    st.caption(
                        "No positive lifestyle utility has "
                        "been assigned to your subscriptions."
                    )

            with st.expander(
                "How is lifestyle preservation calculated?"
            ):

                st.write(
                    "SubSense assigns each subscription "
                    "a weighted utility score based on "
                    "your usage frequency and the importance "
                    "of its spending category."
                )

                st.latex(
                    r"U_i = F_i \times C_i"
                )

                st.markdown(
                    "**Where:**"
                )

                st.markdown(
                    "- U = Weighted subscription utility\n"
                    "- F = Usage frequency score (0–10)\n"
                    "- C = Category importance (1–5)"
                )

                st.write(
                    "The Lifestyle Preservation Score "
                    "compares the total utility of retained "
                    "subscriptions with the total utility "
                    "of all subscriptions."
                )

                st.latex(
                    r"LPS = \frac{\sum U_{\mathrm{retained}}}"
                    r"{\sum U_{\mathrm{all}}} \times 100"
                )

                st.latex(
                    r"\mathrm{Spending\ Reduction} = "
                    r"\frac{\mathrm{Recommended\ Savings}}"
                    r"{\mathrm{Current\ Spending}} \times 100"
                )

                st.caption(
                    "Lifestyle utility is based on subjective "
                    "user preferences. The scoring weights "
                    "are modeling assumptions, not empirically "
                    "validated measures of quality of life."
                )

    # ==============================================
    # SUBSCRIPTION RECOMMENDATIONS
    # ==============================================

    if subscriptions:

        st.write("")

        st.markdown(
            "### Recommended subscription decisions"
        )

        table_rows = []

        for sub in optimizer_candidates:

            if sub["protected"]:
                status = "Protected"
                badge_class = "rec-protected"

            elif sub["id"] in recommended_ids:
                status = "Plan to cancel"
                badge_class = "rec-cancel"

            else:
                status = "Keep"
                badge_class = "rec-keep"

            table_rows.append(
                "<tr>"
                f'<td class="rec-name">{html.escape(sub["name"])}</td>'
                f'<td><span class="rec-muted">{html.escape(sub["category"])}</span></td>'
                f'<td class="rec-cost">{money(sub["cost"])}</td>'
                f'<td><span class="rec-muted">{html.escape(sub["usage"])}</span></td>'
                f'<td><span class="rec-badge {badge_class}">{status}</span></td>'
                "</tr>"
            )

        table_html = (
            '<div class="recommendation-table-wrapper">'
            '<table class="recommendation-table">'
            "<thead><tr>"
            "<th>Subscription</th>"
            "<th>Category</th>"
            "<th>Monthly cost</th>"
            "<th>Usage</th>"
            "<th>Recommendation</th>"
            "</tr></thead>"
            "<tbody>"
            + "".join(table_rows) +
            "</tbody></table></div>"
        )

        st.markdown(table_html, unsafe_allow_html=True)

        st.caption(
            "Applying this plan replaces your existing "
            "simulated cancellation selections. "
            "No actual subscriptions will be canceled."
        )

        if st.button(
            "Apply Recommended Plan",
            type="primary",
            width="stretch",
            key="apply_optimizer_plan"
        ):

            for sub in st.session_state.subs_v3:

                sub["cancel"] = (
                    sub["id"] in recommended_ids
                )

                toggle_key = f"cancel_{sub['id']}"

                if toggle_key in st.session_state:

                    st.session_state[toggle_key] = (
                        sub["cancel"]
                    )

            navigate("Overview")

    # ==============================================
    # 05 — INVESTMENT OUTLOOK
    # ==============================================

    st.write("")

    st.subheader(
        "05 — Your investment outlook"
    )

    st.caption(
        "See how your personalized savings plan "
        "could translate into long-term wealth."
    )

    a, b, c = st.columns(3)

    a.metric(
        "Total contributions",
        money(total_contributions)
    )

    b.metric(
        "Projected investment gain / loss",
        money(investment_gains)
    )

    c.metric(
        "Investment horizon",
        f"{optimizer_years} years"
    )

    with st.container(border=True):

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=optimized_growth["Year"],
                y=optimized_growth["Invested"],
                name="Invested savings",
                mode="lines",

                line=dict(
                    color="#34D399",
                    width=3.5
                ),

                fill="tozeroy",

                fillcolor="rgba(16,185,129,0.10)",

                hovertemplate=(
                    "$%{y:,.2f}<extra></extra>"
                )
            )
        )

        fig.add_trace(
            go.Scatter(
                x=optimized_growth["Year"],
                y=optimized_growth["Cash"],
                name="Cash savings",
                mode="lines",

                line=dict(
                    color="#94A3B8",
                    width=2,
                    dash="dash"
                ),

                hovertemplate=(
                    "$%{y:,.2f}<extra></extra>"
                )
            )
        )

        fig.add_trace(
            go.Scatter(
                x=[0, optimizer_years],
                y=[optimizer_goal, optimizer_goal],
                name="Financial goal",
                mode="lines",

                line=dict(
                    color="#F59E0B",
                    width=2,
                    dash="dot"
                ),

                hovertemplate=(
                    "$%{y:,.2f}<extra></extra>"
                )
            )
        )

        chart_layout(fig, 430)

        fig.update_layout(
            hovermode="x unified",

            xaxis=dict(
                title="Investment horizon (years)",
                gridcolor=BORDER
            ),

            yaxis=dict(
                tickprefix="$",
                gridcolor=BORDER,
                rangemode="tozero"
            )
        )

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None,
            config={
                "displayModeBar": False
            }
        )

    # ==============================================
    # ALGORITHM TRANSPARENCY
    # ==============================================

    with st.expander(
        "How does the SubSense Optimizer work?"
    ):

        st.write(
            "SubSense calculates the monthly investment "
            "required to reach your financial goal and "
            "subtracts any personal monthly contribution."
        )

        st.write(
            "It then evaluates subscription cancellation "
            "combinations to identify a plan that minimizes "
            "the impact on your lifestyle."
        )

        st.markdown(
            "1. Meet the remaining monthly savings target "
            "when feasible.\n"
            "2. Minimize weighted lifestyle disruption.\n"
            "3. Minimize unnecessary cancellations.\n"
            "4. Minimize excess savings among otherwise "
            "equivalent plans."
        )

        st.markdown(
            "**Weighted utility = Usage score × "
            "Category importance**"
        )

        utility_df = pd.DataFrame({

            "Usage frequency": USAGE_OPTIONS,

            "Base utility score": [
                USAGE_WEIGHTS[usage]
                for usage in USAGE_OPTIONS
            ]

        })

        st.dataframe(
            utility_df,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "Higher utility scores represent subscriptions "
            "that are more valuable according to your "
            "stated preferences. These scores are subjective "
            "estimates rather than objective measures of value."
        )

        st.write(
            "Protected subscriptions are never included "
            "in recommended cancellation plans."
        )

        a, b, c = st.columns(3)

        a.metric(
            "Eligible subscriptions",
            len(eligible)
        )

        b.metric(
            "Protected subscriptions",
            len(protected_subscriptions)
        )

        c.metric(
            "Maximum monthly savings",
            money(maximum_monthly)
        )

        if required_subscription_cents == 0:

            st.caption(
                "No subscription optimization is necessary "
                "because your personal contribution already "
                "covers the required monthly investment."
            )

        elif not goal_feasible:

            st.caption(
                "The target is currently infeasible. "
                "The displayed plan represents maximum "
                "eligible subscription savings."
            )

        elif exact_optimization:

            st.caption(
                "Algorithm: exhaustive combinatorial "
                "optimization."
            )

            st.caption(
                f"Possible combinations evaluated: "
                f"{2 ** len(eligible):,}"
            )

        else:

            st.caption(
                "Algorithm: utility-to-cost heuristic. "
                "Used for larger subscription portfolios "
                "to maintain application performance. "
                "Results may not be globally optimal."
            )

    st.caption(
        "SubSense provides hypothetical financial "
        "illustrations, not investment advice. "
        "Projections assume constant returns and "
        "end-of-month contributions. Recommendations "
        "depend on user-provided preferences and "
        "assumed investment returns. Taxes, fees and "
        "inflation are excluded. Actual returns vary "
        "and investment losses are possible."
    )


# ==================================================
# FOOTER
# ==================================================

st.write("")

st.divider()

st.caption(
    "SubSense © 2026  •  "
    "Spend intentionally. Invest thoughtfully."
)
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap');

/* GENERAL TYPOGRAPHY */

html, body, .stApp {
    font-family: 'Inter', sans-serif;
}

/* PAGE TITLES */

h1 {
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 42px !important;
    font-weight: 700 !important;
    letter-spacing: -1.8px !important;
}

/* SECTION HEADINGS */

h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 600 !important;
    letter-spacing: -0.8px !important;
}

/* FINANCIAL METRIC VALUES */

[data-testid="stMetricValue"] {
    font-family: 'IBM Plex Mono', monospace !important;
    font-weight: 600 !important;
    font-size: 30px !important;
    letter-spacing: -1.5px !important;
}

/* HERO CARD FINANCIAL VALUES */

.hero-value {
    font-family: 'IBM Plex Mono', monospace !important;
    font-weight: 600 !important;
    letter-spacing: -2px !important;
}

/* CHART TYPOGRAPHY */

.js-plotly-plot .annotation-text,
.js-plotly-plot .bartext,
.js-plotly-plot .slicetext,
.js-plotly-plot .ytick text {
    font-family: 'IBM Plex Mono', monospace !important;
    font-weight: 500 !important;
}

.js-plotly-plot .legendtext,
.js-plotly-plot .xtick text {
    font-family: 'Inter', sans-serif !important;
}

/* METRIC LABELS */

[data-testid="stMetricLabel"] {
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
}

/* SIDEBAR BUTTONS */

[data-testid="stSidebar"] button p {
    font-family: 'Inter', sans-serif !important;
}

</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>

.recommendation-table-wrapper {
    overflow-x: auto;
    border: 1px solid #263140;
    border-radius: 14px;
    background: #151C25;
}

.recommendation-table {
    width: 100%;
    border-collapse: collapse;
    font-family: 'Inter', sans-serif;
    font-size: 14px;
    white-space: nowrap;
}

.recommendation-table th {
    background: #1B2430;
    color: #94A3B8;
    text-align: left;
    padding: 16px 18px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}

.recommendation-table td {
    padding: 15px 18px;
    border-bottom: 1px solid #263140;
    color: #F1F5F9;
}

.recommendation-table tr:last-child td {
    border-bottom: none;
}

.recommendation-table tbody tr:hover {
    background: #1B2430;
}

.rec-name {
    font-weight: 600;
}

.rec-cost {
    font-family: 'IBM Plex Mono', monospace;
    font-weight: 500;
}

.rec-muted {
    color: #94A3B8;
}

.rec-badge {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
}

.rec-keep {
    color: #34D399;
    background: rgba(16, 185, 129, 0.12);
}

.rec-cancel {
    color: #FBBF24;
    background: rgba(245, 158, 11, 0.12);
}

.rec-protected {
    color: #60A5FA;
    background: rgba(96, 165, 250, 0.12);
}

</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>

.st-key-optimizer_preferences_table {
    background: #151C25;
    border: 1px solid #263140;
    border-radius: 14px;
    padding: 16px 20px;
}

.preference-header {
    color: #94A3B8;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}

.preference-name {
    color: #F1F5F9;
    font-size: 14px;
    font-weight: 600;
}

.preference-cost {
    font-family: 'IBM Plex Mono', monospace;
    color: #F1F5F9;
    font-size: 14px;
}

.preference-category {
    display: inline-flex;
    align-items: center;
    padding: 5px 11px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.2px;
    background: rgba(148, 163, 184, 0.08);
    color: #94A3B8;
    border: 1px solid rgba(148, 163, 184, 0.15);
}

.preference-category[data-category="Entertainment"] {
    color: #93C5FD;
    background: rgba(96, 165, 250, 0.08);
    border-color: rgba(96, 165, 250, 0.20);
}

.preference-category[data-category="Music"] {
    color: #FCD34D;
    background: rgba(245, 158, 11, 0.08);
    border-color: rgba(245, 158, 11, 0.20);
}

.preference-category[data-category="Productivity"] {
    color: #F9A8D4;
    background: rgba(244, 114, 182, 0.08);
    border-color: rgba(244, 114, 182, 0.20);
}

.preference-category[data-category="Shopping"] {
    color: #CBD5E1;
    background: rgba(148, 163, 184, 0.08);
    border-color: rgba(148, 163, 184, 0.20);
}

.preference-category[data-category="Fitness"] {
    color: #C4B5FD;
    background: rgba(167, 139, 250, 0.08);
    border-color: rgba(167, 139, 250, 0.20);
}

.preference-category[data-category="Education"] {
    color: #6EE7B7;
    background: rgba(16, 185, 129, 0.08);
    border-color: rgba(16, 185, 129, 0.20);
}

.preference-category[data-category="Other"] {
    color: #A5B4FC;
    background: rgba(129, 140, 248, 0.08);
    border-color: rgba(129, 140, 248, 0.20);
}

.st-key-optimizer_preferences_table [data-testid="stVerticalBlock"] {
    gap: 0.6rem;
}

.preference-divider {
    border-bottom: 1px solid rgba(148, 163, 184, 0.08);
    margin: 2px 0;
}

</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>

/* PREFERENCES TABLE */

.st-key-optimizer_preferences_table {
    background: #151C25;
    border: 1px solid #263140;
    border-radius: 14px;
    padding: 12px 16px;
}

/* TABLE HEADERS */

.preference-header {
    color: #94A3B8;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
}

/* SUBSCRIPTION IDENTITY */

.preference-identity {
    display: flex;
    align-items: center;
    gap: 12px;
}

.preference-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 36px;
    height: 36px;
    background: #263140;
    border-radius: 10px;
    font-size: 18px;
    flex-shrink: 0;
}

.preference-name {
    color: #F1F5F9;
    font-size: 14px;
    font-weight: 600;
}

/* FINANCIAL VALUES */

.preference-cost {
    font-family: 'IBM Plex Mono', monospace;
    color: #F1F5F9;
    font-size: 14px;
    font-weight: 500;
}

/* INDIVIDUAL ROWS */

.st-key-optimizer_preferences_table
[data-testid="stHorizontalBlock"]:has(.preference-identity) {
    padding: 8px 10px;
    border-radius: 8px;
    transition: background 0.15s ease;
}

.st-key-optimizer_preferences_table
[data-testid="stHorizontalBlock"]:has(.preference-identity):nth-child(even) {
    background: #19222D;
}

.st-key-optimizer_preferences_table
[data-testid="stHorizontalBlock"]:has(.preference-identity):hover {
    background: #223040;
}

/* DROPDOWN STYLING */

.st-key-optimizer_preferences_table
[data-baseweb="select"] > div {
    background: #1B2531;
    border-radius: 8px;
}

/* REDUCE VERTICAL SPACING */

.st-key-optimizer_preferences_table
[data-testid="stVerticalBlock"] {
    gap: 0.35rem;
}

.preference-divider {
    border-bottom: 1px solid #263140;
    margin: 0;
}

</style>
""", unsafe_allow_html=True)
st.markdown("""
<style>

.preference-category:has(.preference-category) {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
    box-shadow: none !important;
}

</style>
""", unsafe_allow_html=True)