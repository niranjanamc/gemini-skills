# Reference 04: Infrastructure, Cloud, CI/CD & DDoS Resilience Rules

Loaded for dynamic web applications, APIs, reverse proxies (NGINX, Caddy, Cloudflare), containers (Docker), and CI/CD pipelines (GitHub Actions). Covers OWASP API4:2023 (Unrestricted Resource Consumption), OWASP A02/A03/A06/A10:2025, MITRE CWE-770 / CWE-1333 / CWE-942, and ASVS 5.0.0 V4 / V13 / V15.

## 1. Application-Layer DDoS & Resource Exhaustion (API4:2023 / CWE-770)

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **INFRA-01** | API4:2023, A06:2025, CWE-770, ASVS V4 | Missing rate limiting on high-value or abuse-prone routes: login, OTP/SMS triggers, password reset, signup, lead/contact forms, search, PDF/export generators, and paid third-party/LLM API proxies. | If rate limiting is enforced at Cloudflare WAF, API Gateway, or NGINX outside the repo, record under Needs Infra Verification instead of a confirmed High. | High |
| **INFRA-02** | API4:2023, CWE-770, CWE-400, ASVS V4 | Unbounded database queries or list endpoints: routes returning full tables without enforced server-side `limit` / pagination caps (e.g., accepting `?limit=999999` or omitting `LIMIT`), or GraphQL APIs without query depth and complexity limits. | Safe if server clamps `limit = Math.min(Math.max(parsed, 1), 100)` or enforces cursor pagination with a hard ceiling. | High / Medium |
| **INFRA-03** | API4:2023, CWE-400, CWE-770, ASVS V4/V5 | Missing request body, JSON depth, and file upload size caps: Express `express.json()` without explicit `limit`, FastAPI/Flask streaming unbounded multipart bodies, or NGINX `client_max_body_size` set overly large or `0` (unlimited). | Note framework defaults (e.g., Express default `100kb`) and flag only when raised unsafely, unset on raw streams/uploads, or absent on NGINX/proxy layers. | Medium / High |
| **INFRA-04** | A06:2025, A10:2025, CWE-1333, CWE-400, ASVS V1/V4 | Regular Expression Denial of Service (ReDoS) and missing outbound timeouts: nested-quantifier regexes (e.g., `(a+)+$`, `(\w+\s?)+`) applied to unbounded user input, or outbound `fetch`/`axios`/`requests`/DB calls without `AbortController`/timeout limits causing worker/connection pool exhaustion. | Safe if regex is linear-time (or length-capped before matching) and every outbound HTTP/DB client sets explicit connect and read timeouts. | High / Medium |
| **INFRA-05** | API4:2023, A06:2025, CWE-770, ASVS V4 | Cost-amplification vectors: unauthenticated or weakly throttled endpoints that trigger paid SMS/WhatsApp/email sends, serverless cold-start loops, cloud storage writes, or AI inference calls without CAPTCHA/Turnstile, per-IP/per-user quotas, and idempotency keys. | Check for upstream Turnstile/hCaptcha verification and server-side quota checks before flagging. | High |

## 2. Reverse Proxy, NGINX, Cloudflare & CORS Hardening

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **INFRA-06** | A02:2025, CWE-942, ASVS V3/V4 | Misconfigured CORS: reflecting arbitrary `Origin` header (`origin: true` or echoing `req.headers.origin`) together with `credentials: true`, or using wildcard `*` on authenticated/internal APIs, or matching origins with unsafe substring/regex checks (`origin.includes("example.com")` matching `evil-example.com`). | `Access-Control-Allow-Origin: *` WITHOUT credentials is acceptable strictly for intentionally public, unauthenticated read-only APIs/CDNs. | High / Critical |
| **INFRA-07** | A02:2025, CWE-400, CWE-693, ASVS V12/V13 | NGINX / reverse-proxy hardening gaps: missing `limit_req_zone` / `limit_conn_zone`, missing `client_body_timeout` / `client_header_timeout` (Slowloris risk), `server_tokens on` (default), missing TLS 1.2/1.3 restriction, missing `X-Forwarded-For` trust restriction (allowing clients to spoof their IP to bypass rate limits). | Flag IP-spoofing risk only when the app reads `X-Forwarded-For` / `req.ip` (`trust proxy: true` unconditionally) without restricting trusted proxy hops or using `CF-Connecting-IP` behind Cloudflare Tunnel/Proxy. | High / Medium |
| **INFRA-08** | A02:2025, CWE-200, CWE-284, ASVS V13 | Direct origin exposure or open internal admin ports: origin server binds directly to `0.0.0.0` exposing backend API/DB/metrics ports (`/metrics`, `/docs`, `/swagger`, `/graphql` playground, phpMyAdmin, Postgres `5432`, Redis `6379`) to the public internet instead of loopback/private tunnel. | If origin firewall rules (Cloudflare Tunnel, UFW, Security Groups) are configured outside the repo, log verification under Needs Infra Verification. | High / Critical |

## 3. Containers, Cloud IAM & Deployment Configs

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **INFRA-09** | A02:2025, CWE-250, CWE-732, ASVS V13 | Docker container hardening flaws: `Dockerfile` runs application as default `root` (no `USER` directive), uses unpinned `:latest` base images, copies `.env` or `.git` due to missing `.dockerignore`, bakes secrets into `ENV`/`ARG` layers, or mounts `/var/run/docker.sock`. | Acceptable if multi-stage build uses root only in builder stage and drops to non-root `USER` in the final runtime stage without copying secrets. | High / Medium |
| **INFRA-10** | A01:2025, A02:2025, CWE-732, CWE-250, ASVS V13 | Cloud IAM & storage over-permissioning: IaC/config files (Terraform, IAM JSON, `wrangler.toml`, GCP/AWS/OCI configs) granting wildcard permissions (`*:*`, `AdministratorAccess`, `allUsers` public bucket read/write on non-public buckets), or unencrypted cloud storage/DB volumes. | Public read is acceptable strictly for intentionally public static website assets; never for user uploads, backups, or logs. | Critical / High |

## 4. CI/CD Pipelines & Software Supply Chain (OWASP A03:2025)

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **INFRA-11** | A03:2025, CWE-829, CWE-94, ASVS V15 | GitHub Actions / CI injection and untrusted execution: interpolating untrusted PR metadata (`github.event.pull_request.title`, `comment.body`, `head_ref`) directly inside `run:` shell commands, or using `pull_request_target` with checkout of untrusted PR head code. | Safe if untrusted values are passed via intermediate `env:` variables and never executed as code, and `pull_request_target` never checks out untrusted head refs. | Critical |
| **INFRA-12** | A03:2025, CWE-732, CWE-829, ASVS V15 | CI workflow over-privilege and unpinned actions: missing top-level `permissions: read-all` / least-privilege block (defaulting to broad write token), or third-party GitHub Actions pinned only to mutable branch/tag (`@main`, `@v3`) instead of full 40-char commit SHA on production deploy workflows. | Official first-party actions on non-deploy lint workflows are `Low`; production deploy/release workflows with secrets are `Medium` to `High`. | Medium / High |
| **INFRA-13** | A02:2025, A04:2025, CWE-532, CWE-798, ASVS V13 | Secrets leaked in CI/CD or version control: printing env vars (`env`, `printenv`, `echo ${{ secrets.* }}`) in workflow steps, passing secrets via CLI arguments visible in process lists, or committed `.env` / service account JSON keys (`*-firebase-adminsdk-*.json`, `service-account.json`) not in `.gitignore`. | Check `.gitignore` and confirm whether the file holds real/non-placeholder credentials before raising `Critical`. | Critical / High |

## 5. Mandatory External Infra Verification Checklist

Because pure static code inspection cannot inspect live cloud consoles, always include relevant items below in Section 5 (`Needs Infra Verification`) for dynamic/production apps:

- **Edge DDoS & WAF:** Cloudflare / CDN proxy enabled (orange-cloud), L7 Managed WAF rules active, Bot Fight / Turnstile enforced on public forms, and origin IP locked down (Cloudflare Tunnel or firewall allowlist so attackers cannot bypass WAF by hitting origin IP directly).
- **TLS & DNS:** HTTPS redirect enforced, HSTS preload/headers verified, TLS 1.2+ minimum, DNSSEC and SPF/DKIM/DMARC configured for transactional emails.
- **Database & Backups:** Automated encrypted backups tested for restore, point-in-time recovery (PITR) enabled, and database network access restricted.
- **Live Dependency & Secret History Scan:** Run `npm audit` / `pip-audit` / `trivy` and `gitleaks` against full Git commit history before production cutover.
