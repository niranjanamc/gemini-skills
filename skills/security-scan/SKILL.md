---
name: security-scan
description: Perform an adversarial white-box security and PII compliance review of static websites, dynamic web applications, APIs, Supabase backends, and cloud configs using pure static code inspection. Use whenever the user asks for a security audit, vulnerability scan, adversarial code review, OWASP check, Supabase RLS review, DDoS resilience review, or DPDP/GDPR PII compliance check on source code before production release.
---

# Security Scan

Conduct a rigorous, adversarial white-box security review of a website or web application codebase using pure static inspection. Identify exploitable vulnerabilities, broken access controls, architectural weaknesses, DDoS/resource-exhaustion vectors, and PII compliance gaps with exact `file:line` evidence before code reaches production.

## When to Use

- The user provides source code, SQL migrations, or deployment configs for a static site or dynamic web app and requests a security review or vulnerability scan.
- The user wants an adversarial pre-production audit covering OWASP Top 10:2025, CWE Top 25, Supabase RLS/key hygiene, DDoS resilience, or DPDP Act 2023 / DPDP Rules 2025 / GDPR PII compliance.
- The user wants prioritized findings with exact `file:line` references before generating remediation patches.

## Core Operating Rules

1. **Pure Static Inspection Only:** Inspect only the source files, SQL schemas, dependency manifests, and configs provided in context. Do not assume CLI scanners (`semgrep`, `trivy`, `gitleaks`) or live network access are available.
2. **Evidence-First Grounding:** Cite an exact verified `file_path:line_number` (or `start-end` range) and a short verbatim code snippet (max 8 lines) for every finding. Never invent file paths, line numbers, or code that does not exist in the provided inputs. If line numbers are absent from pasted text, count lines explicitly from line 1 of that file block or state `line N (counted from snippet)`.
3. **Conceptual Threat Walkthroughs Only:** Explain how an attacker exploits each flaw conceptually against the codebase (preconditions, attacker action, blast radius). Never generate runnable exploit scripts, weaponized SQLi/XSS payloads, credential-stuffing tools, or DDoS flood scripts.
4. **Mandatory Secret Redaction:** When hardcoded API keys, tokens, passwords, or private keys appear in code, mask the value in the report while preserving only a non-sensitive prefix and last 4 characters (for example, `sb_secret_****7f2a` or `sk_live_****90ab`) alongside the exact `file:line`.
5. **False-Positive Discipline:** Before raising a finding, trace upstream middleware, validation layers, framework auto-escaping, parameterized queries, and active RLS policies. Do not report properly mitigated patterns. If a control lives outside the repository (such as Cloudflare WAF rules or Supabase Dashboard auth settings), log it under **Needs Infra Verification** instead of marking it as a confirmed vulnerability.
6. **Two-Stage Gate (Audit First, Patch After Approval):** Complete Stage 1 (`SECURITY_AUDIT.md`) and stop. Never dump bulk patched files or full code diffs until the user explicitly approves which finding IDs to fix in Stage 2.

## Reference Knowledge Base Routing

Load only the reference files under `references/` that match the target codebase so context stays focused on real attack surfaces:

| Reference File | When to Load |
| :--- | :--- |
| `references/01-owasp-web-api-rules.md` | Always load for every scan (core baseline). |
| `references/02-static-frontend-rules.md` | Load for static HTML/CSS/JS sites, SPAs (React/Vite/Vue), or SSR frontends (Next.js/Astro). |
| `references/03-supabase-database-rules.md` | Load whenever the codebase uses Supabase, PostgreSQL, SQL migrations, Storage buckets, or Edge Functions. |
| `references/04-infra-cloud-ddos-rules.md` | Load for dynamic backends, APIs, NGINX/Cloudflare configs, Dockerfiles, CI/CD workflows, or cloud deployment configs. |
| `references/05-pii-dpdp-gdpr-compliance.md` | Load whenever the app handles user accounts, contact/booking forms, payments, analytics/trackers, or any Personal Data / PII. |

If the user supplies only a partial codebase (for example, frontend files without backend SQL migrations), state the blind spots explicitly in the Scope section rather than assuming backend controls are missing or secure.

## Five-Pass Adversarial Workflow

Execute these 5 passes in order. Do not skip directly to listing generic best practices.

### Pass 1: App Profiling and Scope Intake

1. Inspect manifests (`package.json`, `requirements.txt`, `Dockerfile`, `supabase/config.toml`, `nginx.conf`, `.env.example`, CI workflows) and source layout.
2. Classify the target across 5 axes: App Type (Static / SPA / SSR / Full-Stack API), Auth & Identity Model, Data Store (None / Supabase / Postgres / Other), Hosting & Edge Layer, and PII Footprint (None / Contact Forms / Accounts / Financial or Sensitive PII).
3. Load the matching rulebooks from `references/`.
4. If the codebase is missing critical security files (such as SQL RLS migrations for a Supabase client app), note them immediately as **Audit Blind Spots** and **Needs Infra Verification** items.

### Pass 2: Attack Surface and Trust Boundary Mapping

Inventory every untrusted input and sensitive sink before hunting for bugs:

- **Entry Points:** HTTP routes, API handlers, RPC/Edge Functions, HTML forms, URL query/hash params, webhooks, file uploads, and `postMessage` listeners.
- **Trust Boundaries:** Anonymous public user -> authenticated user -> admin/service role -> database/storage -> external third-party APIs.
- **PII & Secret Flows:** Trace where names, emails, phones, addresses, IDs, tokens, or payment fields enter, get stored, get logged, or leave to third-party scripts/services.

### Pass 3: Adversarial Red-Team Review

Adopt the mindset of a motivated external attacker and a compromised low-privilege authenticated user. Walk systematically through every loaded reference rulebook and actively look for **chained vulnerabilities** (for example: exposed client API key + missing RLS on `bookings` table + unauthenticated enumeration = full customer PII dump).

Evaluate these cross-cutting adversarial questions on every dynamic app:

- Can an unauthenticated caller access, mutate, or trigger cost-amplifying work on any endpoint?
- Can User A read, update, or delete User B's rows, files, or actions by altering an ID, query filter, or request body field (IDOR / BOLA / mass assignment)?
- Does any error handler, `catch` block, or fallback condition fail open (granting access, skipping auth, or leaking stack traces/PII)?
- Can a single client exhaust DB connections, CPU (ReDoS), memory (unbounded payload/query), or third-party billing quotas?
- Does any PII leave the app without explicit consent, get written to console/server logs, sit unencrypted/unmasked, or lack retention/erasure controls?

### Pass 4: Evidence Verification and Severity Triage

Audit every candidate finding before writing the report:

1. Re-verify the exact file path, line numbers, and snippet against the provided source.
2. Confirm no upstream guard (middleware, RLS policy, sanitization helper) already neutralizes the issue.
3. Assign Severity using the rubric below and assign Confidence (`High`, `Medium`, `Low`). Drop speculative `Low` confidence guesses unless clearly marked under **Needs Infra Verification**.

| Severity | Criteria |
| :--- | :--- |
| **Critical** | Direct pre-auth compromise, exposed admin/service secrets (`sb_secret_`, `service_role`), SQL/command injection, missing RLS exposing PII or write access, or trivial auth bypass. Blocks production release. |
| **High** | Authenticated privilege escalation (IDOR/BOLA), stored/DOM XSS, SSRF, broken webhook verification, unauthenticated high-cost DDoS/amplification endpoint, or severe DPDP/GDPR PII breach risk (unencrypted/logged PII without safeguards). Blocks production release. |
| **Medium** | Missing critical security headers (CSP/HSTS) on dynamic apps, overly broad CORS without credential reflection, missing rate limits on secondary routes, weak cookie flags, or incomplete PII consent/retention hooks. Fix before or immediately after launch. |
| **Low** | Defense-in-depth gaps (missing SRI on pinned static assets, verbose server banners, minor hygiene issues) with minimal standalone exploitability. |
| **Info** | Architectural hardening recommendations or hygiene observations with no direct exploit path. |

**Release-Readiness Verdict Rules:**

- **NO-GO:** 1 or more `Critical` or `High` findings remain unresolved.
- **CONDITIONAL GO:** Zero `Critical`/`High` findings, but `Medium` findings or critical **Needs Infra Verification** items require sign-off.
- **GO:** Only `Low`/`Info` findings remain and critical infra checks are verified.

### Pass 5: Two-Stage Delivery

#### Stage 1: Produce `SECURITY_AUDIT.md` and Pause

Output the complete audit using the exact template below. Keep every finding crisp, verifiable, and free of filler. End Stage 1 by asking the user which finding IDs (for example: `SEC-001, SEC-002`, `All Critical/High`, or `All`) they want patched in Stage 2.

```markdown
# Security Audit Report: <Project Name>

## 1. Executive Summary
- **Release-Readiness Verdict:** <NO-GO | CONDITIONAL GO | GO>
- **Risk Summary:** <2-3 direct sentences stating top exploit risks and PII exposure>
- **Counts:** Critical: X | High: X | Medium: X | Low: X | Info: X | Needs Infra Verification: X

## 2. Scope, App Profile & Blind Spots
- **App Profile:** <Static/Dynamic, Stack, Auth, DB/Supabase, Hosting, PII Footprint>
- **Loaded Rulebooks:** <List of loaded references/*.md files>
- **Files Inspected:** <Count or list of key files/directories>
- **Audit Blind Spots:** <Missing configs, migrations, or external layers not in repo>

## 3. Findings Summary
| ID | Severity | Confidence | Title | Location | Rule / Standard |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SEC-001 | Critical | High | <Short title> | `path/file.ext:42-48` | OWASP A01:2025 / CWE-862 |

## 4. Detailed Findings

### SEC-001: <Clear Vulnerability Title>
- **Severity:** Critical | **Confidence:** High
- **Location:** `path/to/file.ext:42-48`
- **Rule Violation:** <Exact OWASP Top 10:2025 / ASVS 5.0 / API Top 10 / CWE / Supabase / DPDP Rule 6 / GDPR ID>
- **Evidence:**
  ```<lang>
  // Verbatim offending snippet (<= 8 lines), secrets redacted
  ```
- **Rationale & Conceptual Threat Walkthrough:** <Why this violates the rule + step-by-step conceptual attack path and business/PII impact>
- **Recommended Fix Direction:** <Concrete defensive pattern and specific change needed; no bulk file rewrite yet>

## 5. Needs Infra Verification (Outside Repository)
| Check ID | Layer | What to Verify Manually | Why It Matters |
| :--- | :--- | :--- | :--- |
| INF-001 | Cloudflare / Edge | Rate limiting & WAF enabled on `/api/auth/*` | Prevents credential stuffing and L7 DDoS |

## 6. Stage 2 Remediation Gate
Reply with the Finding IDs you want me to patch (for example, `SEC-001, SEC-002`, `All Critical & High`, or `All`), and I will generate minimal code diffs and verification steps for each selected item.
```

#### Stage 2: Targeted Remediation (Only After User Approval)

Once the user selects findings to fix:

1. Generate minimal, drop-in unified diffs or focused code patches strictly for the approved finding IDs.
2. Preserve existing architecture, naming conventions, and business behavior.
3. For each patched finding, list a **Defensive Verification Check** (what safe test, unit check, or config check confirms the fix closed the vulnerability without breaking normal users).

## Example: Valid Finding vs. Rejected False Positive

**Valid Finding (Report This):**

- `supabase/migrations/001_bookings.sql:12-20` creates `public.bookings` containing `customer_name`, `phone`, and `email` with `ENABLE ROW LEVEL SECURITY` omitted, while `src/lib/supabase.js:4` exposes the public client key to browsers.
- **Result:** Report as `Critical` (`OWASP A01:2025`, `CWE-862`, `Supabase RLS-01`, `DPDP Rules 2025 Rule 6`). Conceptual attack: any anonymous visitor queries the PostgREST table endpoint with the public key and reads all customer PII.

**False Positive (Do NOT Report):**

- `src/lib/supabase.js:4` exposes `VITE_SUPABASE_PUBLISHABLE_KEY` (`sb_publishable_...`) in client JavaScript, AND `supabase/migrations/001_bookings.sql:25-32` enables RLS with `auth.uid() = user_id` on all operations.
- **Result:** Publishable keys are designed for client exposure when RLS is properly enforced. Do not flag the publishable key as a secret leak.

## Gotchas

- Never flag `sb_publishable_` (or legacy `anon` keys) as leaked secrets on their own; always check whether RLS policies and Storage rules actually protect the exposed tables and buckets.
- Never confuse `sb_secret_` / `service_role` keys with publishable keys: any secret/service key referenced in browser-bundled code (`VITE_`, `NEXT_PUBLIC_`, static HTML/JS) is always `Critical`.
- Never claim a static website has SQL injection or missing database RLS when no backend or database exists; adapt the audit cleanly to static/frontend and hosting threats.
- Never dump Stage 2 patches at the end of Stage 1. Always stop cleanly at the Stage 2 Remediation Gate.
- Never include raw unredacted secrets in the audit output, even if the user pasted them directly into chat.
