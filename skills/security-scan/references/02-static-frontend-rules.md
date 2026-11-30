# Reference 02: Static Websites, SPA & SSR Frontend Rules

Loaded for static HTML/CSS/JS websites, client-side SPAs (React, Vite, Vue, Svelte), and SSR frontends (Next.js, Astro, Nuxt). Covers OWASP ASVS 5.0.0 V3 (Web Frontend Security), OWASP A02/A04/A05:2025, and CWE-79 / CWE-200 / CWE-601.

## 1. Client-Side Secret Exposure & Build Hygiene

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **FE-01** | A04:2025, CWE-798, CWE-200, ASVS V13/V14 | Private API keys, service-role keys, SMTP/DB credentials, or webhook secrets placed inside browser-bundled code, static JS/HTML files, or public client env prefixes (`VITE_*`, `NEXT_PUBLIC_*`, `REACT_APP_*`, `PUBLIC_*`). | Do NOT flag intentionally public keys (`sb_publishable_`, Stripe `pk_live_`, Google Maps browser key with domain restriction) unless paired with missing backend protection. | Critical |
| **FE-02** | A02:2025, CWE-200, CWE-540, ASVS V13 | Production build exposes client source maps (`sourcemap: true` / `productionBrowserSourceMaps: true`), commits `.env` / `.env.production` to repo, or leaks `.git/` or backup files in static hosting output (`public/`, `dist/`). | Ignore `.env.example` containing only placeholder values (e.g., `YOUR_API_KEY_HERE`). | Medium / High |

## 2. DOM XSS, Injection & Unsafe Client Sinks

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **FE-03** | A05:2025, CWE-79, ASVS V1/V3 | Untrusted data (URL params, `location.hash`, `document.referrer`, API/DB responses, form inputs) flowing into dangerous DOM sinks: `innerHTML`, `outerHTML`, `document.write()`, `insertAdjacentHTML()`, React `dangerouslySetInnerHTML`, Vue `v-html`, or Angular `bypassSecurityTrustHtml`. | Safe if sanitized immediately before the sink with a vetted sanitizer (`DOMPurify.sanitize()` with safe config) or if input is a static hardcoded string literal. | High |
| **FE-04** | A05:2025, CWE-79, CWE-601, ASVS V3 | Untrusted URLs bound to `<a href>`, `<iframe src>`, `window.location.href`, or `window.open()` without protocol validation (allowing `javascript:` XSS or open redirects to external phishing domains via `?redirect=https://evil.test`). | Safe if URL is parsed with `new URL()` and strictly constrained to relative paths starting with single `/` (not `//`) or an explicit `https:` allowlisted origin. | High / Medium |
| **FE-05** | A01:2025, A05:2025, CWE-346, ASVS V3 | `window.addEventListener("message", ...)` processes `event.data` without strictly validating `event.origin === "https://expected.origin"`, or calls `postMessage(sensitiveData, "*")` with a wildcard target origin. | Ignore if the listener only handles non-sensitive UI state AND explicitly checks exact `event.origin`. | High / Medium |
| **FE-06** | A02:2025, CWE-79, CWE-94, ASVS V3 | SSR state hydration injection: embedding untrusted JSON into `<script>` tags (`JSON.stringify(data)` without escaping `<` / `</script>` / Unicode line separators) in Next.js, Astro, or custom HTML templates. | Safe if framework-managed serialization handles escaping automatically or uses a safe serializer (`devalue`, escaping `<` as `\u003c`). | High |

## 3. Browser Security Headers & Transport Controls

Check hosting/edge header files (`_headers` for Cloudflare Pages/Netlify, `vercel.json`, `next.config.*`, `nginx.conf`, `<meta http-equiv>` fallback for static hosts like GitHub Pages).

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **FE-07** | A02:2025, CWE-693, ASVS V3 | Missing or weak `Content-Security-Policy` (CSP): absent entirely on dynamic/form-bearing apps, uses `unsafe-eval`, allows wildcard `script-src *`, or lacks `object-src 'none'` and `frame-ancestors 'none'` / `'self'`. | On GitHub Pages static sites (where custom HTTP response headers cannot be set without a proxy like Cloudflare), check for `<meta http-equiv="Content-Security-Policy">` and log edge headers under Needs Infra Verification. | Medium |
| **FE-08** | A02:2025, CWE-693, CWE-1021, ASVS V3/V12 | Missing defensive response headers: `Strict-Transport-Security` (HSTS), `X-Content-Type-Options: nosniff`, `Referrer-Policy` (`strict-origin-when-cross-origin` or stricter), `Permissions-Policy`, and clickjacking protection (`frame-ancestors` in CSP or `X-Frame-Options`). | If headers are managed at Cloudflare/CDN outside the repo, record under Needs Infra Verification rather than claiming a confirmed vulnerability. | Medium / Low |
| **FE-09** | A07:2025, CWE-922, CWE-522, ASVS V3/V7 | Storing long-lived session tokens, refresh tokens, or sensitive PII in `localStorage` or `sessionStorage` when the app also contains XSS risks or lacks strict CSP, making tokens trivially readable by any injected script. | Note risk proportional to app sensitivity; prefer `HttpOnly; Secure; SameSite` cookies for custom auth backends. If using Supabase client SDK default storage, pair strictly with strong CSP and zero XSS sinks. | Medium |

## 4. Third-Party Scripts, Static Forms & Client Trust

| Rule ID | Standard Mapping | What to Hunt in Code | False-Positive Guard | Default Severity |
| :--- | :--- | :--- | :--- | :--- |
| **FE-10** | A03:2025, A08:2025, CWE-353, CWE-829, ASVS V3 | External CDN `<script>` or `<link rel="stylesheet">` tags loaded from third-party hosts (unpkg, jsdelivr, cdnjs) without pinned exact versions AND Subresource Integrity (`integrity="sha384-..." crossorigin="anonymous"`), or loaded over plaintext `http://`. | Dynamically updated vendor widgets (such as Stripe.js, Turnstile, or Razorpay Checkout) explicitly prohibit SRI by vendor design; verify they use `https://` and are scoped in CSP instead. | Medium / Low |
| **FE-11** | A06:2025, CWE-602, ASVS V2 | Client-only security enforcement: pricing totals, discount amounts, subscription tiers, role checks, or form rate limits validated solely in browser JavaScript before sending to an API/webhook/database. | Safe if frontend validation is strictly for UX AND backend/DB re-computes prices and enforces permissions authoritatively. | High / Critical |
| **FE-12** | A06:2025, CWE-770, ASVS V2/V4 | Static site contact/lead/booking forms pointing to public endpoints (Formspree, Google Apps Script, Cloudflare Worker, Supabase Edge Function, WhatsApp/SMS webhook) with zero bot/abuse protection (no Turnstile/CAPTCHA, honeypot, or server-side throttle), risking spam flooding or SMS/email billing exhaustion. | If Turnstile/reCAPTCHA is present in HTML, verify server-side token validation exists; if backend is external, log under Needs Infra Verification. | Medium / High |
