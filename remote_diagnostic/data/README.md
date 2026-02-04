# CT Remote Diagnostics – Synthetic Context Pack (v1)

This folder contains **synthetic non-telemetry context** to use alongside your labelled telemetry Excel:
`CT_Tube_Labelled_TimeSeries_Dataset.xlsx`

## What’s included
- `asset_metadata.json` – baseline + thresholds for CT-IND-0001 (derived from your labelled synthetic telemetry)
- `error_codes.json` – project error code dictionary (synthetic but consistent)
- `manual_chunks.jsonl` – RAG chunks (manual/troubleshooting snippets)
- `past_tickets.jsonl` – historical tickets with confirmed root cause + parts
- `service_reports.jsonl` – prior service reports / engineer notes
- `logs.jsonl` – structured log events per case_id
- `pm_reports.jsonl` – predictive maintenance outputs (predicted failure mode + confidence)
- `cases.json` – case registry mapping case_id to telemetry source and evaluation label

## File formats (why)
- JSON: stable config (`asset_metadata.json`, `error_codes.json`, `cases.json`)
- JSONL: append-friendly corpora for RAG/training (`manual_chunks.jsonl`, `past_tickets.jsonl`, `service_reports.jsonl`, `logs.jsonl`, `pm_reports.jsonl`)

## How to use in your pipeline
1) Select a `case_id` from `cases.json`
2) Load telemetry from the Excel file (filter the scan window)
3) Load:
   - PM report for that case_id (`pm_reports.jsonl`)
   - Logs for that case_id (`logs.jsonl`)
   - Retrieve relevant manual/ticket chunks (`manual_chunks.jsonl`, `past_tickets.jsonl`)
4) Feed everything into the RCA agents (Step 3 design)

## Notes
- Error codes are **project-internal** placeholders (not vendor codes).
- PM reports are intentionally sometimes wrong (~18%) to test agent robustness.
