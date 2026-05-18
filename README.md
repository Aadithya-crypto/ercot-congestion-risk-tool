# ⚡ ERCOT Congestion Risk Scorer
### Built by Aadithya Santhanakrishnan — Demo for Paces Interview

---

## What This Is

An interactive early-stage congestion risk tool that mirrors the core analytical 
workflow Paces is building — connecting historical ERCOT market data to project 
siting decisions before formal interconnection studies are complete.

---

## Setup & Run

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Run the dashboard**
```bash
streamlit run dashboard.py
```

**3. Open in browser**
```
http://localhost:8501
```

---

## What's Inside — 5 Tabs

### 📊 Market Overview
- Full year ERCOT hub price distribution with seasonality
- Hub-to-node basis for all 9 nodes — negative = congested
- Monthly basis heatmap showing seasonal congestion patterns

### 🗺️ Node Risk Scores
- Composite congestion risk score (0–100) for every node
- Score breakdown by component (basis, constraint exposure, frequency, negative pricing)
- Revenue impact table — annual congestion cost for a configurable project

### ⚡ Constraint Analysis
- Binding hours and shadow price by constraint
- Diurnal pattern — when each constraint binds across the day
- Full constraint detail table with description and metrics

### 🔍 Node Deep Dive
- Hourly congestion pattern for any selected node
- Monthly constraint binding hours
- List of constraints directly affecting the node

### 🎯 Siting Advisor ← Key demo tab
- Configure project type, capacity, capacity factor, PPA price, project life, WACC
- Get instant risk verdict: HIGH / MODERATE / LOW
- Revenue waterfall — hub revenue vs congestion discount vs net revenue
- Plain English recommendation with specific next steps
- Affected constraint detail and recommended next steps roadmap

---

## Sidebar Controls

- **Project parameters**: MW, capacity factor, PPA price — affect revenue calculations across all tabs
- **Score weights**: Adjust the weighting of each risk component — shows methodology transparency
- **Node deep-dive**: Select any node for the deep-dive tab

---

## How to Demo This in the Interview

**Opening line:**
*"I wanted to show how I think about the problem Paces is solving rather than just 
talk about it. I built a prototype of an early-stage congestion risk tool — it's 
directionally what I understand Paces is building, minus the PTDF layer and live 
MIS data. Can I walk you through it?"*

**Demo flow (5 minutes):**
1. Start on **Market Overview** — show the heatmap, point to west Texas chronic negative basis
2. Jump to **Node Risk Scores** — explain the composite score methodology using the sidebar weights
3. Open **Siting Advisor** — pick WTG_PERMIAN_1, set 200MW solar, run analysis
4. Walk through the revenue waterfall and recommendation
5. Point to the "Next Steps" section — show you understand what a production system needs

**Key line during Siting Advisor demo:**
*"A 200MW solar project at this west Texas node loses roughly $X million per year 
to congestion — that's the signal a developer needs before they spend years in 
the interconnection queue. This is what Paces is automating."*

---

## What This Would Look Like in Production

| Current (Demo) | Production (Paces) |
|---|---|
| Simulated ERCOT data | Live ERCOT MIS API + Yes Energy |
| Basis as congestion proxy | Actual PTDF shift factors |
| 9 nodes | All ERCOT settlement points |
| ERCOT only | PJM + MISO + CAISO |
| Annual historical | Rolling 3-year + forward scenarios |
| Manual run | Automated daily pipeline in Snowflake |

---

*Data: Simulated 2024 ERCOT patterns calibrated to known market dynamics including 
west Texas wind congestion, Houston load pocket premium, and seasonal constraint binding patterns.*
