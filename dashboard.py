import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="ERCOT Congestion Risk Scorer | Paces Demo",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.hero-container {
    background: linear-gradient(135deg, #0f2749 0%, #1a3a5c 50%, #1e5799 100%);
    border-radius: 16px; padding: 2.5rem 3rem; margin-bottom: 2rem; color: white;
}
.hero-title { font-size: 2.2rem; font-weight: 700; margin-bottom: 0.4rem; letter-spacing: -0.5px; }
.hero-sub { font-size: 1rem; opacity: 0.8; margin-bottom: 1.5rem; }
.hero-tags { display: flex; gap: 10px; flex-wrap: wrap; }
.hero-tag {
    background: rgba(255,255,255,0.15); border-radius: 20px;
    padding: 4px 14px; font-size: 0.8rem; font-weight: 500;
}
.metric-card {
    background: white; border-radius: 12px; padding: 1.2rem 1.5rem;
    border: 1px solid #e8ecf0; box-shadow: 0 1px 4px rgba(0,0,0,0.06);
    margin-bottom: 1rem;
}
.metric-label { font-size: 0.75rem; font-weight: 600; color: #8896a5; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px; }
.metric-value { font-size: 1.8rem; font-weight: 700; color: #0f2749; line-height: 1.1; }
.metric-sub { font-size: 0.8rem; color: #8896a5; margin-top: 3px; }
.section-title { font-size: 1.1rem; font-weight: 600; color: #0f2749; margin: 1.2rem 0 0.8rem; }
.risk-badge-high   { background:#fde8e8; color:#b91c1c; padding:3px 12px; border-radius:20px; font-size:0.8rem; font-weight:600; display:inline-block; }
.risk-badge-medium { background:#fef3c7; color:#92400e; padding:3px 12px; border-radius:20px; font-size:0.8rem; font-weight:600; display:inline-block; }
.risk-badge-low    { background:#dcfce7; color:#166534; padding:3px 12px; border-radius:20px; font-size:0.8rem; font-weight:600; display:inline-block; }
.insight-card {
    background: #f0f7ff; border-left: 4px solid #2196F3;
    border-radius: 0 10px 10px 0; padding: 0.9rem 1.2rem;
    margin: 0.6rem 0; font-size: 0.88rem; color: #1a3a5c; line-height: 1.6;
}
.warning-card {
    background: #fff8e6; border-left: 4px solid #f59e0b;
    border-radius: 0 10px 10px 0; padding: 0.9rem 1.2rem;
    margin: 0.6rem 0; font-size: 0.88rem; color: #78350f; line-height: 1.6;
}
.danger-card {
    background: #fef2f2; border-left: 4px solid #ef4444;
    border-radius: 0 10px 10px 0; padding: 0.9rem 1.2rem;
    margin: 0.6rem 0; font-size: 0.88rem; color: #7f1d1d; line-height: 1.6;
}
.success-card {
    background: #f0fdf4; border-left: 4px solid #22c55e;
    border-radius: 0 10px 10px 0; padding: 0.9rem 1.2rem;
    margin: 0.6rem 0; font-size: 0.88rem; color: #14532d; line-height: 1.6;
}
.advisor-output {
    background: white; border-radius: 14px; padding: 2rem;
    border: 1.5px solid #e2e8f0; box-shadow: 0 4px 20px rgba(0,0,0,0.07);
    margin-top: 1.5rem;
}
.advisor-title { font-size: 1.3rem; font-weight: 700; color: #0f2749; margin-bottom: 0.3rem; }
.advisor-sub { font-size: 0.85rem; color: #8896a5; margin-bottom: 1.5rem; }
.score-ring-container { text-align: center; padding: 1rem; }
.roadmap-step {
    display: flex; gap: 12px; margin-bottom: 12px; align-items: flex-start;
    background: #f8fafc; border-radius: 10px; padding: 12px 16px;
}
.step-number {
    width: 26px; height: 26px; border-radius: 50%; background: #0f2749;
    color: white; font-size: 0.75rem; font-weight: 700;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.step-text { font-size: 0.87rem; color: #334155; line-height: 1.5; }
.tab-container { margin-top: 1rem; }
.footer {
    text-align: center; padding: 2rem; color: #94a3b8; font-size: 0.8rem;
    border-top: 1px solid #e8ecf0; margin-top: 3rem;
}
.divider { border: none; border-top: 1px solid #e8ecf0; margin: 1.5rem 0; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# DATA GENERATION
# ═══════════════════════════════════════════════════════════════
@st.cache_data
def generate_all_data():
    np.random.seed(42)
    dates  = pd.date_range('2024-01-01', '2024-12-31 23:00', freq='h')
    n      = len(dates)
    hours  = dates.hour
    months = dates.month

    seasonal = 8  * np.sin(2 * np.pi * (months - 1) / 12 - np.pi / 2)
    diurnal  = 6  * np.sin(2 * np.pi * (hours - 6)  / 24)
    spikes   = np.where(
        pd.Series(months).isin([7,8]).values &
        pd.Series(hours).isin([14,15,16,17]).values &
        (np.random.rand(n) > 0.97),
        np.random.uniform(200, 600, n), 0
    )
    hub = np.clip(32 + seasonal + diurnal + np.random.normal(0, 4, n) + spikes, -10, 9000)

    nodes_def = {
        'LZ_WEST':       {'region':'West Texas',   'type':'Wind Zone',   'base':-6.5,  'ws':-8.0,  'ls':0.5,  'lat':31.8, 'lon':-102.4},
        'WTG_PERMIAN_1': {'region':'West Texas',   'type':'Wind Node',   'base':-9.2,  'ws':-12.0, 'ls':0.3,  'lat':31.5, 'lon':-103.1},
        'WTG_PANHANDLE': {'region':'West Texas',   'type':'Wind Node',   'base':-7.8,  'ws':-10.5, 'ls':0.2,  'lat':35.2, 'lon':-101.8},
        'SOLAR_MIDLAND': {'region':'West Texas',   'type':'Solar Node',  'base':-8.5,  'ws':-6.0,  'ls':0.4,  'lat':31.9, 'lon':-102.1},
        'SOLAR_ABILENE': {'region':'North Texas',  'type':'Solar Node',  'base':-5.2,  'ws':-5.5,  'ls':0.6,  'lat':32.4, 'lon':-99.7},
        'LZ_NORTH':      {'region':'North Texas',  'type':'Load Zone',   'base': 1.1,  'ws': 0.5,  'ls':1.8,  'lat':33.2, 'lon':-97.1},
        'LZ_HOUSTON':    {'region':'Houston',      'type':'Load Zone',   'base': 3.2,  'ws': 0.2,  'ls':4.5,  'lat':29.7, 'lon':-95.4},
        'LZ_SOUTH':      {'region':'South Texas',  'type':'Load Zone',   'base': 2.1,  'ws': 0.8,  'ls':2.2,  'lat':28.0, 'lon':-97.5},
        'SOLAR_LAREDO':  {'region':'South Texas',  'type':'Solar Node',  'base':-3.8,  'ws':-3.0,  'ls':0.9,  'lat':27.5, 'lon':-99.5},
    }

    wind_f = np.clip(0.5 + 0.4*np.sin(2*np.pi*hours/24+np.pi) + 0.2*np.sin(2*np.pi*months/12) + np.random.normal(0,.15,n), 0,1)
    load_f = np.clip(0.5 + 0.3*np.sin(2*np.pi*(hours-14)/24) + 0.2*np.sin(2*np.pi*(months-7)/12) + np.random.normal(0,.1,n), 0,1)

    spp = {'datetime':dates, 'HB_HOUSTON':hub, 'month':months, 'hour':hours}
    for nd, p in nodes_def.items():
        basis = p['base'] + p['ws']*wind_f + p['ls']*load_f + np.random.normal(0,1.5,n)
        spp[nd] = hub + basis
    spp_df = pd.DataFrame(spp)

    constraints_def = [
        {'name':'CCTS_ODESSA_345',    'region':'West TX',  'prob':0.28, 'ph':list(range(10,20)), 'pm':list(range(4,10)),  'aff':['LZ_WEST','WTG_PERMIAN_1','SOLAR_MIDLAND'],  'desc':'Major 345kV export corridor from Permian Basin'},
        {'name':'CCTS_STANTON_WCTE',  'region':'West TX',  'prob':0.22, 'ph':list(range(0,8)),   'pm':list(range(3,11)),  'aff':['LZ_WEST','WTG_PANHANDLE','WTG_PERMIAN_1'],  'desc':'West Texas wind export — overnight constraint'},
        {'name':'TRANS_PECOS_LOOP',   'region':'West TX',  'prob':0.18, 'ph':list(range(8,18)),  'pm':list(range(4,9)),   'aff':['WTG_PERMIAN_1','SOLAR_MIDLAND'],             'desc':'Trans-Pecos transmission loop thermal limit'},
        {'name':'JACINTO_IMPORT_138', 'region':'Houston',  'prob':0.15, 'ph':list(range(13,20)), 'pm':[6,7,8,9],          'aff':['LZ_HOUSTON'],                                'desc':'Houston import constraint — summer afternoons'},
        {'name':'BAYTOWN_N1_345',     'region':'Houston',  'prob':0.09, 'ph':list(range(14,19)), 'pm':[7,8],              'aff':['LZ_HOUSTON'],                                'desc':'Baytown N-1 contingency — peak summer'},
        {'name':'ABILENE_SOLAR_XFMR', 'region':'North TX', 'prob':0.14, 'ph':list(range(9,17)),  'pm':list(range(3,10)),  'aff':['SOLAR_ABILENE','LZ_NORTH'],                  'desc':'Abilene area solar transformer thermal limit'},
        {'name':'LAREDO_138_IMPORT',  'region':'South TX', 'prob':0.08, 'ph':list(range(12,20)), 'pm':[6,7,8],            'aff':['SOLAR_LAREDO','LZ_SOUTH'],                   'desc':'Laredo 138kV import constraint'},
    ]

    records = []
    for _, row in spp_df.iterrows():
        for c in constraints_def:
            hb = 1.6 if row['hour'] in c['ph'] else 1.0
            mb = 1.5 if row['month'] in c['pm'] else 0.7
            if np.random.rand() < min(c['prob']*hb*mb, 0.85):
                records.append({
                    'datetime': row['datetime'], 'month': row['month'], 'hour': row['hour'],
                    'constraint_name': c['name'], 'region': c['region'], 'desc': c['desc'],
                    'shadow_price': round(np.random.uniform(8,35)*hb*(1+0.3*np.random.rand()), 2),
                    'affected_nodes': ','.join(c['aff'])
                })
    cdf = pd.DataFrame(records)
    return spp_df, cdf, nodes_def, constraints_def

@st.cache_data
def compute_risk_scores(spp_df, cdf):
    node_cols = [c for c in spp_df.columns if c not in ['datetime','month','hour','HB_HOUSTON']]
    total_hours = len(spp_df)

    cm = (cdf.groupby(['constraint_name','region','desc'])
          .agg(binding_hours=('shadow_price','count'),
               avg_shadow=('shadow_price','mean'),
               p90_shadow=('shadow_price', lambda x: x.quantile(0.9)),
               max_shadow=('shadow_price','max'))
          .reset_index())
    cm['binding_pct']    = (cm['binding_hours'] / total_hours * 100).round(1)
    cm['expected_cost']  = (cm['avg_shadow'] * cm['binding_hours']).round(0)
    cm = cm.sort_values('expected_cost', ascending=False)

    node_exposure = {n: 0 for n in node_cols}
    for _, row in cm.iterrows():
        aff = cdf[cdf['constraint_name']==row['constraint_name']]['affected_nodes'].iloc[0].split(',')
        for nd in aff:
            if nd in node_exposure:
                node_exposure[nd] += row['expected_cost']

    basis_records = []
    for nd in node_cols:
        b = spp_df[nd] - spp_df['HB_HOUSTON']
        basis_records.append({
            'node': nd,
            'avg_basis':          round(b.mean(), 2),
            'median_basis':       round(b.median(), 2),
            'p10_basis':          round(b.quantile(0.10), 2),
            'pct_hours_negative': round((b < 0).mean()*100, 1),
            'neg_price_pct':      round((spp_df[nd] < 0).mean()*100, 2),
            'avg_node_price':     round(spp_df[nd].mean(), 2),
            'constraint_exposure': node_exposure[nd],
        })
    rdf = pd.DataFrame(basis_records)

    def norm(s, invert=False):
        mn, mx = s.min(), s.max()
        if mx == mn: return pd.Series([0.5]*len(s), index=s.index)
        n = (s - mn)/(mx - mn)
        return 1-n if invert else n

    rdf['basis_score']      = norm(-rdf['avg_basis'])
    rdf['freq_score']       = norm(rdf['pct_hours_negative'])
    rdf['constraint_score'] = norm(rdf['constraint_exposure'])
    rdf['neg_price_score']  = norm(rdf['neg_price_pct'])
    rdf['risk_score'] = (
        0.35*rdf['basis_score'] + 0.25*rdf['constraint_score'] +
        0.25*rdf['freq_score']  + 0.15*rdf['neg_price_score']
    ) * 100
    return rdf.sort_values('risk_score', ascending=False).reset_index(drop=True), cm

spp_df, cdf, nodes_def, constraints_def = generate_all_data()
risk_df, cm = compute_risk_scores(spp_df, cdf)
node_cols = [c for c in spp_df.columns if c not in ['datetime','month','hour','HB_HOUSTON']]
MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

def risk_badge(score):
    if score > 65: return f'<span class="risk-badge-high">🔴 HIGH RISK ({score:.0f}/100)</span>'
    if score > 40: return f'<span class="risk-badge-medium">🟡 MODERATE ({score:.0f}/100)</span>'
    return f'<span class="risk-badge-low">🟢 LOW RISK ({score:.0f}/100)</span>'

def risk_color(score):
    if score > 65: return '#ef4444'
    if score > 40: return '#f59e0b'
    return '#22c55e'

# ═══════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚡ Paces Congestion Tool")
    st.markdown("*ERCOT Market · 2024 Data*")
    st.divider()
    st.markdown("### 🏗️ Project Parameters")
    capacity_mw     = st.slider("Capacity (MW)", 50, 500, 200, 25)
    capacity_factor = st.slider("Capacity Factor (%)", 15, 40, 25, 1) / 100
    ppa_price       = st.slider("Hub PPA Price ($/MWh)", 20, 60, 35, 1)
    annual_mwh      = capacity_mw * capacity_factor * 8760
    st.markdown(f"*Annual generation: {annual_mwh:,.0f} MWh*")
    st.divider()
    st.markdown("### 🎚️ Score Weights")
    w_basis      = st.slider("Basis weight",      0, 100, 35, 5) / 100
    w_constraint = st.slider("Constraint weight", 0, 100, 25, 5) / 100
    w_freq       = st.slider("Frequency weight",  0, 100, 25, 5) / 100
    w_neg        = st.slider("Neg price weight",  0, 100, 15, 5) / 100
    total_w = w_basis + w_constraint + w_freq + w_neg
    if abs(total_w - 1.0) > 0.05:
        st.warning(f"Weights sum to {total_w:.0%}")
    st.divider()
    st.markdown("### 🔍 Node Deep-Dive")
    selected_node = st.selectbox("Select node", risk_df['node'].tolist())
    st.divider()
    st.markdown("*Built by Aadithya Santhanakrishnan*")
    st.markdown("*Demo for Paces interview*")

# Recompute with custom weights
risk_df['risk_score'] = (
    w_basis*risk_df['basis_score'] + w_constraint*risk_df['constraint_score'] +
    w_freq*risk_df['freq_score']   + w_neg*risk_df['neg_price_score']
) * 100
risk_df = risk_df.sort_values('risk_score', ascending=False).reset_index(drop=True)

# ═══════════════════════════════════════════════════════════════
# HERO
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-container">
    <div class="hero-title">⚡ ERCOT Congestion Risk Scorer</div>
    <div class="hero-sub">Early-stage siting analysis · Binding constraint history · Node risk scores · Revenue impact · Project siting advisor</div>
    <div class="hero-tags">
        <span class="hero-tag">ERCOT Market</span>
        <span class="hero-tag">2024 Full Year</span>
        <span class="hero-tag">9 Nodes</span>
        <span class="hero-tag">7 Constraints</span>
        <span class="hero-tag">8,760 Hours</span>
        <span class="hero-tag">Hub-to-Node Basis</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
# TABS
# ═══════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Market Overview",
    "🗺️ Node Risk Scores",
    "⚡ Constraint Analysis",
    "🔍 Node Deep Dive",
    "🎯 Siting Advisor"
])

# ═══════════════════════════════════════
# TAB 1 — MARKET OVERVIEW
# ═══════════════════════════════════════
with tab1:
    st.markdown('<div class="section-title">2024 ERCOT Market Snapshot</div>', unsafe_allow_html=True)

    c1,c2,c3,c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Avg Hub Price</div>
            <div class="metric-value">${spp_df['HB_HOUSTON'].mean():.1f}</div>
            <div class="metric-sub">$/MWh · HB_HOUSTON</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Total Binding Events</div>
            <div class="metric-value">{len(cdf):,}</div>
            <div class="metric-sub">constraint-hours in 2024</div></div>""", unsafe_allow_html=True)
    with c3:
        worst = risk_df.iloc[0]
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Highest Risk Node</div>
            <div class="metric-value">{worst['node']}</div>
            <div class="metric-sub">Score: {worst['risk_score']:.0f}/100</div></div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Worst Avg Basis</div>
            <div class="metric-value">${risk_df['avg_basis'].min():.1f}</div>
            <div class="metric-sub">$/MWh vs hub · most congested</div></div>""", unsafe_allow_html=True)

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-title">Hub Price — Monthly Distribution</div>', unsafe_allow_html=True)
        monthly_hub = spp_df.groupby('month')['HB_HOUSTON'].agg(['mean','std','min','max']).reset_index()
        monthly_hub['month_name'] = MONTHS
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=monthly_hub['month_name'], y=monthly_hub['mean']+monthly_hub['std'],
            fill=None, mode='lines', line_color='rgba(33,150,243,0)', showlegend=False))
        fig.add_trace(go.Scatter(
            x=monthly_hub['month_name'], y=monthly_hub['mean']-monthly_hub['std'],
            fill='tonexty', mode='lines', line_color='rgba(33,150,243,0)',
            fillcolor='rgba(33,150,243,0.15)', name='±1 Std Dev'))
        fig.add_trace(go.Scatter(
            x=monthly_hub['month_name'], y=monthly_hub['mean'],
            mode='lines+markers', line=dict(color='#2196F3', width=2.5),
            marker=dict(size=7), name='Avg Price'))
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=10,b=40),
            plot_bgcolor='white', paper_bgcolor='white',
            yaxis_title='$/MWh', legend=dict(orientation='h', y=-0.25))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Node Price vs Hub — Annual Average</div>', unsafe_allow_html=True)
        node_avgs = pd.DataFrame({
            'node': node_cols,
            'avg_price': [spp_df[n].mean() for n in node_cols],
            'avg_basis': [round((spp_df[n]-spp_df['HB_HOUSTON']).mean(), 2) for n in node_cols]
        }).sort_values('avg_basis')
        colors = ['#ef4444' if v < -5 else '#f59e0b' if v < 0 else '#22c55e' for v in node_avgs['avg_basis']]
        fig2 = go.Figure(go.Bar(
            x=node_avgs['avg_basis'], y=node_avgs['node'],
            orientation='h', marker_color=colors,
            text=[f'${v:+.1f}' for v in node_avgs['avg_basis']],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Basis: $%{x:.2f}/MWh<extra></extra>'))
        fig2.add_vline(x=0, line_color='#334155', line_width=1.5)
        fig2.update_layout(height=300, margin=dict(l=10,r=60,t=10,b=40),
            plot_bgcolor='white', paper_bgcolor='white',
            xaxis_title='Avg Basis vs HB_HOUSTON ($/MWh)',
            yaxis=dict(autorange='reversed'))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-title">Monthly Basis Heatmap — All Nodes vs Hub ($/MWh)</div>', unsafe_allow_html=True)
    hm = {}
    for nd in node_cols:
        hm[nd] = (spp_df[nd] - spp_df['HB_HOUSTON']).groupby(spp_df['month']).mean().values
    hm_df = pd.DataFrame(hm, index=MONTHS).T
    fig3 = px.imshow(hm_df, color_continuous_scale='RdYlGn', zmin=-15, zmax=8,
        text_auto='.1f', aspect='auto', labels=dict(color='$/MWh'))
    fig3.update_layout(height=320, margin=dict(l=10,r=10,t=10,b=10),
        coloraxis_colorbar=dict(title='$/MWh', thickness=14))
    fig3.update_traces(textfont_size=9)
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("""<div class="insight-card">
    💡 <strong>Key insight:</strong> West Texas nodes (LZ_WEST, WTG_PERMIAN_1, SOLAR_MIDLAND) show persistent negative basis 
    year-round driven by chronic export constraints on the Odessa and Stanton corridors. Houston nodes show positive basis 
    during summer peak driven by load pocket constraints — favorable for load-serving entities but signals import congestion risk.
    </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════
# TAB 2 — NODE RISK SCORES
# ═══════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">Node Congestion Risk Scores</div>', unsafe_allow_html=True)
    st.markdown("*Composite score combining hub-to-node basis, constraint exposure, negative price frequency, and binding hours. Higher = more congestion risk for a project sited at that node.*")

    col1, col2 = st.columns([3,2])
    with col1:
        colors = [risk_color(s) for s in risk_df['risk_score']]
        fig = go.Figure(go.Bar(
            x=risk_df['risk_score'], y=risk_df['node'],
            orientation='h', marker_color=colors,
            text=[f"{s:.0f}" for s in risk_df['risk_score']],
            textposition='outside',
            hovertemplate='<b>%{y}</b><br>Risk Score: %{x:.1f}/100<br>Avg Basis: $' +
                risk_df['avg_basis'].round(1).astype(str) + '/MWh<extra></extra>'))
        fig.add_vline(x=50, line_dash='dot', line_color='#94a3b8', opacity=0.7,
            annotation_text="Medium threshold", annotation_position="top")
        fig.add_vline(x=65, line_dash='dot', line_color='#ef4444', opacity=0.5,
            annotation_text="High threshold", annotation_position="top")
        fig.update_layout(height=400, margin=dict(l=10,r=60,t=30,b=40),
            xaxis=dict(range=[0,120], title='Risk Score (0=safe · 100=high risk)'),
            plot_bgcolor='white', paper_bgcolor='white',
            yaxis=dict(autorange='reversed'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Score Components</div>', unsafe_allow_html=True)
        for _, row in risk_df.iterrows():
            with st.expander(f"{row['node']} — {row['risk_score']:.0f}/100"):
                components = {
                    'Basis score':      row['basis_score']*100,
                    'Constraint score': row['constraint_score']*100,
                    'Frequency score':  row['freq_score']*100,
                    'Neg price score':  row['neg_price_score']*100,
                }
                for label, val in components.items():
                    st.markdown(f"**{label}:** {val:.0f}/100")
                st.markdown(f"**Avg basis:** ${row['avg_basis']:+.2f}/MWh")
                st.markdown(f"**Neg hours:** {row['pct_hours_negative']:.1f}%")

    st.markdown('<hr class="divider">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Revenue Impact — All Nodes</div>', unsafe_allow_html=True)
    st.markdown(f"*{capacity_mw} MW project · {capacity_factor*100:.0f}% CF · ${ppa_price}/MWh hub PPA · {annual_mwh:,.0f} MWh/year*")

    rev_rows = []
    for _, row in risk_df.iterrows():
        basis    = row['avg_basis']
        hub_rev  = annual_mwh * ppa_price
        cong     = annual_mwh * abs(min(basis, 0))
        net_rev  = hub_rev - cong
        pct_loss = (cong / hub_rev * 100) if hub_rev > 0 else 0
        rev_rows.append({
            'Node':                  row['node'],
            'Risk Score':            f"{row['risk_score']:.0f}",
            'Avg Basis ($/MWh)':     f"${basis:+.2f}",
            'Annual Congestion Cost': f"${cong:,.0f}",
            'Net Annual Revenue':    f"${net_rev:,.0f}",
            'Revenue Loss %':        f"{pct_loss:.1f}%",
        })
    rev_df = pd.DataFrame(rev_rows)

    def highlight_risk(val):
        try:
            v = float(val)
            if v > 65: return 'background-color:#fef2f2'
            if v > 40: return 'background-color:#fefce8'
            return 'background-color:#f0fdf4'
        except: return ''

    st.dataframe(rev_df.style.map(highlight_risk, subset=['Risk Score']),
        use_container_width=True, hide_index=True)

# ═══════════════════════════════════════
# TAB 3 — CONSTRAINT ANALYSIS
# ═══════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">Binding Constraint Analysis</div>', unsafe_allow_html=True)

    c1,c2,c3 = st.columns(3)
    with c1:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Most Chronic Constraint</div>
            <div class="metric-value" style="font-size:1rem">{cm.iloc[0]['constraint_name']}</div>
            <div class="metric-sub">{cm.iloc[0]['binding_hours']:,} binding hours</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Highest Avg Shadow Price</div>
            <div class="metric-value">${cm['avg_shadow'].max():.1f}</div>
            <div class="metric-sub">$/MWh — {cm.loc[cm['avg_shadow'].idxmax(),'constraint_name']}</div></div>""", unsafe_allow_html=True)
    with c3:
        total_binding_hours = cm['binding_hours'].sum()
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Total Constraint-Hours</div>
            <div class="metric-value">{total_binding_hours:,}</div>
            <div class="metric-sub">across all constraints in 2024</div></div>""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">Binding Hours by Constraint</div>', unsafe_allow_html=True)
        region_colors = {'West TX':'#ef4444','Houston':'#3b82f6','North TX':'#8b5cf6','South TX':'#10b981'}
        fig = go.Figure()
        cm_sorted = cm.sort_values('binding_hours', ascending=True)
        for region, color in region_colors.items():
            sub = cm_sorted[cm_sorted['region']==region]
            if len(sub):
                fig.add_trace(go.Bar(
                    x=sub['binding_hours'], y=sub['constraint_name'],
                    orientation='h', name=region, marker_color=color,
                    hovertemplate='<b>%{y}</b><br>%{x:,} binding hours<extra></extra>'))
        fig.update_layout(barmode='stack', height=320,
            margin=dict(l=10,r=10,t=10,b=40),
            xaxis_title='Binding Hours (2024)',
            plot_bgcolor='white', paper_bgcolor='white',
            legend=dict(orientation='h', y=-0.25),
            yaxis=dict(autorange='reversed'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Shadow Price Distribution</div>', unsafe_allow_html=True)
        fig2 = go.Figure()
        for _, row in cm.iterrows():
            constraint_data = cdf[cdf['constraint_name']==row['constraint_name']]['shadow_price']
            color = region_colors.get(row['region'], '#64748b')
            fig2.add_trace(go.Box(
                y=constraint_data, name=row['constraint_name'],
                marker_color=color, line_color=color,
                boxmean=True, showlegend=False,
                hovertemplate='<b>%{x}</b><br>Shadow price: $%{y:.1f}/MWh<extra></extra>'))
        fig2.update_layout(height=320, margin=dict(l=10,r=10,t=10,b=80),
            yaxis_title='Shadow Price ($/MWh)',
            plot_bgcolor='white', paper_bgcolor='white',
            xaxis_tickangle=-30)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-title">Diurnal Binding Pattern — When Do Constraints Bind?</div>', unsafe_allow_html=True)
    hourly_binding = cdf.groupby(['hour','region']).size().reset_index(name='count')
    fig3 = px.line(hourly_binding, x='hour', y='count', color='region',
        color_discrete_map=region_colors, markers=True,
        labels={'count':'Binding Events','hour':'Hour of Day','region':'Region'})
    fig3.update_layout(height=280, margin=dict(l=10,r=10,t=10,b=40),
        plot_bgcolor='white', paper_bgcolor='white',
        xaxis=dict(tickvals=list(range(0,24,2))),
        legend=dict(orientation='h', y=-0.25))
    st.plotly_chart(fig3, use_container_width=True)

    st.markdown('<div class="section-title">Constraint Detail Table</div>', unsafe_allow_html=True)
    display_cm = cm[['constraint_name','region','desc','binding_hours','binding_pct',
                      'avg_shadow','p90_shadow','expected_cost']].copy()
    display_cm.columns = ['Constraint','Region','Description','Binding Hours',
                           'Binding %','Avg Shadow $/MWh','P90 Shadow $/MWh','Expected Cost $']
    display_cm['Avg Shadow $/MWh'] = display_cm['Avg Shadow $/MWh'].round(1)
    display_cm['P90 Shadow $/MWh'] = display_cm['P90 Shadow $/MWh'].round(1)
    display_cm['Expected Cost $']  = display_cm['Expected Cost $'].apply(lambda x: f"${x:,.0f}")
    st.dataframe(display_cm, use_container_width=True, hide_index=True)

    st.markdown("""<div class="insight-card">
    💡 <strong>How to read this for siting:</strong> The <strong>expected cost</strong> column (binding hours × avg shadow price) 
    is the best single metric for chronic congestion risk. A constraint that binds rarely but at very high shadow prices 
    (like BAYTOWN_N1_345) is an event risk. A constraint that binds constantly at moderate shadow prices 
    (like CCTS_ODESSA_345) is a structural siting problem. Projects sited near structural constraints face 
    persistent curtailment and revenue discounts — not just occasional spikes.
    </div>""", unsafe_allow_html=True)

# ═══════════════════════════════════════
# TAB 4 — NODE DEEP DIVE
# ═══════════════════════════════════════
with tab4:
    node_row = risk_df[risk_df['node']==selected_node].iloc[0]
    risk_score = node_row['risk_score']
    avg_basis  = node_row['avg_basis']

    st.markdown(f'<div class="section-title">Deep Dive: {selected_node}</div>', unsafe_allow_html=True)
    st.markdown(risk_badge(risk_score), unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    c1,c2,c3,c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Avg Basis vs Hub</div>
            <div class="metric-value">${avg_basis:+.2f}</div>
            <div class="metric-sub">$/MWh annual average</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Hours Negative Basis</div>
            <div class="metric-value">{node_row['pct_hours_negative']:.1f}%</div>
            <div class="metric-sub">of all hours in 2024</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Negative Price Hours</div>
            <div class="metric-value">{node_row['neg_price_pct']:.1f}%</div>
            <div class="metric-sub">price below $0/MWh</div></div>""", unsafe_allow_html=True)
    with c4:
        annual_cong = annual_mwh * abs(min(avg_basis, 0))
        st.markdown(f"""<div class="metric-card">
            <div class="metric-label">Annual Congestion Cost</div>
            <div class="metric-value">${annual_cong:,.0f}</div>
            <div class="metric-sub">{capacity_mw}MW · {capacity_factor*100:.0f}% CF project</div></div>""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">Diurnal Congestion Pattern</div>', unsafe_allow_html=True)
        hourly_basis = (spp_df[selected_node] - spp_df['HB_HOUSTON']).groupby(spp_df['hour']).mean()
        fig = go.Figure()
        pos_mask = hourly_basis.values >= 0
        neg_mask = hourly_basis.values < 0
        fig.add_trace(go.Scatter(
            x=hourly_basis.index[pos_mask], y=hourly_basis.values[pos_mask],
            fill='tozeroy', mode='lines', fillcolor='rgba(34,197,94,0.2)',
            line=dict(color='#22c55e', width=0), name='Positive basis', showlegend=True))
        fig.add_trace(go.Scatter(
            x=hourly_basis.index, y=hourly_basis.values,
            mode='lines+markers', line=dict(color='#0f2749', width=2.5),
            marker=dict(size=6, color=[risk_color(80) if v < 0 else '#22c55e' for v in hourly_basis.values]),
            name='Avg basis', showlegend=True,
            hovertemplate='Hour %{x}:00 → $%{y:.2f}/MWh<extra></extra>'))
        fig.add_hline(y=0, line_color='#334155', line_width=1.5)
        fig.update_layout(height=300, margin=dict(l=10,r=10,t=10,b=40),
            xaxis=dict(tickvals=list(range(0,24,2)), title='Hour of Day'),
            yaxis_title='Avg Basis vs Hub ($/MWh)',
            plot_bgcolor='white', paper_bgcolor='white',
            legend=dict(orientation='h', y=-0.25))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Monthly Constraint Binding Hours</div>', unsafe_allow_html=True)
        aff_constraints = [c['name'] for c in constraints_def if selected_node in c['aff']]
        if aff_constraints:
            node_binding = cdf[cdf['constraint_name'].isin(aff_constraints)]
            monthly_b = node_binding.groupby('month').size().reindex(range(1,13), fill_value=0)
            avg_m = monthly_b.mean()
            colors_m = ['#ef4444' if v > avg_m*1.2 else '#f59e0b' if v > avg_m else '#3b82f6' for v in monthly_b.values]
            fig2 = go.Figure(go.Bar(
                x=MONTHS, y=monthly_b.values, marker_color=colors_m,
                hovertemplate='%{x}: %{y} binding hours<extra></extra>'))
            fig2.add_hline(y=avg_m, line_dash='dot', line_color='#64748b',
                annotation_text=f"Avg: {avg_m:.0f} hrs/mo",
                annotation_position="top right")
            fig2.update_layout(height=300, margin=dict(l=10,r=10,t=10,b=40),
                yaxis_title='Binding Hours',
                plot_bgcolor='white', paper_bgcolor='white')
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No binding constraints directly affecting this node.")

    st.markdown('<div class="section-title">Constraints Affecting This Node</div>', unsafe_allow_html=True)
    if aff_constraints:
        aff_cm = cm[cm['constraint_name'].isin(aff_constraints)].copy()
        for _, row in aff_cm.iterrows():
            severity = "🔴" if row['binding_hours'] > 1500 else "🟡" if row['binding_hours'] > 800 else "🟢"
            st.markdown(f"""<div class="insight-card">
            {severity} <strong>{row['constraint_name']}</strong> — {row['desc']}<br>
            Binding hours: <strong>{row['binding_hours']:,}</strong> ({row['binding_pct']}% of year) ·
            Avg shadow price: <strong>${row['avg_shadow']:.1f}/MWh</strong> ·
            P90 shadow: <strong>${row['p90_shadow']:.1f}/MWh</strong>
            </div>""", unsafe_allow_html=True)
    else:
        st.success("No binding constraints directly identified for this node — lower congestion risk.")

# ═══════════════════════════════════════
# TAB 5 — SITING ADVISOR
# ═══════════════════════════════════════
with tab5:
    st.markdown("""
    <div style="background:linear-gradient(135deg,#0f2749,#1e5799);border-radius:12px;padding:1.5rem 2rem;margin-bottom:1.5rem;color:white">
        <div style="font-size:1.4rem;font-weight:700;margin-bottom:0.3rem">🎯 Project Siting Advisor</div>
        <div style="opacity:0.85;font-size:0.9rem">Configure your project parameters and get an instant congestion risk assessment, 
        revenue impact estimate, and siting recommendation — the early-stage signal that Paces delivers before formal interconnection studies.</div>
    </div>
    """, unsafe_allow_html=True)

    col_input, col_output = st.columns([1, 2])

    with col_input:
        st.markdown('<div class="section-title">Project Configuration</div>', unsafe_allow_html=True)
        proj_type   = st.selectbox("Project Type", ["Solar", "Wind", "Battery Storage (BESS)", "Large Load / Data Center"])
        proj_node   = st.selectbox("Proposed Injection Node", node_cols)
        proj_mw     = st.slider("Project Capacity (MW)", 50, 500, 200, 25, key='adv_mw')
        proj_cf     = st.slider("Capacity Factor (%)", 10, 45, 25, 1, key='adv_cf') / 100
        proj_ppa    = st.slider("Target PPA Price at Hub ($/MWh)", 20, 60, 35, 1, key='adv_ppa')
        proj_life   = st.slider("Project Life (years)", 10, 30, 20, 1)
        wacc        = st.slider("WACC / Discount Rate (%)", 4, 12, 7, 1) / 100

        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        run_analysis = st.button("⚡ Run Siting Analysis", type="primary", use_container_width=True)

    with col_output:
        if run_analysis or True:  # always show output
            node_data   = risk_df[risk_df['node']==proj_node].iloc[0]
            node_info   = nodes_def[proj_node]
            rs          = node_data['risk_score']
            avg_b       = node_data['avg_basis']
            proj_annual = proj_mw * proj_cf * 8760
            hub_rev     = proj_annual * proj_ppa
            cong_cost   = proj_annual * abs(min(avg_b, 0))
            net_annual  = hub_rev - cong_cost
            lifetime_loss = cong_cost * proj_life
            # Simple NPV of congestion cost
            npv_loss    = cong_cost * ((1-(1+wacc)**(-proj_life))/wacc)
            pct_loss    = (cong_cost/hub_rev*100) if hub_rev > 0 else 0

            aff_c       = [c for c in constraints_def if proj_node in c['aff']]
            aff_names   = [c['name'] for c in aff_c]
            aff_cm_data = cm[cm['constraint_name'].isin(aff_names)]

            # Risk verdict
            if rs > 65:
                verdict = "HIGH RISK — Significant congestion exposure"
                verdict_color = "#b91c1c"
                verdict_bg = "#fef2f2"
                rec_class = "danger-card"
                recommendation = (
                    f"A {proj_mw} MW {proj_type} project at <strong>{proj_node}</strong> faces material congestion risk. "
                    f"The node averages a <strong>${avg_b:.2f}/MWh</strong> discount to the hub driven by "
                    f"<strong>{len(aff_c)} chronic constraint(s)</strong> that bind a combined "
                    f"<strong>{aff_cm_data['binding_hours'].sum():,} hours</strong> annually. "
                    f"At your project parameters this translates to <strong>${cong_cost:,.0f}/year</strong> "
                    f"in congestion losses — <strong>{pct_loss:.1f}%</strong> of gross hub revenue. "
                    f"NPV of congestion losses over {proj_life} years at {wacc*100:.0f}% WACC: <strong>${npv_loss:,.0f}</strong>. "
                    f"<br><br><strong>Recommendation: Proceed with caution.</strong> Commission a detailed PTDF analysis "
                    f"and production cost model run before committing to this node. "
                    f"Explore alternative siting in the {node_info['region']} area with lower constraint exposure, "
                    f"or negotiate CRR positions to partially hedge congestion risk."
                )
            elif rs > 40:
                verdict = "MODERATE RISK — Monitor closely"
                verdict_color = "#92400e"
                verdict_bg = "#fffbeb"
                rec_class = "warning-card"
                recommendation = (
                    f"A {proj_mw} MW {proj_type} project at <strong>{proj_node}</strong> faces moderate congestion exposure. "
                    f"The node averages a <strong>${avg_b:.2f}/MWh</strong> basis vs the hub. "
                    f"Annual congestion cost at your parameters: <strong>${cong_cost:,.0f}</strong> "
                    f"(<strong>{pct_loss:.1f}%</strong> of gross revenue). "
                    f"NPV of congestion losses: <strong>${npv_loss:,.0f}</strong> over {proj_life} years. "
                    f"<br><br><strong>Recommendation: Viable with risk management.</strong> "
                    f"Structure the PPA to include congestion risk sharing provisions. "
                    f"Run a production cost model to stress-test revenue under high-congestion scenarios. "
                    f"Monitor constraint binding trends — if binding hours are increasing year over year, risk is elevated."
                )
            else:
                verdict = "LOW RISK — Favorable siting signal"
                verdict_color = "#166534"
                verdict_bg = "#f0fdf4"
                rec_class = "success-card"
                recommendation = (
                    f"A {proj_mw} MW {proj_type} project at <strong>{proj_node}</strong> shows a favorable early-stage "
                    f"congestion risk profile. The node averages a <strong>${avg_b:+.2f}/MWh</strong> basis vs the hub "
                    f"with limited chronic constraint exposure. "
                    f"Estimated congestion cost: <strong>${cong_cost:,.0f}/year</strong> "
                    f"(<strong>{pct_loss:.1f}%</strong> of gross revenue). "
                    f"<br><br><strong>Recommendation: Proceed to formal interconnection study.</strong> "
                    f"This node passes the early-stage siting screen. Validate with a PTDF analysis "
                    f"and confirm the interconnection queue in this area doesn't add significant upgrade costs "
                    f"under FERC Order 2023 cluster study methodology."
                )

            st.markdown(f"""
            <div class="advisor-output">
                <div class="advisor-title">Siting Analysis: {proj_node}</div>
                <div class="advisor-sub">{proj_mw} MW {proj_type} · {proj_cf*100:.0f}% CF · ${proj_ppa}/MWh PPA · {proj_annual:,.0f} MWh/year</div>
                <div style="background:{verdict_bg};border-radius:10px;padding:12px 16px;margin-bottom:1rem;border:1.5px solid {verdict_color}20">
                    <span style="font-weight:700;color:{verdict_color};font-size:1rem">{verdict}</span>
                </div>
            """, unsafe_allow_html=True)

            # KPI row
            k1,k2,k3,k4 = st.columns(4)
            with k1:
                st.metric("Risk Score", f"{rs:.0f}/100", delta=None)
            with k2:
                st.metric("Avg Node Basis", f"${avg_b:+.2f}/MWh")
            with k3:
                st.metric("Annual Congestion Cost", f"${cong_cost:,.0f}")
            with k4:
                st.metric("NPV Congestion Loss", f"${npv_loss:,.0f}", delta=f"{proj_life}yr @ {wacc*100:.0f}% WACC")

            # Revenue waterfall
            st.markdown('<div class="section-title">Revenue Waterfall</div>', unsafe_allow_html=True)
            waterfall = go.Figure(go.Waterfall(
                name="Revenue", orientation="v",
                measure=["absolute","relative","total"],
                x=["Hub Revenue", "Congestion Discount", "Net Revenue"],
                y=[hub_rev, -cong_cost, 0],
                connector=dict(line=dict(color="#94a3b8", width=1)),
                decreasing=dict(marker=dict(color="#ef4444")),
                increasing=dict(marker=dict(color="#22c55e")),
                totals=dict(marker=dict(color="#3b82f6")),
                text=[f"${hub_rev:,.0f}", f"-${cong_cost:,.0f}", f"${net_annual:,.0f}"],
                textposition="outside"
            ))
            waterfall.update_layout(height=280, margin=dict(l=10,r=10,t=10,b=40),
                yaxis_title="Annual Revenue ($)",
                plot_bgcolor='white', paper_bgcolor='white',
                showlegend=False)
            st.plotly_chart(waterfall, use_container_width=True)

            # Recommendation
            st.markdown(f'<div class="{rec_class}">{recommendation}</div>', unsafe_allow_html=True)

            # Affected constraints
            if aff_c:
                st.markdown('<div class="section-title">Primary Risk Drivers</div>', unsafe_allow_html=True)
                for c in aff_c:
                    c_data = cm[cm['constraint_name']==c['name']]
                    if len(c_data):
                        bh = c_data.iloc[0]['binding_hours']
                        sp = c_data.iloc[0]['avg_shadow']
                        sev = "🔴" if bh > 1500 else "🟡" if bh > 800 else "🟢"
                        st.markdown(f"""<div class="insight-card">
                        {sev} <strong>{c['name']}</strong> — {c['desc']}<br>
                        Binds <strong>{bh:,} hours/year</strong> ({bh/87.6:.1f}% of year) at avg shadow price 
                        <strong>${sp:.1f}/MWh</strong>. This constraint directly loads the {proj_node} injection point.
                        </div>""", unsafe_allow_html=True)

            # Next steps
            st.markdown('<div class="section-title">Recommended Next Steps</div>', unsafe_allow_html=True)
            steps = [
                ("Run PTDF analysis", f"Compute shift factors from {proj_node} to all binding constraints to quantify how much of this project's output loads each congested line. High PTDFs confirm the congestion exposure identified here."),
                ("Pull interconnection queue data", f"Check how many other projects are queued in the {node_info['region']} area. Under FERC Order 2023 cluster study rules, shared upgrade costs could significantly increase project costs."),
                ("Run production cost model", f"Configure a PROBE or PLEXOS run with and without this {proj_mw} MW project to get an investment-grade curtailment and revenue estimate. Compare to the early-stage signal from this tool."),
                ("Evaluate CRR hedging", f"If proceeding, model a CRR position on the highest-shadow-price constraints affecting {proj_node} to partially hedge the ${cong_cost:,.0f}/year congestion exposure."),
                ("Stress test with future scenarios", "Run the analysis under a higher renewable penetration scenario — constraint binding is likely to increase as more wind and solar comes online in the same corridor.")
            ]
            for i, (title, desc) in enumerate(steps, 1):
                st.markdown(f"""<div class="roadmap-step">
                    <div class="step-number">{i}</div>
                    <div class="step-text"><strong>{title}</strong><br>{desc}</div>
                </div>""", unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

            # Methodology note
            with st.expander("⚠️ Methodology & Limitations"):
                st.markdown(f"""
**What this tool does**
Produces an early-stage congestion risk signal using historical ERCOT hub-to-node basis and binding constraint records.
Composite score weights: Basis {w_basis*100:.0f}% · Constraint exposure {w_constraint*100:.0f}% · Negative price frequency {w_freq*100:.0f}% · Negative price hours {w_neg*100:.0f}%.

**What this tool does NOT replace**
- Formal ERCOT interconnection study (power flow + thermal/voltage analysis)
- PTDF / shift factor computation from actual network model
- Investment-grade production cost model run (PROBE, PLEXOS, PROMOD)
- Forward fuel price and load growth assumptions

**In a production Paces system**
This analysis would connect to live ERCOT MIS data, incorporate actual PTDF tables from the transmission model,
cross-reference the interconnection queue for cluster study cost exposure, and extend to PJM Data Miner 2 and MISO MIDC for multi-ISO coverage.
                """)

# ═══════════════════════════════════════════════════════════════
# FOOTER
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<div class="footer">
    ⚡ ERCOT Congestion Risk Scorer · Built by <strong>Aadithya Santhanakrishnan</strong> · Demo for Paces Interview<br>
    <span style="font-size:0.75rem">Data: Simulated ERCOT 2024 patterns calibrated to known market dynamics · 
    Production system would connect to live ERCOT MIS + Yes Energy APIs</span>
</div>
""", unsafe_allow_html=True)
