import pandas as pd
import numpy as np
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "College_Scorecard_Raw_Data_03232026")

# ── Institution-level dataset (data.csv) ──────────────────────────────────────
INST_COLS = [
    # Identifiers
    "UNITID", "INSTNM", "STABBR",
    # Institution characteristics
    "REGION", "CONTROL", "PREDDEG", "HIGHDEG", "LOCALE",
    # Selectivity & outcomes
    "ADM_RATE", "SAT_AVG", "C150_4", "RET_FT4",
    # Size & costs
    "UGDS", "COSTT4_A", "TUITFTE", "INEXPFTE",
    # Student demographics
    "PCTPELL", "PCTFLOAN", "FEMALE", "FIRST_GEN", "MD_FAMINC",
    # Debt & earnings (outcome + distribution)
    "GRAD_DEBT_MDN",
    "MD_EARN_WNE_1YR", "MD_EARN_WNE_4YR", "MD_EARN_WNE_P10",
    "PCT25_EARN_WNE_P10", "PCT75_EARN_WNE_P10",
]

inst = pd.read_csv(
    os.path.join(DATA_DIR, "Most-Recent-Cohorts-Institution.csv"),
    usecols=INST_COLS,
    low_memory=False,
)

SUPPRESS = {"PrivacySuppressed", "PS", "NULL", "null", ""}
inst.replace(SUPPRESS, np.nan, inplace=True)

inst = inst[inst['PREDDEG'] >= 3]

inst.to_csv(os.path.join(BASE, "data.csv"), index=False)
print(f"Saved data.csv  ({len(inst):,} rows × {inst.shape[1]} columns)")

# ── Field-of-study + institution merge (master_data.csv) ─────────────────────
FOS_COLS = [
    "UNITID", "INSTNM",
    "CIPCODE", "CIPDESC",
    "CREDLEV", "CREDDESC",
]

fos = pd.read_csv(
    os.path.join(DATA_DIR, "Most-Recent-Cohorts-Field-of-Study.csv"),
    usecols=FOS_COLS,
    low_memory=False,
)

master = fos.merge(inst, on="UNITID", how="left")
master.replace(SUPPRESS, np.nan, inplace=True)

master.to_csv(os.path.join(BASE, "master_data.csv"), index=False)
print(f"Saved master_data.csv  ({len(master):,} rows × {master.shape[1]} columns)")
