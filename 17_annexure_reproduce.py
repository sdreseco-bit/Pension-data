"""
17_annexure_reproduce.py
========================
Self-contained replication script for every table and figure in ANNEXURE.md.
"From Savings to Security: Rethinking India's Pension System"
MOCCM Symposium, IIT Bombay, 15 January 2027

USAGE
-----
  python analysis/17_annexure_reproduce.py

REQUIREMENTS
------------
  Python 3.11+   pandas  numpy  matplotlib  openpyxl
  Run analysis/00_read_data.py once first to build the *.pkl files.

OUTPUTS
-------
  analysis/tables/   — all CSV tables
  analysis/figures/  — all PNG figures
  analysis/annexure_reproduce_log.txt — run log

Each section is labelled with the annexure item it produces.
"""

import pickle, os, pathlib, warnings, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.colors as mcolors

warnings.filterwarnings("ignore")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE = pathlib.Path(r"c:\Users\susan\Downloads\Pension Data\analysis")
TBLS = BASE / "tables";   TBLS.mkdir(exist_ok=True)
FIGS = BASE / "figures";  FIGS.mkdir(exist_ok=True)
STYLE = dict(dpi=150, bbox_inches="tight")

# colour palette (consistent throughout)
BLUE   = "#1f77b4"
ORANGE = "#ff7f0e"
GREEN  = "#2ca02c"
RED    = "#d62728"
PURPLE = "#9467bd"
GREY   = "#7f7f7f"
NAVY   = "#2E4057"

log = []
def say(msg):
    print(msg); log.append(msg)

def load(name):
    p = BASE / f"{name}.pkl"
    with open(p, "rb") as f:
        return pickle.load(f)

def save_csv(df, name):
    path = TBLS / name
    df.to_csv(path, index=False)
    say(f"  saved {name}")

def save_fig(name):
    path = FIGS / name
    plt.savefig(path, **STYLE)
    plt.close()
    say(f"  saved {name}")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION A — eNPS Channel Growth and Persistence
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== SECTION A: eNPS Channel Growth and Persistence ===")

# ── Parse A21 (eNPS) ──────────────────────────────────────────────────────────
raw21 = list(load("A21_eNPS").values())[0]
enps = raw21.iloc[3:14].copy()
enps.columns = ["_drop", "_sr", "FY", "enps_subs", "contrib_cum_cr"]
enps = enps[["FY","enps_subs","contrib_cum_cr"]].copy()
enps["enps_subs"]      = pd.to_numeric(enps["enps_subs"],      errors="coerce")
enps["contrib_cum_cr"] = pd.to_numeric(enps["contrib_cum_cr"], errors="coerce")
enps = enps.dropna().reset_index(drop=True)
enps["FY"] = enps["FY"].astype(str).str.strip()

# Annual flow = first difference of cumulative column
enps["contrib_flow_cr"] = enps["contrib_cum_cr"].diff().fillna(enps["contrib_cum_cr"].iloc[0])
enps["contrib_per_sub"] = enps["contrib_flow_cr"] * 1e7 / enps["enps_subs"]

# ── Parse A3 for All Citizen totals ───────────────────────────────────────────
raw3 = list(load("A3_subscribers_sector").values())[0]
raw3.columns = raw3.iloc[0]
raw3 = raw3.iloc[1:].copy()
raw3.columns = ["period","APY","ALL_CITIZEN","CG","CORPORATE","NPS_LITE","NPS_VATSALYA","SG"]
raw3 = raw3[raw3["period"].notna() &
            raw3["period"].astype(str).str.startswith("Mar")].copy()
raw3["ALL_CITIZEN"] = pd.to_numeric(raw3["ALL_CITIZEN"], errors="coerce")

def period_to_fy(p):
    yr = int(str(p).replace("Mar-", ""))
    return f"{yr-1}-{yr}"                       # → "2015-2016" to match A21

raw3["fy"] = raw3["period"].apply(period_to_fy)
enps = enps.merge(raw3[["fy","ALL_CITIZEN"]], left_on="FY", right_on="fy", how="left")
enps["enps_share_pct"] = enps["enps_subs"] / enps["ALL_CITIZEN"] * 100

# ── TABLE A1 ──────────────────────────────────────────────────────────────────
say("\nTable A1: eNPS Subscriber Growth and Contribution Flow")
t_a1 = enps[["FY","enps_subs","contrib_flow_cr","contrib_per_sub","ALL_CITIZEN","enps_share_pct"]].copy()
t_a1.columns = ["FY","eNPS Subscribers","Annual Contribution (Rs cr)",
                "Contribution per Subscriber (Rs)","All Citizen Subscribers","eNPS Share of AC (%)"]
t_a1["Annual Contribution (Rs cr)"]  = t_a1["Annual Contribution (Rs cr)"].round(0).astype(int)
t_a1["Contribution per Subscriber (Rs)"] = t_a1["Contribution per Subscriber (Rs)"].round(0).astype(int)
t_a1["eNPS Share of AC (%)"] = t_a1["eNPS Share of AC (%)"].round(1)
save_csv(t_a1, "TA1_enps_growth.csv")
say(t_a1.to_string(index=False))

# ── FIGURE A1 (F1) · eNPS Growth dual-axis ────────────────────────────────────
say("\nFigure A1 (F1): eNPS Subscriber Growth and Annual Contribution Flow")
fig, ax1 = plt.subplots(figsize=(11, 5))
ax2 = ax1.twinx()
x = range(len(enps))
ax1.bar(x, enps["enps_subs"]/1e6, color=BLUE, alpha=0.75, label="Subscribers (mn, left)")
ax2.plot(x, enps["contrib_flow_cr"]/1e5, color=ORANGE, marker="o",
         linewidth=2.2, label="Annual contribution (Rs lakh cr, right)")
ax1.set_xticks(x)
ax1.set_xticklabels(enps["FY"], rotation=45, ha="right", fontsize=9)
ax1.set_xlabel("Financial Year")
ax1.set_ylabel("eNPS Subscribers (millions)", color=BLUE)
ax2.set_ylabel("Annual Contributions (Rs lakh crore)", color=ORANGE)
h1, l1 = ax1.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax1.legend(h1+h2, l1+l2, loc="upper left", fontsize=9)
ax1.set_title("Figure A1: eNPS Subscriber Growth and Annual Contribution Flow (2015-16 to 2025-26)\n"
              "Source: PFRDA Annual Reports, Table A21", fontsize=10)
ax1.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FA1_enps_growth.png")

# ── FIGURE A2 (F2) · eNPS channel share ──────────────────────────────────────
say("\nFigure A2 (F2): eNPS as Share of NPS All Citizen Subscriber Base")
fig, ax = plt.subplots(figsize=(11, 4.5))
x = range(len(enps))
ax.plot(x, enps["enps_share_pct"], color=GREEN, marker="s", linewidth=2.2)
ax.fill_between(x, enps["enps_share_pct"], alpha=0.15, color=GREEN)
# Annotate peak
pk = enps["enps_share_pct"].idxmax()
ax.annotate(f"Peak: {enps['enps_share_pct'].iloc[pk]:.1f}%\n({enps['FY'].iloc[pk]})",
            xy=(pk, enps["enps_share_pct"].iloc[pk]),
            xytext=(pk+0.4, enps["enps_share_pct"].iloc[pk]+1.5),
            arrowprops=dict(arrowstyle="->", color="black"), fontsize=8)
ax.set_xticks(x)
ax.set_xticklabels(enps["FY"], rotation=45, ha="right", fontsize=9)
ax.set_ylabel("eNPS share of All Citizen subscribers (%)")
ax.set_title("Figure A2: eNPS Channel Share of NPS All Citizen Subscriber Base\n"
             "Source: PFRDA A21 (eNPS) and A3 (All Citizen totals)", fontsize=10)
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FA2_enps_channel_share.png")

# ── FIGURE A3 (F3) · Corrected contribution per subscriber ───────────────────
say("\nFigure A3 (F3): Annual eNPS Contribution per Enrolled Subscriber (corrected)")
fig, ax = plt.subplots(figsize=(11, 4.5))
x = range(len(enps))
bars = ax.bar(x, enps["contrib_per_sub"]/1000, color=ORANGE, alpha=0.85)
ax.set_xticks(x)
ax.set_xticklabels(enps["FY"], rotation=45, ha="right", fontsize=9)
ax.set_ylabel("Annual contribution per subscriber (Rs thousand)")
ax.set_title("Figure A3: Annual eNPS Contribution per Enrolled Subscriber\n"
             "Note: denominator = total enrolled at year-end (active count unavailable, M8 missing)\n"
             "Source: PFRDA A21 (annual flow = first difference of cumulative column)", fontsize=9)
for i, row in enps.iterrows():
    ax.text(i, row["contrib_per_sub"]/1000 + 0.5,
            f"₹{row['contrib_per_sub']:,.0f}", ha="center", fontsize=7)
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FA3_enps_contrib_per_sub.png")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION B — Subscriber Age Profile and Lifecycle Fund Design
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== SECTION B: Subscriber Age Profile and Lifecycle Fund Design ===")

# ── Parse A11 (All Citizen age-gender) ───────────────────────────────────────
raw11 = list(load("A11_NPS_AC_age_gender").values())[0]
AGE_BANDS = ["18-20","20-25","25-30","30-35","35-40",
             "40-45","45-50","50-55","55-60","60-65","65-70","70-75","75+"]
FYS11 = [str(raw11.iloc[r, 0]).strip() for r in range(3, 14)]
records = []
col = 1
for band in AGE_BANDS:
    for fi, fy in enumerate(FYS11):
        ri = fi + 3
        m = pd.to_numeric(raw11.iloc[ri, col],   errors="coerce") or 0
        f = pd.to_numeric(raw11.iloc[ri, col+1], errors="coerce") or 0
        t = pd.to_numeric(raw11.iloc[ri, col+2], errors="coerce") or 0
        records.append({"FY": fy, "band": band, "male": m, "female": f,
                        "trans": t, "total": m+f+t})
    col += 3
ac_age = pd.DataFrame(records)

pivot_ac = ac_age.pivot_table(index="FY", columns="band",
                              values="total", aggfunc="sum")[AGE_BANDS]
pivot_pct = pivot_ac.div(pivot_ac.sum(axis=1), axis=0) * 100

# ── TABLE B1 ──────────────────────────────────────────────────────────────────
say("\nTable B1: NPS All Citizen Registrations by Age Band (% of FY total)")
# Display: aggregate 60+ for compactness
t_b1 = pivot_pct.copy()
t_b1["60+"] = t_b1[["60-65","65-70","70-75","75+"]].sum(axis=1)
display_bands = ["18-20","20-25","25-30","30-35","35-40","40-45","45-50","50-55","55-60","60+"]
t_b1 = t_b1[display_bands].round(1)
t_b1.insert(0, "FY", t_b1.index)
t_b1 = t_b1.reset_index(drop=True)
save_csv(t_b1, "TB1_age_distribution_AC.csv")
say(t_b1.to_string(index=False))

# Mean entry age for latest FY
AMM = {"18-20":19,"20-25":22.5,"25-30":27.5,"30-35":32.5,"35-40":37.5,
       "40-45":42.5,"45-50":47.5,"50-55":52.5,"55-60":57.5,
       "60-65":62.5,"65-70":67.5,"70-75":72.5,"75+":77}
w = np.array([float(pivot_pct.iloc[-1].get(b, 0)) for b in AGE_BANDS])
m = np.array([AMM[b] for b in AGE_BANDS])
mean_age = float(np.average(m, weights=w))
say(f"  Weighted mean entry age ({FYS11[-1]}): {mean_age:.1f} years")

# ── FIGURE B1 (F4) · Age heatmap ─────────────────────────────────────────────
say("\nFigure B1 (F4): Age Distribution Heatmap")
fig, ax = plt.subplots(figsize=(13, 6))
im = ax.imshow(pivot_pct.values, aspect="auto", cmap="YlOrRd", vmin=0, vmax=25)
ax.set_xticks(range(len(AGE_BANDS)))
ax.set_xticklabels(AGE_BANDS, rotation=45, ha="right", fontsize=9)
ax.set_yticks(range(len(pivot_pct)))
ax.set_yticklabels(pivot_pct.index, fontsize=9)
plt.colorbar(im, ax=ax, label="Share of annual registrations (%)")
for i in range(len(pivot_pct)):
    for j in range(len(AGE_BANDS)):
        v = pivot_pct.values[i, j]
        if v >= 1.0:
            ax.text(j, i, f"{v:.1f}", ha="center", va="center",
                    fontsize=7, color="white" if v > 15 else "black")
ax.set_title("Figure B1: Age Distribution of NPS All Citizen Annual Registrations\n"
             "Each cell = % of that FY's registrations in that age band\n"
             "Source: PFRDA Annual Reports, Table A11", fontsize=10)
plt.tight_layout()
save_fig("FB1_age_heatmap.png")

# ── FIGURE B2 (F5) · Latest-year age distribution vs LC-50 assumption ─────────
say("\nFigure B2 (F5): Age Distribution vs. LC-50 Design Assumption")
# Also parse A12 for Corporate sector
raw12 = list(load("A12_NPS_Corp_age_gender").values())[0]
corp_bands = ["18-20","20-25","26-30","31-35","36-40","41-45",
              "46-50","51-55","56-60","61-65","66-70","70-75","75+"]
clean_b = ["18-20","20-25","25-30","30-35","35-40","40-45",
           "45-50","50-55","55-60","60-65","65-70","70-75","75+"]
corp_fys = ["2015-16","2016-17","2017-18","2018-19","2019-20","2020-21",
            "2021-22","2022-23","2023-24","2024-25","2025-26"]
rec2 = []
for bi, band in enumerate(corp_bands):
    ri = bi + 3
    col = 1
    for fy in corp_fys:
        mm = pd.to_numeric(raw12.iloc[ri, col],   errors="coerce") or 0
        ff = pd.to_numeric(raw12.iloc[ri, col+1], errors="coerce") or 0
        rec2.append({"FY": fy, "band": clean_b[bi], "total": mm+ff})
        col += 3
corp_age = pd.DataFrame(rec2)
pivot_corp = corp_age.pivot_table(index="FY", columns="band",
                                  values="total", aggfunc="sum")[clean_b]
pivot_corp_pct = pivot_corp.div(pivot_corp.sum(axis=1), axis=0) * 100

latest_ac   = pivot_pct.iloc[-1].reindex(AGE_BANDS, fill_value=0)
latest_corp = pivot_corp_pct.iloc[-1].reindex(AGE_BANDS, fill_value=0)

fig, ax = plt.subplots(figsize=(12, 5))
x = np.arange(len(AGE_BANDS)); w_ = 0.35
ax.bar(x - w_/2, latest_ac.values,   w_, label=f"All Citizen ({FYS11[-1]})",   color=BLUE,   alpha=0.85)
ax.bar(x + w_/2, latest_corp.values, w_, label=f"Corporate ({corp_fys[-1]})", color=ORANGE, alpha=0.85)
ax.axvspan(-0.5, 1.5, alpha=0.09, color=GREEN, label="LC-50 designed entry (18-25)")
ax.axvline(mean_age - 18, color=RED, linestyle="--", linewidth=1.8,
           label=f"Actual mean entry age: {mean_age:.1f} yrs")
ax.set_xticks(x); ax.set_xticklabels(AGE_BANDS, rotation=45, ha="right")
ax.set_ylabel("Share of annual registrations (%)")
ax.set_title("Figure B2: Age Distribution of New NPS Subscribers vs. LC-50 Design Assumption\n"
             "Source: PFRDA Annual Reports, Tables A11 (All Citizen) and A12 (Corporate)", fontsize=10)
ax.legend(fontsize=9); ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FB2_age_vs_lc50.png")

# ── Parse A20 (lifecycle subscribers) ────────────────────────────────────────
raw20 = list(load("A20_lifecycle_subscribers").values())[0]
lc_rec = []
for r in range(3, 21):
    yr = str(raw20.iloc[r, 1]).strip()
    if "20" not in yr: continue
    lc75  = pd.to_numeric(raw20.iloc[r, 14], errors="coerce") or 0
    blc50 = pd.to_numeric(raw20.iloc[r, 15], errors="coerce") or 0
    lc50  = pd.to_numeric(raw20.iloc[r, 16], errors="coerce") or 0
    lc25  = pd.to_numeric(raw20.iloc[r, 17], errors="coerce") or 0
    lc_rec.append({"FY": yr, "LC75": lc75, "BLC50": blc50, "LC50": lc50, "LC25": lc25})
lc = pd.DataFrame(lc_rec)
lc = lc[lc["LC50"] > 0].copy()
lc["total_lc"] = lc["LC75"] + lc["LC50"] + lc["LC25"]   # exclude BLC50 (incomplete series)
for c in ["LC75","LC50","LC25"]:
    lc[c+"_pct"] = lc[c] / lc["total_lc"] * 100

# ── TABLE B2 ──────────────────────────────────────────────────────────────────
say("\nTable B2: Lifecycle Fund Subscriber Mix — All Citizen Sector")
t_b2 = lc[["FY","LC75","LC50","LC25","total_lc","LC75_pct","LC50_pct","LC25_pct"]].copy()
t_b2.columns = ["FY","LC-75","LC-50","LC-25","Total LC","LC-75 (%)","LC-50 (%)","LC-25 (%)"]
save_csv(t_b2, "TB2_lifecycle_mix.csv")
say(t_b2[["FY","LC-75 (%)","LC-50 (%)","LC-25 (%)","Total LC"]].to_string(index=False))

# ── FIGURE B3 (F6) · LC fund mix stacked area ────────────────────────────────
say("\nFigure B3 (F6): Lifecycle Fund Mix — All Citizen Sector")
fig, ax = plt.subplots(figsize=(12, 5))
ax.stackplot(lc["FY"],
             lc["LC75_pct"], lc["LC50_pct"], lc["LC25_pct"],
             labels=["LC-75 Aggressive","LC-50 Moderate (auto-default)","LC-25 Conservative"],
             colors=[RED, BLUE, GREEN], alpha=0.85)
ax.set_xlabel("Financial Year")
ax.set_ylabel("Share of lifecycle subscribers (%)")
ax.set_title("Figure B3: Lifecycle Fund Mix — NPS All Citizen Sector\n"
             "Source: PFRDA Annual Reports, Table A20", fontsize=10)
ax.legend(loc="upper left", fontsize=9)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FB3_lifecycle_mix.png")

# ── FIGURE B4 (F7) · Glide paths vs. mean entry age ──────────────────────────
say("\nFigure B4 (F7): NPS Lifecycle Glide Paths vs. Actual Mean Entry Age")
lc75_eq  = {18:75,35:75,40:55,45:35,50:15,55:15,60:15}
lc50_eq  = {18:50,35:50,40:40,45:30,50:20,55:10,60:10}
lc25_eq  = {18:25,35:20,40:15,45:10,50:10,55:5, 60:5}

def interp(sched, age):
    keys = sorted(sched.keys())
    for i in range(len(keys)-1):
        if keys[i] <= age <= keys[i+1]:
            t = (age-keys[i])/(keys[i+1]-keys[i])
            return sched[keys[i]]*(1-t)+sched[keys[i+1]]*t
    return sched[keys[-1]] if age > keys[-1] else sched[keys[0]]

ages = list(range(18, 61))
fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(ages, [interp(lc75_eq, a) for a in ages], color=RED,    lw=2.2, label="LC-75 Aggressive")
ax.plot(ages, [interp(lc50_eq, a) for a in ages], color=BLUE,   lw=2.2, label="LC-50 Moderate (auto-default)")
ax.plot(ages, [interp(lc25_eq, a) for a in ages], color=GREEN,  lw=2.2, label="LC-25 Conservative")
ax.axvline(mean_age,  color=ORANGE, linestyle="--", lw=1.8,
           label=f"Mean entry age ({FYS11[-1]}): {mean_age:.1f} yrs")
ax.axvline(22,        color=GREY,   linestyle=":",  lw=1.5,
           label="LC-50 design entry age (~22 yrs)")
ax.fill_betweenx([0,80], mean_age, 60, alpha=0.07, color=ORANGE)
ax.set_xlabel("Subscriber Age"); ax.set_ylabel("Equity Allocation (%)")
ax.set_title("Figure B4: NPS Lifecycle Fund Equity Glide Paths vs. Actual Mean Entry Age\n"
             "Orange shading = accumulation horizon of mean-entry subscriber\n"
             "Source: PFRDA NPS lifecycle fund regulations; mean age from PFRDA A11", fontsize=9)
ax.legend(fontsize=9); ax.grid(alpha=0.3)
plt.tight_layout()
save_fig("FB4_glide_paths.png")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION C — NPS Fund Performance
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== SECTION C: NPS Fund Performance ===")

# ── Parse D1 Part 1 NAV ───────────────────────────────────────────────────────
raw_d1 = list(load("D1_nav_scheme_p1").values())[0]
# CORRECTED column map (E-TIER II POP, confirmed by 14_nav_column_audit.py)
COL_MAP = {
    ("SBI",  "E"):7,  ("SBI",  "C"):9,  ("SBI",  "G"):11, ("SBI",  "A"):13,
    ("UTI",  "E"):22, ("UTI",  "C"):24, ("UTI",  "G"):26, ("UTI",  "A"):28,
    ("LIC",  "E"):37, ("LIC",  "C"):39, ("LIC",  "G"):41, ("LIC",  "A"):43,
    ("KOTAK","E"):48, ("KOTAK","C"):50, ("KOTAK","G"):52, ("KOTAK","A"):54,
    ("ICICI","E"):58, ("ICICI","C"):60, ("ICICI","G"):62, ("ICICI","A"):64,
    ("HDFC", "E"):68, ("HDFC", "C"):70, ("HDFC", "G"):72, ("HDFC", "A"):74,
    ("AB",   "E"):77, ("AB",   "C"):79, ("AB",   "G"):81, ("AB",   "A"):83,
    ("TATA", "E"):86, ("TATA", "C"):88, ("TATA", "G"):90, ("TATA", "A"):92,
}
dates_d1 = pd.to_datetime(raw_d1.iloc[2:, 0], dayfirst=True, errors="coerce")
valid_d1  = dates_d1.dropna()
END = valid_d1.max()

nav_series = {}
for (pfm, sch), ci in COL_MAP.items():
    if ci - 1 >= raw_d1.shape[1]: continue
    vals = pd.to_numeric(raw_d1.iloc[2:, ci-1], errors="coerce")
    s = pd.Series(vals.values, index=dates_d1.values).dropna()
    s = s[pd.notna(s.index) & (s > 0)]
    if len(s) > 50:
        nav_series[f"{pfm}_{sch}"] = s

def window_cagr(s, start, end):
    s = s.sort_index()
    before_s = s[s.index <= start]
    before_e = s[s.index <= end]
    if len(before_s) == 0 or s.index.min() > start + pd.Timedelta(days=10):
        return np.nan
    v0 = float(before_s.iloc[-1]); v1 = float(before_e.iloc[-1])
    if v0 <= 0: return np.nan
    yrs = (before_e.index[-1] - before_s.index[-1]).days / 365.25
    if yrs < 0.5: return np.nan
    return ((v1/v0)**(1/yrs) - 1) * 100

W5_S  = pd.Timestamp("2018-03-31")
W10_S = pd.Timestamp("2013-03-31")
CPI_AVG = 0.052   # MoSPI calendar-year average 2014-2023 (hardcoded assumption)

ret_rows = []
for key, s in nav_series.items():
    pfm, sch = key.split("_", 1)
    c5  = window_cagr(s, W5_S,  END)
    c10 = window_cagr(s, W10_S, END)
    ret_rows.append({"PFM": pfm, "Scheme": sch, "cagr_5y": c5, "cagr_10y": c10})
ret_df = pd.DataFrame(ret_rows)

# ── TABLE C1 ──────────────────────────────────────────────────────────────────
say("\nTable C1: NPS Scheme Returns — Mean CAGR by Scheme")
def scheme_summary(col, window_label, cpi=CPI_AVG):
    sub = ret_df.dropna(subset=[col])
    out = sub.groupby("Scheme")[col].agg(["mean","std","min","max","count"]).round(2)
    out["real_fisher"] = ((1 + out["mean"]/100)/(1 + cpi) - 1)*100
    out.columns = ["Mean CAGR (%)","Std Dev (pp)","Min (%)","Max (%)","PFMs (n)","Real — Fisher (%)"]
    out.insert(0, "Window", window_label)
    out = out.round(2)
    return out.reset_index()

t_c1 = pd.concat([scheme_summary("cagr_10y", "10-yr Apr 2013-Mar 2023"),
                  scheme_summary("cagr_5y",  "5-yr Apr 2018-Mar 2023")], ignore_index=True)
# Drop Scheme A from headline (anomalous SBI value)
t_c1_pub = t_c1[t_c1["Scheme"].isin(["C","E","G"])].copy()
save_csv(t_c1_pub, "TC1_scheme_returns.csv")
say(t_c1_pub.to_string(index=False))

# ── TABLE C2 ──────────────────────────────────────────────────────────────────
say("\nTable C2: Scheme E 5-Year CAGR by PFM (Apr 2018-Mar 2023)")
e5 = ret_df[(ret_df["Scheme"]=="E") & ret_df["cagr_5y"].notna()].copy()
e5 = e5.sort_values("cagr_5y")[["PFM","cagr_5y"]].rename(columns={"cagr_5y":"5-yr CAGR (%)"})
e5["5-yr CAGR (%)"] = e5["5-yr CAGR (%)"].round(2)
save_csv(e5, "TC2_pfm_dispersion_E_5yr.csv")
say(e5.to_string(index=False))
say(f"  Spread: {e5['5-yr CAGR (%)'].max() - e5['5-yr CAGR (%)'].min():.2f} pp across {len(e5)} PFMs")

# ── FIGURE C1 (F8) · SBI scheme NAV growth ───────────────────────────────────
say("\nFigure C1 (F8): SBI PF NAV Growth (Tier II POP, 2009-2023)")
fig, ax = plt.subplots(figsize=(12, 5))
scheme_colors = {"SBI_E": RED, "SBI_C": ORANGE, "SBI_G": BLUE, "SBI_A": PURPLE}
scheme_labels = {"SBI_E":"Scheme E (Equity)", "SBI_C":"Scheme C (Corp Bonds)",
                 "SBI_G":"Scheme G (Govt Sec.)", "SBI_A":"Scheme A (Alternatives)"}
for key, clr in scheme_colors.items():
    if key in nav_series:
        s = nav_series[key].sort_index()
        s_norm = s / s.iloc[0] * 10
        ax.plot(s_norm.index, s_norm.values, color=clr, lw=1.8, label=scheme_labels[key])
ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-06-30"),
           alpha=0.1, color=RED, label="COVID shock (Mar-Jun 2020)")
ax.set_ylabel("NAV (rebased to 10 at inception)")
ax.set_title("Figure C1: NPS Scheme NAV Growth — SBI Pension Fund (Tier II POP, 2009-2023)\n"
             "Source: PFRDA D1_part1_scheme-wise.xlsx; E-TIER II POP series confirmed by vol audit", fontsize=9)
ax.legend(fontsize=9); ax.grid(alpha=0.3)
plt.tight_layout()
save_fig("FC1_sbi_nav_growth.png")

# ── FIGURE C2 (F9) · PFM dispersion bar charts ───────────────────────────────
say("\nFigure C2 (F9): PFM Return Dispersion — Scheme E and G")
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, sch, clr, lbl in [
        (axes[0], "E", RED,  "Scheme E — Equity (Tier II POP)"),
        (axes[1], "G", BLUE, "Scheme G — Govt Securities (Tier II POP)")]:
    sub = ret_df[(ret_df["Scheme"]==sch) & ret_df["cagr_5y"].notna()].sort_values("cagr_5y")
    ax.bar(sub["PFM"], sub["cagr_5y"], color=clr, alpha=0.85)
    mn = sub["cagr_5y"].mean()
    ax.axhline(mn, color="black", ls="--", lw=1.3, label=f"Mean: {mn:.2f}%")
    sp = sub["cagr_5y"].max() - sub["cagr_5y"].min()
    ax.text(0.98, 0.98, f"Spread: {sp:.2f} pp",
            transform=ax.transAxes, ha="right", va="top", fontsize=9,
            bbox=dict(boxstyle="round", fc="white", alpha=0.8))
    for i, (_, row) in enumerate(sub.iterrows()):
        ax.text(i, row["cagr_5y"]+0.07, f"{row['cagr_5y']:.2f}%", ha="center", fontsize=7)
    ax.set_title(f"{lbl}\n5-yr CAGR (Apr 2018–Mar 2023)", fontsize=9)
    ax.set_ylabel("CAGR (%)"); ax.tick_params(axis="x", rotation=30)
    ax.legend(fontsize=9); ax.grid(axis="y", alpha=0.3)
plt.suptitle("Figure C2: PFM Return Dispersion — Common 5-Year Window (Apr 2018–Mar 2023)\n"
             "Source: PFRDA D1_part1_scheme-wise.xlsx", fontsize=10)
plt.tight_layout()
save_fig("FC2_pfm_dispersion.png")

# ── FIGURE C3 (F10) · Asset class composition ────────────────────────────────
say("\nFigure C3 (F10): NPS Asset Class Composition")
raw6 = list(load("M6_asset_class").values())[0]
raw6.columns = ["period","total","corp","equity","gsec","nca","reit","short"]
raw6 = raw6.iloc[1:].copy()
raw6 = raw6[raw6["period"].notna() & ~raw6["period"].astype(str).str.contains("LAST", na=False)]
for c in ["total","corp","equity","gsec","nca"]:
    raw6[c] = pd.to_numeric(raw6[c], errors="coerce")
raw6 = raw6.dropna(subset=["total"])
raw6["date"] = pd.to_datetime(raw6["period"], format="%b-%Y", errors="coerce")
ann6 = raw6.dropna(subset=["date"]).set_index("date").sort_index()
ann6 = ann6[ann6.index.month == 3]   # March each year
for c in ["equity","corp","gsec","nca"]:
    ann6[c+"_pct"] = ann6[c] / ann6["total"] * 100

fig, ax = plt.subplots(figsize=(12, 5))
ax.stackplot(ann6.index,
             ann6["equity_pct"], ann6["corp_pct"],
             ann6["gsec_pct"],   ann6["nca_pct"],
             labels=["Equity","Corporate Bonds","Govt Securities","NCA / Other"],
             colors=[RED, ORANGE, BLUE, GREY], alpha=0.85)
ax.set_ylabel("Share of total NPS AUM (%)")
ax.set_title("Figure C3: NPS Asset Class Composition (% of AUM) — March Each Year\n"
             "Source: PFRDA Monthly M6 — Asset Class-wise Classification of AUM", fontsize=10)
ax.legend(loc="upper left", fontsize=9); ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FC3_asset_class_aum.png")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION D — Annuity Market at Exit
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== SECTION D: Annuity Market at Exit ===")

raw13 = list(load("A13_annuity_plan").values())[0]
ann = raw13.iloc[2:16].copy()
ann.columns = ["FY","A","B","C","D","E","F","G","Others","Not_avail","Total"]
for c in ["A","B","C","D","E","F","G","Others","Not_avail","Total"]:
    ann[c] = pd.to_numeric(ann[c], errors="coerce").fillna(0)
ann["FY"] = ann["FY"].astype(str).str.strip()
ann = ann[ann["Total"] > 0].copy()
ann["known"] = ann["Total"] - ann["Not_avail"]
for c in ["A","B","C","D","E","F","G","Others"]:
    ann[c+"_pct"] = np.where(ann["known"] > 0, ann[c]/ann["known"]*100, np.nan)

# ── TABLE D1 ──────────────────────────────────────────────────────────────────
say("\nTable D1: Annuity Plan Choice at NPS Exit")
t_d1 = ann[["FY","A","B","C","D","E","F","G","Others","Total",
            "A_pct","B_pct","C_pct","D_pct","E_pct"]].copy()
t_d1 = t_d1.round(1)
save_csv(t_d1, "TD1_annuity_choice.csv")
say(t_d1[["FY","A_pct","B_pct","D_pct","E_pct","Total"]].to_string(index=False))

# ── FIGURE D1 (F11) · Annuity plan mix ───────────────────────────────────────
say("\nFigure D1 (F11): Annuity Plan Mix at NPS Exit")
OPT = {"A_pct":"Life annuity","B_pct":"Life + RoPP","C_pct":"Joint life",
       "D_pct":"Joint + RoPP","E_pct":"Family income","F_pct":"RoPP parts",
       "G_pct":"RoPP critical illness","Others_pct":"Others"}
clrs_ann = [RED,BLUE,GREEN,ORANGE,PURPLE,GREY,"#e377c2","#bcbd22"]
fig, ax = plt.subplots(figsize=(13, 5))
bot = np.zeros(len(ann))
for i, (col, lbl) in enumerate(OPT.items()):
    vals = ann[col].fillna(0).values
    ax.bar(ann["FY"], vals, bottom=bot, label=lbl, color=clrs_ann[i], alpha=0.88)
    bot += vals
# Annotate Option B share in bar
for i, row in ann.iterrows():
    idx = list(ann["FY"]).index(row["FY"])
    if row["B_pct"] > 0:
        ax.text(idx, row["B_pct"]/2, f"{row['B_pct']:.0f}%",
                ha="center", va="center", fontsize=7, color="white", fontweight="bold")
ax.set_ylabel("Share of exits (%)"); ax.set_xlabel("Financial Year")
ax.set_title("Figure D1: Annuity Plan Choice at NPS Superannuation Exit\n"
             "RoPP = Return of Purchase Price | Source: PFRDA Annual Reports, Table A13", fontsize=10)
ax.legend(fontsize=8, loc="upper left", ncol=2)
ax.tick_params(axis="x", rotation=45); ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FD1_annuity_plan_mix.png")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION E — System Architecture: Fees and Coverage
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== SECTION E: Fees and Coverage ===")

# ── TABLE E1 ──────────────────────────────────────────────────────────────────
say("\nTable E1: NPS Operating Cost vs. OECD Pension Fund Systems")
oc_raw = load("oecd_operating_costs")
oc_raw["OBS_VALUE"] = pd.to_numeric(oc_raw["OBS_VALUE"], errors="coerce")
oc = oc_raw[(oc_raw["MEASURE"].astype(str)=="4410") &
            (oc_raw["UNIT_MEASURE"]=="PT_AS")].dropna(subset=["OBS_VALUE"])
oc_lat = oc.sort_values("TIME_PERIOD").groupby("REF_AREA").last().reset_index()
oc_lat = oc_lat[["REF_AREA","Reference area","TIME_PERIOD","OBS_VALUE"]].copy()
oc_lat.columns = ["Code","Country","Year","OpCost_pct_AUM"]
oc_lat = oc_lat.sort_values("OpCost_pct_AUM")
india_row = pd.DataFrame([{"Code":"IND","Country":"India (NPS)","Year":2026,"OpCost_pct_AUM":0.09}])
oc_full = pd.concat([oc_lat, india_row], ignore_index=True).sort_values("OpCost_pct_AUM")
save_csv(oc_full, "TE1_oecd_fee_benchmark.csv")
say(f"  OECD dataset: {len(oc_lat)} systems")
say(f"  OECD median: {oc_lat['OpCost_pct_AUM'].median():.3f}%")
say(f"  India (NPS): 0.09% (PFM fee cap only)")

# ── FIGURE E1 (F12) · OECD fee comparison ────────────────────────────────────
say("\nFigure E1 (F12): NPS Fee vs. OECD Pension Fund Operating Costs")
# Show bottom 20 + India
plot_df = oc_full.head(20).copy()
if "India (NPS)" not in plot_df["Country"].values:
    plot_df = pd.concat([plot_df, india_row], ignore_index=True).sort_values("OpCost_pct_AUM")
fig, ax = plt.subplots(figsize=(9, 8))
bar_colors = [RED if c=="India (NPS)" else BLUE for c in plot_df["Country"]]
ax.barh(plot_df["Country"], plot_df["OpCost_pct_AUM"], color=bar_colors, alpha=0.85)
ax.axvline(0.09, color=RED, ls="--", lw=1.5, label="NPS: 0.09% (PFM fee cap only)")
med = oc_lat["OpCost_pct_AUM"].median()
ax.axvline(med, color=GREEN, ls=":", lw=1.5, label=f"OECD median: {med:.3f}%")
ax.set_xlabel("Total operating cost (% of AUM)")
ax.set_title("Figure E1: NPS PFM Fee vs. OECD Pension Fund Operating Costs (20 lowest)\n"
             "Source: OECD.DAF.CM DSD_FP@DF_OC v1.0 (measure 4410); PFRDA Charge Structure 31-Mar-2026\n"
             "Caveat: NPS 0.09% excludes CRA, POP and trustee charges — a lower bound", fontsize=9)
ax.legend(fontsize=9); ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
save_fig("FE1_fee_benchmark.png")

# ── TABLE E2 · SDG 1.3.1 coverage ────────────────────────────────────────────
say("\nTable E2: SDG 1.3.1 Pension Coverage of Elderly Population")
sdg = load("sdg_131_coverage")
pension_cov = sdg[sdg["classif1.label"].str.contains("retirement age receiving", na=False)].copy()
pension_cov["obs_value"] = pd.to_numeric(pension_cov["obs_value"], errors="coerce")
pc_lat = (pension_cov[pension_cov["sex.label"]=="Total"]
          .sort_values("time").groupby("ref_area.label").last().reset_index())
pc_lat = pc_lat[["ref_area.label","time","obs_value"]].dropna()
pc_lat.columns = ["Country","Year","Pension_coverage_pct"]
pc_lat = pc_lat.sort_values("Pension_coverage_pct", ascending=False)
save_csv(pc_lat, "TE2_sdg_coverage.csv")
focus = ["Brazil","Indonesia","Philippines","Viet Nam","Bangladesh"]
say(pc_lat[pc_lat["Country"].isin(focus)].to_string(index=False))
say("  Note: India not in SDG dataset for this indicator; external estimate 24.1% used in figure")

# ── FIGURE E2 (F14) · SDG coverage ──────────────────────────────────────────
say("\nFigure E2 (F14): SDG 1.3.1 Pension Coverage of Elderly")
focus2 = ["Brazil","Indonesia","Philippines","Viet Nam","Bangladesh",
          "South Africa","Mexico","Pakistan","Nepal","Sri Lanka"]
plot_sdg = pc_lat[pc_lat["Country"].isin(focus2)].copy()
india_sdg = pd.DataFrame([{"Country":"India (est.)","Year":2022,"Pension_coverage_pct":24.1}])
plot_sdg = pd.concat([plot_sdg, india_sdg], ignore_index=True).sort_values("Pension_coverage_pct")
fig, ax = plt.subplots(figsize=(9, 6))
bar_c = [RED if "India" in c else BLUE for c in plot_sdg["Country"]]
ax.barh(plot_sdg["Country"], plot_sdg["Pension_coverage_pct"], color=bar_c, alpha=0.85)
ax.set_xlabel("Population above retirement age receiving a pension (%)")
ax.set_title("Figure E2: Pension Coverage of Elderly Population (SDG 1.3.1)\n"
             "Source: ILO Social Security Inquiry Database; India: external estimate (NSSO/PLFS)", fontsize=9)
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
save_fig("FE2_sdg_coverage.png")

# ── FIGURE E3 (F15) · NPS AUM growth ─────────────────────────────────────────
say("\nFigure E3 (F15): NPS Total AUM Growth by Sector")
raw2 = list(load("A2_AUM_sector").values())[0]
raw2.columns = raw2.iloc[0]
raw2 = raw2.iloc[1:].copy()
raw2.columns = ["period","APY","ALL_CITIZEN","CG","CORPORATE","NPS_LITE","NPS_VATSALYA","SG"]
for c in ["APY","ALL_CITIZEN","CG","CORPORATE","NPS_LITE","SG"]:
    raw2[c] = pd.to_numeric(raw2[c], errors="coerce").fillna(0)
raw2 = raw2[raw2["CG"] > 1000].copy()

fig, ax = plt.subplots(figsize=(12, 5))
ax.stackplot(range(len(raw2)),
             raw2["CG"]/1e5, raw2["SG"]/1e5,
             raw2["CORPORATE"]/1e5, raw2["ALL_CITIZEN"]/1e5, raw2["APY"]/1e5,
             labels=["Central Govt","State Govt","Corporate","All Citizen","APY"],
             colors=[NAVY, GREEN, ORANGE, RED, PURPLE], alpha=0.85)
ax.set_xticks(range(0, len(raw2), 2))
ax.set_xticklabels(raw2["period"].iloc[::2].values, rotation=45, ha="right", fontsize=8)
ax.set_ylabel("AUM (Rs lakh crore)")
ax.set_title("Figure E3: NPS Total AUM Growth by Sector\n"
             "Source: PFRDA Annual Reports, Table A2 — Sector-wise AUM", fontsize=10)
ax.legend(loc="upper left", fontsize=9); ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FE3_aum_growth.png")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION F — Gender Participation
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== SECTION F: Gender Participation ===")

# ── Reuse ac_age from Section B for NPS All Citizen gender trend ──────────────
fy_gender = ac_age.groupby("FY")[["male","female"]].sum().reset_index()
fy_gender["total"]           = fy_gender["male"] + fy_gender["female"]
fy_gender["female_pct"]      = fy_gender["female"] / fy_gender["total"] * 100
fy_gender["per100males"]     = fy_gender["female"] / fy_gender["male"] * 100

# ── TABLE F1 ──────────────────────────────────────────────────────────────────
say("\nTable F1: Female Share of NPS All Citizen Annual Registrations")
t_f1 = fy_gender[["FY","total","female","female_pct","per100males"]].copy()
t_f1.columns = ["FY","Total registrations","Female","Female share (%)","Females per 100 males"]
t_f1["Female share (%)"]   = t_f1["Female share (%)"].round(1)
t_f1["Females per 100 males"] = t_f1["Females per 100 males"].round(1)
save_csv(t_f1, "TF1_gender_gap_summary.csv")
say(t_f1.to_string(index=False))

# ── FIGURE F1 (F16) · Gender trend dual-axis ─────────────────────────────────
say("\nFigure F1 (F16): Female Share of NPS All Citizen Registrations")
fig, ax1 = plt.subplots(figsize=(11, 5))
ax2 = ax1.twinx()
x = range(len(fy_gender))
ax1.bar(x, fy_gender["female"]/1000, color=ORANGE, alpha=0.7, label="Female registrations (thousands, left)")
ax2.plot(x, fy_gender["female_pct"], color=RED, marker="o", lw=2.2, label="Female share (%, right)")
ax1.set_xticks(x); ax1.set_xticklabels(fy_gender["FY"], rotation=45, ha="right", fontsize=9)
ax1.set_ylabel("Female registrations (thousands)", color=ORANGE)
ax2.set_ylabel("Female share of annual registrations (%)", color=RED)
h1,l1=ax1.get_legend_handles_labels(); h2,l2=ax2.get_legend_handles_labels()
ax1.legend(h1+h2, l1+l2, loc="upper left", fontsize=9)
ax1.set_title("Figure F1: Female Participation in NPS All Citizen — Trend (2015-16 to 2025-26)\n"
              "Note: annual new registrations, not cumulative stock\n"
              "Source: PFRDA Annual Reports, Table A11", fontsize=9)
ax1.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FF1_gender_trend.png")

# ── Parse A6 (APY state-gender) ───────────────────────────────────────────────
raw6a = list(load("A6_APY_state_gender").values())[0]
APY_YRS = ["2015-2016","2016-2017","2017-2018","2018-2019","2019-2020",
           "2020-2021","2021-2022","2022-2023","2023-2024","2024-2025","2025-2026"]
YR_COL = {yr: 1 + i*3 for i, yr in enumerate(APY_YRS)}

apy_recs = []
for r in range(3, 40):
    state = str(raw6a.iloc[r, 0]).strip()
    if not state or state in ["nan","-"] or "Note" in state or "Total" in state:
        continue
    for yr in APY_YRS:
        cs = YR_COL[yr]
        mm = pd.to_numeric(raw6a.iloc[r, cs],   errors="coerce") or 0
        ff = pd.to_numeric(raw6a.iloc[r, cs+1], errors="coerce") or 0
        tt = pd.to_numeric(raw6a.iloc[r, cs+2], errors="coerce") or 0
        apy_recs.append({"state": state, "fy": yr, "male": mm, "female": ff, "trans": tt})

apy = pd.DataFrame(apy_recs)
apy["total"] = apy["male"] + apy["female"] + apy["trans"]
apy_latest = apy[apy["fy"] == "2025-2026"].copy()
apy_latest["female_pct"] = apy_latest["female"] / (apy_latest["male"]+apy_latest["female"]) * 100
apy_all    = apy.groupby("state")[["male","female"]].sum()
apy_all["female_share_all_pct"] = apy_all["female"] / (apy_all["male"]+apy_all["female"]) * 100

# ── TABLE F2 ──────────────────────────────────────────────────────────────────
say("\nTable F2: APY Female Share by State")
t_f2 = apy_latest[["state","male","female","total","female_pct"]].merge(
    apy_all[["female_share_all_pct"]], left_on="state", right_index=True, how="left")
t_f2.columns = ["State","Male (2025-26)","Female (2025-26)","Total (2025-26)",
                "Female share 2025-26 (%)","Female share all-years (%)"]
t_f2 = t_f2.sort_values("Female share all-years (%)", ascending=False)
save_csv(t_f2, "TF2_apy_gender_state.csv")
large = t_f2[t_f2["Total (2025-26)"] > 50000]
say("  Top 5 states by all-years female share:")
say(large.head(5)[["State","Female share all-years (%)","Female share 2025-26 (%)"]].to_string(index=False))
say("  Bottom 5 states:")
say(large.tail(5)[["State","Female share all-years (%)","Female share 2025-26 (%)"]].to_string(index=False))

# ── FIGURE F2 (F17) · APY female share by state ───────────────────────────────
say("\nFigure F2 (F17): APY Female Share by State (2025-26)")
plot_st = apy_latest[apy_latest["total"] > 50000].copy()
plot_st = plot_st.sort_values("female_pct")
fig, ax = plt.subplots(figsize=(10, 10))
bar_c = [RED if v < 40 else GREEN for v in plot_st["female_pct"]]
ax.barh(plot_st["state"], plot_st["female_pct"], color=bar_c, alpha=0.85)
nat_avg = apy_latest["female"].sum() / (apy_latest["male"]+apy_latest["female"]).sum() * 100
ax.axvline(50,      color="black", ls="--", lw=1.3, label="Gender parity (50%)")
ax.axvline(nat_avg, color=BLUE,   ls=":",  lw=1.5,
           label=f"National average: {nat_avg:.1f}%")
ax.set_xlabel("Female share of APY subscribers (%)")
ax.set_title("Figure F2: APY Female Share by State (annual enrolments, 2025-26)\n"
             "States with > 50,000 subscribers | Source: PFRDA Annual Reports, Table A6", fontsize=9)
ax.legend(fontsize=9); ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
save_fig("FF2_apy_gender_state.png")

# ── FIGURE F3 (F17b) · Female share by age band ──────────────────────────────
say("\nFigure F3 (F17b): Female Share by Age Band — NPS All Citizen")
latest_ac_gen = ac_age[ac_age["FY"] == FYS11[-1]].groupby("band")[["male","female"]].sum()
latest_ac_gen = latest_ac_gen.reindex(AGE_BANDS).dropna()
latest_ac_gen["female_pct"] = latest_ac_gen["female"] / (latest_ac_gen["male"]+latest_ac_gen["female"]) * 100
fig, ax = plt.subplots(figsize=(11, 4.5))
bar_c = [RED if v < 30 else BLUE for v in latest_ac_gen["female_pct"]]
ax.bar(latest_ac_gen.index, latest_ac_gen["female_pct"], color=bar_c, alpha=0.85)
ax.axhline(50, color="black", ls="--", lw=1.2, label="Parity (50%)")
nat_nps = fy_gender.iloc[-1]["female_pct"]
ax.axhline(nat_nps, color=GREEN, ls=":", lw=1.5, label=f"National ({FYS11[-1]}): {nat_nps:.1f}%")
ax.set_ylabel("Female share (%)"); ax.tick_params(axis="x", rotation=45)
ax.set_title(f"Figure F3: Female Share of NPS All Citizen Annual Registrations by Age Band ({FYS11[-1]})\n"
             "Source: PFRDA Annual Reports, Table A11", fontsize=10)
ax.legend(fontsize=9); ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FF3_gender_by_age_band.png")

# ══════════════════════════════════════════════════════════════════════════════
# SECTION G — Replacement Rate Benchmarks
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== SECTION G: Replacement Rate Benchmarks ===")

# ── TABLE G1 ──────────────────────────────────────────────────────────────────
say("\nTable G1: Gross Pension Replacement Rates — Mandatory Systems, 2024")
rr_raw = load("oecd_replacement_rates")
rr = rr_raw[(rr_raw["MEASURE"]=="GPRR100") &
            (rr_raw["OPTIONALITY"]=="M") &
            (rr_raw["SEX"]=="M") &
            (rr_raw["TIME_PERIOD"]==2024)].copy()
rr["OBS_VALUE"] = pd.to_numeric(rr["OBS_VALUE"], errors="coerce")
rr = rr.dropna(subset=["OBS_VALUE"])[["REF_AREA","Reference area","OBS_VALUE"]].copy()
rr.columns = ["Code","Country","GRR_pct"]
rr = rr.sort_values("GRR_pct", ascending=False)
save_csv(rr, "TG1_replacement_rates.csv")
india_rr = float(rr[rr["Code"]=="IND"]["GRR_pct"].values[0])
oecd_avg = float(rr[rr["Code"]=="OECD_REP"]["GRR_pct"].values[0])
say(f"  India: {india_rr}%  |  OECD average: {oecd_avg}%")
say(rr.head(20).to_string(index=False))

# ── TABLE G2 ──────────────════════════════════════════════════════════════════
say("\nTable G2: Illustrative NPS Replacement Rate Grid")
# Assumptions — clearly labelled as unsourced placeholders
ASSUME = dict(contrib_real=33750, years=25, wage_real=350000)
grid_rows = []
for rr_rate in [0.02, 0.03, 0.04, 0.05]:
    for ann_rate in [0.05, 0.06, 0.07]:
        for share, label in [(1.0,"All years"),(0.6,"60% of years")]:
            n = ASSUME["years"]
            corpus = sum(ASSUME["contrib_real"] * (1+rr_rate)**(n-k-1)
                         for k in range(n) if (k % 10) < round(10*share))
            rr_pct = corpus * ann_rate / ASSUME["wage_real"] * 100
            grid_rows.append({"Contribution pattern": label,
                               "Real return": f"{rr_rate*100:.0f}%",
                               f"Annuity {ann_rate*100:.0f}%": round(rr_pct, 1)})
t_g2 = pd.DataFrame(grid_rows)
t_g2_piv = t_g2.pivot_table(index=["Contribution pattern","Real return"],
                              aggfunc="first")
t_g2_piv = t_g2_piv.reset_index()
save_csv(t_g2_piv, "TG2_replacement_scenarios.csv")
say("  ASSUMPTIONS (unsourced placeholders):")
say(f"    Annual real contribution: Rs {ASSUME['contrib_real']:,} (eNPS mid-period average)")
say(f"    Pre-retirement income:    Rs {ASSUME['wage_real']:,}/yr (median formal sector — PLFS 2023 not in data)")
say(f"    Entry age: 35, retirement: 60, horizon: 25 years")
say(t_g2_piv.to_string(index=False))

# ── FIGURE G1 (F13) · Replacement rates international comparison ──────────────
say("\nFigure G1 (F13): Gross Replacement Rates — International Comparison")
top_n = rr.head(25).copy()
fig, ax = plt.subplots(figsize=(12, 7))
bar_c = [RED if c=="IND" else BLUE for c in top_n["Code"]]
ax.bar(top_n["Country"], top_n["GRR_pct"], color=bar_c, alpha=0.78)
ax.axhline(oecd_avg, color=GREEN, ls="--", lw=1.5, label=f"OECD average: {oecd_avg}%")
# Mark India
india_idx = list(top_n["Country"]).index("India") if "India" in list(top_n["Country"]) else None
if india_idx is not None:
    ax.text(india_idx, india_rr + 0.5, f"India\n{india_rr}%",
            ha="center", fontsize=8, color=RED, fontweight="bold")
ax.set_ylabel("Gross Replacement Rate (%)")
ax.set_title("Figure G1: Gross Pension Replacement Rates — Mandatory Systems (2024)\n"
             "Measure: GPRR100 at 100% average wage, mandatory only, male\n"
             "Source: OECD.ELS.SPD DSD_PAG@DF_PRR v1.0, downloaded 2026-12-13", fontsize=9)
ax.tick_params(axis="x", rotation=60)
ax.legend(fontsize=9); ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
save_fig("FG1_replacement_rates.png")

# ══════════════════════════════════════════════════════════════════════════════
# FINAL MANIFEST
# ══════════════════════════════════════════════════════════════════════════════
say("\n=== OUTPUT MANIFEST ===")
tables = sorted(TBLS.glob("T*.csv")) + sorted(TBLS.glob("T[A-G]*.csv"))
say(f"\nTables ({len(list(TBLS.glob('T*.csv')))} files):")
for p in sorted(TBLS.glob("T*.csv")):
    say(f"  {p.name}  ({p.stat().st_size:,} bytes)")

say(f"\nFigures ({len(list(FIGS.glob('F*.png')))} files in figures/):")
for p in sorted(FIGS.glob("F[A-G]*.png")):
    say(f"  {p.name}  ({p.stat().st_size:,} bytes)")

(BASE / "annexure_reproduce_log.txt").write_text("\n".join(log), encoding="utf-8")
say("\nLog saved: analysis/annexure_reproduce_log.txt")
say("DONE.")
