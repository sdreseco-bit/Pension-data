"""
16_replicate.py — Reviewer replication script
===============================================
"From Savings to Security: Rethinking India's Pension System"
MOCCM Symposium, IIT Bombay, 15 January 2027

PURPOSE
-------
Runs the complete pipeline from raw PFRDA xlsx / OECD csv files through to
every table and figure in ANNEXURE.md. Writes outputs into:
    analysis/tables/   — CSV result tables
    analysis/figures/  — PNG figures

ENVIRONMENT
-----------
Python 3.11+  |  packages: pandas, numpy, matplotlib, openpyxl
Install:  pip install pandas numpy matplotlib openpyxl

USAGE
-----
  cd "c:\\Users\\susan\\Downloads\\Pension Data"
  python analysis/16_replicate.py

Expected runtime: ~60 seconds (NAV parsing is the slowest step).

AUDIT TRAIL
-----------
Each section prints the script it corresponds to and the key output files.
Column-map correction documented in scripts 14 and 15; run those separately
for the full audit output.

"""

import subprocess, sys, os, time, pathlib

PY   = sys.executable
BASE = pathlib.Path(__file__).parent           # analysis/
ROOT = BASE.parent                             # Pension Data/

def run(script, label):
    path = BASE / script
    print(f"\n{'='*65}")
    print(f"STEP: {script}")
    print(f"      {label}")
    print(f"{'='*65}")
    t0 = time.time()
    r  = subprocess.run([PY, str(path)], cwd=str(ROOT),
                        capture_output=True, text=True, encoding="utf-8", errors="replace")
    elapsed = time.time() - t0
    if r.returncode == 0:
        print(r.stdout[-3000:] if len(r.stdout) > 3000 else r.stdout)
        print(f"  OK  ({elapsed:.1f}s)")
        return True
    else:
        print("  STDOUT:", r.stdout[-2000:])
        print("  STDERR:", r.stderr[-2000:])
        print(f"  FAIL ({elapsed:.1f}s)")
        return False

# ── Pipeline ──────────────────────────────────────────────────────────────────

PIPELINE = [
    # (script, description, annexure tables/figures)
    ("00_read_data.py",
     "Read all PFRDA xlsx and OECD csv files; write pickles.\n"
     "  Produces: analysis/*.pkl (all source data)\n"
     "  Run once; subsequent scripts load pickles."),

    ("01_enps_persistence.py",
     "eNPS channel growth and contribution gap.\n"
     "  Tables : T1_enps_growth.csv (raw cumulative; use T1_enps_growth_fixed.csv)\n"
     "  Figures: F1_enps_growth.png, F2_enps_channel_share.png,\n"
     "           F3_contrib_per_subscriber.png (corrected version: run 08_apply_fixes.py)"),

    ("02_lifecycle_age_mismatch.py",
     "Subscriber age distribution and lifecycle fund design mismatch.\n"
     "  Tables : T2_age_distribution_AC.csv, T3_age_distribution_Corp.csv,\n"
     "           T4_lifecycle_fund_mix.csv\n"
     "  Figures: F4_age_profile_AC_heatmap.png, F5_age_profile_latest.png,\n"
     "           F6_lifecycle_fund_mix.png, F7_lc_design_vs_actual_age.png"),

    ("03_nav_returns.py",
     "NPS scheme returns and PFM dispersion (corrected column map).\n"
     "  COLUMN MAP: E-TIER II POP series used (not Tier I POP).\n"
     "  Confirmed by 14_nav_column_audit.py and 15_verify_map.py.\n"
     "  Tables : T5_scheme_returns.csv (5-yr and 10-yr common windows),\n"
     "           T5a_real_returns_10yr.csv, T6_pfm_dispersion.csv\n"
     "  Figures: F8_scheme_nav_growth.png, F9_pfm_dispersion.png,\n"
     "           F10_asset_class_aum.png"),

    ("04_annuity_oecd.py",
     "Annuity plan mix, OECD fee benchmark, replacement rates, AUM growth.\n"
     "  Tables : T7_annuity_trends.csv, T8_oecd_fee_benchmark.csv,\n"
     "           T9_replacement_rates.csv, T10_sdg_coverage.csv\n"
     "  Figures: F11_annuity_plan_mix.png, F12_oecd_fee_benchmark.png,\n"
     "           F13_replacement_rates.png, F14_sdg_coverage.png, F15_nps_aum_growth.png"),

    ("05_gender_gap.py",
     "Gender gap in NPS All Citizen and APY.\n"
     "  Tables : T11_gender_gap_summary.csv, T12_state_gender_gap.csv\n"
     "  Figures: F16_gender_ratio_trend.png, F17_state_gender_gap.png (initial),\n"
     "           F17b_gender_by_age_band.png"),

    ("07_audit_fixes.py",
     "Audit checks: APY denomination, NAV window, real returns, eNPS cumulative.\n"
     "  Writes: T12_state_gender_gap_fixed.csv, T6_pfm_dispersion_fixed.csv,\n"
     "          T5a_real_returns_10yr (real column), T1_enps_growth_fixed.csv\n"
     "  READ-ONLY checks; run to verify audit trail."),

    ("08_apply_fixes.py",
     "Apply audit corrections: corrected F3, corrected F9, real-return table.\n"
     "  Writes: F3_contrib_per_subscriber_CORRECTED.png,\n"
     "          F9_pfm_dispersion_CORRECTED.png,\n"
     "          T5a_real_returns_10yr.csv (real column appended)"),

    ("09_fix_apy_gender.py",
     "Reparse A6 APY gender with correct M/F/T column positions.\n"
     "  Verifies against J&K 2015-16 and AP 2025-26 reference rows.\n"
     "  Overwrites: T12_state_gender_gap_fixed.csv, F17_state_gender_gap.png\n"
     "  Creates   : FINAL_NUMBERS.md"),

    ("10_final_fixes.py",
     "Replacement-rate illustrative grid; APY basis check; stale-string search.\n"
     "  Writes: T9b_replacement_scenarios.csv, final_fixes_report.txt"),

    ("12_final_nav.py",
     "Common-window NAV returns (confirms script 03 results independently).\n"
     "  Writes: T6_pfm_dispersion_common_window.csv,\n"
     "          T5a_real_returns_10yr_common_window.csv,\n"
     "          F9_pfm_dispersion_common_window.png"),

    ("14_nav_column_audit.py",
     "Behavioural audit of D1 Part 1 columns (READ-ONLY, diagnostic).\n"
     "  Classifies every column by volatility and 2020 COVID drawdown.\n"
     "  Writes: tables/nav_part1_column_audit.csv\n"
     "  KEY OUTPUT: confirms E-TIER II POP is the equity series (vol 16-18%,\n"
     "  COVID dd -36 to -39%); E-TIER I POP carried the APY scheme."),

    ("15_verify_map.py",
     "Verify corrected column map (READ-ONLY, diagnostic).\n"
     "  Confirms all 32 positions unique; all pass behavioural criteria.\n"
     "  Writes: tables/nav_map_check.csv"),
]

# ── Run each step ─────────────────────────────────────────────────────────────
results = []
for script, label in PIPELINE:
    ok = run(script, label)
    results.append((script, "OK" if ok else "FAIL"))

# ── Summary ───────────────────────────────────────────────────────────────────
print(f"\n\n{'='*65}")
print("REPLICATION SUMMARY")
print(f"{'='*65}")
for s, st in results:
    print(f"  {st:6s}  {s}")

# ── List authoritative output files ──────────────────────────────────────────
TBLS = BASE / "tables"
FIGS = BASE / "figures"

AUTH_TABLES = [
    "T1_enps_growth_fixed.csv",
    "T2_age_distribution_AC.csv",
    "T3_age_distribution_Corp.csv",
    "T4_lifecycle_fund_mix.csv",
    "T5_scheme_returns.csv",
    "T5a_real_returns_10yr.csv",
    "T6_pfm_dispersion.csv",
    "T7_annuity_trends.csv",
    "T8_oecd_fee_benchmark.csv",
    "T9_replacement_rates.csv",
    "T9b_replacement_scenarios.csv",
    "T10_sdg_coverage.csv",
    "T11_gender_gap_summary.csv",
    "T12_state_gender_gap_fixed.csv",
    "nav_map_check.csv",
    "nav_part1_column_audit.csv",
]

AUTH_FIGS = [
    "F1_enps_growth.png",
    "F2_enps_channel_share.png",
    "F3_contrib_per_subscriber_CORRECTED.png",
    "F4_age_profile_AC_heatmap.png",
    "F5_age_profile_latest.png",
    "F6_lifecycle_fund_mix.png",
    "F7_lc_design_vs_actual_age.png",
    "F8_scheme_nav_growth.png",
    "F9_pfm_dispersion.png",
    "F10_asset_class_aum.png",
    "F11_annuity_plan_mix.png",
    "F12_oecd_fee_benchmark.png",
    "F13_replacement_rates.png",
    "F14_sdg_coverage.png",
    "F15_nps_aum_growth.png",
    "F16_gender_ratio_trend.png",
    "F17_state_gender_gap.png",
    "F17b_gender_by_age_band.png",
]

print(f"\nAuthoritative tables in {TBLS}:")
for t in AUTH_TABLES:
    p = TBLS / t
    if p.exists():
        print(f"  OK     {t}  ({p.stat().st_size:,} bytes)")
    else:
        print(f"  MISSING {t}")

print(f"\nAuthoritative figures in {FIGS}:")
for f in AUTH_FIGS:
    p = FIGS / f
    if p.exists():
        print(f"  OK     {f}  ({p.stat().st_size:,} bytes)")
    else:
        print(f"  MISSING {f}")

print("\nANNEXURE: analysis/ANNEXURE.md")
print("FINAL NUMBERS: analysis/FINAL_NUMBERS.md")
