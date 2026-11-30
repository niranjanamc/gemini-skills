# Reference 05: PII Protection, India DPDP Act 2023 / DPDP Rules 2025 & GDPR Technical Compliance

Loaded whenever the application collects, stores, processes, transmits, or logs any Personal Data / Personally Identifiable Information (PII): names, emails, phone numbers, physical addresses, government IDs (Aadhaar, PAN, passport), payment/bank details, IP addresses/device identifiers linked to users, or children's data.

> Note: This rulebook audits technical and code-level safeguards required by law. It is not formal legal advice; organizational items (such as Data Processor contracts or DPO appointments) belong under Needs Infra Verification.

## 1. Encryption, Masking & Data-at-Rest / In-Transit Safeguards (DPDP Rule 6 / GDPR Art. 32)

Under DPDP Act Section 8(5) and DPDP Rules 2025 Rule 6(1), Data Fiduciaries and Data Processors must implement reasonable security safeguards (carrying penalties up to INR 250 crore for breach-causing failure), starting with encryption, obfuscation, masking, or virtual tokens.

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **PII-01** | DPDP Act s8(5), DPDP Rules 2025 Rule 6(1), GDPR Art. 32, CWE-311, ASVS V11 | Sensitive PII (Aadhaar, PAN, passport numbers, bank accounts, health/financial records, API tokens) stored in plaintext DB columns, unencrypted local files, cookies, or browser `localStorage` without application-layer encryption, tokenization, or strict masking. | Standard account identifiers (name, email) rely on DB disk encryption + strict access control/RLS; flag `Critical`/`High` when high-risk identifiers (govt IDs, financial/health data) lack field-level encryption, masking, or tokenization. | High / Critical |
| **PII-02** | DPDP Rules 2025 Rule 6(1), GDPR Art. 32, CWE-319, ASVS V12 | PII transmitted over plaintext `http://`, placed in URL query strings (`GET /api/booking?email=...&phone=...` where it leaks into browser history, proxy logs, and `Referer` headers), or sent to external webhooks/APIs without TLS verification. | Always transmit PII in HTTPS `POST`/`PUT`/`PATCH` request bodies, never in URL query parameters. | High |
| **PII-03** | DPDP Rules 2025 Rule 6(1), GDPR Art. 5(1)(c), CWE-200, ASVS V8 | Unmasked PII over-exposure in API responses and UI: backend returns full database rows (`SELECT *`) including phone numbers, home addresses, DOB, or government IDs to views/roles that only need display name or masked last-4 digits (e.g., `******1234`). | Safe if backend projects minimal columns and masks sensitive fields server-side before serialization. | High / Medium |

## 2. PII Leakage in Logs, Error Traces & Third-Party Trackers

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **PII-04** | DPDP Rules 2025 Rule 6(1), GDPR Art. 5(1)(f)/32, OWASP A09:2025, CWE-532, ASVS V16 | PII dumped into application logs, console output, or third-party error trackers (Sentry, LogRocket, Datadog): `console.log(req.body)`, `logger.info("Booking created", userPayload)`, or unredacted form submissions/emails/phones written to stdout or crash reports. | Safe if structured logging uses explicit field allowlists or automated PII scrubbing/redaction middleware before emission. | High |
| **PII-05** | DPDP Act s6, DPDP Rules 2025 Rule 3, GDPR Art. 6/7, ePrivacy | Third-party analytics, session replay, or ad pixels (Meta Pixel, Google Analytics/Ads, Hotjar, Clarity) loaded unconditionally on page load before explicit user consent, OR passing raw PII (email, phone, name) into analytics event properties or URL parameters. | Privacy-preserving cookieless aggregate analytics without PII capture is lower risk; flag unconsented tracking cookies and any PII sent to ad/analytics SDKs. | Medium / High |

## 3. Standalone Notice, Explicit Consent & Withdrawal (DPDP Rule 3 & s6 / GDPR Art. 6, 7, 13)

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **PII-06** | DPDP Act s5 & s6, DPDP Rules 2025 Rule 3, GDPR Art. 7/13 | Missing or dark-pattern consent at PII collection points (signup, contact, booking, checkout forms): pre-checked consent boxes, consent bundled into generic Terms & Conditions without an itemized standalone privacy notice stating what data is collected and for what specific purpose, or missing consent audit trail (timestamp, policy version, purpose ID, user/session ref). | Static brochure sites with zero forms and zero tracking cookies are exempt. Any form collecting name/email/phone must show clear purpose notice and record affirmative consent for dynamic apps. | Medium / High |
| **PII-07** | DPDP Act s6(4), DPDP Rules 2025 Rule 3 & Rule 14, GDPR Art. 7(3) | Missing consent-withdrawal mechanism: user can grant consent in one click during signup/booking, but the codebase provides no self-service UI/API endpoint to withdraw consent (and halt processing) with comparable ease, nor links to exercise Data Principal rights. | If consent withdrawal is handled via a dedicated account settings route or documented privacy workflow endpoint, verify it actually updates DB state and stops downstream jobs/emails. | Medium |

## 4. Data Minimization, Retention, Erasure & Breach Readiness (DPDP Rules 6, 7, 8, 14 / GDPR Art. 5, 17, 33)

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **PII-08** | DPDP Act s8(7), DPDP Rules 2025 Rule 8 & Rule 14, GDPR Art. 5(1)(e) & Art. 17 | Infinite PII retention and broken erasure: DB tables storing PII have no retention/TTL policy, scheduled cleanup job, or working account/data deletion endpoint; OR "delete user" only soft-deletes a boolean (`is_deleted = true`) leaving full PII intact forever across primary tables, storage buckets, and secondary tables without cascading erasure or anonymization. | Note that DPDP Rules 2025 Rule 6(1) and Rule 8(3) require retaining security/processing logs for a minimum of 1 year for detection and investigation; separate audit logs (minimized/pseudonymized) from active user PII erasure. | High / Medium |
| **PII-09** | DPDP Act s11 & s12, DPDP Rules 2025 Rule 14, GDPR Art. 15 & 16 | Absence of Data Principal access & correction endpoints/flows in authenticated dynamic apps: users cannot view what personal data is stored about them or correct/update inaccurate profile/contact records. | Applies to account-based dynamic apps; simple one-off static inquiry forms only need a clear contact/grievance channel in the privacy notice. | Medium / Low |
| **PII-10** | DPDP Act s8(5)-(6), DPDP Rules 2025 Rule 6(1) & Rule 7, GDPR Art. 33, OWASP A09:2025 | Insufficient security audit logging for breach detection & 72-hour reporting readiness: codebase records no immutable audit trail for PII reads/exports, admin access, authentication anomalies, or role changes, making it impossible to detect unauthorized access or reconstruct affected Data Principals within the 72-hour DPDP Board / GDPR reporting window. | Verify whether platform-level audit logs (Supabase Auth logs, Postgres `pgaudit`, Cloudflare logs) are enabled and retained >= 1 year; log external retention config under Needs Infra Verification. | High / Medium |

## 5. Children's Data & High-Risk Processing (DPDP s9 & Rule 10 / GDPR Art. 8)

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **PII-11** | DPDP Act s9, DPDP Rules 2025 Rule 10, GDPR Art. 8 | Student, K-12, or youth-accessible apps collecting personal data without an age gate / verifiable parental consent workflow, OR enabling behavioral tracking, third-party ad networks, or user profiling on children's accounts (under 18 under DPDP Act; under 16/13 under GDPR). | Strictly flag on educational/student portals or general-audience apps collecting DOB/age or targeting minors; mark N/A for strictly B2B/adult enterprise apps with no child users. | Critical / High |
| **PII-12** | DPDP Act s16, DPDP Rules 2025 Rule 6(1), GDPR Ch. V | Uncontrolled PII egress to third-party APIs/LLMs/SaaS processors: code sends raw customer PII (names, phones, IDs, addresses) to external AI APIs, webhook tools, Google Sheets, or foreign SaaS endpoints without data minimization, field stripping, or documented processor boundaries. | Flag any unnecessary raw PII forwarded to third parties; list Data Processing Agreements (DPAs) and cross-border transfer compliance checks under Needs Infra Verification. | High / Medium |
