# RecycLens AI — Normalized Database Schema Reference

All domain models use UUIDv4 primary keys (`TimeStampedModel`) and explicit `created_at` / `updated_at` timestamps. Operational records support reversible soft deletion via `SoftDeleteModel` (`is_deleted`, `deleted_at`).

## Core Tables by App

| App | Model | Key Relationships & Indexes |
| :--- | :--- | :--- |
| `accounts` | `Role` | Unique `code` (5 RBAC roles) |
| `accounts` | `User` | FK `role`, `organization`, `recycling_center`; indexed `(email, is_active)`, `(role, organization)` |
| `accounts` | `PasswordResetToken` | FK `user`; unique `token`, expiry & consumed flag |
| `organizations` | `Organization` | Soft-deleted parent enterprise/municipality |
| `organizations` | `RecyclingCenter` | FK `organization`; unique `facility_code` |
| `organizations` | `ScrapDealer` | FK `organization` (nullable); specialization JSON |
| `materials` | `MaterialCategory` | Unique `code`, default processing cost, hazard flag |
| `materials` | `MaterialSubtype` | FK `category`; unique `code`, CO₂e factor |
| `materials` | `MaterialRate` | 1:1 `subtype`; local admin-maintained rate & source label |
| `materials` | `MaterialRateHistory` | FK `subtype`, `changed_by`; indexed `(subtype, created_at)` |
| `materials` | `MaterialImage` | SHA-256 checksum index, dimensions, preprocessing metadata |
| `quality` | `MaterialQuality` | 0–100 score, grade, visual cues JSON vs user-provided fields |
| `recommendations` | `RecoveryRecommendation` | Method, priority, loss %, improvement tips, safety notes |
| `valuation` | `MaterialQuantity` | Entered value/unit, gross/packaging/net kg |
| `valuation` | `ValuationPrediction` | Local rate snapshot, formula JSON, range low/high |
| `valuation` | `MaterialAssessment` | Unique `reference_code`; FKs + 1:1s linking complete trace |
| `classification` | `MLModel` | Unique `version`, task, `is_development_data`, metrics JSON |
| `classification` | `ModelEvaluation` | FK `ml_model`; confusion matrix & primary metric |
| `classification` | `TrainingDataset` | Class distribution, duplicate count, split config |
| `classification` | `PredictionFeedback` | FK `assessment`; tracks predicted vs corrected classes |
| `inventory` | `MaterialBatch` | Unique `batch_code`; M2M `assessments` |
| `inventory` | `InventoryItem` | Unique `(recycling_center, subtype)` |
| `transactions` | `Transaction` | Unique `tx_code`; indexed `(tx_type, created_at)` |
| `transactions` | `PurchaseRecord` / `SalesRecord` | 1:1 `transaction` |
| `notifications` | `Notification` | FK `recipient`; indexed `(recipient, is_read)` |
| `audit` | `AuditLog` | Indexed `(action, created_at)`, `(resource_type, resource_id)` |
| `audit` | `SystemConfiguration` | Unique `key`, JSON value, `updated_by` |
