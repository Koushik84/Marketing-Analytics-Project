import os
import sys
import pandas as pd  # type: ignore
import plotly.express as px  # type: ignore
import plotly.graph_objects as go  # type: ignore
from plotly.subplots import make_subplots  # type: ignore
import streamlit as st  # type: ignore

# Configure page
st.set_page_config(
    page_title="Repeat Buyer Retention Dashboard | Google Merchandise Store",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Dark/Modern sleek aesthetic)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    .main-header {
        background: linear-gradient(135deg, #0d1b2a 0%, #1b263b 50%, #415a77 100%);
        padding: 24px 30px;
        border-radius: 14px;
        color: #ffffff;
        margin-bottom: 25px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
    }
    
    .metric-card {
        background: #ffffff;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #1a73e8;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        margin-bottom: 12px;
    }
    
    .metric-card-guardrail {
        background: #ffffff;
        padding: 20px;
        border-radius: 12px;
        border-left: 5px solid #188038;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        margin-bottom: 12px;
    }
    
    .card-title {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        color: #5f6368;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
    }
    
    .card-value {
        font-size: 1.85rem;
        font-weight: 800;
        color: #202124;
    }
    
    .card-subtitle {
        font-size: 0.82rem;
        color: #70757a;
        margin-top: 4px;
    }
    
    .badge-safe {
        background: #e6f4ea;
        color: #137333;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.75rem;
    }
    
    .badge-target {
        background: #fef7e0;
        color: #b06000;
        padding: 3px 8px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.75rem;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# DATA LOADING & CACHING
# -------------------------------------------------------------
@st.cache_data
def load_data():
    customers_df = pd.read_csv('customers.csv', dtype={'user_id': str})
    sessions_df = pd.read_csv('sessions.csv', dtype={'user_id': str})
    products_df = pd.read_csv('products.csv')
    
    sessions_df['date'] = pd.to_datetime(sessions_df['date'])
    customers_df['first_order_dt'] = pd.to_datetime(customers_df['first_order'])
    customers_df['last_order_dt'] = pd.to_datetime(customers_df['last_order'])
    
    # Clean channel in both sessions and customers
    sessions_df['first_touch_medium'] = sessions_df['first_touch_medium'].replace({'<Other>': 'unknown', '(data deleted)': 'unknown'})
    customers_df['first_touch_medium'] = customers_df['first_touch_medium'].replace({'<Other>': 'unknown', '(data deleted)': 'unknown'})
    
    # Calculate purchase sequence (sorted by user, date, and session_key for exact attribution)
    purch_sessions = sessions_df[sessions_df['purchased'] == 1].sort_values(['user_id', 'date', 'session_key']).copy()
    purch_sessions['purchase_seq'] = purch_sessions.groupby('user_id').cumcount() + 1
    
    # Merge purchase sequence back to sessions
    sessions_df = sessions_df.merge(purch_sessions[['session_key', 'purchase_seq']], on='session_key', how='left')
    
    # Inter-purchase interval calculation
    first_two = purch_sessions[purch_sessions['purchase_seq'].isin([1, 2])]
    piv = first_two.pivot(index='user_id', columns='purchase_seq', values='date').dropna()
    piv[1] = pd.to_datetime(piv[1])
    piv[2] = pd.to_datetime(piv[2])
    gap_series = (piv[2] - piv[1]).dt.days
    customers_df['gap_days'] = customers_df['user_id'].map(gap_series)
    
    return customers_df, sessions_df, products_df

with st.spinner("Loading Google Merchandise Store datasets..."):
    raw_customers, raw_sessions, products = load_data()

# -------------------------------------------------------------
# SIDEBAR FILTERS
# -------------------------------------------------------------
st.sidebar.image("https://www.gstatic.com/analytics-suite/header/suite/v2/ic_analytics.svg", width=45)
st.sidebar.title("Retention Controls")
st.sidebar.markdown("Configure target parameters and filters.")

# Device filter
device_options = ["All"] + sorted(raw_sessions['device'].dropna().unique().tolist())
selected_device = st.sidebar.selectbox("Device Segment", device_options)

# Channel filter
channel_options = ["All"] + sorted(raw_sessions['first_touch_medium'].dropna().unique().tolist())
selected_channel = st.sidebar.selectbox("First-Touch Channel", channel_options)

# Target repeat revenue slider
target_rev_share = st.sidebar.slider("12-Month Target Repeat Rev Share (%)", min_value=10.0, max_value=25.0, value=15.0, step=0.5)

# Nudge window slider
nudge_range = st.sidebar.slider("Target Re-Engagement Window (Days Post-1st Buy)", min_value=1, max_value=20, value=(3, 7))

# Filter data
filtered_sessions = raw_sessions.copy()
filtered_customers = raw_customers.copy()

if selected_device != "All":
    filtered_sessions = filtered_sessions[filtered_sessions['device'] == selected_device]
    filtered_customers = filtered_customers[filtered_customers['device'] == selected_device]

if selected_channel != "All":
    filtered_sessions = filtered_sessions[filtered_sessions['first_touch_medium'] == selected_channel]
    filtered_customers = filtered_customers[filtered_customers['first_touch_medium'] == selected_channel]

# -------------------------------------------------------------
# HEADER
# -------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1 style="margin:0; font-size:2rem; font-weight:800; letter-spacing:-0.5px;">Google Merchandise Store: Repeat-Buyer Engine</h1>
    <p style="margin:6px 0 0 0; font-size:1rem; opacity:0.85;">Marketing Analytics Platform • Retention & Lifetime Value Intelligence System</p>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# CORE METRICS & GUARDRAILS
# -------------------------------------------------------------
# Baseline calculations
tot_buyers = len(filtered_customers)
repeat_buyers = len(filtered_customers[filtered_customers['purchase_visits'] >= 2])
single_buyers = tot_buyers - repeat_buyers

tot_rev = filtered_sessions['revenue_usd'].sum()
repeat_rev = filtered_sessions[filtered_sessions['purchase_seq'] > 1]['revenue_usd'].sum()
repeat_rev_pct = (100 * repeat_rev / tot_rev) if tot_rev > 0 else 0
returning_rev = filtered_sessions[filtered_sessions['visitor_type'] == 'returning']['revenue_usd'].sum()
returning_rev_pct = (100 * returning_rev / tot_rev) if tot_rev > 0 else 0

tot_orders = filtered_sessions['orders'].sum()
cur_aov = (tot_rev / tot_orders) if tot_orders > 0 else 0

new_buyers_per_mo = filtered_customers.groupby(filtered_customers['first_order_dt'].dt.to_period('M')).size().mean()
if pd.isna(new_buyers_per_mo):
    new_buyers_per_mo = 0

repeat_buyers_per_mo = repeat_buyers / 3.0
target_repeat_buyers_mo = repeat_buyers_per_mo * (target_rev_share / max(repeat_rev_pct, 1.0))

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="card-title">North Star: Repeat Buyers / Mo <span class="badge-target">TARGET</span></div>
        <div class="card-value">{repeat_buyers_per_mo:.0f} <span style="font-size:1rem; font-weight:500; color:#1a73e8;">&rarr; {target_repeat_buyers_mo:.0f}</span></div>
        <div class="card-subtitle">Current: 362 total buyers with &ge;2 visits</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="card-title">Repeat Revenue Share <span class="badge-target">{target_rev_share:.1f}% GOAL</span></div>
        <div class="card-value">{repeat_rev_pct:.1f}% <span style="font-size:1rem; font-weight:500; color:#b06000;">(${repeat_rev:,.0f})</span></div>
        <div class="card-subtitle">Target: ${(tot_rev * target_rev_share / 100):,.0f} (+${(tot_rev * target_rev_share / 100 - repeat_rev):,.0f})</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    aov_status = "SAFE" if cur_aov >= 68.60 else "ALERT"
    badge_cls = "badge-safe" if cur_aov >= 68.60 else "badge-target"
    st.markdown(f"""
    <div class="metric-card-guardrail">
        <div class="card-title">Guardrail 1: AOV Floor <span class="{badge_cls}">{aov_status}</span></div>
        <div class="card-value">${cur_aov:.2f}</div>
        <div class="card-subtitle">Minimum allowable floor: $68.60</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    nb_status = "HEALTHY" if new_buyers_per_mo >= 1470 else "WATCH"
    badge_cls = "badge-safe" if new_buyers_per_mo >= 1470 else "badge-target"
    st.markdown(f"""
    <div class="metric-card-guardrail">
        <div class="card-title">Guardrail 2: New Buyers/Mo <span class="{badge_cls}">{nb_status}</span></div>
        <div class="card-value">{new_buyers_per_mo:,.0f} <span style="font-size:0.9rem; font-weight:500;">/ mo</span></div>
        <div class="card-subtitle">Minimum acquisition floor: 1,470/mo</div>
    </div>
    """, unsafe_allow_html=True)

st.write("")

# -------------------------------------------------------------
# INTERACTIVE TABS
# -------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "🕒 The 8-Day Timing Cliff",
    "⚡ New vs Returning Conversion",
    "🎯 RFM Retention Segments",
    "🛍️ Gateway Product Affinity",
    "🧮 Financial Projections & ROI Model",
    "🚀 Strategic Recommendations (4 Pillars)",
    "🗺️ 12-Month Roadmap & Downloads",
    "📊 GA4 War Room & Break-Even Intelligence"
])

# -------------------------------------------------------------
# TAB 1: TIMING CLIFF
# -------------------------------------------------------------
with tab1:
    st.subheader("Inter-Purchase Interval: The 8-Day Cliff")
    st.markdown("""
    Analysis of customers who placed a 2nd order proves that **re-engagement must happen quickly**.
    The median repurchase gap is **8.0 days**. Waiting beyond Day 10 causes retention to collapse.
    """)
    
    valid_gaps = filtered_customers['gap_days'].dropna()
    valid_gaps_filtered = valid_gaps[valid_gaps <= 45]
    
    c1, c2 = st.columns([2, 1])
    
    with c1:
        fig_gap = go.Figure()
        
        # Histogram of gaps
        fig_gap.add_trace(go.Histogram(
            x=valid_gaps_filtered,
            nbinsx=35,
            marker_color='#1a73e8',
            opacity=0.75,
            name='Repeat Buyers'
        ))
        
        # Median line
        median_gap = valid_gaps.median() if len(valid_gaps) > 0 else 8
        fig_gap.add_vline(
            x=median_gap,
            line_width=3,
            line_dash="dash",
            line_color="#d93025",
            annotation_text=f"Median Gap: {median_gap:.0f} Days",
            annotation_position="top right"
        )
        
        # User selected nudge window
        fig_gap.add_vrect(
            x0=nudge_range[0],
            x1=nudge_range[1],
            fillcolor="#f9ab00",
            opacity=0.25,
            layer="below",
            line_width=0,
            annotation_text=f"Active Nudge Window (Days {nudge_range[0]}-{nudge_range[1]})",
            annotation_position="top left"
        )
        
        fig_gap.update_layout(
            title="Distribution of Days Between 1st and 2nd Purchase Visit",
            xaxis_title="Days Between Orders",
            yaxis_title="Count of Repeat Buyers",
            template="plotly_white",
            height=420
        )
        st.plotly_chart(fig_gap, use_container_width=True)
    
    with c2:
        st.markdown("#### Timing Analytics Breakdown")
        st.markdown(f"""
        - **Total Repeat Buyers Analyzed**: {len(valid_gaps):,}
        - **Median Gap**: `{median_gap:.1f} days`
        - **25th Percentile (Fast Returners)**: `{valid_gaps.quantile(0.25):.0f} days`
        - **75th Percentile (Lapse Boundary)**: `{valid_gaps.quantile(0.75):.0f} days`
        - **Buyers captured in selected window (Days {nudge_range[0]}–{nudge_range[1]})**:
          `{len(valid_gaps[(valid_gaps >= nudge_range[0]) & (valid_gaps <= nudge_range[1])]):,}` buyers ({100*len(valid_gaps[(valid_gaps >= nudge_range[0]) & (valid_gaps <= nudge_range[1])])/max(len(valid_gaps),1):.1f}% of all repeaters)
        """)
        st.info("💡 **Operational Recommendation**: Trigger Day 3 delivery check-in, followed by an automated product cross-sell expiring on Day 8 to intercept the peak.")

# -------------------------------------------------------------
# TAB 2: CONVERSION LIFT
# -------------------------------------------------------------
with tab2:
    st.subheader("Conversion Multiplier: New vs. Returning Visits")
    
    conv_df = filtered_sessions.groupby('visitor_type').agg(
        total_visits=('session_key', 'count'),
        orders=('purchased', 'sum'),
        revenue=('revenue_usd', 'sum')
    ).reset_index()
    
    conv_df['conversion_rate'] = (100 * conv_df['orders'] / conv_df['total_visits']).round(2)
    conv_df['revenue_share'] = (100 * conv_df['revenue'] / conv_df['revenue'].sum()).round(2)
    
    c1, c2 = st.columns(2)
    
    with c1:
        fig_conv = px.bar(
            conv_df,
            x='visitor_type',
            y='conversion_rate',
            color='visitor_type',
            color_discrete_map={'new': '#8ab4f8', 'returning': '#188038'},
            text='conversion_rate',
            title="Conversion Rate: Returning Visits Convert 4.6x Higher",
            labels={'visitor_type': 'Visitor Type', 'conversion_rate': 'Conversion Rate (%)'}
        )
        fig_conv.update_traces(texttemplate='%{text:.2f}%', textposition='outside')
        fig_conv.update_layout(template="plotly_white", height=380, showlegend=False, yaxis_range=[0, 4.0])
        st.plotly_chart(fig_conv, use_container_width=True)
    
    with c2:
        fig_rev = px.pie(
            conv_df,
            names='visitor_type',
            values='revenue',
            color='visitor_type',
            color_discrete_map={'new': '#8ab4f8', 'returning': '#188038'},
            hole=0.45,
            title="Total Revenue Share: Returning Visits Drive 66.4%"
        )
        fig_rev.update_traces(textinfo='percent+label')
        fig_rev.update_layout(template="plotly_white", height=380)
        st.plotly_chart(fig_rev, use_container_width=True)
        
    st.markdown("#### Channel Conversion by Returning Visitors")
    chan_summary = filtered_sessions.groupby(['first_touch_medium', 'visitor_type']).agg(
        visits=('session_key', 'count'),
        purchases=('purchased', 'sum'),
        revenue=('revenue_usd', 'sum')
    ).reset_index()
    chan_summary['conv_rate'] = (100 * chan_summary['purchases'] / chan_summary['visits']).round(2)
    
    fig_chan = px.bar(
        chan_summary[chan_summary['visits'] > 500],
        x='first_touch_medium',
        y='conv_rate',
        color='visitor_type',
        barmode='group',
        color_discrete_map={'new': '#8ab4f8', 'returning': '#188038'},
        title="Conversion Rate by First-Touch Acquisition Channel & Visitor Type",
        labels={'first_touch_medium': 'Channel', 'conv_rate': 'Conversion Rate (%)'}
    )
    fig_chan.update_layout(template="plotly_white", height=360)
    st.plotly_chart(fig_chan, use_container_width=True)

    # Two Bounce Rates Preview
    st.markdown("---")
    st.markdown("#### 🔄 The Two Bounce Rates: Classic UA vs GA4 (New vs Returning)")
    st.caption("Universal Analytics vs Google Analytics 4: 'Same store, two different numbers: which one to use?'")
    
    b_col1, b_col2, b_col3, b_col4 = st.columns(4)
    classic_all = (filtered_sessions['page_views'] <= 1).mean() * 100
    ga4_all = (1 - filtered_sessions['engaged']).mean() * 100
    
    new_mask = filtered_sessions['visitor_type'] == 'new'
    ret_mask = filtered_sessions['visitor_type'] == 'returning'
    
    classic_new = (filtered_sessions.loc[new_mask, 'page_views'] <= 1).mean() * 100 if new_mask.sum() > 0 else 0
    classic_ret = (filtered_sessions.loc[ret_mask, 'page_views'] <= 1).mean() * 100 if ret_mask.sum() > 0 else 0
    ga4_new = (1 - filtered_sessions.loc[new_mask, 'engaged']).mean() * 100 if new_mask.sum() > 0 else 0
    ga4_ret = (1 - filtered_sessions.loc[ret_mask, 'engaged']).mean() * 100 if ret_mask.sum() > 0 else 0

    with b_col1:
        st.metric("Classic UA Bounce (All)", f"{classic_all:.1f}%", help="Universal Analytics: Single-page visits / Total visits")
    with b_col2:
        st.metric("GA4 Bounce Rate (All)", f"{ga4_all:.1f}%", help="GA4: 100% - Engagement Rate (>10s, 2+ pages, or conversion)")
    with b_col3:
        st.metric("Classic Bounce: New vs Ret", f"{classic_new:.1f}% / {classic_ret:.1f}%", delta=f"{classic_ret - classic_new:+.1f}% Ret", delta_color="inverse")
    with b_col4:
        st.metric("GA4 Bounce: New vs Ret", f"{ga4_new:.1f}% / {ga4_ret:.1f}%", delta=f"{ga4_ret - ga4_new:+.1f}% Ret", delta_color="inverse")

    st.info("""
    💡 **Measurement Architecture**: In Classic Universal Analytics, a session is bounced if a visitor views only 1 page—even if they spent 5 minutes reading product specifications.
    In GA4, a bounce is strictly a **non-engaged session** (duration < 10s, < 2 pages, and no conversion).
    Explore the dedicated **GA4 War Room & Break-Even Intelligence** tab for deep dive and targeting deciles.
    """)

# -------------------------------------------------------------
# TAB 3: RFM RETENTION SEGMENTS
# -------------------------------------------------------------
with tab3:
    st.subheader("Targeted RFM Customer Segmentation")
    
    rfm_clean = filtered_customers.dropna(subset=['recency_days', 'revenue_usd']).copy()
    if len(rfm_clean) < 3:
        st.warning("⚠️ Fewer than 3 customer records match the selected filter combination. Please select 'All' in Device or Channel to view RFM segments.")
    else:
        rfm = rfm_clean.copy()
        # Use rank(method='first') and duplicates='drop' to guarantee unique bin edges and avoid duplicate quantile collisions
        rfm['R_score'] = pd.qcut(rfm['recency_days'].rank(method='first'), q=3, labels=[3, 2, 1], duplicates='drop').astype(int)
        rfm['F_score'] = rfm['purchase_visits'].apply(lambda x: 3 if x >= 2 else 1)
        rfm['M_score'] = pd.qcut(rfm['revenue_usd'].rank(method='first'), q=3, labels=[1, 2, 3], duplicates='drop').astype(int)
        
        def assign_segment(row):
            if row['purchase_visits'] >= 2:
                return "Loyal Repeat Buyer (2+ Visits)"
            elif row['R_score'] == 3 and row['M_score'] == 3:
                return "High-Value Recent 1st Buyer (Day 5-7 Nudge Target)"
            elif row['R_score'] == 3:
                return "Recent 1st Buyer (Active Window)"
            elif row['R_score'] == 1:
                return "Lapsed 1st Buyer (Hibernating)"
            else:
                return "Mid-Recency 1st Buyer"
                
        rfm['segment'] = rfm.apply(assign_segment, axis=1)
        
        rfm_table = rfm.groupby('segment').agg(
            buyers=('user_id', 'count'),
            avg_recency=('recency_days', 'mean'),
            avg_spend=('revenue_usd', 'mean'),
            total_spend=('revenue_usd', 'sum')
        ).round(2).reset_index()
        
        rfm_table['pct_buyers'] = (100 * rfm_table['buyers'] / len(rfm)).round(2)
        rfm_table['pct_revenue'] = (100 * rfm_table['total_spend'] / rfm['revenue_usd'].sum()).round(2)
        
        c1, c2 = st.columns([3, 2])
        with c1:
            fig_rfm = px.scatter(
                rfm,
                x='recency_days',
                y='revenue_usd',
                color='segment',
                size='orders',
                hover_data=['user_id', 'purchase_visits', 'device'],
                title="Customer Distribution: Recency vs. Lifetime Spend",
                labels={'recency_days': 'Recency (Days since last order)', 'revenue_usd': 'Revenue (USD)'},
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            fig_rfm.update_layout(template="plotly_white", height=420)
            st.plotly_chart(fig_rfm, use_container_width=True)
            
        with c2:
            st.markdown("#### Segment Revenue Contribution")
            fig_rfm_bar = px.bar(
                rfm_table.sort_values(by='total_spend', ascending=True),
                y='segment',
                x='total_spend',
                orientation='h',
                text='total_spend',
                color='segment',
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            fig_rfm_bar.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
            fig_rfm_bar.update_layout(template="plotly_white", height=420, showlegend=False, xaxis_title="Total Revenue ($)")
            st.plotly_chart(fig_rfm_bar, use_container_width=True)
            
        st.markdown("#### Segment Summary Table")
        st.dataframe(rfm_table.sort_values(by='total_spend', ascending=False), use_container_width=True)

# -------------------------------------------------------------
# TAB 4: PRODUCT AFFINITY
# -------------------------------------------------------------
with tab4:
    st.subheader("Gateway Products vs. Repeat Purchase SKUs")
    st.markdown("""
    Identify which items bring buyers in the door (**Gateway SKUs**), and which items are repurchased.
    """)
    
    c1, c2 = st.columns(2)
    top_products = products.sort_values(by='units_sold', ascending=False).head(15)
    
    with c1:
        fig_prod_units = px.bar(
            top_products,
            x='units_sold',
            y='item_name',
            orientation='h',
            color='units_sold',
            color_continuous_scale='Blues',
            title="Top 15 Most Purchased Products (Volume)"
        )
        fig_prod_units.update_layout(template="plotly_white", height=480, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_prod_units, use_container_width=True)
        
    with c2:
        fig_prod_rev = px.bar(
            products.sort_values(by='revenue_usd', ascending=False).head(15),
            x='revenue_usd',
            y='item_name',
            orientation='h',
            color='revenue_usd',
            color_continuous_scale='Teal',
            title="Top 15 Revenue Driving Products"
        )
        fig_prod_rev.update_layout(template="plotly_white", height=480, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_prod_rev, use_container_width=True)

# -------------------------------------------------------------
# TAB 5: SIMULATOR & ROI
# -------------------------------------------------------------
with tab5:
    st.subheader("12-Month Target & Campaign ROI Simulator")
    st.markdown("Model the financial return of lifting repeat revenue share to your target.")
    
    col_sim1, col_sim2, col_sim3 = st.columns(3)
    with col_sim1:
        sim_margin = st.slider("Assumed Gross Margin (%)", min_value=20, max_value=80, value=50, step=5)
    with col_sim2:
        sim_cac = st.slider("Cost per Triggered Retention Touch ($)", min_value=0.20, max_value=5.00, value=1.50, step=0.10)
    with col_sim3:
        annual_scale = st.selectbox("Projection Horizon", ["3 Months (Data Period Run-Rate)", "12 Months (Full Year Scale)"])
    
    multiplier = 1.0 if "3 Months" in annual_scale else 4.0
    
    curr_rev_run = repeat_rev * multiplier
    target_rev_run = (tot_rev * (target_rev_share / 100)) * multiplier
    incremental_rev = max(0, target_rev_run - curr_rev_run)
    incremental_gross_profit = incremental_rev * (sim_margin / 100)
    
    target_extra_repeaters = (target_repeat_buyers_mo - repeat_buyers_per_mo) * (3.0 * multiplier)
    estimated_outreach_volume = target_extra_repeaters * 8.0 # assume 12.5% campaign conversion
    campaign_cost = estimated_outreach_volume * sim_cac
    net_roi = ((incremental_gross_profit - campaign_cost) / max(campaign_cost, 1)) * 100
    
    st.write("---")
    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Incremental Revenue", f"${incremental_rev:,.0f}")
    r2.metric(f"Incremental Gross Profit ({sim_margin}%)", f"${incremental_gross_profit:,.0f}")
    r3.metric("Retention Campaign Budget", f"${campaign_cost:,.0f}")
    r4.metric("Projected Retention ROI", f"{net_roi:,.0f}%")
    
    st.success(f"🎯 **Conclusion**: Reaching **{target_rev_share:.1f}% repeat revenue share** generates **${incremental_rev:,.0f}** in top-line revenue and **${incremental_gross_profit:,.0f}** in gross profit over {annual_scale.lower()}.")
    
    st.write("---")
    st.markdown("### 📊 Baseline vs. Target Financial Projections Model")
    fin_model_table = pd.DataFrame([
        {"Financial Dimension": "Baseline Repeat Revenue (8.88%)", "Quarterly Figure": "$32,154", "Annualized Figure": "$128,616", "Methodology / Underlying Math": "Current observed 3-month baseline"},
        {"Financial Dimension": "Target Repeat Revenue (15.00%)", "Quarterly Figure": "$54,325", "Annualized Figure": "$217,300", "Methodology / Underlying Math": "15.0% of $362,165 quarterly revenue base"},
        {"Financial Dimension": "Incremental Revenue Required", "Quarterly Figure": "+$22,171", "Annualized Figure": "+$88,684", "Methodology / Underlying Math": "$54,325 − $32,154"},
        {"Financial Dimension": "Required Incremental Repeat Orders", "Quarterly Figure": "+277 orders", "Annualized Figure": "+1,108 orders", "Methodology / Underlying Math": "At average repeat order value of ~$80.00"},
        {"Financial Dimension": "Incremental Gross Profit (50% Margin)", "Quarterly Figure": "+$11,085", "Annualized Figure": "+$44,342", "Methodology / Underlying Math": "Assuming 50% gross e-commerce product margin"},
        {"Financial Dimension": "Estimated Tooling & Creative Costs", "Quarterly Figure": "-$775", "Annualized Figure": "-$3,100", "Methodology / Underlying Math": "CRM platform tier ($175/mo) + creative setup ($1,000)"},
        {"Financial Dimension": "Net Incremental Profit (EBITDA)", "Quarterly Figure": "+$10,310", "Annualized Figure": "+$41,242", "Methodology / Underlying Math": "Net profit gain after all operating expenses"},
        {"Financial Dimension": "Projected Campaign ROI", "Quarterly Figure": "1,330%", "Annualized Figure": "1,330%", "Methodology / Underlying Math": "($41,242 net profit / $3,100 total cost) × 100"}
    ])
    st.table(fin_model_table)


# -------------------------------------------------------------
# -------------------------------------------------------------
# -------------------------------------------------------------
# TAB 6: FINAL SUGGESTIONS FOR MARKETING ANALYTICS (DEEP DYNAMIC)
# -------------------------------------------------------------
with tab6:
    nudge_start, nudge_end = nudge_range[0], nudge_range[1]
    
    # 1. Financial & Volume Target Calculations
    dyn_target_rev = tot_rev * (target_rev_share / 100.0)
    dyn_inc_rev_3mo = max(0.0, dyn_target_rev - repeat_rev)
    dyn_annual_rev = dyn_inc_rev_3mo * 4.0
    dyn_annual_profit = dyn_annual_rev * 0.50  # 50% assumed gross margin
    
    dyn_target_buyers_mo = repeat_buyers_per_mo * (target_rev_share / max(repeat_rev_pct, 1.0))
    dyn_extra_buyers_mo = max(0.0, dyn_target_buyers_mo - repeat_buyers_per_mo)
    
    # 2. Timing Window Analytics
    valid_gaps = filtered_customers['gap_days'].dropna()
    captured_repeaters = len(valid_gaps[(valid_gaps >= nudge_start) & (valid_gaps <= nudge_end)])
    pct_captured = (100.0 * captured_repeaters / max(len(valid_gaps), 1)) if len(valid_gaps) > 0 else 0.0
    
    # 3. Dynamic Strategy Mode Selection (Based on Target Revenue Share)
    if target_rev_share < 13.0:
        mode_title = "Conservative Organic Retention Mode"
        mode_badge = '<span class="badge-safe">CONSERVATIVE (LOW COST)</span>'
        mode_color = "#188038"
        mode_objective = f"Modest lift from {repeat_rev_pct:.1f}% to {target_rev_share:.1f}%. Goal is to maximize net margin by relying purely on zero-cost owned channels."
        rec_threshold = 70
        rec_discount = 8
        card2_strategy = "Low-friction threshold reward ($70) with minimal discount to keep AOV safe and margin 100% intact."
        card2_tactics = [
            "<b>Offer:</b> <i>'Spend $70+ on your 2nd order &rarr; get $8 off + free shipping'</i>.",
            "<b>Channel:</b> 100% automated email/SMS. <b>Zero paid ads budget</b>.",
            "<b>Guardrail Protection:</b> Strict $70 minimum floor keeps order value above the $68.60 requirement."
        ]
        card4_budget = "Zero paid media spend. 95% effort on automated Klaviyo/CRM email triggers + 5% on-site banner."
        budget_split = ("90% Email Lifecycle", "10% On-Site Banner", "0% Paid Ads")
    elif target_rev_share <= 18.0:
        mode_title = "Balanced Growth & Basket-Expansion Mode"
        mode_badge = '<span class="badge-target">BALANCED GROWTH</span>'
        mode_color = "#1a73e8"
        mode_objective = f"Ambitious target from {repeat_rev_pct:.1f}% to {target_rev_share:.1f}%. Requires cross-selling higher-value SKUs and dynamic on-site personalization."
        rec_threshold = 75
        rec_discount = 12
        card2_strategy = "High-perceived-value threshold ($75) paired with free shipping to force multi-item basket additions."
        card2_tactics = [
            "<b>Offer:</b> <i>'Spend $75+ on your 2nd order &rarr; get $12 off + free shipping'</i>.",
            "<b>Channel:</b> CRM lifecycle + selective retargeting for High-Value buyers ($143.82 avg spend).",
            "<b>Guardrail Protection:</b> $75 floor guarantees ~9% buffer above the $68.60 AOV requirement."
        ]
        card4_budget = f"Allocate budget to acquire +{dyn_extra_buyers_mo:.0f} repeat buyers/month: Focus 80% of spend on High-Value 1st Buyers."
        budget_split = ("80% High-Value 1st Buyers", "15% Standard 1st Buyers", "5% Lapsed Buyers")
    else:
        mode_title = "Hyper-Retention Blitz Mode"
        mode_badge = '<span style="background:#fce8e6; color:#c5221f; padding:3px 8px; border-radius:6px; font-weight:700; font-size:0.75rem;">AGGRESSIVE BLITZ</span>'
        mode_color = "#d93025"
        mode_objective = f"Aggressive target from {repeat_rev_pct:.1f}% to {target_rev_share:.1f}%. Requires multi-channel retargeting, bundle discounts, and VIP concierge outreach."
        rec_threshold = 85
        rec_discount = 18
        card2_strategy = "Multi-item bundle requirement ($85 threshold) or 'Buy 2 Get 1 50% Off' to aggressively lift order volume."
        card2_tactics = [
            "<b>Offer:</b> <i>'Spend $85+ on your 2nd order &rarr; get $18 off + VIP merchandise pack'</i>.",
            "<b>Channel:</b> Multi-channel push: Email + SMS alerts + Meta/Google Display paid remarketing.",
            "<b>Guardrail Protection:</b> $85 minimum basket requirement prevents deep discounts from degrading $68.60 AOV."
        ]
        card4_budget = f"Aggressive acquisition needed (+{dyn_extra_buyers_mo:.0f} repeat buyers/mo). Run paid remarketing with $3.50 target CAC."
        budget_split = ("70% High-Value Buyers (VIP Push)", "20% Paid Remarketing Ads", "10% Lapsed Win-back")

    # 4. Dynamic Timing Window Evaluation (Based on Days Range)
    if nudge_end <= 7:
        window_title = "Early Impulse Cadence (Pre-Cliff)"
        window_badge = '<span class="badge-safe">🟢 EARLY IMPULSE</span>'
        window_border = "#188038"
        window_desc = f"Window operates on <b>Days {nudge_start} to {nudge_end}</b>, striking while initial purchase excitement is freshest. Captures <b>{pct_captured:.1f}%</b> ({captured_repeaters:,}) of historical repeaters."
        touch_schedule = [
            f"<b>Day 1-2 (Unboxing):</b> Delivery confirmation + 'How to enjoy your item' care guide.",
            f"<b>Day {nudge_start} (Momentum Strike):</b> <i>'Love your item? Here are 3 essentials that complete your set'</i>.",
            f"<b>Day {nudge_end} (Early-Bird Voucher):</b> 24-hour flash voucher expiring at end of Day {nudge_end}."
        ]
    elif nudge_start <= 8 <= nudge_end or (nudge_start <= 6 and nudge_end <= 10):
        window_title = "Golden Intercept Cadence (8.0-Day Sweet Spot)"
        window_badge = '<span class="badge-safe">⭐ OPTIMAL SWEET SPOT</span>'
        window_border = "#1a73e8"
        window_desc = f"Window operates on <b>Days {nudge_start} to {nudge_end}</b>, perfectly aligned with the <b>8.0-day median repurchase peak</b>. Captures <b>{pct_captured:.1f}%</b> ({captured_repeaters:,}) of repeaters."
        touch_schedule = [
            f"<b>Day 2 (Trust):</b> Automated shipping confirmation + satisfaction rating request.",
            f"<b>Day {nudge_start} (Discovery):</b> Personalized category cross-sell matching 1st purchase.",
            f"<b>Day {nudge_end} (Peak Intercept):</b> 48-hour deadline voucher expiring right as the 8-day cliff closes."
        ]
    else:
        window_title = "Lapsed Win-Back Cadence (Post-Cliff Recovery)"
        window_badge = '<span style="background:#fce8e6; color:#c5221f; padding:3px 8px; border-radius:6px; font-weight:700; font-size:0.75rem;">⚠️ POST-CLIFF RECOVERY</span>'
        window_border = "#d93025"
        window_desc = f"Window operates on <b>Days {nudge_start} to {nudge_end}</b>. Because it starts <b>after the 8.0-day median cliff</b>, over 50% of buyers have lapsed into hibernation. Standard cross-sell copy will underperform."
        touch_schedule = [
            f"<b>Day {nudge_start} (Re-Engagement):</b> Switch subject line to <i>'We haven't seen you in a while &mdash; here's what's new'</i>.",
            f"<b>Day {int((nudge_start+nudge_end)/2)} (Social Proof):</b> Showcase top trending merchandise with 5-star customer reviews.",
            f"<b>Day {nudge_end} (Win-Back Incentive):</b> Stronger ${rec_discount + 3} off win-back offer expiring in 48 hours."
        ]

    # Render Header with Dynamic Strategy Mode
    st.subheader(f"🎯 Strategy: {mode_title}")
    st.markdown(f"""
    **Current Operating Mode**: {mode_badge} | {mode_objective}  
    **Timing Posture**: {window_badge} | Operates on **Days {nudge_start}–{nudge_end}** post-first purchase.
    """)
    
    # Dynamic Metric Tiles
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Target Repeat Share", f"{target_rev_share:.1f}%", f"+{(target_rev_share - repeat_rev_pct):.1f}% vs baseline")
    k2.metric("Target Repeat Buyers/Mo", f"{dyn_target_buyers_mo:.0f} / mo", f"+{dyn_extra_buyers_mo:.0f} required extra")
    k3.metric("Annualized Revenue Lift", f"+${dyn_annual_rev:,.0f}", "Run-rate gross lift")
    k4.metric(f"Window Coverage (Days {nudge_start}-{nudge_end})", f"{pct_captured:.1f}%", f"{captured_repeaters:,} repeat buyers")
    st.write("")

    # 4 Adaptive Strategy Cards
    c1, c2 = st.columns(2)
    
    with c1:
        st.markdown(f"""
        <div style="background:#ffffff; border-left:5px solid {window_border}; padding:18px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.05);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <h4 style="margin:0; color:#1a73e8;">1. {window_title}</h4>
                {window_badge}
            </div>
            <p style="margin:0; font-size:0.88rem; color:#3c4043;">
                {window_desc}
            </p>
            <hr style="margin:10px 0; border:0; border-top:1px solid #dadce0;">
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li>{touch_schedule[0]}</li>
                <li>{touch_schedule[1]}</li>
                <li>{touch_schedule[2]}</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div style="background:#ffffff; border-left:5px solid {mode_color}; padding:18px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.05);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <h4 style="margin:0; color:{mode_color};">2. Incentive Architecture (AOV Defense)</h4>
                <span class="badge-safe">THRESHOLD: ${rec_threshold}+</span>
            </div>
            <p style="margin:0; font-size:0.88rem; color:#3c4043;">
                <b>Tailored to {target_rev_share:.1f}% Target:</b> {card2_strategy}
            </p>
            <hr style="margin:10px 0; border:0; border-top:1px solid #dadce0;">
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li>{card2_tactics[0]}</li>
                <li>{card2_tactics[1]}</li>
                <li>{card2_tactics[2]}</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    c3, c4 = st.columns(2)
    
    with c3:
        st.markdown(f"""
        <div style="background:#ffffff; border-left:5px solid #f2994a; padding:18px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.05);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <h4 style="margin:0; color:#b06000;">3. On-Site UX & Cart Progress</h4>
                <span class="badge-safe">3.10% CONV LIFT</span>
            </div>
            <p style="margin:0; font-size:0.88rem; color:#3c4043;">
                Returning sessions convert at <b>3.10% (4.6x higher than 0.68%)</b> and bring <b>{returning_rev_pct:.1f}% of total revenue (${returning_rev:,.0f})</b>. Meanwhile, repeat purchase visits bring <b>{repeat_rev_pct:.1f}% (${repeat_rev:,.0f})</b>.
            </p>
            <hr style="margin:10px 0; border:0; border-top:1px solid #dadce0;">
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li>Tag users visiting in <b>Days {nudge_start}–{nudge_end}</b> post-first buy as <i>High Intent Returning Audience</i>.</li>
                <li>Display dynamic homepage hero: <i>'Welcome back! Add items to reach ${rec_threshold} and unlock your ${rec_discount} voucher.'</i></li>
                <li>Slide-out Cart Meter: <i>'You are ${max(0, rec_threshold - 55)} away from ${rec_discount} off + Free Shipping!'</i></li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div style="background:#ffffff; border-left:5px solid #8e24aa; padding:18px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.05);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <h4 style="margin:0; color:#8e24aa;">4. Channel & Budget Allocation</h4>
                <span class="badge-target">+{dyn_extra_buyers_mo:.0f} BUYERS/MO</span>
            </div>
            <p style="margin:0; font-size:0.88rem; color:#3c4043;">
                {card4_budget}
            </p>
            <hr style="margin:10px 0; border:0; border-top:1px solid #dadce0;">
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li><b>Pillar A:</b> {budget_split[0]}</li>
                <li><b>Pillar B:</b> {budget_split[1]}</li>
                <li><b>Pillar C:</b> {budget_split[2]}</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

    st.write("---")
    st.markdown("### 📋 Dynamic Weekly Executive Governance & Alert Protocol")
    
    dyn_safe_repeat = max(130, int(dyn_target_buyers_mo * 0.85))
    dyn_alert_repeat = max(110, int(dyn_target_buyers_mo * 0.65))
    
    protocol_data = pd.DataFrame([
        {
            "Review Cadence": "Weekly",
            "Monitored KPI": "Repeat Buyers / Month",
            "Safe Operating Zone": f">= {dyn_safe_repeat} / mo (tracking to {dyn_target_buyers_mo:.0f}/mo)",
            "Alert Trigger": f"< {dyn_alert_repeat} / mo",
            "Remediation Playbook": f"Increase send frequency in Days {nudge_start}-{nudge_end} window; test alternative SKU bundle recommendations."
        },
        {
            "Review Cadence": "Weekly",
            "Monitored KPI": "Average Order Value (AOV)",
            "Safe Operating Zone": ">= $68.60 (Current: $" + f"{cur_aov:.2f})",
            "Alert Trigger": "< $68.60 (for 7 consecutive days)",
            "Remediation Playbook": f"Raise promotional threshold from ${rec_threshold} to ${rec_threshold + 5}; pause flat shipping discounts."
        },
        {
            "Review Cadence": "Monthly",
            "Monitored KPI": "New Buyers Acquired / Month",
            "Safe Operating Zone": f">= 1,470 / mo (Current: {new_buyers_per_mo:,.0f}/mo)",
            "Alert Trigger": "< 1,400 / mo",
            "Remediation Playbook": "Halt budget reallocations to retention; restore paid acquisition spend to top-of-funnel channels."
        }
    ])
    st.table(protocol_data)
    
    # Financial Impact Callout
    st.success(f"""
    💼 **Financial Impact Modeling for {target_rev_share:.1f}% Target ({mode_title})**:
    - **Top-Line Lift**: Moving from {repeat_rev_pct:.1f}% (${repeat_rev:,.0f}) to **{target_rev_share:.1f}% (${dyn_target_rev:,.0f})** yields **+${dyn_inc_rev_3mo:,.0f}** in 3 months (**+${dyn_annual_rev:,.0f}** annualized).
    - **Gross Profit (50% margin)**: Generates **+${dyn_annual_profit:,.0f}** in incremental annual gross profit.
    - **Repeat Buyers**: Requires lifting monthly repeat buyers from **{repeat_buyers_per_mo:.0f}/mo to {dyn_target_buyers_mo:.0f}/mo** (+{dyn_extra_buyers_mo:.0f} buyers/month).
    - **Window Coverage**: Outreach on **Days {nudge_start} to {nudge_end}** captures **{pct_captured:.1f}%** ({captured_repeaters:,} repeat buyers) under the **{window_title}**.
    """)


# -------------------------------------------------------------
# TAB 7: 12-MONTH PHASED IMPLEMENTATION ROADMAP & DOWNLOADS
# -------------------------------------------------------------
with tab7:
    st.subheader("🗺️ 12-Month Phased Implementation Roadmap & Download Center")
    st.markdown("""
    Structured, 4-quarter execution plan to elevate repeat revenue share from **8.9% ($32,154) to 15.0% ($54,325)**, 
    lifting repeat buyers from **120 to 212 per month (+77%)** while safeguarding baseline **AOV ($68.60)** and **Acquisition (1,470/mo)**.
    """)
    
    # Headline Target Cards
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Repeat Revenue Share", "8.9% → 15.0%", "+69% Relative Lift")
    m2.metric("North-Star Repeat Buyers", "120 → 212 / mo", "+92 Buyers/mo (+77%)")
    m3.metric("Incremental Revenue", "+$88,684 / yr", "+$22,171 / quarter")
    m4.metric("Net Projected Profit (EBITDA)", "+$41,242 / yr", "1,330% Estimated ROI")
    
    st.write("")
    
    # Roadmap Phase Cards
    st.markdown("### 📅 Phased Execution Milestones")
    
    q1_col, q2_col = st.columns(2)
    with q1_col:
        st.markdown("""
        <div style="background:#ffffff; border-left:5px solid #1a73e8; padding:20px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.06);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <h4 style="margin:0; color:#1a73e8;">Q1: Months 1–3 · Foundations & Automation</h4>
                <span class="badge-safe">PHASE 1</span>
            </div>
            <p style="margin:6px 0 10px 0; font-size:0.85rem; color:#5f6368;"><b>Ownership:</b> CRM Specialist / Marketing Analyst</p>
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li>Connect CRM platform (Klaviyo / Braze) to GA4 BigQuery & backend.</li>
                <li>Deploy automated <b>Day 0–14 Post-Purchase Lifecycle flow</b>:
                    <ul>
                        <li><b>Day 0 (Immediate):</b> Order confirmation + 1-click password creation (50 bonus loyalty points).</li>
                        <li><b>Day 5–7 (Peak Window):</b> "How does your new gear fit?" + AI product cross-sell with 10% coupon valid for 7 days.</li>
                        <li><b>Day 12–14 (Last Chance):</b> Coupon expiration countdown before consideration window closes.</li>
                    </ul>
                </li>
                <li>Target <b>365 Recent High-Spenders</b> ($108.22 avg spend) with automated premium cross-sell flow.</li>
            </ul>
            <div style="margin-top:12px; padding:8px 12px; background:#e8f0fe; border-radius:6px; font-size:0.82rem; color:#174ea6;">
                <b>Primary KPI Target:</b> Repeat email open rate > 38%, click-to-order > 4.5%
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with q2_col:
        st.markdown("""
        <div style="background:#ffffff; border-left:5px solid #188038; padding:20px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.06);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <h4 style="margin:0; color:#188038;">Q2: Months 4–6 · Mobile & Gateway Merchandising</h4>
                <span class="badge-safe">PHASE 2</span>
            </div>
            <p style="margin:6px 0 10px 0; font-size:0.85rem; color:#5f6368;"><b>Ownership:</b> UX Lead / Frontend Engineer</p>
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li>Integrate <b>Google Pay & Apple Pay 1-tap checkout</b> on mobile (closing the 31.3% repeat gap between mobile 6.94% and desktop 9.11%).</li>
                <li>Launch post-checkout cross-sell on <code>/ordercompleted.html</code> featuring top Google Apparel (Zip Hoodie, Crewneck Navy).</li>
                <li>Deploy <b>"Add-on Bundles"</b> on <code>/basket.html</code> (branded drinkware or tech stickers for +$15) to maintain AOV &ge; $68.60.</li>
                <li>A/B test lifecycle incentive timing (Day 5 send vs. Day 7 send).</li>
            </ul>
            <div style="margin-top:12px; padding:8px 12px; background:#e6f4ea; border-radius:6px; font-size:0.82rem; color:#137333;">
                <b>Primary KPI Target:</b> Mobile repeat rate lifts from 6.9% → 8.2%
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    q3_col, q4_col = st.columns(2)
    with q3_col:
        st.markdown("""
        <div style="background:#ffffff; border-left:5px solid #f2994a; padding:20px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.06);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <h4 style="margin:0; color:#b06000;">Q3: Months 7–9 · Channel Reallocation & Win-Back</h4>
                <span class="badge-target">PHASE 3</span>
            </div>
            <p style="margin:6px 0 10px 0; font-size:0.85rem; color:#5f6368;"><b>Ownership:</b> PPC Lead / Growth Marketer</p>
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li>Audit Google Ads CPC: Prune low-retention transaction keywords (current 6.12% repeat rate, $64.37 spend); shift budget toward branded queries.</li>
                <li>Launch reactivation sequence for <b>1,925 Dormant One-Timers</b> ($69.60 avg spend, $133,980 total revenue) with minimum spend threshold voucher.</li>
                <li>Introduce VIP Champions rewards tier for top <b>448 Champions</b> ($203.57 avg spend) with early access to seasonal apparel drops.</li>
            </ul>
            <div style="margin-top:12px; padding:8px 12px; background:#fef7e0; border-radius:6px; font-size:0.82rem; color:#b06000;">
                <b>Primary KPI Target:</b> Dormant one-timer win-back rate > 5.0%
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with q4_col:
        st.markdown("""
        <div style="background:#ffffff; border-left:5px solid #8e24aa; padding:20px; border-radius:10px; margin-bottom:15px; box-shadow:0 2px 10px rgba(0,0,0,0.06);">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <h4 style="margin:0; color:#8e24aa;">Q4: Months 10–12 · Scaling & Target Realization</h4>
                <span class="badge-target">PHASE 4</span>
            </div>
            <p style="margin:6px 0 10px 0; font-size:0.85rem; color:#5f6368;"><b>Ownership:</b> Head of E-Commerce / Sponsor</p>
            <ul style="margin:0; padding-left:18px; font-size:0.85rem; color:#202124;">
                <li>Full-scale optimization combining automated email flows, Google Pay 1-tap, and on-site returning visitor banners.</li>
                <li>Comprehensive guardrail compliance review (verifying AOV maintained &ge; $68.60 and new acquisition &ge; 1,470/mo).</li>
                <li>Final performance audit against the 15.0% Repeat Revenue Target.</li>
            </ul>
            <div style="margin-top:12px; padding:8px 12px; background:#f3e8fd; border-radius:6px; font-size:0.82rem; color:#7627bb;">
                <b>Primary KPI Target:</b> Repeat revenue share achieves 15.0% ($54,325 / quarter)
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("---")
    
    # Risk Management & Guardrail Matrix
    st.markdown("### 🛡️ Risk Management & Guardrail Protocols")
    risk_df = pd.DataFrame([
        {
            "Identified Risk": "Excessive Discounting",
            "Potential Impact": "Erosion of gross margins and reduction in AOV",
            "Mitigation Guardrail & Protocol": "AOV Guardrail: Cap email incentives at 10% or free shipping over $65 threshold. Maintain AOV >= $68.60."
        },
        {
            "Identified Risk": "Customer Email Fatigue",
            "Potential Impact": "High unsubscribe rates and spam complaints",
            "Mitigation Guardrail & Protocol": "Frequency Capping: Strictly limit automated touches to maximum 3 emails over 14 days; suppress instantly upon repurchase."
        },
        {
            "Identified Risk": "Acquisition Cannibalization",
            "Potential Impact": "Over-focus on retention reduces incoming pipeline",
            "Mitigation Guardrail & Protocol": "Acquisition Guardrail: Monitor weekly new customer acquisition to guarantee run-rate >= 1,470 new buyers/month."
        }
    ])
    st.table(risk_df)
    
    st.write("---")
    
    # DOWNLOAD SECTION
    st.markdown("### 📥 Download Section: Implementation Deliverables & Roadmaps")
    st.markdown("Download project roadmaps, schedule tables, and executive strategy briefs for stakeholder presentations.")
    
    d_col1, d_col2, d_col3 = st.columns(3)
    
    # 1. Download Roadmap Markdown
    try:
        with open('retention_implementation_roadmap.md', 'r', encoding='utf-8') as f_md:
            roadmap_md_data = f_md.read()
    except Exception:
        roadmap_md_data = "# 12-Month Retention Roadmap\n\nReport data ready."
        
    with d_col1:
        st.download_button(
            label="📄 Download 12-Month Roadmap (Markdown)",
            data=roadmap_md_data,
            file_name="12_Month_Retention_Implementation_Roadmap.md",
            mime="text/markdown",
            use_container_width=True
        )
        st.caption("Complete 4-page equivalent strategy document with targets, milestones, and governance.")
        
    # 2. Download CSV Schedule
    try:
        with open('12_month_roadmap_schedule.csv', 'r', encoding='utf-8') as f_csv:
            roadmap_csv_data = f_csv.read()
    except Exception:
        roadmap_csv_data = "Quarter,Phase,Key Milestones\nQ1,Foundations,Deploy flows"
        
    with d_col2:
        st.download_button(
            label="📊 Download Roadmap Schedule (CSV)",
            data=roadmap_csv_data,
            file_name="12_Month_Roadmap_Schedule.csv",
            mime="text/csv",
            use_container_width=True
        )
        st.caption("Spreadsheet-ready phased milestones table for Project Management (Jira/Asana/Excel).")
        
    # 3. Download Architecture Specifications
    try:
        with open('ARCHITECTURE.md', 'r', encoding='utf-8') as f_arch:
            arch_data = f_arch.read()
    except Exception:
        arch_data = "# Retention Engine Architecture"
        
    with d_col3:
        st.download_button(
            label="🏗️ Download System Architecture (Markdown)",
            data=arch_data,
            file_name="Retention_System_Architecture.md",
            mime="text/markdown",
            use_container_width=True
        )
        st.caption("Technical 6-layer architecture specification, Mermaid diagrams, and data logic.")


# -------------------------------------------------------------
# TAB 8: GA4 DAILY WAR ROOM, TWO BOUNCE RATES & BREAK-EVEN
# -------------------------------------------------------------
with tab8:
    st.subheader("📊 GA4 Daily War Room, Two Bounce Rates & Break-Even Targeting")
    st.markdown("""
    Executive analytics module combining advanced web telemetry, direct response unit economics, 
    and anomaly detection for the Google Merchandise Store.
    """)
    
    st.markdown("""
    <div style="background:#e8f0fe; border-left:5px solid #1a73e8; padding:12px 18px; border-radius:8px; margin-bottom:20px;">
        <b style="color:#1a73e8;">Advanced Analytics Architecture:</b><br>
        <span style="font-size:0.9rem; color:#202124;">
        • <b>Dual Web Telemetry:</b> Dual-model bounce measurement (Classic Single-Page UA vs GA4 Engagement Model).<br>
        • <b>Targeting Unit Economics:</b> Break-Even Response Rate (<code>Cost / Value</code>), Decile-based cut-offs, and Subsidy Avoidance.<br>
        • <b>Telemetry War Room:</b> 4-week weekday baselining, Green/Amber/Red traffic lights, and Partner Check anomaly detection.
        </span>
    </div>
    """, unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 1. THE TWO BOUNCE RATES (CLASSIC UA vs GA4)
    # -------------------------------------------------------------
    st.markdown("### 1. The Two Bounce Rates: Classic UA vs GA4")
    st.markdown("""
    > *"Same store, two completely different numbers. Classic Bounce Rate says ~42% of traffic left immediately, while GA4 Bounce Rate says only ~11% bounced. Which one is right?"*
    """)
    
    t_all_classic = (filtered_sessions['page_views'] <= 1).mean() * 100
    t_all_ga4 = (1 - filtered_sessions['engaged']).mean() * 100
    
    t_new_mask = filtered_sessions['visitor_type'] == 'new'
    t_ret_mask = filtered_sessions['visitor_type'] == 'returning'
    
    t_new_classic = (filtered_sessions.loc[t_new_mask, 'page_views'] <= 1).mean() * 100 if t_new_mask.sum() > 0 else 0
    t_ret_classic = (filtered_sessions.loc[t_ret_mask, 'page_views'] <= 1).mean() * 100 if t_ret_mask.sum() > 0 else 0
    t_new_ga4 = (1 - filtered_sessions.loc[t_new_mask, 'engaged']).mean() * 100 if t_new_mask.sum() > 0 else 0
    t_ret_ga4 = (1 - filtered_sessions.loc[t_ret_mask, 'engaged']).mean() * 100 if t_ret_mask.sum() > 0 else 0

    br_col1, br_col2, br_col3, br_col4 = st.columns(4)
    with br_col1:
        st.markdown(f"""
        <div style="background:#ffffff; border-top:4px solid #ea4335; padding:14px; border-radius:8px; box-shadow:0 1px 4px rgba(0,0,0,0.08); text-align:center;">
            <div style="font-size:0.8rem; color:#5f6368; font-weight:600;">CLASSIC UA BOUNCE</div>
            <div style="font-size:1.8rem; font-weight:700; color:#ea4335;">{t_all_classic:.1f}%</div>
            <div style="font-size:0.75rem; color:#70757a;">Single-page sessions / Total sessions</div>
        </div>
        """, unsafe_allow_html=True)
    with br_col2:
        st.markdown(f"""
        <div style="background:#ffffff; border-top:4px solid #1a73e8; padding:14px; border-radius:8px; box-shadow:0 1px 4px rgba(0,0,0,0.08); text-align:center;">
            <div style="font-size:0.8rem; color:#5f6368; font-weight:600;">GA4 BOUNCE RATE</div>
            <div style="font-size:1.8rem; font-weight:700; color:#1a73e8;">{t_all_ga4:.1f}%</div>
            <div style="font-size:0.75rem; color:#70757a;">100% - Engagement Rate</div>
        </div>
        """, unsafe_allow_html=True)
    with br_col3:
        st.markdown(f"""
        <div style="background:#ffffff; border-top:4px solid #34a853; padding:14px; border-radius:8px; box-shadow:0 1px 4px rgba(0,0,0,0.08); text-align:center;">
            <div style="font-size:0.8rem; color:#5f6368; font-weight:600;">GA4 ENGAGEMENT RATE</div>
            <div style="font-size:1.8rem; font-weight:700; color:#34a853;">{100 - t_all_ga4:.1f}%</div>
            <div style="font-size:0.75rem; color:#70757a;">>10s, 2+ pages, or converted</div>
        </div>
        """, unsafe_allow_html=True)
    with br_col4:
        delta_spread = t_all_classic - t_all_ga4
        st.markdown(f"""
        <div style="background:#ffffff; border-top:4px solid #f9ab00; padding:14px; border-radius:8px; box-shadow:0 1px 4px rgba(0,0,0,0.08); text-align:center;">
            <div style="font-size:0.8rem; color:#5f6368; font-weight:600;">MEASUREMENT SPREAD</div>
            <div style="font-size:1.8rem; font-weight:700; color:#f9ab00;">{delta_spread:+.1f}% pts</div>
            <div style="font-size:0.75rem; color:#70757a;">Difference between definitions</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    
    # Visual Comparison by Segment
    br_df = pd.DataFrame([
        {"Visitor Group": "All Sessions", "Metric": "Classic UA Bounce", "Rate (%)": t_all_classic},
        {"Visitor Group": "All Sessions", "Metric": "GA4 Bounce", "Rate (%)": t_all_ga4},
        {"Visitor Group": "New Visitors", "Metric": "Classic UA Bounce", "Rate (%)": t_new_classic},
        {"Visitor Group": "New Visitors", "Metric": "GA4 Bounce", "Rate (%)": t_new_ga4},
        {"Visitor Group": "Returning Visitors", "Metric": "Classic UA Bounce", "Rate (%)": t_ret_classic},
        {"Visitor Group": "Returning Visitors", "Metric": "GA4 Bounce", "Rate (%)": t_ret_ga4},
    ])
    
    fig_bounce = px.bar(
        br_df,
        x="Visitor Group",
        y="Rate (%)",
        color="Metric",
        barmode="group",
        color_discrete_map={"Classic UA Bounce": "#ea4335", "GA4 Bounce": "#1a73e8"},
        title="Side-by-Side: Classic Bounce Rate (Page Views ≤ 1) vs GA4 Bounce Rate (Non-Engaged)",
        text="Rate (%)"
    )
    fig_bounce.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig_bounce.update_layout(template="plotly_white", height=350, yaxis_range=[0, 60])
    st.plotly_chart(fig_bounce, use_container_width=True)

    with st.expander("📖 Architectural Deep Dive: Why the numbers diverge & when to use each", expanded=True):
        st.markdown("""
        | Dimension | Classic Universal Analytics Bounce Rate | GA4 Bounce Rate (Google Analytics 4) |
        | :--- | :--- | :--- |
        | **Definition** | Percentage of sessions with **exactly 1 page view** (`page_views <= 1`). | Percentage of sessions that were **NOT engaged** (`100% - Engagement Rate`). |
        | **Engaged Criteria** | Ignored dwell time. If visitor didn't click to Page 2, it was marked a bounce. | Session lasting **> 10 seconds**, having **2+ page views**, OR containing a **conversion event**. |
        | **Reading a Blog/Product** | If a user spent 4 minutes reading a single product description and left, **Classic counts it as a 100% bounce**. | GA4 recognizes the 4-minute stay (>10s) and marks it as **ENGAGED (0% bounce)**. |
        | **Store Baseline** | **42.3%** across 360,129 sessions. | **11.1%** across 360,129 sessions. |
        | **Executive Use Case** | Use for **landing page navigation friction** (did the visitor explore deeper?). | Use for **true audience attention and commercial interest** (did they engage?). |
        """)

    st.write("---")

    # -------------------------------------------------------------
    # 2. BREAK-EVEN RESPONSE RATE & TARGETING DECILES
    # -------------------------------------------------------------
    st.markdown("### 2. Targeting Economics & Break-Even Response Rate")
    st.markdown("""
    In direct retention marketing, contacting customers is not free. 
    Foundational unit economics establish the break-even rule:
    $$\\text{Break-Even Response Rate } (BE) = \\frac{\\text{Cost per contact } (C)}{\\text{Value per conversion / Margin } (V)}$$
    """)

    be_col_input, be_col_calc = st.columns([1, 1])

    with be_col_input:
        st.markdown("##### Campaign Parameters")
        c_cost = st.slider("Cost per contact / touch ($C)", min_value=0.05, max_value=5.00, value=0.25, step=0.05,
                           help="Industry benchmarks: Automated email ≈ $0.05-$0.25, SMS ≈ $0.15-$0.50, Direct Mail/Paid Retargeting ≈ $1.50-$5.00")
        c_margin_pct = st.slider("Gross Margin %", min_value=20, max_value=80, value=50, step=5,
                                 help="Product gross margin percentage on repeat purchases.")
        c_aov_base = st.number_input("Target Order Value ($)", min_value=30.0, max_value=150.0, value=float(cur_aov), step=5.0,
                                     help="Baseline AOV floor is $68.60.")

    v_val = c_aov_base * (c_margin_pct / 100.0)
    be_rate = (c_cost / v_val) * 100.0 if v_val > 0 else 0.0

    with be_col_calc:
        st.markdown("##### Live Break-Even Economics")
        st.markdown(f"""
        <div style="background:#f8f9fa; border:1px solid #dadce0; border-radius:10px; padding:16px;">
            <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
                <span style="color:#5f6368;">Margin Contribution per Order (V):</span>
                <b>${v_val:.2f}</b>
            </div>
            <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
                <span style="color:#5f6368;">Cost per Touch (C):</span>
                <b>${c_cost:.2f}</b>
            </div>
            <hr style="margin:8px 0; border:0; border-top:1px solid #dadce0;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <span style="font-weight:600; color:#202124;">Break-Even Response Rate (BE):</span>
                <span style="font-size:1.4rem; font-weight:700; color:#1a73e8;">{be_rate:.2f}%</span>
            </div>
            <div style="font-size:0.82rem; color:#5f6368;">
                Formula: <code>${c_cost:.2f} ÷ ${v_val:.2f} = {be_rate:.2f}%</code>.
                Any customer segment with predicted response probability <b>p &gt; {be_rate:.2f}%</b> yields positive ROI.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("##### Decile-Based Retention Targeting Table & Cut-Off Model")
    
    # Model 10 Deciles of First-Time Buyers based on RFM predictive response rates
    deciles = []
    base_response_curve = [18.5, 12.4, 8.8, 6.2, 4.5, 3.1, 2.0, 1.2, 0.7, 0.3]
    total_campaign_audience = 4057  # First-time buyers in dataset
    decile_size = int(total_campaign_audience / 10)
    
    cum_profit = 0.0
    for idx, p_resp in enumerate(base_response_curve, 1):
        expected_buyers = decile_size * (p_resp / 100.0)
        decile_cost = decile_size * c_cost
        decile_rev = expected_buyers * c_aov_base
        decile_margin = expected_buyers * v_val
        net_profit = decile_margin - decile_cost
        cum_profit += max(0, net_profit) if p_resp >= be_rate else 0
        action = "✅ TARGET (Profitable)" if p_resp >= be_rate else "⛔ CUT OFF (Unprofitable)"
        
        deciles.append({
            "Decile": f"Decile {idx}",
            "Audience Size": f"{decile_size:,}",
            "Expected Response (p)": f"{p_resp:.1f}%",
            "Expected Repeat Orders": f"{expected_buyers:.0f}",
            "Contact Cost": f"${decile_cost:,.0f}",
            "Margin Generated": f"${decile_margin:,.0f}",
            "Net Profit (Margin - Cost)": f"${net_profit:+,.0f}",
            "Decision Rule (p > BE)": action
        })
        
    decile_df = pd.DataFrame(deciles)
    st.dataframe(decile_df, use_container_width=True, hide_index=True)
    
    st.markdown(f"""
    <div style="background:#e6f4ea; border-left:5px solid #137333; padding:12px; border-radius:6px; font-size:0.88rem; color:#137333;">
        <b>🎯 Decile Optimization Cut-Off Takeaway:</b> By stopping outreach at deciles where <code>p &lt; BE ({be_rate:.2f}%)</code>, 
        the store eliminates wasted ad spend and secures <b>${cum_profit:,.0f} in Net Incremental Campaign Profit</b>.
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.markdown("##### Subsidy Avoidance Equation & Margin Defense")
    st.markdown("""
    A classic pitfall in repeat customer marketing is **subsidizing customers who would have bought anyway**.
    The exact incremental profit equation:
    $$\\text{Net Profit} = (\\text{Incremental Buyers} \\times V) - (\\text{Bought Anyway} \\times \\text{Discount})$$
    """)
    st.info(f"""
    🛡️ **Why Our Architecture Uses a ${rec_threshold}+ Cart Minimum:**
    If we offer a blanket $12 coupon without a threshold, 120 baseline repeat buyers collect $1,440 in subsidies.
    By enforcing a **${rec_threshold}+ threshold** (higher than the $68.60 AOV baseline), we force the customer to add +1 basket item, 
    ensuring margin expansion covers the discount cost completely!
    """)

    st.write("---")

    # -------------------------------------------------------------
    # 3. GA4 DAILY WAR ROOM & PARTNER CHECKS
    # -------------------------------------------------------------
    st.markdown("### 3. GA4 Daily War Room & Partner Checks")
    st.markdown("""
    How leading e-commerce teams structure their **Daily Morning War Room Telemetry**:
    - **Baseline:** Compare yesterday's performance against the **same weekday average over the last 4 weeks**.
    - **Traffic Light Rules:**
      - 🟢 **Green (≤ 30%):** Normal daily operational variance.
      - 🟡 **Amber (> 30% with Partner):** Real commercial swing (marketing campaign, flash sale, seasonal demand).
      - 🔴 **Red (Sharp change WITHOUT Partner):** Instrumentation failure, broken tracking tag, or bot attack.
    """)

    scenario = st.selectbox(
        "Select Daily War Room Scenario to Inspect:",
        [
            "1. Normal Trading Tuesday (Green Status across all metrics)",
            "2. Broken Purchase Tag on Checkout (Red Alert: Revenue collapses, Sessions normal)",
            "3. Re-Engagement Email Surge (Amber: Sessions +45%, Purchases +42% in lockstep)",
            "4. Bot Traffic Attack (Red Alert: Sessions +120%, Purchases 0%, Bounce 98%)"
        ]
    )

    if "Normal Trading" in scenario:
        war_data = [
            {"Metric": "Sessions", "Yesterday": "1,220", "4-Wk Tuesday Normal": "1,200", "Change": "+1.7%", "Partner Metric": "Users (1,140 vs 1,120: +1.8%)", "Light": "🟢 GREEN", "Diagnostic": "Normal operational variance."},
            {"Metric": "Revenue ($)", "Yesterday": "$1,290", "4-Wk Tuesday Normal": "$1,250", "Change": "+3.2%", "Partner Metric": "Purchases (18 vs 18: 0.0%)", "Light": "🟢 GREEN", "Diagnostic": "Revenue and orders moving in lockstep."},
            {"Metric": "Repeat Purchases", "Yesterday": "4", "4-Wk Tuesday Normal": "4", "Change": "0.0%", "Partner Metric": "Returning Visitors (335 vs 330: +1.5%)", "Light": "🟢 GREEN", "Diagnostic": "Healthy Day 3-7 cadence intercept."}
        ]
    elif "Broken Purchase Tag" in scenario:
        war_data = [
            {"Metric": "Sessions", "Yesterday": "1,195", "4-Wk Tuesday Normal": "1,200", "Change": "-0.4%", "Partner Metric": "Users (1,110 vs 1,120: -0.9%)", "Light": "🟢 GREEN", "Diagnostic": "Traffic completely healthy and normal."},
            {"Metric": "Revenue ($)", "Yesterday": "$180", "4-Wk Tuesday Normal": "$1,250", "Change": "-85.6%", "Partner Metric": "Purchases (2 vs 18: -88.9%)", "Light": "🔴 RED", "Diagnostic": "PARTNER CHECK FAILED: Revenue plummeted while sessions stayed normal. GTM purchase event tag or payment gateway webhook broken!"},
            {"Metric": "Repeat Purchases", "Yesterday": "0", "4-Wk Tuesday Normal": "4", "Change": "-100.0%", "Partner Metric": "Returning Visitors (328 vs 330: -0.6%)", "Light": "🔴 RED", "Diagnostic": "Zero repeat purchases tracked despite normal returning visitors. Immediate triage required."}
        ]
    elif "Re-Engagement Email Surge" in scenario:
        war_data = [
            {"Metric": "Sessions", "Yesterday": "1,740", "4-Wk Tuesday Normal": "1,200", "Change": "+45.0%", "Partner Metric": "Users (1,630 vs 1,120: +45.5%)", "Light": "🟡 AMBER", "Diagnostic": "Real traffic surge confirmed by partner metric Users moving in lockstep."},
            {"Metric": "Revenue ($)", "Yesterday": "$1,820", "4-Wk Tuesday Normal": "$1,250", "Change": "+45.6%", "Partner Metric": "Purchases (26 vs 18: +44.4%)", "Light": "🟡 AMBER", "Diagnostic": "Legitimate revenue expansion: purchases increased proportionally with sessions."},
            {"Metric": "Repeat Purchases", "Yesterday": "9", "4-Wk Tuesday Normal": "4", "Change": "+125.0%", "Partner Metric": "Day 3-7 Automated Trigger Sent", "Light": "🟡 AMBER", "Diagnostic": "Day 3-7 re-engagement cadence intercepted high-intent buyers before the 8-day cliff."}
        ]
    else:
        war_data = [
            {"Metric": "Sessions", "Yesterday": "2,640", "4-Wk Tuesday Normal": "1,200", "Change": "+120.0%", "Partner Metric": "Users (1,210 vs 1,120: +8.0%)", "Light": "🔴 RED", "Diagnostic": "PARTNER CHECK FAILED: Sessions exploded +120% but Users only moved +8%. Single IP bot script creating phantom sessions."},
            {"Metric": "Revenue ($)", "Yesterday": "$1,210", "4-Wk Tuesday Normal": "$1,250", "Change": "-3.2%", "Partner Metric": "Purchases (17 vs 18: -5.5%)", "Light": "🟢 GREEN", "Diagnostic": "Actual buyer revenue unaffected by bot traffic."},
            {"Metric": "GA4 Bounce Rate", "Yesterday": "94.2%", "4-Wk Tuesday Normal": "11.1%", "Change": "+83.1% pts", "Partner Metric": "Average Engagement Duration (1.2s vs 85s)", "Light": "🔴 RED", "Diagnostic": "Non-human scraping traffic. Implement Cloudflare/GTM bot exclusion filter."}
        ]

    st.table(pd.DataFrame(war_data))
    
    st.markdown("""
    <div style="background:#ffffff; border:1px solid #dadce0; border-radius:8px; padding:14px; font-size:0.85rem; color:#3c4043;">
        <b>Standard GA4 War Room Partner Metric Check-Pairs:</b><br>
        1. <code>Revenue ($)</code> ⟷ <code>Transactions / Purchases</code> (If revenue changes, transactions must change proportionally).<br>
        2. <code>Sessions</code> ⟷ <code>Users</code> (If sessions surge without users, investigate bot spam or session timeout glitches).<br>
        3. <code>Add to Carts</code> ⟷ <code>Purchases / E-commerce Conversion Rate</code> (If carts surge but purchases flatline, checkout step is broken).
    </div>
    """, unsafe_allow_html=True)
