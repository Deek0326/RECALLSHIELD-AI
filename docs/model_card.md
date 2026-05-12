# Model Card

## Purpose

Predict whether a healthcare manufacturing lot is likely to create a recall or serious quality event within 90 days.

## Target

`recall_risk_label`:

- `LOW_RECALL_RISK`
- `WATCHLIST`
- `RECALL_RISK`

## Features

- Supplier defect rate and audit score
- Material-lot nonconformance history
- Production downtime and line changeovers
- Sterility margin, bioburden, seal variability, leak failures
- Temperature and humidity excursions
- Distribution exposure
- Complaint/deviation/CAPA counts
- Cortex-extracted quality text signals

## Limitations

Demo labels are synthetic. Real deployment requires validated historical labels, quality-system governance, model monitoring, and QA/regulatory approval.

## Required Human Review

The model must not automatically trigger recalls. It prioritizes investigation and containment review.
