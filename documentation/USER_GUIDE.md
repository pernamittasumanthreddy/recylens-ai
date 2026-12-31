# RecycLens AI — Operator & Administrator User Guide

## 1. Signing In
Navigate to `/login` and sign in with your local laboratory credentials (no external OAuth or internet connection required).

## 2. Analyzing a Recyclable Material (`/analyze`)
1. Upload a JPG, JPEG, PNG, or WEBP photograph (max 15 MB).
2. Enter gross weight, unit (`g`, `kg`, or metric `t`), optional packaging deduction, and item count.
3. Adjust physical quality observations (contamination %, dirt/dust, moisture, damage, purity estimate, surface condition).
4. Mark **Physically Measured** when values come from scales/meters rather than visual inspection.
5. Click **Run Classification & Valuation** to execute the 6-stage local AI pipeline.

## 3. Reviewing & Correcting Predictions (`/assessments/:id`)
Authorized roles (`Material Inspector`, `Recycling Center Manager`, `Super Administrator`) can override any classification via **Correct Classification**. RecycLens logs feedback in `PredictionFeedback` and automatically recalculates recovery value using the corrected subtype's local rate.

## 4. Managing Local Material Rates (`/rates`)
Only `Super Administrator` accounts may edit local rates and processing costs. Every revision appends a record to `MaterialRateHistory` and `AuditLog`.

## 5. Exporting Reports (`/reports`)
Generate individual **PDF** valuation certificates, bulk **CSV** exports, or styled **Excel (.xlsx)** workbooks locally.

## 6. Retraining Local Models (`/models`)
Super Administrators can retrain the NumPy CNN Hybrid Classifier or 5-model regression suite directly against locally stored datasets.
