#!/usr/bin/env python
import warnings
import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from remote_diagnostic.crew import RemoteDiagnostic

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# -------------------------
# Thresholds (bootstrap)
# -------------------------
BASELINE = {
    "Rotor_RPM": {"min": 8900, "max": 9130},
    "Spinup_Time_sec": {"min": 1.9, "max": 2.1},
    "Cooling_DeltaT_sec": {"min": 2.5, "max": 3.2},
    "Tube_kVp": {"min": 119.5, "max": 120.5},
    "Tube_mA": {"min": 290, "max": 310},
    "Warmup_Time_sec": {"min": 7.5, "max": 8.5},
    "Tube_NotReady_Delay": {"min": 0, "max": 0},
    "NVA": {"min": 1.0, "max": 1.35},
}

WARNING = {
    "Spinup_Time_sec": 2.3,
    "Cooling_DeltaT_sec": 3.5,
    "Warmup_Time_sec": 9.5,
    "Tube_NotReady_Delay": 1,
    "NVA": 1.6,
}

CRITICAL = {
    "Spinup_Time_sec": 2.6,
    "Warmup_Time_sec": 11.0,
    "NVA": 2.3,
}


def _safe_float(x):
    try:
        return float(x)
    except Exception:
        return None


def build_telemetry_summary(df: pd.DataFrame, case_id: str) -> dict:
    df.columns = [c.strip() for c in df.columns]

    id_cols = [c for c in ["case_id", "Case_ID", "CASE_ID", "scan_id", "Scan_ID", "SCAN_ID"] if c in df.columns]
    if id_cols:
        id_col = id_cols[0]
        df_case = df[df[id_col].astype(str) == str(case_id)].copy()
        if df_case.empty:
            df_case = df.copy()
    else:
        df_case = df.copy()

    numeric_cols = [
        "Time_sec", "Rotor_RPM", "Spinup_Time_sec", "Cooling_DeltaT_sec",
        "Tube_kVp", "Tube_mA", "Exposure_Time_sec", "Warmup_Time_sec",
        "Tube_NotReady_Delay", "Scan_Time_sec", "NVA"
    ]
    for c in numeric_cols:
        if c in df_case.columns:
            df_case[c] = pd.to_numeric(df_case[c], errors="coerce")

    def stats(col):
        if col not in df_case.columns:
            return {"present": False}
        s = df_case[col].dropna()
        if s.empty:
            return {"present": True, "count": 0}
        return {
            "present": True,
            "count": int(s.shape[0]),
            "min": _safe_float(s.min()),
            "max": _safe_float(s.max()),
            "mean": _safe_float(s.mean()),
            "std": _safe_float(s.std(ddof=0)),
        }

    warning_flags = []
    critical_flags = []

    def flag_threshold(col, warn, crit):
        if col not in df_case.columns:
            return
        s = df_case[col].dropna()
        if s.empty:
            return
        maxv = float(s.max())
        if col in crit and maxv > crit[col]:
            critical_flags.append(f"{col} > {crit[col]} (max={maxv:.3f})")
        if col in warn and maxv > warn[col]:
            warning_flags.append(f"{col} > {warn[col]} (max={maxv:.3f})")

    for col in WARNING.keys():
        flag_threshold(col, WARNING, CRITICAL)

    not_ready_count = 0
    if "Tube_NotReady_Delay" in df_case.columns:
        not_ready_count = int((df_case["Tube_NotReady_Delay"].fillna(0) >= 1).sum())
        if not_ready_count > 0:
            warning_flags.append(f"Tube_NotReady_Delay events = {not_ready_count}")

    nva_spike_rate_per_min = None
    if "NVA" in df_case.columns and "Time_sec" in df_case.columns:
        s = df_case[["Time_sec", "NVA"]].dropna()
        if not s.empty:
            duration_sec = float(s["Time_sec"].max() - s["Time_sec"].min()) if s.shape[0] > 1 else 0.0
            spikes = int((s["NVA"] > WARNING["NVA"]).sum())
            if duration_sec > 0:
                nva_spike_rate_per_min = spikes / (duration_sec / 60.0)

    return {
        "case_id": case_id,
        "rows_used": int(df_case.shape[0]),
        "columns_present": [c for c in numeric_cols if c in df_case.columns],
        "signal_stats": {c: stats(c) for c in numeric_cols},
        "warning_flags": warning_flags,
        "critical_flags": critical_flags,
        "derived": {
            "tube_not_ready_event_count": not_ready_count,
            "nva_spike_rate_per_min": nva_spike_rate_per_min,
        },
        "thresholds": {
            "baseline": BASELINE,
            "warning": WARNING,
            "critical": CRITICAL,
        }
    }


def run():
    case_id = "CASE-0001"
    telemetry_path = "src/remote_diagnostic/data/CT_Tube_Labelled_TimeSeries_Dataset.xlsx"
    context_dir = "src/remote_diagnostic/data"

    if not Path(telemetry_path).exists():
        raise FileNotFoundError(f"Telemetry file not found: {telemetry_path}")

    df = pd.read_excel(telemetry_path)
    telemetry_summary = build_telemetry_summary(df, case_id=case_id)

    inputs = {
        "case_id": case_id,
        "telemetry_path": telemetry_path,
        "context_dir": context_dir,
        "error_codes_observed": ["HV-REG-001"],
        "telemetry_summary": json.dumps(telemetry_summary, indent=2),
        "current_year": str(datetime.now().year),
        "run_mode": "local_test",
    }

    RemoteDiagnostic().crew().kickoff(inputs=inputs)


if __name__ == "__main__":
    run()
