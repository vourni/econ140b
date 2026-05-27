import pandas as pd
import glob
import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from scipy import stats

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "College_Scorecard_Raw_Data_03232026")

# ── TASK 1: Merge all relevant MERGED files ──────────────────────────────────
KEEP_COLS = ["UNITID", "INSTNM", "GRAD_DEBT_MDN", "MD_EARN_WNE_P10"]

frames = []
for path in sorted(glob.glob(os.path.join(DATA_DIR, "MERGED*.csv"))):
    df = pd.read_csv(path, usecols=KEEP_COLS, low_memory=False)
    # Extract cohort year from filename, e.g. MERGED2013_14_PP.csv → 2013
    basename = os.path.basename(path)
    year = int(basename.replace("MERGED", "").split("_")[0])
    df["year"] = year
    frames.append(df)

master = pd.concat(frames, ignore_index=True)

# Convert to numeric (suppressed values like "PrivacySuppressed" become NaN)
master["GRAD_DEBT_MDN"] = pd.to_numeric(master["GRAD_DEBT_MDN"], errors="coerce")
master["MD_EARN_WNE_P10"] = pd.to_numeric(master["MD_EARN_WNE_P10"], errors="coerce")

print(f"Rows before dropping NA: {len(master):,}")

# ── TASK 2: Drop rows where debt or earnings is NA ───────────────────────────
master = master.dropna(subset=["GRAD_DEBT_MDN", "MD_EARN_WNE_P10"])
master = master.reset_index(drop=True)

print(f"Rows after dropping NA:  {len(master):,}")
print(master[["INSTNM", "GRAD_DEBT_MDN", "MD_EARN_WNE_P10", "year"]].head(5).to_string(index=False))

master.to_csv(os.path.join(BASE, "master_data.csv"), index=False)
print("Saved master_data.csv")

# ── TASK 3: Scatter plot with line of best fit ───────────────────────────────
x = master["GRAD_DEBT_MDN"].values
y = master["MD_EARN_WNE_P10"].values

slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

fig, ax = plt.subplots(figsize=(10, 7))

ax.scatter(x, y, alpha=0.35, s=18, color="#2563EB", linewidths=0)

x_line = np.linspace(x.min(), x.max(), 300)
y_line = slope * x_line + intercept
ax.plot(x_line, y_line, color="#DC2626", linewidth=2,
        label=f"Best fit  (slope={slope:.2f}, R²={r_value**2:.3f})")

ax.set_xlabel("Median Graduate Debt ($)", fontsize=13)
ax.set_ylabel("Median Earnings 10 Years After Entry ($)", fontsize=13)
ax.set_title("Student Debt vs. Future Earnings\n(institution-level medians, College Scorecard)", fontsize=14)

fmt = mticker.FuncFormatter(lambda val, _: f"${val:,.0f}")
ax.xaxis.set_major_formatter(fmt)
ax.yaxis.set_major_formatter(fmt)

ax.legend(fontsize=11)
ax.grid(True, linestyle="--", alpha=0.4)

plt.tight_layout()
out_path = os.path.join(BASE, "debt_vs_earnings.png")
plt.savefig(out_path, dpi=150)
print(f"Saved plot to {out_path}")
plt.show()
