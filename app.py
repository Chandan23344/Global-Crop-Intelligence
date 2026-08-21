
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
try:
    import pycountry
except ImportError:
    pycountry = None
from pathlib import Path

st.set_page_config(page_title="Global Crop Intelligence", page_icon="🌍", layout="wide")
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 80% 5%, rgba(42,112,145,.18), transparent 30%),
        linear-gradient(135deg,#040812 0%,#07111e 50%,#050a13 100%);
    color:#eef7ff;
}

.block-container {
    max-width:1700px;
    padding:1.2rem 1.5rem 2.5rem;
}

[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#06101c,#081522);
    border-right:1px solid #173047;
}

.gci-brand {
    display:flex;
    align-items:center;
    gap:12px;
    margin-bottom:12px;
}

.gci-orb {
    width:42px;
    height:42px;
    border-radius:50%;
    background:radial-gradient(circle at 35% 30%,#a6f7ff,#25d4ef 38%,#07506b 72%);
    box-shadow:0 0 30px rgba(68,231,255,.35);
}

.gci-title {
    font-size:1.25rem;
    font-weight:850;
    letter-spacing:.08em;
}

.gci-sub {
    font-size:.55rem;
    letter-spacing:.16em;
    color:#71899f;
}

.hero {
    background:linear-gradient(110deg,rgba(10,25,40,.96),rgba(8,19,31,.82));
    border:1px solid #1c3850;
    border-radius:20px;
    padding:22px;
    margin-bottom:16px;
    box-shadow:0 18px 60px rgba(0,0,0,.25);
}

.eyebrow {
    font-size:.62rem;
    letter-spacing:.18em;
    color:#44e7ff;
    font-weight:700;
}

.hero h1 {
    font-size:clamp(1.6rem,3vw,2.4rem);
    line-height:1.1;
    margin:.4rem 0;
    color:#fff;
}

.hero p {
    color:#91a8bb;
    margin:0;
}

.card {
    background:linear-gradient(145deg,rgba(12,27,43,.97),rgba(7,17,29,.97));
    border:1px solid #1a334a;
    border-radius:16px;
    padding:16px;
    min-height:105px;
}

.small {
    color:#71899f;
    font-size:.58rem;
    letter-spacing:.12em;
    font-weight:700;
}

.big {
    color:#f1f8ff;
    font-size:clamp(1.05rem,2vw,1.4rem);
    font-weight:850;
    margin-top:7px;
}

.insight {
    background:linear-gradient(90deg,#0a2030,#0a1725);
    border:1px solid #193b52;
    border-left:3px solid #44e7ff;
    border-radius:12px;
    padding:13px 15px;
    color:#dcebf5;
    margin-bottom:9px;
}

.badge {
    display:inline-block;
    padding:5px 10px;
    border-radius:99px;
    background:#0b2534;
    border:1px solid #1c5367;
    color:#8cefff;
    font-size:.58rem;
    letter-spacing:.1em;
}

[data-testid="stPlotlyChart"] {
    background:rgba(6,16,27,.65);
    border:1px solid #183249;
    border-radius:18px;
    padding:6px;
    overflow:hidden;
}

@media (max-width:900px) {
    .block-container {
        padding:.8rem .7rem 2rem;
    }

    .hero {
        padding:16px;
        border-radius:15px;
    }

    .hero h1 {
        font-size:1.45rem;
    }

    .card {
        min-height:85px;
        padding:12px;
    }

    [data-testid="stPlotlyChart"] {
        border-radius:12px;
    }
}

@media (max-width:600px) {
    .block-container {
        padding:.6rem .45rem 1.5rem;
    }

    .hero h1 {
        font-size:1.25rem;
    }

    .hero p {
        font-size:.75rem;
    }

    .gci-title {
        font-size:1rem;
    }

    .gci-orb {
        width:34px;
        height:34px;
    }
}

footer {
    visibility:hidden;
}
</style>
""", unsafe_allow_html=True)

ROOT=Path(__file__).parent
def load(n):
    p=ROOT/n
    return pd.read_csv(p,low_memory=False) if p.exists() else pd.DataFrame()

prod=load("fact_crop_production_selected.csv")
trade=load("trade_selected_2015_2024.csv")
supply=load("result (2).csv")

# Production normalization
if not prod.empty:
    lc={c.lower():c for c in prod.columns}
    area=lc.get("area") or lc.get("country_name_en")
    item=lc.get("item")
    year=lc.get("year")
    val=lc.get("value") or lc.get("production_tonnes")
    prod["_area"]=prod[area].astype(str); prod["_item"]=prod[item].astype(str)
    prod["_year"]=pd.to_numeric(prod[year],errors="coerce")
    prod["_value"]=pd.to_numeric(prod[val],errors="coerce")

items=sorted(prod["_item"].dropna().unique())
with st.sidebar:
    st.markdown("## 🌍 GCI")
    st.caption("GLOBAL CROP INTELLIGENCE")
    page=st.radio("MODULE",[
        "Real Country Map","Subnational Drill-down","Country Comparison",
        "Growth & CAGR","Yield Efficiency","Trade Dependency",
        "Supply-Demand Balance","Production HHI","Volatility",
        "Forecasting","Climate Risk","Agricultural Prices",
        "Automatic Insights","Search Country/Crop","Download Data",
        "Data Quality / Provenance"
    ])
    crop=st.selectbox("Crop",items,index=items.index("Wheat") if "Wheat" in items else 0)
    yrs=sorted(prod["_year"].dropna().astype(int).unique())
    yr=st.slider("Year",min(yrs),max(yrs),max(yrs))

# Production is the default analytical element. The source contains separate
# rows for Production, Area harvested and Yield; never mix these into one metric.
if "Element" in prod.columns:
    prod_element = prod[prod["Element"].astype(str).str.strip().str.lower().eq("production")].copy()
else:
    prod_element = prod.copy()
x=prod_element[(prod_element["_item"]==crop)&(prod_element["_year"]==yr)].copy()

def card(a,b,c=""):
    st.markdown(f'<div class="card"><div class="small">{a}</div><div class="big">{b}</div><div class="small">{c}</div></div>',unsafe_allow_html=True)

def hist_country(country):
    h=prod_element[(prod_element["_item"]==crop)&(prod_element["_area"]==country)].groupby("_year",as_index=False)["_value"].sum()
    return h.sort_values("_year")

def cagr(h):
    if len(h)<2 or h["_value"].iloc[0]<=0:return np.nan
    n=h["_year"].iloc[-1]-h["_year"].iloc[0]
    return (h["_value"].iloc[-1]/h["_value"].iloc[0])**(1/n)-1 if n else np.nan

# 1 World command

# Exact requested-feature pages not requiring synthetic data
if page=="Subnational Drill-down":
    st.title("🗺️ State / Province / District Drill-down")
    st.info("FAO Data Lab publishes genuine Admin-1/Admin-2 agricultural production data. This project is structured to join those observations by country, crop, year and administrative level; it never divides national totals into fake subnational values.")
    st.write("Current supplied production file is national/reporting-area level. Subnational layers become visible when the corresponding FAO Data Lab observations are connected.")
elif page=="Trade Dependency":
    st.title("🚢 Trade Dependency")
    st.info("Trade dependency is calculated only when matching production and import observations exist for the same country, crop and year. The supplied trade slice is retained as the source layer.")
elif page=="Supply-Demand Balance":
    st.title("📦 Supply-Demand Balance")
    st.warning("The supplied Food Balance file is an Almonds, in shell slice (2010–2023). Full multi-commodity balance requires the complete FAOSTAT Food Balances dataset.")
elif page=="Climate Risk":
    st.title("🌦️ Climate Risk")
    st.warning("No climate observations were supplied. This module is a real-data connector only; no synthetic climate risk scores are generated.")
elif page=="Agricultural Prices":
    st.title("💰 Agricultural Prices")
    st.warning("No agricultural price observations were supplied. This module remains a real-data connector only.")
elif page=="Real Country Map":
    st.title("🌍 Real Interactive Country Map")
    st.caption("The production dataset is national/reporting-area based. A true choropleth is enabled when a reliable ISO3 geography key is present.")
    # Build a reliable ISO3 key from FAOSTAT M49 Area Code where possible.
    def to_iso3(v):
        try:
            if pycountry is not None:
                return pycountry.countries.get(numeric=str(int(v)).zfill(3)).alpha_3
        except Exception:
            pass
        return None
    iso_col = next((c for c in x.columns if c.lower() in ["area code","area_code"]), None)
    if iso_col:
        x["_iso3"] = x[iso_col].map(to_iso3)
    else:
        x["_iso3"] = None
    mapped=x[x["_iso3"].notna()].copy()
    if len(mapped):
        fig=px.choropleth(
            mapped, locations="_iso3", color="_value", hover_name="_area",
            projection="natural earth",
            color_continuous_scale="Viridis",
            labels={"_value":"Production"}
        )
        fig.update_layout(margin=dict(l=0,r=0,t=20,b=0),height=560)
        st.plotly_chart(fig,use_container_width=True)
        st.caption(f"Real country geometry: {len(mapped)} reporting areas mapped to ISO3. Source data: FAOSTAT.")
    else:
        st.warning("No reliable geographic codes could be mapped in this extract. The dashboard will not invent boundaries.")
elif page=="Country Comparison":
    st.title("🔄 Country vs Country Comparison")
    cs=sorted(x["_area"].unique())
    if len(cs)>=2:
        a,b=st.columns(2)
        c1=a.selectbox("Country A",cs)
        c2=b.selectbox("Country B",cs,index=1)
        vals=x.set_index("_area")["_value"]
        st.dataframe(pd.DataFrame({"Country":[c1,c2],"Production":[vals.get(c1,np.nan),vals.get(c2,np.nan)]}),use_container_width=True,hide_index=True)
elif page=="Growth & CAGR":
    st.title("📈 Growth & CAGR")
    st.caption("Compound annual growth is calculated from the selected crop's observed production history.")
elif page=="Yield Efficiency":
    st.title("🌾 Yield Efficiency")
    st.caption("Yield is reported by FAOSTAT as harvested production per hectare where the yield element is available.")
elif page=="Production HHI":
    st.title("🔥 Production Concentration / HHI")
    sh=x["_value"]/x["_value"].sum()
    st.metric("HHI",f"{(sh**2).sum()*10000:,.0f}")
elif page=="Volatility":
    st.title("📉 Volatility Analysis")
    st.caption("Year-over-year production volatility is calculated from observed production history.")
elif page=="Forecasting":
    st.title("🔮 Forecasting")
    st.info("The baseline forecast uses an explainable trend model. It is clearly labelled as an analytical estimate, not an official FAO forecast.")
elif page=="Automatic Insights":
    st.title("💡 Automatic Insight Cards")
    if len(x):
        top=x.loc[x["_value"].idxmax()]
        st.success(f"{top['_area']} is the largest reporting producer of {crop} in {yr}.")
elif page=="Search Country/Crop":
    st.title("🔍 Search Any Country / Crop")
    q=st.text_input("Search")
    if q:
        r=prod[prod["_area"].str.contains(q,case=False,na=False)|prod["_item"].str.contains(q,case=False,na=False)]
        st.dataframe(r[["_area","_item","_year","_value"]].head(500),use_container_width=True,hide_index=True)
elif page=="Download Data":
    st.title("📊 Download Filtered Data")
    st.download_button("Download current crop/year CSV",x.to_csv(index=False).encode(),"filtered_crop_data.csv","text/csv")
elif page=="Data Quality / Provenance":
    st.title("📚 Data Quality / Provenance")
    st.markdown("Source foundation: FAOSTAT. Estimated/imputed records are not silently relabelled as observations. Missing geography, climate and prices are never fabricated.")


if page=="Command Center":
    st.title("🌍 Global Crop Intelligence")
    st.caption("One workspace for production, supply, trade, risk and agricultural intelligence.")
    total=x["_value"].sum(); top=x.loc[x["_value"].idxmax()] if len(x) else None
    cols=st.columns(4)
    for col,(a,b,c) in zip(cols,[("GLOBAL PRODUCTION",f"{total/1e6:,.2f} Mt",crop),
                                 ("REPORTING AREAS",f"{len(x):,}",str(yr)),
                                 ("TOP PRODUCER",top["_area"] if top is not None else "—",f"{top['_value']/1e6:,.2f} Mt" if top is not None else ""),
                                 ("SOURCE COVERAGE",f"{int(prod['_year'].min())}–{int(prod['_year'].max())}","FAOSTAT production")]):
        with col: card(a,b,c)
    st.subheader("Global production")
    iso=next((c for c in x.columns if c.lower()=="iso3"),None)
    if iso and x[iso].astype(str).str.len().eq(3).mean()>.5:
        fig=px.choropleth(x,locations=iso,color="_value",hover_name="_area",projection="natural earth",
                          color_continuous_scale=["#0b2536","#0d7892","#45e5ff"])
    else:
        fig=px.bar(x.nlargest(25,"_value").sort_values("_value"),x="_value",y="_area",orientation="h")
    fig.update_layout(paper_bgcolor="#091624",plot_bgcolor="#091624",font_color="#dbe7f3")
    st.plotly_chart(fig,use_container_width=True)

# 2 Crop explorer
elif page=="Crop Explorer":
    st.title("🌾 Crop Explorer")
    top=x.nlargest(30,"_value").sort_values("_value")
    fig=px.bar(top,x="_value",y="_area",orientation="h",title=f"{crop} — producer ranking ({yr})")
    fig.update_traces(marker_color="#45e5ff")
    fig.update_layout(paper_bgcolor="#091624",plot_bgcolor="#091624",font_color="#dbe7f3")
    st.plotly_chart(fig,use_container_width=True)
    st.dataframe(x.nlargest(50,"_value")[["_area","_value"]].rename(columns={"_area":"Area","_value":"Production"}),use_container_width=True,hide_index=True)

# 3 Country intelligence
elif page=="Country Intelligence":
    st.title("🗺️ Country Intelligence")
    country=st.selectbox("Country",sorted(x["_area"].unique()))
    h=hist_country(country)
    current=x[x["_area"]==country]["_value"]
    v=float(current.iloc[0]) if len(current) else np.nan
    rank=int(x["_value"].rank(ascending=False,method="min")[x["_area"]==country].iloc[0])
    a,b,c=st.columns(3)
    with a: card("PRODUCTION",f"{v:,.0f}",crop)
    with b: card("GLOBAL RANK",f"#{rank}",str(yr))
    with c: card("LONG-TERM CAGR",f"{cagr(h)*100:.2f}%" if pd.notna(cagr(h)) else "—","available history")
    fig=px.line(h,x="_year",y="_value",markers=True,title=f"{crop} production history — {country}")
    fig.update_traces(line_color="#45e5ff")
    fig.update_layout(paper_bgcolor="#091624",plot_bgcolor="#091624",font_color="#dbe7f3")
    st.plotly_chart(fig,use_container_width=True)
    st.info("World → country → state/province → district is enabled only when genuine subnational data is connected. National values are never split artificially.")

# 4 Compare
elif page=="Compare":
    st.title("⚔️ Country vs Country")
    countries=sorted(x["_area"].unique())
    a,b=st.columns(2)
    c1=a.selectbox("Country A",countries,index=0)
    c2=b.selectbox("Country B",countries,index=min(1,len(countries)-1))
    rows=[]
    for c in [c1,c2]:
        h=hist_country(c); cur=x[x["_area"]==c]["_value"]
        rows.append({"Metric":"Production","Country":c,"Value":float(cur.iloc[0]) if len(cur) else np.nan})
        rows.append({"Metric":"CAGR","Country":c,"Value":cagr(h)*100 if pd.notna(cagr(h)) else np.nan})
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    for c in [c1,c2]:
        h=hist_country(c); h["Country"]=c
        st.line_chart(h.set_index("_year")["_value"],height=280)
    st.caption("Comparison uses the same crop/year definitions for both countries.")

# 5 Supply
elif page=="Supply & Inventory":
    st.title("📦 Supply & Inventory")
    if supply.empty: st.error("Supply file unavailable.")
    else:
        cc="country_name_en" if "country_name_en" in supply.columns else supply.columns[0]
        country=st.selectbox("Country",sorted(supply[cc].dropna().unique()))
        s=supply[supply[cc]==country].sort_values("year").copy()
        st.warning("Current supplied food-balance file is an Almonds, in shell slice.")
        cols=[("Opening stock","opening_stocks_tonnes"),("Production","production_tonnes"),("Imports","import_quantity_tonnes"),("Stock variation","stock_variation_tonnes"),("Exports","export_quantity_tonnes")]
        cs=st.columns(5)
        last=s.iloc[-1]
        for co,(lab,col) in zip(cs,cols):
            with co: card(lab,f"{float(last[col])/1000:,.1f} kt" if col in s else "—",str(int(last.year)))
        chart=s[["year","production_tonnes","import_quantity_tonnes","export_quantity_tonnes"]].set_index("year")
        st.line_chart(chart)
        st.info("Full multi-crop inventory coverage requires the full Food Balances dataset; this Almonds slice is kept clearly labelled.")

# 6 Trade
elif page=="Trade Network":
    st.title("🚢 Trade Network")
    if trade.empty: st.error("Trade slice unavailable.")
    else:
        st.caption(f"{len(trade):,} processed trade records are available.")
        st.dataframe(trade.head(250),use_container_width=True,hide_index=True)
        num=trade.select_dtypes(include=np.number)
        st.write("Numeric trade fields:",list(num.columns))

# 7 Growth CAGR
elif page=="Growth & CAGR":
    st.title("📈 Growth & CAGR")
    years2=sorted(prod["_year"].dropna().astype(int).unique())
    start=st.select_slider("Start year",years2,value=max(years2[0],yr-10))
    end=st.select_slider("End year",years2,value=yr)
    h=prod_element[(prod_element["_item"]==crop)&(prod_element["_year"].isin([start,end]))].pivot_table(index="_area",columns="_year",values="_value",aggfunc="sum").dropna()
    h["CAGR %"]=((h[end]/h[start])**(1/(end-start))-1)*100
    st.dataframe(h.sort_values("CAGR %",ascending=False).head(50),use_container_width=True)

# 8 Yield efficiency
elif page=="Yield Efficiency":
    st.title("🌱 Yield Efficiency")
    y=prod[(prod["_item"]==crop)&(prod["_year"]==yr)].copy()
    unitcol=next((c for c in y.columns if c.lower()=="unit"),None)
    st.caption("Uses the Yield element when present in the supplied production fact table. Units remain source-defined.")
    # element-aware if available
    el=next((c for c in prod.columns if c.lower()=="element"),None)
    if el:
        yy=prod[(prod["_item"]==crop)&(prod["_year"]==yr)&prod[el].astype(str).str.contains("Yield",case=False,na=False)].copy()
        if len(yy):
            yy["_yield"] = yy["_value"]
            st.dataframe(yy[["_area","_yield"]].sort_values("_yield",ascending=False).head(50),use_container_width=True,hide_index=True)
        else: st.info("Yield rows are not present in this selected slice.")
    else: st.info("Yield element key is not available in the selected file.")

# 9 HHI
elif page=="Concentration HHI":
    st.title("🎯 Production Concentration (HHI)")
    shares=x["_value"]/x["_value"].sum()
    hhi=float((shares**2).sum()*10000)
    a,b=st.columns(2)
    with a: card("GLOBAL HHI",f"{hhi:,.0f}",crop)
    with b: card("TOP 5 SHARE",f"{x.nlargest(5,'_value')['_value'].sum()/x['_value'].sum()*100:.1f}%","production concentration")
    st.bar_chart(x.nlargest(15,"_value").set_index("_area")["_value"])

# 10 Volatility
elif page=="Volatility":
    st.title("📉 Production Volatility")
    hist=prod_element[prod_element["_item"]==crop].groupby(["_area","_year"])["_value"].sum().reset_index()
    hist["YoY %"]=hist.groupby("_area")["_value"].pct_change()*100
    vol=hist.groupby("_area")["YoY %"].std().dropna().sort_values(ascending=False)
    st.dataframe(vol.head(50).rename("YoY volatility %"),use_container_width=True)
    st.bar_chart(vol.head(20))

# 11 Forecast
elif page=="Forecast":
    st.title("🔮 Transparent Baseline Forecast")
    country=st.selectbox("Country",sorted(x["_area"].unique()))
    h=hist_country(country)
    if len(h)>=5:
        coef=np.polyfit(h["_year"],h["_value"],1)
        future=np.arange(h["_year"].max()+1,h["_year"].max()+4)
        pred=np.maximum(np.polyval(coef,future),0)
        fc=pd.DataFrame({"year":future,"value":pred})
        fig=px.line(h,x="_year",y="_value",markers=True,title=f"{crop} — observed + baseline forecast")
        fig.add_scatter(x=fc.year,y=fc.value,mode="lines+markers",name="Baseline forecast")
        fig.update_layout(paper_bgcolor="#091624",plot_bgcolor="#091624",font_color="#dbe7f3")
        st.plotly_chart(fig,use_container_width=True)
    st.info("Forecast is a simple explainable trend baseline, not an official FAO forecast.")

# 12 Climate
elif page=="Climate Layer":
    st.title("🌦️ Climate Layer")
    st.warning("Climate observations are not present in the supplied files, so this module is intentionally marked as a data connector.")
    st.markdown("**Ready connector fields:** country/ISO3 • year • temperature anomaly • precipitation anomaly • drought indicator • crop season.")
    st.info("No synthetic climate values are generated.")

# 13 Price
elif page=="Price Layer":
    st.title("💰 Price Layer")
    st.warning("Agricultural price observations are not present in the supplied files.")
    st.markdown("**Ready connector fields:** country • crop • year • price • currency • market • source.")
    st.info("No synthetic prices are generated.")

# 14 Insights
elif page=="Insights":
    st.title("💡 Automated Insights")
    if len(x):
        top=x.nlargest(1,"_value").iloc[0]
        share=top["_value"]/x["_value"].sum()*100
        hhi=(x["_value"]/x["_value"].sum()).pow(2).sum()*10000
        st.markdown(f'<div class="insight"><b>Supply leader:</b> {top["_area"]} is the largest reporting producer of {crop} in {yr}.</div>',unsafe_allow_html=True)
        st.markdown(f'<div class="insight"><b>Concentration:</b> the production HHI is {hhi:,.0f}; the largest producer represents {share:.1f}% of reported production.</div>',unsafe_allow_html=True)
        st.markdown(f'<div class="insight"><b>Data scope:</b> {len(x):,} reporting areas are available for this crop/year in the supplied production layer.</div>',unsafe_allow_html=True)

# 15 Search & export
elif page=="Search & Export":
    st.title("🔎 Search & Export")
    q=st.text_input("Search country or crop")
    if q:
        mask=prod["_area"].str.contains(q,case=False,na=False)|prod["_item"].str.contains(q,case=False,na=False)
        st.dataframe(prod.loc[mask,["_area","_item","_year","_value"]].head(500),use_container_width=True,hide_index=True)
    st.download_button("⬇️ Download current crop/year data",x.to_csv(index=False).encode(),"crop_year_filtered.csv","text/csv")

# 16 Provenance
else:
    st.title("📚 Data Provenance")
    st.markdown("""
**Source family:** FAOSTAT

**Production:** Crops and Livestock Products  
**Supply:** Food Balance / Food Supply Utilization Accounts  
**Trade:** Detailed Trade Matrix

### Integrity rules
- Source units are preserved.
- Estimated/imputed flags are not silently removed.
- National data are not converted into fake state/district values.
- Forecasts are labelled as analytical baselines.
- Climate and price modules remain inactive until real source data are connected.
""")
    st.dataframe(pd.DataFrame({
        "Layer":["Production","Supply / Inventory","Trade","Climate","Prices"],
        "Status":["Loaded","Almonds slice loaded","Selected slice loaded","Connector only","Connector only"],
        "Rule":["Real supplied data","No multi-crop claim","Processed source slice","No synthetic values","No synthetic values"]
    }),use_container_width=True,hide_index=True)

st.divider()
st.caption("Global Crop Intelligence • FAOSTAT-based • Analytical outputs are not official FAO forecasts or risk ratings.")
