import streamlit as st
import pandas as pd
import math
import re
from datetime import datetime, date

# ============================================================
# Page config
# ============================================================
st.set_page_config(
    page_title="FHWS Transport Dashboard",
    page_icon="🚌",
    layout="wide",
)

# ============================================================
# Data loading
# ============================================================
@st.cache_data
def load_data():
    trips = pd.read_csv("trips_by_department.csv")
    trips["date"] = pd.to_datetime(trips["date"], errors="coerce")
    costs = pd.read_csv("routes_and_costs.csv")
    return trips, costs

trips, costs = load_data()

# ============================================================
# EXACT MATCH SITE NORMALIZATION
# ============================================================
SITE_ALIASES = {
    # Groote Schuur
    "gsh": "Groote Schuur Hospital", "groote schuur": "Groote Schuur Hospital", "groote schuur hospital": "Groote Schuur Hospital",
    "gsh night duty": "Groote Schuur Hospital",
    # Tygerberg
    "tbh": "Tygerberg Hospital", "tygerberg": "Tygerberg Hospital", "tygerberg hospital": "Tygerberg Hospital",
    "tbh night duty": "Tygerberg Hospital",
    # Red Cross
    "red cross": "Red Cross War Memorial Children's Hospital", "redcross hospital": "Red Cross War Memorial Children's Hospital",
    # Khayelitsha District Hospital
    "khayelitsha": "Khayelitsha District Hospital", 
    "khayelitsha district hospital": "Khayelitsha District Hospital",
    "khayelitsha distric hospital": "Khayelitsha District Hospital",
    # Site B Khayelitsha (Kept separate)
    "site b": "Site B Khayelitsha MOU", 
    "site b khayelitsha": "Site B Khayelitsha MOU", 
    "khayelitsha site b": "Site B Khayelitsha MOU",
    "site b (khayelitsha)": "Site B Khayelitsha MOU",
    "site bkhayelitsha mou": "Site B Khayelitsha MOU",
    # Mitchells Plain
    "mitchells plain": "Mitchells Plain Hospital", "mitchell's plain": "Mitchells Plain Hospital",
    "mitchells plain hospital": "Mitchells Plain Hospital", "mitchelles plain": "Mitchells Plain Hospital",
    "mitchelles plain (uwc dental)": "UWC Dental Mitchells Plain", "uwc dental mitchells plain": "UWC Dental Mitchells Plain",
    # Karl Bremer
    "karl bremer": "Karl Bremer Hospital", "karl bremer hospital": "Karl Bremer Hospital",
    "karl bremmer hospital": "Karl Bremer Hospital", "karl bremmer hosp": "Karl Bremer Hospital", "karl bremmer": "Karl Bremer Hospital",
    # Paarl / Stellenbosch
    "paarl": "Paarl Provincial Hospital", "paarl provincial hospital": "Paarl Provincial Hospital",
    "stellenbosch": "Stellenbosch Hospital", "stellenbosch hospital": "Stellenbosch Hospital", "stellenbosh hosp": "Stellenbosch Hospital",
    # Mowbray / New Somerset
    "mowbray": "Mowbray Maternity Hospital", "mowbray maternity": "Mowbray Maternity Hospital", "mowbray maternity hospital": "Mowbray Maternity Hospital",
    "new somerset": "New Somerset Hospital", "new somerset hospital": "New Somerset Hospital",
    # Eerste River
    "eerstervier": "Eerste River Hospital", "eersterivier": "Eerste River Hospital", "eerste river": "Eerste River Hospital",
    "eerste river hospital": "Eerste River Hospital", "eester river": "Eerste River Hospital",
    # Other Clinics
    "elsies river": "Elsies River CHC", "elsiesriver": "Elsies River CHC", "elsies river chc": "Elsies River CHC",
    "gugulethu": "Gugulethu CHC", "gugulethu chc": "Gugulethu CHC",
    "kraaifontein": "Kraaifontein CHC", "kraaifontein chc": "Kraaifontein CHC", "kraaifontein community health centre": "Kraaifontein CHC",
    "bishops lavis": "Bishop Lavis CHC", "bishop lavis": "Bishop Lavis CHC", "bishop lavis chc": "Bishop Lavis CHC",
    "delft": "Delft CHC", "delft chc": "Delft CHC", "delft hospital": "Delft CHC",
    "pinelands": "Pinelands EMS", "pinelands ems": "Pinelands EMS",
    "symphony way": "Symphony Way Clinic", "symphony way clinic": "Symphony Way Clinic", "symphony": "Symphony Way Clinic",
    "vanguard": "Vanguard CHC", "vanguard chc": "Vanguard CHC", "vanguard mou": "Vanguard CHC",
    "michael mpongwana": "Michael Mapongwana MOU", "michaelmpongwana mou": "Michael Mapongwana MOU",
    "michael m mou": "Michael Mapongwana MOU", "michael m chc": "Michael Mapongwana MOU",
    "langa": "Langa CHC", "langa cdc": "Langa CHC", "nyanga": "Nyanga CHC", "nyanga chc": "Nyanga CHC",
    "retreat": "Retreat CHC", "retreat chc": "Retreat CHC", "retreat mou": "Retreat MOU",
    "victoria": "Victoria Hospital", "victoria hospital": "Victoria Hospital",
    "lady michaelis": "Lady Michaelis CHC", "lady michaelis cdc": "Lady Michaelis CHC", "lady michaelis chc": "Lady Michaelis CHC",
    "parow": "Parow CHC", "parow chc": "Parow CHC", "parow cdc": "Parow CHC",
    "ravensmead": "Ravensmead CHC", "ravensmead cdc": "Ravensmead CHC",
    "ruyterwacht": "Ruyterwacht CHC", "ruyterwacht cdc": "Ruyterwacht CHC",
    "reed street": "Reed Street CDC", "reed st": "Reed Street CDC",
    "goodwood": "Goodwood CHC", "dirkie uys": "Dirkie Uys (Goodwood) CDC", "dirkie uys (goodwood) cdc": "Dirkie Uys (Goodwood) CDC",
    "kasselsvlei": "Kasselsvlei CHC", "kasselsvlei chc": "Kasselsvlei CHC", "kasselsvlei (bellville south) cdc": "Kasselsvlei CHC",
    "st vincent": "St Vincent CHC", "st vincent cdc": "St Vincent CHC",
    "scottsdene": "Scottsdene Clinic", "scottsdene cdc": "Scottsdene Clinic",
    "helderberg": "Helderberg Hospital", "helderberg hospital": "Helderberg Hospital",
    "macassar": "Macassar MOU", "macassar mou": "Macassar MOU", "macassar chc": "Macassar MOU",
    "ikhwezi": "Ikhwezi CHC", "ikhwezi chc": "Ikhwezi CHC",
    "lentegeur": "Lentegeur Hospital", "lentegeur hospital": "Lentegeur Hospital", "lentegeur psychiatric hospital": "Lentegeur Hospital",
    "eastridge": "Eastridge Clinic", "eastridge clinic": "Eastridge Clinic",
    "rocklands": "Rocklands Clinic", "rocklands clinic": "Rocklands Clinic",
    "kuyasa": "Kuyasa Clinic", "kuyasa clinic": "Kuyasa Clinic",
    "nolungile": "Nolungile CHC", "nolungile cdc": "Nolungile CHC",
    "valkenberg": "Valkenberg Hospital", "alexander": "Alexandra Hospital", "alexandra hospital": "Alexandra Hospital",
    "ams": "AMS", "south point, belhar": "South Point (Belhar)", "worcester hospital": "Worcester Hospital", "worcester": "Worcester Hospital",
    "cape town international airport": "CPT Airport", "cpt airport": "CPT Airport",
    # Non-sites
    "weekend duty": None, "study day": None, "university holiday": None, "worker's day": None, "youth day": None, "freedom day": None, "public holiday": None
}

def normalise_site(name):
    if pd.isna(name): return None
    key = str(name).strip().lower()
    key = re.sub(r"\s+", " ", key)
    if key in SITE_ALIASES: return SITE_ALIASES[key]
    key2 = key.rstrip(",. ").strip()
    if key2 in SITE_ALIASES: return SITE_ALIASES[key2]
    return str(name).strip()

# Apply exact match
trips["site"] = trips["site"].apply(normalise_site)

# Compute derived columns
trips["month"] = trips["date"].dt.to_period("M").astype(str)
trips["weekday"] = trips["date"].dt.day_name()

# Filter out None sites
trips = trips[trips["site"].notna()].copy()

# ============================================================
# Header & Tabs
# ============================================================
st.title("🚌 FHWS Student Transport Dashboard")
st.caption("Faculty of Health and Wellness Sciences · CPUT")

# 6 TABS NOW
tab_overview, tab_analysis, tab_consolidation, tab_costs, tab_bus, tab_nursing_routes = st.tabs(
    ["📊 Overview", "📈 Visual Analysis", "🎯 Consolidation", "💰 Costs", "🚐 Bus Utilization", "🏥 Nursing Routes"]
)

# ---------------- TAB 1: OVERVIEW ----------------
with tab_overview:
    st.subheader("Transport Activity Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Trips", f"{len(trips):,}")
    c2.metric("Students Transported", f"{int(trips['num_students'].sum()):,}")
    c3.metric("Unique Sites", f"{trips['site'].nunique()}")
    c4.metric("Avg Students/Trip", f"{trips['num_students'].mean():.2f}")
    
    monthly = trips.groupby(["month", "department"], as_index=False).agg(trips=("date", "count"))
    st.bar_chart(monthly.pivot(index="month", columns="department", values="trips").fillna(0))

# ---------------- TAB 2: VISUAL ANALYSIS ----------------
with tab_analysis:
    st.subheader("📈 Data Analysis & Trends")
    st.markdown("### 1. Bus Size Over-Provisioning")
    hist_values = pd.cut(trips['num_students'], bins=[0,1,2,3,5,10,15,22,50])
    hist_df = hist_values.value_counts().sort_index().reset_index()
    hist_df.columns = ["Students on Bus", "Number of Trips"]
    hist_df["Students on Bus"] = hist_df["Students on Bus"].astype(str)
    st.bar_chart(hist_df.set_index("Students on Bus"))
    
    st.markdown("### 2. Trip Volume by Day of Week")
    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    weekday_counts = trips.groupby("weekday").size().reset_index(name="Trips")
    weekday_counts["weekday"] = pd.Categorical(weekday_counts["weekday"], categories=weekday_order, ordered=True)
    st.bar_chart(weekday_counts.sort_values("weekday").set_index("weekday"))

    st.markdown("### 3. Top 10 Most Expensive Routes")
    costs_clean = costs.dropna(subset=["total_cost"])
    top_routes = costs_clean.groupby("route_description")["total_cost"].sum().nlargest(10).reset_index()
    st.bar_chart(top_routes.set_index("route_description")["total_cost"])

# ---------------- TAB 3: CONSOLIDATION ----------------
with tab_consolidation:
    st.subheader("🎯 Route Consolidation Opportunities")
    
    duplicates = trips.groupby(["date", "site"], as_index=False).agg(
        trips=("num_students", "count"), total_students=("num_students", "sum")
    ).query("trips > 1").sort_values(["trips", "total_students"], ascending=False)
    
    credible = costs[costs["cost_per_unit"] >= 100]
    median_cost = credible["cost_per_unit"].median() if not credible.empty else 1200
    excess_trips = max(duplicates["trips"].sum() - len(duplicates), 0)
    saving = excess_trips * median_cost
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Days with Duplication", f"{len(duplicates):,}")
    c2.metric("Excess Trips", f"{int(excess_trips):,}")
    c3.metric("Est. Annual Saving", f"R {saving:,.0f}")

    st.markdown("### Top Consolidation Targets")
    targets = duplicates.groupby("site", as_index=False).agg(
        duplicate_days=("date", "count"),
        excess_trips=("trips", lambda x: (x - 1).sum()),
    ).sort_values("excess_trips", ascending=False).head(10)
    targets["potential_saving_R"] = targets["excess_trips"] * median_cost
    st.dataframe(targets, use_container_width=True)

# ---------------- TAB 4: COSTS ----------------
with tab_costs:
    st.subheader("💰 Cost Breakdown (AY2024)")
    costs_clean = costs.dropna(subset=["cost_per_unit", "total_cost"])
    by_dept = costs_clean.groupby("department")["total_cost"].sum()
    st.bar_chart(by_dept)

# ---------------- TAB 5: BUS UTILIZATION ----------------
with tab_bus:
    st.subheader("🚐 Bus Utilization Details")
    student_load = trips.groupby(["date", "site"], as_index=False).agg(students=("num_students", "sum"))
    c1, c2 = st.columns(2)
    c1.metric("Avg Students/Trip", f"{trips['num_students'].mean():.2f}")
    c2.metric("Day+Sites with ≤5 Students", f"{(student_load['students'] <= 5).sum()}")
    st.info("Consider replacing 13-seaters and 22-seaters with 7-seaters on days with low student volume to save costs.")

# ---------------- TAB 6: NURSING ROUTES ----------------
with tab_nursing_routes:
    st.subheader("🏥 Nursing Department: Cluster Routes")
    st.info("Nursing operates on a weekly 'Cluster' model, covering multiple sites per bus. This data is sourced from the route schedules.")
    
    nursing_data = costs[costs["department"] == "Nursing"].copy()
    
    if not nursing_data.empty:
        st.markdown("### Bus Size Utilization")
        bus_counts = nursing_data["bus_size"].value_counts().reset_index()
        bus_counts.columns = ["Bus Size", "Number of Routes"]
        st.dataframe(bus_counts, use_container_width=True)
        
        st.markdown("### Detailed Nursing Routes")
        display_df = nursing_data[["week", "route_description", "bus_size"]].dropna()
        st.dataframe(display_df, use_container_width=True)
    else:
        st.write("No route data available.")

# Footer
st.markdown("---")
st.caption("Built by Masiu Thabang and Mbalentle Mgingqizana · Faculty of Applied Sciences · CPUT")
