import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

try:
    import pycountry
except ImportError:
    pycountry = None


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Global Crop Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# PREMIUM RESPONSIVE DESIGN
# ============================================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(
            circle at 80% 5%,
            rgba(42,112,145,.18),
            transparent 30%
        ),
        linear-gradient(
            135deg,
            #040812 0%,
            #07111e 50%,
            #050a13 100%
        );
    color:#eef7ff;
}

.block-container {
    max-width:1700px;
    padding:1.1rem 1.5rem 2.5rem;
}

[data-testid="stSidebar"] {
    background:linear-gradient(
        180deg,
        #06101c,
        #081522
    );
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
    background:
        radial-gradient(
            circle at 35% 30%,
            #a6f7ff,
            #25d4ef 38%,
            #07506b 72%
        );
    box-shadow:0 0 30px rgba(68,231,255,.35);
}

.gci-title {
    font-size:1.25rem;
    font-weight:850;
    letter-spacing:.08em;
    color:#ffffff;
}

.gci-sub {
    font-size:.55rem;
    letter-spacing:.16em;
    color:#71899f;
}

.hero {
    background:
        linear-gradient(
            110deg,
            rgba(10,25,40,.96),
            rgba(8,19,31,.82)
        );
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
    color:#ffffff;
}

.hero p {
    color:#91a8bb;
    margin:0;
}

.card {
    background:
        linear-gradient(
            145deg,
            rgba(12,27,43,.97),
            rgba(7,17,29,.97)
        );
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
    background:
        linear-gradient(
            90deg,
            #0a2030,
            #0a1725
        );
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
    padding:5px;
    overflow:hidden;
}

[data-testid="stDataFrame"] {
    border:1px solid #183249;
    border-radius:14px;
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


# ============================================================
# DATA LOADING
# ============================================================

ROOT = Path(__file__).parent


def load_csv(filename):
    path = ROOT / filename

    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path, low_memory=False)
    except Exception as e:
        st.error(f"Unable to load {filename}: {e}")
        return pd.DataFrame()


prod = load_csv("fact_crop_production_selected.csv")
trade = load_csv("trade_selected_2015_2024.csv")
supply = load_csv("result (2).csv")


# ============================================================
# PRODUCTION NORMALIZATION
# ============================================================

if not prod.empty:

    lower_cols = {
        str(c).lower().strip(): c
        for c in prod.columns
    }

    area_col = (
        lower_cols.get("area")
        or lower_cols.get("country")
        or lower_cols.get("country_name_en")
    )

    item_col = lower_cols.get("item")
    year_col = lower_cols.get("year")
    value_col = lower_cols.get("value")

    if not all([area_col, item_col, year_col, value_col]):
        st.error("Production dataset does not contain the expected fields.")
        st.stop()

    prod["_area"] = prod[area_col].astype(str).str.strip()
    prod["_item"] = prod[item_col].astype(str).str.strip()
    prod["_year"] = pd.to_numeric(
        prod[year_col],
        errors="coerce"
    )
    prod["_value"] = pd.to_numeric(
        prod[value_col],
        errors="coerce"
    )


if prod.empty:
    st.error("Production dataset is missing.")
    st.stop()


# ============================================================
# HELPERS
# ============================================================

def production_rows():
    if "Element" in prod.columns:
        return prod[
            prod["Element"]
            .astype(str)
            .str.strip()
            .str.lower()
            .eq("production")
        ].copy()

    return prod.copy()


prod_element = production_rows()

items = sorted(
    prod["_item"]
    .dropna()
    .unique()
)


years = sorted(
    prod["_year"]
    .dropna()
    .astype(int)
    .unique()
)


def card(title, value, subtitle=""):
    st.markdown(
        f"""
        <div class="card">
            <div class="small">{title}</div>
            <div class="big">{value}</div>
            <div class="small">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def insight(title, text):
    st.markdown(
        f"""
        <div class="insight">
            <b>{title}</b><br>
            {text}
        </div>
        """,
        unsafe_allow_html=True
    )


def iso3_from_m49(value):

    try:

        if pycountry is None:
            return None

        code = str(int(float(value))).zfill(3)

        country = pycountry.countries.get(
            numeric=code
        )

        if country:
            return country.alpha_3

    except Exception:
        pass

    return None


def history(country, crop):
    h = prod_element[
        (prod_element["_area"] == country) &
        (prod_element["_item"] == crop)
    ]

    return (
        h.groupby(
            "_year",
            as_index=False
        )["_value"]
        .sum()
        .sort_values("_year")
    )


def calculate_cagr(series):

    if len(series) < 2:
        return np.nan

    first = series["_value"].iloc[0]
    last = series["_value"].iloc[-1]

    if first <= 0:
        return np.nan

    years_diff = (
        series["_year"].iloc[-1]
        - series["_year"].iloc[0]
    )

    if years_diff <= 0:
        return np.nan

    return (
        (last / first) ** (1 / years_diff) - 1
    )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class="gci-brand">
            <div class="gci-orb"></div>
            <div>
                <div class="gci-title">GCI</div>
                <div class="gci-sub">
                    GLOBAL CROP INTELLIGENCE
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption("COMMAND CENTER")

    page = st.radio(
        "MODULE",
        [
            "🌍 Real Country Map",
            "🗺️ Subnational Drill-down",
            "🔄 Country Comparison",
            "📈 Growth & CAGR",
            "🌾 Yield Efficiency",
            "🚢 Trade Dependency",
            "📦 Supply-Demand Balance",
            "🔥 Production HHI",
            "📉 Volatility Analysis",
            "🔮 Forecasting",
            "🌦️ Climate Risk",
            "💰 Agricultural Prices",
            "💡 Automatic Insights",
            "🔍 Search Country/Crop",
            "📊 Download Filtered Data",
            "📚 Data Quality / Provenance"
        ]
    )

    crop = st.selectbox(
        "Crop",
        items,
        index=(
            items.index("Wheat")
            if "Wheat" in items
            else 0
        )
    )

    year = st.slider(
        "Year",
        min_value=min(years),
        max_value=max(years),
        value=max(years)
    )


# ============================================================
# FILTERED DATA
# ============================================================

x = prod_element[
    (prod_element["_item"] == crop) &
    (prod_element["_year"] == year)
].copy()


# ============================================================
# 1. REAL COUNTRY MAP
# ============================================================

if page == "🌍 Real Country Map":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">
                GLOBAL PRODUCTION INTELLIGENCE
            </div>
            <h1>🌍 Interactive Crop Production Map</h1>
            <p>
                Explore production intensity by country,
                crop and year.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    map_df = x.copy()

    code_col = next(
        (
            c for c in map_df.columns
            if str(c).lower().replace("_", " ")
            in [
                "area code",
                "m49 code",
                "m49"
            ]
        ),
        None
    )

    if code_col:

        map_df["_iso3"] = (
            map_df[code_col]
            .map(iso3_from_m49)
        )

    else:

        map_df["_iso3"] = None

    map_df = map_df[
        map_df["_iso3"].notna()
        & map_df["_value"].notna()
    ].copy()

    if len(map_df):

        total = map_df["_value"].sum()

        leader = map_df.loc[
            map_df["_value"].idxmax()
        ]

        leader_share = (
            leader["_value"] / total * 100
            if total
            else 0
        )

        k1, k2, k3, k4 = st.columns(4)

        with k1:
            card(
                "SELECTED CROP",
                crop,
                f"Reporting year {year}"
            )

        with k2:
            card(
                "GLOBAL PRODUCTION",
                f"{total / 1e6:,.2f} M",
                "reported units"
            )

        with k3:
            card(
                "COUNTRIES MAPPED",
                f"{len(map_df):,}",
                "valid ISO3 geography"
            )

        with k4:
            card(
                "TOP PRODUCER",
                leader["_area"],
                f"{leader_share:.1f}% of mapped output"
            )

        st.markdown("")

        fig = px.choropleth(
            map_df,
            locations="_iso3",
            locationmode="ISO-3",
            color="_value",
            hover_name="_area",
            custom_data=[
                "_value",
                "_iso3"
            ],
            projection="natural earth",
            color_continuous_scale=[
                "#07111e",
                "#083b4d",
                "#087c91",
                "#20c6d9",
                "#7af2df"
            ],
            labels={
                "_value": "Production"
            }
        )

        fig.update_traces(
            marker_line_color="#17384d",
            marker_line_width=.55,
            hovertemplate=(
                "<b>%{hovertext}</b><br>"
                "Production: %{customdata[0]:,.0f}<br>"
                "ISO3: %{customdata[1]}"
                "<extra></extra>"
            )
        )

        fig.update_geos(
            showframe=False,
            showcoastlines=True,
            coastlinecolor="#315268",
            coastlinewidth=.7,
            showcountries=True,
            countrycolor="#25465a",
            countrywidth=.55,
            showland=True,
            landcolor="#07121e",
            showocean=True,
            oceancolor="#030914",
            showlakes=True,
            lakecolor="#04101b",
            bgcolor="rgba(0,0,0,0)"
        )

        fig.update_layout(
            height=580,
            margin=dict(
                l=0,
                r=0,
                t=5,
                b=5
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                family="Arial",
                color="#dceaf4"
            ),
            coloraxis_colorbar=dict(
                title="Production",
                thickness=12,
                len=.65,
                outlinewidth=0
            ),
            hoverlabel=dict(
                bgcolor="#081522",
                bordercolor="#45e5ff",
                font=dict(
                    color="#ffffff",
                    size=12
                )
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "scrollZoom": True,
                "responsive": True
            }
        )

        st.markdown("### Executive Signals")

        a, b, c = st.columns(3)

        with a:
            insight(
                "🏆 Production Leader",
                f"{leader['_area']} leads {crop} "
                f"production with "
                f"{leader['_value']:,.0f} reported units."
            )

        top5_share = (
            map_df.nlargest(5, "_value")["_value"].sum()
            / total * 100
            if total
            else 0
        )

        with b:
            insight(
                "🔥 Concentration",
                f"The top five mapped producers "
                f"account for {top5_share:.1f}% "
                f"of reported output."
            )

        with c:
            insight(
                "📡 Coverage",
                f"{len(map_df):,} reporting areas "
                f"have reliable geographic identifiers."
            )

        st.markdown("### 🌾 Top Producers")

        table = (
            map_df
            .nlargest(15, "_value")
            [
                [
                    "_area",
                    "_value",
                    "_iso3"
                ]
            ]
            .rename(
                columns={
                    "_area": "Country",
                    "_value": "Production",
                    "_iso3": "ISO3"
                }
            )
        )

        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning(
            "No reliable geographic identifier is available "
            "for this crop/year selection."
        )


# ============================================================
# 2. SUBNATIONAL DRILL-DOWN
# ============================================================

elif page == "🗺️ Subnational Drill-down":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">GEOGRAPHIC DRILL-DOWN</div>
            <h1>🗺️ State / Province / District</h1>
            <p>Explore genuine administrative observations.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.warning(
        "The supplied production dataset is national/reporting-area "
        "level. No state/province/district observations were supplied."
    )

    insight(
        "Data integrity rule",
        "National totals are never divided into artificial "
        "state or district values."
    )


# ============================================================
# 3. COUNTRY COMPARISON
# ============================================================

elif page == "🔄 Country Comparison":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">BENCHMARKING</div>
            <h1>🔄 Country vs Country</h1>
            <p>Compare production performance using the same crop.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    countries = sorted(
        x["_area"].dropna().unique()
    )

    if len(countries) >= 2:

        a, b = st.columns(2)

        with a:
            country_a = st.selectbox(
                "Country A",
                countries,
                index=0
            )

        with b:
            country_b = st.selectbox(
                "Country B",
                countries,
                index=1
            )

        va = x[
            x["_area"] == country_a
        ]["_value"].sum()

        vb = x[
            x["_area"] == country_b
        ]["_value"].sum()

        ca, cb, cc = st.columns(3)

        with ca:
            card(
                country_a,
                f"{va:,.0f}",
                crop
            )

        with cb:
            card(
                country_b,
                f"{vb:,.0f}",
                crop
            )

        with cc:
            difference = va - vb

            card(
                "DIFFERENCE",
                f"{difference:,.0f}",
                f"{country_a} − {country_b}"
            )

        comparison = pd.DataFrame({
            "Country":[
                country_a,
                country_b
            ],
            "Production":[
                va,
                vb
            ]
        })

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Not enough countries for comparison.")


# ============================================================
# 4. GROWTH & CAGR
# ============================================================

elif page == "📈 Growth & CAGR":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">LONG-TERM PERFORMANCE</div>
            <h1>📈 Growth & CAGR</h1>
            <p>Rank countries by observed production growth.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if len(years) >= 2:

        start_year = st.select_slider(
            "Start year",
            options=years,
            value=years[max(0, len(years)-10)]
        )

        end_year = st.select_slider(
            "End year",
            options=years,
            value=years[-1]
        )

        if end_year > start_year:

            start = prod_element[
                (prod_element["_item"] == crop) &
                (prod_element["_year"] == start_year)
            ]

            end = prod_element[
                (prod_element["_item"] == crop) &
                (prod_element["_year"] == end_year)
            ]

            s = start.groupby(
                "_area"
            )["_value"].sum()

            e = end.groupby(
                "_area"
            )["_value"].sum()

            growth = pd.DataFrame({
                "Start":s,
                "End":e
            }).dropna()

            growth = growth[
                (growth["Start"] > 0) &
                (growth["End"] >= 0)
            ]

            growth["CAGR %"] = (
                (
                    growth["End"]
                    / growth["Start"]
                )
                ** (
                    1 / (end_year - start_year)
                )
                - 1
            ) * 100

            st.dataframe(
                growth
                .sort_values(
                    "CAGR %",
                    ascending=False
                )
                .head(50),
                use_container_width=True
            )


# ============================================================
# 5. YIELD EFFICIENCY
# ============================================================

elif page == "🌾 Yield Efficiency":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">PRODUCTIVITY</div>
            <h1>🌾 Yield Efficiency</h1>
            <p>Compare crop yield across reporting areas.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if "Element" in prod.columns:

        yield_df = prod[
            (prod["_item"] == crop) &
            (prod["_year"] == year) &
            (
                prod["Element"]
                .astype(str)
                .str.lower()
                .str.contains("yield")
            )
        ].copy()

        if len(yield_df):

            yield_df["_yield"] = yield_df["_value"]

            result = (
                yield_df
                .groupby("_area")["_yield"]
                .mean()
                .sort_values(
                    ascending=False
                )
                .reset_index()
            )

            result.columns = [
                "Country",
                "Yield"
            ]

            st.dataframe(
                result.head(50),
                use_container_width=True,
                hide_index=True
            )

            chart = result.head(20).sort_values(
                "Yield"
            )

            fig = px.bar(
                chart,
                x="Yield",
                y="Country",
                orientation="h",
                title=f"{crop} yield — {year}"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#dbe7f3"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info(
                "Yield rows are not available for this selection."
            )


# ============================================================
# 6. TRADE DEPENDENCY
# ============================================================

elif page == "🚢 Trade Dependency":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">TRADE EXPOSURE</div>
            <h1>🚢 Trade Dependency</h1>
            <p>Compare imports with domestic production.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if trade.empty:

        st.error(
            "Trade dataset is unavailable."
        )

    else:

        trade_items = sorted(
            trade["Item"]
            .dropna()
            .astype(str)
            .unique()
        )

        selected_trade_crop = st.selectbox(
            "Trade crop",
            trade_items,
            index=(
                trade_items.index(crop)
                if crop in trade_items
                else 0
            )
        )

        reporter_col = "Reporter Countries"

        t = trade[
            trade["Item"].astype(str)
            == selected_trade_crop
        ].copy()

        t["_value"] = pd.to_numeric(
            t["Value"],
            errors="coerce"
        )

        imports = t[
            t["Element"]
            .astype(str)
            .str.lower()
            .eq("import quantity")
        ]

        exports = t[
            t["Element"]
            .astype(str)
            .str.lower()
            .eq("export quantity")
        ]

        imp = (
            imports
            .groupby(reporter_col)["_value"]
            .sum()
        )

        exp = (
            exports
            .groupby(reporter_col)["_value"]
            .sum()
        )

        p = prod_element[
            prod_element["_item"]
            == selected_trade_crop
        ]

        p = (
            p.groupby("_area")["_value"]
            .sum()
        )

        result = pd.DataFrame({
            "Imports":imp,
            "Exports":exp,
            "Production":p
        }).fillna(0)

        result["Import Dependency %"] = np.where(
            result["Production"] > 0,
            result["Imports"]
            / result["Production"]
            * 100,
            np.nan
        )

        st.dataframe(
            result
            .sort_values(
                "Import Dependency %",
                ascending=False
            )
            .head(50),
            use_container_width=True
        )


# ============================================================
# 7. SUPPLY-DEMAND BALANCE
# ============================================================

elif page == "📦 Supply-Demand Balance":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">FOOD BALANCE</div>
            <h1>📦 Supply-Demand Balance</h1>
            <p>Inspect supplied food-balance observations.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if supply.empty:

        st.error(
            "Supply dataset is unavailable."
        )

    else:

        st.warning(
            "The supplied Food Balance dataset is an "
            "Almonds, in shell slice."
        )

        country_col = "country_name_en"

        countries = sorted(
            supply[country_col]
            .dropna()
            .unique()
        )

        selected_country = st.selectbox(
            "Country",
            countries
        )

        s = supply[
            supply[country_col]
            == selected_country
        ].copy()

        s["year"] = pd.to_numeric(
            s["year"],
            errors="coerce"
        )

        s = s.sort_values("year")

        latest = s.iloc[-1]

        production = latest.get(
            "production_tonnes",
            np.nan
        )

        imports = latest.get(
            "import_quantity_tonnes",
            np.nan
        )

        exports = latest.get(
            "export_quantity_tonnes",
            np.nan
        )

        food = latest.get(
            "food_supply_quantity_tonnesonnes_tonnes",
            np.nan
        )

        balance = (
            production
            + imports
            - exports
            - food
        )

        a, b, c, d = st.columns(4)

        with a:
            card(
                "PRODUCTION",
                f"{production:,.0f}",
                "tonnes"
            )

        with b:
            card(
                "IMPORTS",
                f"{imports:,.0f}",
                "tonnes"
            )

        with c:
            card(
                "EXPORTS",
                f"{exports:,.0f}",
                "tonnes"
            )

        with d:
            card(
                "BALANCE",
                f"{balance:,.0f}",
                "simplified balance"
            )

        st.line_chart(
            s.set_index("year")[
                [
                    "production_tonnes",
                    "import_quantity_tonnes",
                    "export_quantity_tonnes"
                ]
            ]
        )


# ============================================================
# 8. PRODUCTION HHI
# ============================================================

elif page == "🔥 Production HHI":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">MARKET CONCENTRATION</div>
            <h1>🔥 Production Concentration / HHI</h1>
            <p>Measure concentration of global production.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if len(x):

        total = x["_value"].sum()

        shares = (
            x["_value"]
            / total
        )

        hhi = (
            shares.pow(2).sum()
            * 10000
        )

        top5 = (
            x.nlargest(5, "_value")
            ["_value"]
            .sum()
            / total
            * 100
        )

        a, b = st.columns(2)

        with a:
            card(
                "HHI",
                f"{hhi:,.0f}",
                "0–10,000 scale"
            )

        with b:
            card(
                "TOP 5 SHARE",
                f"{top5:.1f}%",
                "global production"
            )

        chart = (
            x.nlargest(15, "_value")
            .sort_values("_value")
        )

        fig = px.bar(
            chart,
            x="_value",
            y="_area",
            orientation="h",
            title=f"{crop} production concentration"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#dbe7f3"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# ============================================================
# 9. VOLATILITY
# ============================================================

elif page == "📉 Volatility Analysis":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">STABILITY ANALYTICS</div>
            <h1>📉 Production Volatility</h1>
            <p>Year-over-year production variability.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    hist = (
        prod_element[
            prod_element["_item"] == crop
        ]
        .groupby(
            ["_area", "_year"],
            as_index=False
        )["_value"]
        .sum()
        .sort_values(
            ["_area", "_year"]
        )
    )

    hist["YoY %"] = (
        hist
        .groupby("_area")["_value"]
        .pct_change()
        * 100
    )

    volatility = (
        hist
        .groupby("_area")["YoY %"]
        .std()
        .dropna()
        .sort_values(
            ascending=False
        )
    )

    st.dataframe(
        volatility
        .head(50)
        .rename("YoY volatility %")
        .to_frame(),
        use_container_width=True
    )

    fig = px.bar(
        volatility.head(20).reset_index(),
        x="YoY %",
        y="_area",
        orientation="h",
        title=f"{crop} — highest volatility"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#dbe7f3"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# 10. FORECASTING
# ============================================================

elif page == "🔮 Forecasting":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">FORWARD VIEW</div>
            <h1>🔮 Production Forecast</h1>
            <p>Transparent baseline trend forecast.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    countries = sorted(
        x["_area"].dropna().unique()
    )

    if countries:

        country = st.selectbox(
            "Country",
            countries
        )

        h = history(
            country,
            crop
        )

        if len(h) >= 5:

            coefficients = np.polyfit(
                h["_year"],
                h["_value"],
                1
            )

            future_years = np.arange(
                int(h["_year"].max()) + 1,
                int(h["_year"].max()) + 4
            )

            forecast_values = np.maximum(
                np.polyval(
                    coefficients,
                    future_years
                ),
                0
            )

            forecast = pd.DataFrame({
                "Year":future_years,
                "Production":forecast_values
            })

            fig = px.line(
                h,
                x="_year",
                y="_value",
                markers=True,
                title=f"{crop} — {country}"
            )

            fig.add_scatter(
                x=forecast["Year"],
                y=forecast["Production"],
                mode="lines+markers",
                name="Baseline forecast"
            )

            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#dbe7f3"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.dataframe(
                forecast,
                use_container_width=True,
                hide_index=True
            )

            st.info(
                "This is an explainable trend baseline, "
                "not an official FAO forecast."
            )

        else:

            st.info(
                "At least five historical observations "
                "are required."
            )


# ============================================================
# 11. CLIMATE RISK
# ============================================================

elif page == "🌦️ Climate Risk":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">CLIMATE INTELLIGENCE</div>
            <h1>🌦️ Climate Risk Layer</h1>
            <p>Prepared connector for real climate observations.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.warning(
        "No climate dataset was supplied with this project."
    )

    st.markdown(
        """
        **Expected real-data fields**

        - Country / ISO3
        - Year
        - Temperature anomaly
        - Precipitation anomaly
        - Drought indicator
        - Crop season

        No synthetic climate-risk scores are generated.
        """
    )


# ============================================================
# 12. AGRICULTURAL PRICES
# ============================================================

elif page == "💰 Agricultural Prices":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">MARKET PRICES</div>
            <h1>💰 Agricultural Price Layer</h1>
            <p>Prepared connector for real price observations.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.warning(
        "No agricultural price dataset was supplied."
    )

    st.markdown(
        """
        **Expected real-data fields**

        - Country
        - Crop
        - Year
        - Price
        - Currency
        - Market
        - Source
        """
    )


# ============================================================
# 13. AUTOMATIC INSIGHTS
# ============================================================

elif page == "💡 Automatic Insights":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">DECISION SUPPORT</div>
            <h1>💡 Automatic Insight Cards</h1>
            <p>Automatically generated observations from supplied data.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if len(x):

        total = x["_value"].sum()

        leader = x.loc[
            x["_value"].idxmax()
        ]

        leader_share = (
            leader["_value"]
            / total
            * 100
            if total
            else 0
        )

        shares = (
            x["_value"]
            / total
        )

        hhi = (
            shares.pow(2).sum()
            * 10000
        )

        top5_share = (
            x.nlargest(5, "_value")["_value"].sum()
            / total
            * 100
            if total
            else 0
        )

        insight(
            "🏆 Production Leader",
            f"{leader['_area']} is the largest "
            f"reporting producer of {crop} in {year}."
        )

        insight(
            "📊 Leader Share",
            f"{leader['_area']} represents "
            f"{leader_share:.1f}% of mapped production."
        )

        insight(
            "🔥 Concentration",
            f"Production HHI is {hhi:,.0f}."
        )

        insight(
            "🌍 Top Five",
            f"The five largest producers account "
            f"for {top5_share:.1f}% of reported output."
        )

        insight(
            "📡 Coverage",
            f"{len(x):,} reporting areas are available "
            f"for this crop/year."
        )


# ============================================================
# 14. SEARCH ANY COUNTRY / CROP
# ============================================================

elif page == "🔍 Search Country/Crop":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">GLOBAL SEARCH</div>
            <h1>🔍 Search Country / Crop</h1>
            <p>Search the supplied production dataset.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    query = st.text_input(
        "Search any country or crop",
        placeholder="Example: India, Wheat, Rice..."
    )

    if query:

        mask = (
            prod["_area"]
            .str.contains(
                query,
                case=False,
                na=False
            )
            |
            prod["_item"]
            .str.contains(
                query,
                case=False,
                na=False
            )
        )

        result = prod.loc[
            mask,
            [
                "_area",
                "_item",
                "_year",
                "_value"
            ]
        ].copy()

        result.columns = [
            "Country",
            "Crop",
            "Year",
            "Value"
        ]

        st.dataframe(
            result.head(1000),
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 15. DOWNLOAD FILTERED DATA
# ============================================================

elif page == "📊 Download Filtered Data":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">DATA EXPORT</div>
            <h1>📊 Download Filtered Data</h1>
            <p>Export the current crop and year selection.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    export_df = x.copy()

    st.write(
        f"**Rows available:** {len(export_df):,}"
    )

    st.dataframe(
        export_df.head(100),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download CSV",
        data=export_df.to_csv(
            index=False
        ).encode("utf-8"),
        file_name=(
            f"{crop.replace(' ','_')}_{year}.csv"
        ),
        mime="text/csv"
    )


# ============================================================
# 16. DATA QUALITY / PROVENANCE
# ============================================================

elif page == "📚 Data Quality / Provenance":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">TRUST & TRACEABILITY</div>
            <h1>📚 Data Quality / Provenance</h1>
            <p>Understand exactly what is supplied and calculated.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    provenance = pd.DataFrame({
        "Layer":[
            "Production",
            "Trade",
            "Food Balance",
            "Climate",
            "Agricultural Prices"
        ],
        "Status":[
            "Loaded",
            "Loaded",
            "Almonds slice loaded",
            "Not supplied",
            "Not supplied"
        ],
        "Treatment":[
            "Observed source data",
            "Observed source data",
            "Observed source slice",
            "Connector only",
            "Connector only"
        ]
    })

    st.dataframe(
        provenance,
        use_container_width=True,
        hide_index=True
    )

    st.markdown(
        """
        ### Integrity Rules

        ✅ Source values are preserved.

        ✅ Production, yield and area are kept as separate elements.

        ✅ National totals are not artificially split into districts.

        ✅ Forecasts are labelled as analytical baselines.

        ✅ Missing climate data is not fabricated.

        ✅ Missing price data is not fabricated.

        ✅ Geography is mapped only when a reliable code exists.
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Global Crop Intelligence • FAOSTAT-based analytical dashboard • "
    "Forecast outputs are analytical estimates and are not official FAO forecasts."
)
