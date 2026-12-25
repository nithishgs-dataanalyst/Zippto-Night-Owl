from pathlib import Path
from datetime import date, timedelta
import json

import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# ZIPPTO NIGHT OWL — EXECUTIVE ANALYTICS DASHBOARD
# Red • Violet • Blue visual theme
# ============================================================

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "database" / "zippto.duckdb"
RAW_PATH = ROOT / "data" / "raw"
COST_PATH = RAW_PATH / "cost_sheet.json"

LAUNCH = date(2026, 9, 28)
DATA_END = date(2026, 11, 22)

# Palette
RED = "#FF416C"
VIOLET = "#A855F7"
BLUE = "#3B82F6"
CYAN = "#22D3EE"
ORANGE = "#F97316"
GOLD = "#FACC15"

st.set_page_config(
    page_title="Zippto | Night Owl Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #090817;
    --panel: #17132d;
    --border: #49316e;
    --text: #f5f3ff;
    --muted: #b4a8d2;
    --red: #ff416c;
    --violet: #a855f7;
    --blue: #3b82f6;
    --cyan: #22d3ee;
}

.stApp {
    background:
        radial-gradient(ellipse at 5% 5%, #51113f 0%, transparent 35%),
        radial-gradient(ellipse at 95% 10%, #202b70 0%, transparent 38%),
        radial-gradient(ellipse at 50% 100%, #35104f 0%, transparent 42%),
        #090817;
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"] { background: transparent; }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #170d29, #10152e);
    border-right: 1px solid #49316e;
}

[data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text) !important;
}

h1 { font-weight: 700 !important; letter-spacing: -1.4px; }
h2 { font-weight: 600 !important; letter-spacing: -.5px; }
p, label, span { font-family: 'DM Sans', sans-serif; }

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #35143e, #24205a, #142c58);
    border: 1px solid #8050b9;
    padding: 22px;
    border-radius: 16px;
    min-height: 125px;
    box-shadow: 0 5px 22px rgba(119, 54, 190, 0.17);
}

[data-testid="stMetricLabel"] {
    color: #c8bce5 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-size: 27px !important;
    font-weight: 700 !important;
}

[data-testid="stMetricDelta"] { font-size: 12px !important; }

.stTabs [data-baseweb="tab-list"] { gap: 10px; }

.stTabs [data-baseweb="tab"] {
    background: #1b1533;
    border-radius: 8px;
    padding: 10px 18px;
}

.stTabs [aria-selected="true"] {
    background: #512477 !important;
    color: #ffffff !important;
}

.stButton > button, .stDownloadButton > button {
    border: 1px solid #8050b9;
    border-radius: 9px;
    background: linear-gradient(110deg, #40164e, #242c67);
    color: #ffffff;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #ff416c;
    color: #ff8bab;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #49316e;
    border-radius: 10px;
}

hr { border-color: #49316e; }

.eyebrow {
    color: #ff6b9a;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero {
    background: linear-gradient(110deg, #741b50, #522078 55%, #203b83);
    border: 1px solid #a35bcb;
    padding: 28px;
    border-radius: 18px;
    margin-bottom: 22px;
    box-shadow: 0 8px 30px rgba(112, 42, 180, 0.22);
}

.hero-sub { color: #e4d9f5; font-size: 14px; margin-top: 6px; }

.insight {
    background: linear-gradient(100deg, #241638, #18244a);
    border-left: 3px solid #a855f7;
    border-radius: 8px;
    padding: 15px 18px;
    color: #eee6ff;
    margin: 10px 0;
}

.warning {
    background: linear-gradient(100deg, #39172d, #302044);
    border-left: 3px solid #ff416c;
    border-radius: 8px;
    padding: 15px 18px;
    color: #ffe0eb;
    margin: 10px 0;
}

div[data-testid="stExpander"] {
    border: 1px solid #49316e;
    border-radius: 12px;
    background: rgba(25, 17, 48, 0.65);
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# DATABASE AND HELPERS
# ============================================================

@st.cache_resource
def connection():
    return duckdb.connect(str(DB_PATH), read_only=True)


@st.cache_data
def load_costs():
    with open(COST_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


con = connection()
costs = load_costs()

GM = float(costs["gross_margin_on_goods"])
PACKAGING = float(costs["packaging_cost_per_order"])
STORE_NIGHT_COST = float(
    costs["night_store_cost_per_store_per_night_inr"]
)


def sql_df(query):
    return con.execute(query).df()


def sql_value(query):
    return con.execute(query).fetchone()[0]


def inr(value):
    if pd.isna(value):
        return "—"
    return f"₹{value:,.2f}"


def number(value):
    if pd.isna(value):
        return "—"
    return f"{value:,.0f}"


def metric_row(items):
    columns = st.columns(len(items))
    for column, (label, value, help_text) in zip(columns, items):
        with column:
            st.metric(label, value, help=help_text)


def section_title(title, subtitle=None):
    st.markdown(f"## {title}")
    if subtitle:
        st.caption(subtitle)


def insight(message):
    st.markdown(
        f'<div class="insight">{message}</div>',
        unsafe_allow_html=True,
    )


def warning(message):
    st.markdown(
        f'<div class="warning">{message}</div>',
        unsafe_allow_html=True,
    )


def style_chart(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        colorway=[RED, VIOLET, BLUE, CYAN, ORANGE, GOLD],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#EDE7FF", size=12),
        title_font=dict(
            family="Space Grotesk", size=18, color="#FFFFFF"
        ),
        height=height,
        margin=dict(l=15, r=15, t=55, b=35),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            orientation="h",
            y=-0.2,
        ),
        xaxis=dict(
            showgrid=False,
            linecolor="#49316e",
            tickfont=dict(color="#D5C8EF"),
        ),
        yaxis=dict(
            gridcolor="#35264e",
            zerolinecolor="#8050a8",
            tickfont=dict(color="#D5C8EF"),
        ),
    )
    return fig


def show_chart(fig, height=350):
    fig = style_chart(fig, height)
    st.plotly_chart(fig, width="stretch")


def export_button(df, filename, label="Download CSV"):
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
    )


def order_filter(start, end, selected_city, alias="d"):
    condition = (
        f"{alias}.created_at_ist >= TIMESTAMP '{start} 00:00:00' "
        f"AND {alias}.created_at_ist < "
        f"TIMESTAMP '{end + timedelta(days=1)} 00:00:00'"
    )
    if selected_city != "All cities":
        condition += f" AND {alias}.city = '{selected_city}'"
    return condition


# ============================================================
# SIDEBAR AND FILTERS
# ============================================================

with st.sidebar:
    st.markdown(
        "<div class='eyebrow'>ZIP P T O • INTELLIGENCE</div>",
        unsafe_allow_html=True,
    )
    st.markdown("# 🌙 Night Owl")
    st.caption("Executive analytics platform")
    st.divider()

    page = st.radio(
        "WORKSPACE",
        [
            "Executive Overview",
            "Night vs Day",
            "Profitability",
            "Customer & Experiment",
            "Data Quality",
            "Methodology",
        ],
    )

    st.divider()
    st.markdown("### Analysis filters")

    city_options = ["All cities"] + sql_df(
        "SELECT DISTINCT city FROM delivered_orders ORDER BY city"
    )["city"].tolist()

    city = st.selectbox("City", city_options)

    date_range = st.date_input(
        "Reporting period",
        value=(LAUNCH, DATA_END),
        min_value=LAUNCH,
        max_value=DATA_END,
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = date_range
    else:
        start = date_range
        end = date_range

    if start > end:
        st.error("Start date must be before end date.")
        st.stop()

    st.divider()
    st.caption("DATA SOURCE")
    st.markdown("**DuckDB** · Competition dataset")
    st.caption("Night: 00:00–04:00 IST")
    st.caption("Launch: 28 September 2026")

WHERE = order_filter(start, end, city)
DAYS = (end - start).days + 1

if city == "All cities":
    enabled_stores = sql_value(
        "SELECT COUNT(*) FROM stores WHERE night_enabled = TRUE"
    )
else:
    enabled_stores = sql_value(f"""
        SELECT COUNT(*) FROM stores
        WHERE night_enabled = TRUE AND city = '{city}'
    """)

# Fixed costs cover every calendar night in the selected date range,
# including store-nights with zero orders.
fixed_night_cost = enabled_stores * DAYS * STORE_NIGHT_COST

# ============================================================
# GLOBAL HEADER
# ============================================================

st.markdown("""
<div class="hero">
    <div class="eyebrow">INDIA AI OPEN CHALLENGE · ROUND 2</div>
    <h1 style="margin:7px 0 0 0;">Night Owl Intelligence</h1>
    <div class="hero-sub">
        Are late-night orders making or losing money?
        &nbsp; | &nbsp; Executive business intelligence
    </div>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Selected period: {start.strftime('%d %b %Y')} — "
    f"{end.strftime('%d %b %Y')}  |  City: {city}  |  "
    f"Fixed night cost: {inr(fixed_night_cost)}"
)

# ============================================================
# SHARED ORDER DATA
# ============================================================

base = sql_df(f"""
SELECT
    d.order_id,
    d.customer_id,
    d.store_id,
    d.city,
    d.created_at_ist,
    d.gmv,
    d.discount,
    d.delivery_fee,
    d.promised_minutes,
    d.delivered_minutes,
    CASE
        WHEN EXTRACT(HOUR FROM d.created_at_ist) < 4
        THEN 'Night' ELSE 'Day'
    END AS period,
    c.rider_cost_per_order
FROM delivered_orders d
JOIN cost_rider_by_hour c
    ON EXTRACT(HOUR FROM d.created_at_ist) = c.hour
WHERE {WHERE}
""")

total_orders = len(base)
night = base[base["period"] == "Night"].copy()
day = base[base["period"] == "Day"].copy()

night_count = len(night)
day_count = len(day)

total_gmv = base["gmv"].sum() if total_orders else 0
night_gmv = night["gmv"].sum() if night_count else 0
day_gmv = day["gmv"].sum() if day_count else 0

night_share = night_count / total_orders * 100 if total_orders else 0
night_aov = night_gmv / night_count if night_count else 0
day_aov = day_gmv / day_count if day_count else 0

# ============================================================
# PAGE 1 — EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":
    section_title(
        "Executive overview",
        "A high-level view of demand, customer value and night operations.",
    )

    metric_row([
        ("Delivered orders", number(total_orders),
         "Delivered, non-test orders in selected period"),
        ("Delivered GMV", inr(total_gmv),
         "Gross merchandise value before refunds"),
        ("Night order share", f"{night_share:.2f}%",
         "Share of delivered orders between 00:00 and 04:00 IST"),
        ("Night orders", number(night_count),
         "Delivered orders in the night window"),
    ])

    st.divider()
    left, right = st.columns([1.25, 1])

    with left:
        section_title("Order mix", "Night versus daytime delivered orders")
        mix = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Orders": [night_count, day_count],
        })
        fig = px.pie(
            mix,
            names="Period",
            values="Orders",
            hole=0.68,
            color="Period",
            color_discrete_map={"Night": VIOLET, "Day": BLUE},
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        show_chart(fig, 340)

    with right:
        section_title("Average order value", "GMV per delivered order")
        aov = pd.DataFrame({
            "Period": ["Night", "Day"],
            "AOV": [night_aov, day_aov],
        })
        fig = px.bar(
            aov,
            x="Period",
            y="AOV",
            text="AOV",
            color="Period",
            color_discrete_map={"Night": RED, "Day": BLUE},
        )
        fig.update_traces(
            texttemplate="₹%{text:,.0f}",
            textposition="outside",
        )
        fig.update_layout(showlegend=False)
        show_chart(fig, 340)

    st.divider()
    section_title("City performance", "Net GMV after linked refunds")

    city_sql = f"""
    WITH d AS (
        SELECT d.order_id, d.city, d.gmv
        FROM delivered_orders d
        WHERE d.created_at_ist >= TIMESTAMP '{start} 00:00:00'
          AND d.created_at_ist < TIMESTAMP '{end + timedelta(days=1)} 00:00:00'
          {"AND d.city = '" + city + "'" if city != "All cities" else ""}
    ),
    r AS (
        SELECT original_order_id, SUM(gmv) AS refund_gmv
        FROM refunds
        GROUP BY original_order_id
    )
    SELECT
        d.city,
        SUM(d.gmv) AS delivered_gmv,
        SUM(COALESCE(r.refund_gmv, 0)) AS refund_gmv,
        SUM(d.gmv) + SUM(COALESCE(r.refund_gmv, 0)) AS net_gmv
    FROM d
    LEFT JOIN r ON d.order_id = r.original_order_id
    GROUP BY d.city
    ORDER BY net_gmv DESC
    """
    city_gmv = sql_df(city_sql)

    if not city_gmv.empty:
        fig = px.bar(
            city_gmv,
            x="city",
            y="net_gmv",
            text="net_gmv",
            color="net_gmv",
            color_continuous_scale=[RED, VIOLET, BLUE, CYAN],
        )
        fig.update_traces(
            texttemplate="₹%{text:,.0f}",
            textposition="outside",
            marker_line_width=0,
        )
        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="City",
            yaxis_title="Net GMV (₹)",
        )
        show_chart(fig, 380)
        export_button(city_gmv, "zippto_city_net_gmv.csv")
    else:
        warning("No city-level GMV data exists for the selected filters.")

    st.divider()
    section_title("Daily Night vs Day demand trend")
    daily_trend = sql_df(f"""
        SELECT
            CAST(d.created_at_ist AS DATE) AS order_date,
            CASE WHEN EXTRACT(HOUR FROM d.created_at_ist) < 4
                 THEN 'Night' ELSE 'Day' END AS period,
            COUNT(*) AS orders
        FROM delivered_orders d
        WHERE {WHERE}
        GROUP BY order_date, period
        ORDER BY order_date, period
    """)
    if not daily_trend.empty:
        fig = px.line(
            daily_trend, x="order_date", y="orders", color="period",
            markers=True, color_discrete_map={"Night": RED, "Day": BLUE},
        )
        fig.update_layout(
            title="Daily delivered orders — Night vs Day",
            xaxis_title="Date", yaxis_title="Delivered orders",
        )
        show_chart(fig, 390)

    st.divider()
    section_title("Hourly demand heatmap")
    hourly = sql_df(f"""
        SELECT
            EXTRACT(DOW FROM d.created_at_ist) AS weekday_num,
            STRFTIME(d.created_at_ist, '%a') AS weekday,
            EXTRACT(HOUR FROM d.created_at_ist) AS hour,
            COUNT(*) AS orders
        FROM delivered_orders d
        WHERE {WHERE}
        GROUP BY weekday_num, weekday, hour
        ORDER BY weekday_num, hour
    """)
    if not hourly.empty:
        weekday_order = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        hourly["weekday"] = pd.Categorical(
            hourly["weekday"], categories=weekday_order, ordered=True
        )
        fig = px.density_heatmap(
            hourly, x="hour", y="weekday", z="orders",
            histfunc="sum", category_orders={"weekday": weekday_order},
            color_continuous_scale=["#17132d", VIOLET, RED],
            labels={"hour": "Hour of day", "weekday": "Day of week",
                    "orders": "Delivered orders"},
        )
        fig.update_layout(title="Order density by weekday and hour")
        show_chart(fig, 390)

    st.divider()
    section_title("Night demand by city")
    night_city = sql_df(f"""
        SELECT d.city, COUNT(*) AS night_orders
        FROM delivered_orders d
        WHERE {WHERE}
          AND EXTRACT(HOUR FROM d.created_at_ist) < 4
        GROUP BY d.city
        ORDER BY night_orders DESC
    """)
    if not night_city.empty:
        fig = px.bar(
            night_city, x="city", y="night_orders", text="night_orders",
            color="night_orders", color_continuous_scale=[RED, VIOLET, BLUE],
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(
            title="Night delivered orders by city",
            xaxis_title="City", yaxis_title="Night orders",
            coloraxis_showscale=False,
        )
        show_chart(fig, 360)

    st.divider()
    section_title("Management signals")

    if night_count and night_aov < day_aov:
        insight(
            f"Night AOV is {inr(day_aov - night_aov)} lower than "
            "daytime AOV. Basket value is an area to investigate."
        )
    if night_count:
        insight(
            f"Night demand represents {night_share:.2f}% of delivered "
            "orders in the selected reporting period."
        )
    if total_orders == 0:
        warning("No delivered orders found for the selected filters.")

# ============================================================
# PAGE 2 — NIGHT VS DAY
# ============================================================

elif page == "Night vs Day":
    section_title(
        "Night vs day performance",
        "Compare order value, delivery quality and refund behaviour.",
    )

    def period_metrics(df):
        if len(df) == 0:
            return {"orders": 0, "aov": 0, "on_time": 0}
        on_time = (
            df["delivered_minutes"] <= df["promised_minutes"]
        ).sum()
        return {
            "orders": len(df),
            "aov": df["gmv"].mean(),
            "on_time": on_time / len(df) * 100,
        }

    n_metrics = period_metrics(night)
    d_metrics = period_metrics(day)

    refund_sql = f"""
    WITH d AS (
        SELECT
            d.order_id,
            d.gmv,
            CASE WHEN EXTRACT(HOUR FROM d.created_at_ist) < 4
                 THEN 'Night' ELSE 'Day' END AS period
        FROM delivered_orders d
        WHERE {WHERE}
    ),
    r AS (
        SELECT original_order_id, SUM(gmv) AS refund_gmv
        FROM refunds
        GROUP BY original_order_id
    )
    SELECT
        d.period,
        SUM(d.gmv) AS gmv,
        SUM(ABS(COALESCE(r.refund_gmv, 0))) AS refunded_gmv,
        100.0 * SUM(ABS(COALESCE(r.refund_gmv, 0)))
        / NULLIF(SUM(d.gmv), 0) AS refund_rate
    FROM d
    LEFT JOIN r ON d.order_id = r.original_order_id
    GROUP BY d.period
    """
    refund_df = sql_df(refund_sql)
    refund_map = dict(zip(refund_df["period"], refund_df["refund_rate"]))
    n_refund = refund_map.get("Night", 0)
    d_refund = refund_map.get("Day", 0)

    metric_row([
        ("Night AOV", inr(n_metrics["aov"]), "GMV / night orders"),
        ("Day AOV", inr(d_metrics["aov"]), "GMV / day orders"),
        ("Night on-time", f"{n_metrics['on_time']:.2f}%",
         "Night delivery performance"),
        ("Day on-time", f"{d_metrics['on_time']:.2f}%",
         "Day delivery performance"),
    ])

    st.divider()
    comparison = pd.DataFrame({
        "Period": ["Night", "Day"],
        "Orders": [night_count, day_count],
        "AOV": [night_aov, day_aov],
        "On-time rate": [n_metrics["on_time"], d_metrics["on_time"]],
        "Refund rate": [n_refund, d_refund],
    })

    t1, t2, t3 = st.tabs([
        "Order value", "Delivery performance", "Refund behaviour"
    ])

    with t1:
        fig = px.bar(
            comparison, x="Period", y="AOV", color="Period",
            text="AOV",
            color_discrete_map={"Night": RED, "Day": BLUE},
        )
        fig.update_traces(
            texttemplate="₹%{text:,.2f}", textposition="outside"
        )
        show_chart(fig)
        insight(
            f"Night AOV is {inr(day_aov - night_aov)} "
            "lower than daytime AOV."
        )

    with t2:
        fig = px.bar(
            comparison, x="Period", y="On-time rate", color="Period",
            text="On-time rate",
            color_discrete_map={"Night": VIOLET, "Day": CYAN},
        )
        fig.update_traces(
            texttemplate="%{text:.2f}%", textposition="outside"
        )
        show_chart(fig)
        insight(
            f"Night on-time performance is "
            f"{n_metrics['on_time'] - d_metrics['on_time']:.2f} "
            "percentage points different from daytime."
        )

    with t3:
        fig = px.bar(
            comparison, x="Period", y="Refund rate", color="Period",
            text="Refund rate",
            color_discrete_map={"Night": RED, "Day": BLUE},
        )
        fig.update_traces(
            texttemplate="%{text:.2f}%", textposition="outside"
        )
        show_chart(fig)
        insight(
            f"Night refund rate: {n_refund:.2f}%. "
            f"Day refund rate: {d_refund:.2f}%."
        )

    st.dataframe(comparison, width="stretch", hide_index=True)
    export_button(comparison, "zippto_night_day_comparison.csv")
    st.caption(
        "Refunds are attributed to the original delivered order's "
        "time period, not the refund processing timestamp."
    )

# ============================================================
# PAGE 3 — PROFITABILITY
# ============================================================

elif page == "Profitability":
    section_title(
        "Profitability & unit economics",
        "Understand whether night operations create or destroy contribution.",
    )

    if base.empty:
        warning("No orders exist for this filter.")
        st.stop()

    base["net_revenue"] = (
        GM * (base["gmv"] - base["discount"]) + base["delivery_fee"]
    )
    base["packaging_cost"] = PACKAGING
    base["rider_cost"] = base["rider_cost_per_order"]

    rows = []
    for period in ["Night", "Day"]:
        subset = base[base["period"] == period]
        orders = len(subset)
        revenue = subset["net_revenue"].sum()
        rider = subset["rider_cost"].sum()
        packaging = subset["packaging_cost"].sum()
        store_cost = fixed_night_cost if period == "Night" else 0
        contribution = revenue - rider - packaging - store_cost

        rows.append({
            "Period": period,
            "Orders": orders,
            "Net revenue": revenue,
            "Rider cost": rider,
            "Packaging cost": packaging,
            "Night store cost": store_cost,
            "Contribution margin": contribution,
            "Contribution per order": (
                contribution / orders if orders else 0
            ),
        })

    margin = pd.DataFrame(rows)
    night_cm = margin.loc[
        margin["Period"] == "Night", "Contribution per order"
    ].iloc[0]
    day_cm = margin.loc[
        margin["Period"] == "Day", "Contribution per order"
    ].iloc[0]

    metric_row([
        ("Night contribution / order", inr(night_cm),
         "After all applicable night costs"),
        ("Day contribution / order", inr(day_cm),
         "Daytime has no night store cost"),
        ("Night fixed store cost", inr(fixed_night_cost),
         f"{enabled_stores} stores × {DAYS} nights × ₹2,300"),
        ("Night orders", number(night_count),
         "Delivered night orders"),
    ])

    contribution_comparison = margin[
        ["Period", "Contribution margin"]
    ].copy()

    fig = px.bar(
        contribution_comparison,
        x="Period",
        y="Contribution margin",
        color="Period",
        text="Contribution margin",
        color_discrete_map={"Night": RED, "Day": BLUE},
    )
    fig.update_traces(
        texttemplate="₹%{text:,.0f}",
        textposition="outside",
    )
    fig.update_layout(
        title="Night vs Day — Total Contribution Margin",
        xaxis_title="Operating period",
        yaxis_title="Contribution margin (₹)",
        showlegend=False,
        yaxis=dict(zeroline=True, zerolinewidth=2),
    )
    show_chart(fig, 380)

    st.divider()
    section_title("Contribution margin breakdown")
    st.dataframe(margin.round(2), width="stretch", hide_index=True)
    export_button(margin, "zippto_contribution_margin.csv")

    fig = go.Figure()
    chart_components = [
        ("Net revenue", VIOLET),
        ("Rider cost", BLUE),
        ("Packaging cost", GOLD),
        ("Night store cost", RED),
        ("Contribution margin", CYAN),
    ]
    for column, color in chart_components:
        fig.add_trace(go.Bar(
            name=column,
            x=margin["Period"],
            y=margin[column],
            marker=dict(
                color=color,
                line=dict(color="#ffffff", width=0.4),
            ),
            hovertemplate=(
                "%{x}<br>" + column + ": ₹%{y:,.2f}<extra></extra>"
            ),
        ))

    fig.update_layout(
        barmode="group",
        title="Night vs Day — Revenue, Costs & Contribution",
        xaxis_title="Operating period",
        yaxis_title="Amount (₹)",
        legend_title="Financial components",
        yaxis=dict(zeroline=True, zerolinewidth=2),
    )
    show_chart(fig, 450)

    st.divider()
    section_title("City-level night profitability")

    city_filter = (
        f"AND d.city = '{city}'" if city != "All cities" else ""
    )

    city_orders = sql_df(f"""
    SELECT
        d.city,
        COUNT(*) AS orders,
        SUM({GM} * (d.gmv - d.discount) + d.delivery_fee)
            AS net_revenue,
        SUM(c.rider_cost_per_order) AS rider_cost
    FROM delivered_orders d
    JOIN cost_rider_by_hour c
      ON EXTRACT(HOUR FROM d.created_at_ist) = c.hour
    WHERE d.created_at_ist >= TIMESTAMP '{start} 00:00:00'
      AND d.created_at_ist < TIMESTAMP '{end + timedelta(days=1)} 00:00:00'
      AND EXTRACT(HOUR FROM d.created_at_ist) < 4
      {city_filter}
    GROUP BY d.city
    """)

    if not city_orders.empty:
        store_df = sql_df("""
            SELECT city, COUNT(*) AS enabled_stores
            FROM stores
            WHERE night_enabled = TRUE
            GROUP BY city
        """)
        city_orders = city_orders.merge(store_df, on="city", how="left")
        city_orders["night_store_cost"] = (
            city_orders["enabled_stores"] * DAYS * STORE_NIGHT_COST
        )
        city_orders["packaging_cost"] = city_orders["orders"] * PACKAGING
        city_orders["contribution_margin"] = (
            city_orders["net_revenue"]
            - city_orders["rider_cost"]
            - city_orders["packaging_cost"]
            - city_orders["night_store_cost"]
        )
        city_orders["margin_per_order"] = (
            city_orders["contribution_margin"] / city_orders["orders"]
        )
        city_orders = city_orders.sort_values("margin_per_order")

        fig = px.bar(
            city_orders,
            x="city",
            y="margin_per_order",
            color="margin_per_order",
            text="margin_per_order",
            color_continuous_scale=[RED, ORANGE, VIOLET, BLUE, CYAN],
        )
        fig.update_traces(
            texttemplate="₹%{text:.2f}", textposition="outside"
        )
        fig.update_layout(
            coloraxis_showscale=False,
            yaxis_title="Contribution per order (₹)",
        )
        show_chart(fig, 390)
        st.dataframe(city_orders.round(2), width="stretch", hide_index=True)
        export_button(city_orders, "zippto_city_profitability.csv")

    warning(
        "Refunds are excluded from contribution margin because the "
        "official supplied formula does not specify refund treatment. "
        "Fixed night store cost includes zero-order store-nights."
    )

# ============================================================
# PAGE 4 — CUSTOMER AND EXPERIMENT
# ============================================================

elif page == "Customer & Experiment":
    section_title(
        "Customer behaviour & experiment",
        "Repeat night demand and free-delivery experiment performance.",
    )

    city_customer_filter = (
        f"AND c.city = '{city}'" if city != "All cities" else ""
    )

    repeat_df = sql_df(f"""
    WITH customer_orders AS (
        SELECT d.customer_id, COUNT(*) AS night_orders
        FROM delivered_orders d
        JOIN customers c USING (customer_id)
        WHERE d.created_at_ist >= TIMESTAMP '{start} 00:00:00'
          AND d.created_at_ist < TIMESTAMP '{end + timedelta(days=1)} 00:00:00'
          AND EXTRACT(HOUR FROM d.created_at_ist) < 4
          {city_customer_filter}
        GROUP BY d.customer_id
    )
    SELECT
        COUNT(*) AS night_customers,
        COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_customers
    FROM customer_orders
    """)

    customers = int(repeat_df.iloc[0]["night_customers"])
    repeat_customers = int(repeat_df.iloc[0]["repeat_customers"])
    repeat_rate = (
        repeat_customers / customers * 100 if customers else 0
    )

    metric_row([
        ("Night customers", number(customers),
         "Customers with at least one night order"),
        ("Repeat customers", number(repeat_customers),
         "Customers with at least two night orders"),
        ("Repeat rate", f"{repeat_rate:.2f}%",
         "Repeat customers / night customers"),
    ])

    st.divider()
    section_title("Free-delivery experiment")

    experiment = sql_df(f"""
    WITH night_orders AS (
        SELECT d.customer_id, COUNT(*) AS orders
        FROM delivered_orders d
        JOIN customers c USING (customer_id)
        WHERE d.created_at_ist >= TIMESTAMP '{start} 00:00:00'
          AND d.created_at_ist < TIMESTAMP '{end + timedelta(days=1)} 00:00:00'
          AND EXTRACT(HOUR FROM d.created_at_ist) < 4
          {city_customer_filter}
        GROUP BY d.customer_id
    )
    SELECT
        e.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(COALESCE(n.orders, 0)) AS total_night_orders,
        AVG(COALESCE(n.orders, 0)) AS orders_per_user
    FROM experiment_assignment e
    JOIN customers c USING (customer_id)
    LEFT JOIN night_orders n USING (customer_id)
    {"WHERE c.city = '" + city + "'" if city != "All cities" else ""}
    GROUP BY e.experiment_group
    ORDER BY e.experiment_group
    """)

    control_rows = experiment.loc[
        experiment["experiment_group"] == "control", "orders_per_user"
    ]
    free_rows = experiment.loc[
        experiment["experiment_group"] == "free_delivery", "orders_per_user"
    ]

    control = float(control_rows.iloc[0]) if not control_rows.empty else 0
    free = float(free_rows.iloc[0]) if not free_rows.empty else 0
    lift = (free - control) / control * 100 if control else 0

    metric_row([
        ("Control orders / user", f"{control:.4f}",
         "Average night orders per assigned control user"),
        ("Free-delivery orders / user", f"{free:.4f}",
         "Average night orders per assigned free-delivery user"),
        ("Observed lift", f"{lift:+.2f}%",
         "Free delivery relative to control"),
    ])

    if not experiment.empty:
        fig = px.bar(
            experiment,
            x="experiment_group",
            y="orders_per_user",
            color="experiment_group",
            text="orders_per_user",
            color_discrete_map={
                "control": BLUE,
                "free_delivery": VIOLET,
            },
        )
        fig.update_traces(
            texttemplate="%{text:.4f}", textposition="outside"
        )
        fig.update_layout(
            xaxis_title="Experiment group",
            yaxis_title="Night orders per assigned user",
        )
        show_chart(fig, 370)
        st.dataframe(
            experiment.round(4), width="stretch", hide_index=True
        )
        export_button(experiment, "zippto_experiment_results.csv")

    insight(
        f"The free-delivery group recorded an observed "
        f"{lift:+.2f}% difference in night orders per assigned user."
    )
    warning(
        "The experiment comparison includes zero-order assigned users. "
        "Causal interpretation depends on valid random assignment and "
        "correct experiment execution. City filters restrict the comparison "
        "to assigned customers in that city."
    )

# ============================================================
# PAGE 5 — DATA QUALITY
# ============================================================

elif page == "Data Quality":
    section_title(
        "Data quality & validation",
        "A transparent view of raw data, cleaning and database integrity.",
    )

    raw = sql_value("""
        SELECT COUNT(*)
        FROM read_csv_auto('data/raw/orders.csv')
    """)
    canonical = sql_value("SELECT COUNT(*) FROM canonical_orders")
    delivered = sql_value("SELECT COUNT(*) FROM delivered_orders")
    refunds = sql_value("SELECT COUNT(*) FROM refunds")
    cancelled = sql_value("SELECT COUNT(*) FROM cancelled_orders")

    duplicate_ids = sql_value("""
        SELECT COUNT(*) FROM (
            SELECT order_id
            FROM canonical_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1
        )
    """)

    utc_rows = sql_value("""
        SELECT COUNT(*)
        FROM read_csv_auto('data/raw/orders.csv')
        WHERE ends_with(trim(CAST(created_at AS VARCHAR)), 'Z')
    """)

    exact_duplicates = 1133
    removed_ids = raw - canonical

    metric_row([
        ("Raw rows", number(raw), "Original orders CSV"),
        ("Canonical rows", number(canonical),
         "After order ID deduplication"),
        ("Duplicate IDs remaining", number(duplicate_ids),
         "Expected zero"),
        ("UTC-stamped rows", number(utc_rows),
         "Raw timestamp values ending in Z"),
    ])

    st.divider()
    section_title("Cleaning pipeline")

    audit = pd.DataFrame({
        "Validation": [
            "Raw order rows",
            "Duplicate order-ID records removed",
            "Canonical rows",
            "Delivered rows",
            "Refund rows",
            "Cancelled rows",
            "Exact duplicate raw rows",
            "UTC-stamped raw rows",
            "Remaining duplicate order IDs",
        ],
        "Actual": [
            raw, removed_ids, canonical, delivered, refunds, cancelled,
            exact_duplicates, utc_rows, duplicate_ids,
        ],
    })

    st.dataframe(audit, width="stretch", hide_index=True)
    export_button(audit, "zippto_data_quality_audit.csv")

    if duplicate_ids == 0:
        st.success("PASS — No duplicate order IDs remain in canonical data.")
    else:
        st.error("FAIL — Duplicate order IDs remain.")

    if delivered + refunds + cancelled == 335647:
        st.success("PASS — Cleaned status rows reconcile to 335,647.")
    else:
        st.warning(
            "Status row counts differ from the validated total. "
            "Investigate before submission."
        )

    st.caption(
        "900 test rows remain in canonical data but are excluded from "
        "the delivered, refund and cancelled analysis extracts."
    )

# ============================================================
# PAGE 6 — METHODOLOGY
# ============================================================

elif page == "Methodology":
    section_title(
        "Methodology & definitions",
        "Definitions, assumptions and calculation rules used in this analysis.",
    )

    with st.expander("Night and reporting period", expanded=True):
        st.markdown("""
        - Night: 00:00–04:00 IST.
        - Launch date: 28 September 2026, inclusive.
        - Analysis window ends on 22 November 2026.
        - Delivered orders only are used for order performance.
        - Test orders are excluded from cleaned analysis.
        """)

    with st.expander("Timestamp standardisation"):
        st.markdown("""
        - App timestamps without a timezone suffix are interpreted as IST.
        - Legacy POS timestamps ending in Z are interpreted as UTC.
        - UTC timestamps are converted to IST before analysis.
        - Raw source files are preserved unchanged.
        """)

    with st.expander("Duplicate and refund treatment"):
        st.markdown("""
        - Duplicate order IDs are removed after timestamp and city normalisation.
        - Canonical city spellings are applied before deduplication.
        - Refund rows are stored separately.
        - Refunds are linked to original orders by order ID.
        - Refunds are attributed to the original order's city and period.
        """)

    with st.expander("Contribution margin formula"):
        st.latex(
            r"Net\ Revenue = 0.22 \times (GMV - Discount) + Delivery\ Fee"
        )
        st.latex(
            r"Contribution = Net\ Revenue - Rider\ Cost - Packaging - Store\ Cost"
        )
        st.markdown(f"""
        - Gross margin: {GM * 100:.0f}%.
        - Packaging: ₹{PACKAGING:.2f} per order.
        - Night store cost: ₹{STORE_NIGHT_COST:,.2f} per enabled store per night.
        - Enabled stores: 16 across all four cities (4 per city).
        - When a single city is selected, 4 enabled stores are used for that city.
        - Full reporting period: 56 calendar nights.
        - Fixed night store cost uses the selected date range and applicable enabled stores.
        - Fixed cost is charged even for zero-order store-nights.
        - Refunds are excluded from the official contribution formula
          because the supplied formula does not specify their treatment.
        """)

    with st.expander("Experiment methodology"):
        st.markdown("""
        - All assigned users are included, including zero-order users.
        - Free-delivery is compared with control.
        - Metric: night delivered orders per assigned user.
        - Lift = (Free-delivery average − Control average) /
          Control average × 100.
        - This is an intention-to-treat comparison.
        - Causal interpretation depends on valid random assignment
          and correct experiment execution.
        """)

    with st.expander("Known limitations"):
        st.markdown("""
        - Contribution margin is based on the supplied cost assumptions.
        - Refund impact is reported separately from contribution margin.
        - Repeat customer rate is measured within the reporting window,
          not as long-term retention.
        - The experiment result should be interpreted with its
          assignment and execution assumptions.
        """)

# ============================================================
# FOOTER
# ============================================================

st.divider()
st.markdown("""
<div style="text-align:center; padding:12px 0 4px 0;">
    <div class="eyebrow">ZIP P T O · NIGHT OWL INTELLIGENCE</div>
    <p style="color:#b4a8d2; font-size:12px;">
        Built with Python · DuckDB · Streamlit · Plotly
        <br>India AI Open Challenge — Round 2
    </p>
</div>
""", unsafe_allow_html=True)
