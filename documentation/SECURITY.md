# RecycLens AI — Security & Governance

- **Authentication:** SimpleJWT access/refresh tokens with rotation and blacklist on logout.
- **Passwords:** Django PBKDF2 hashing and built-in password validators; local offline reset token workflow requiring zero SMTP providers.
- **RBAC:** 5 distinct roles (`super_admin`, `recycling_center_manager`, `material_inspector`, `scrap_dealer`, `customer`) enforced at DRF permission-class level and mirrored in frontend route guards.
- **Upload Security:** Strict allowlist (`jpg`, `jpeg`, `png`, `webp`), 15 MB cap, Pillow `verify()` header check, UUID-randomized local filenames, and SHA-256 content checksums.
- **Rate Limiting & Audit:** DRF throttling on anon/user endpoints plus immutable `AuditLog` entries for logins, rate updates, model retrains, manual corrections, and report exports.
