# IPI BIMI logo

Hosts the BIMI (Brand Indicators for Message Identification) logo for Inspired
Performance Institute email-sending domains, served over GitHub Pages.

BIMI is what puts a brand's logo beside its messages in Gmail, Yahoo, and Apple Mail.
Mail providers fetch the SVG at the URL in the domain's DNS record, so **this repository
is live infrastructure** — if the file moves or stops serving, the logo silently
disappears from inboxes.

## ⚠️ The DNS records currently point at a dead URL

Both domains still reference the repository's **old** owner:

```
default._bimi.iperformancei.com  TXT  "v=BIMI1; l=https://quin-admin.github.io/ipi-bimi/ipi-bimi-logo.svg;"
default._bimi.ipinstitutes.com   TXT  "v=BIMI1; l=https://quin-admin.github.io/ipi-bimi/ipi-bimi-logo.svg;"
```

That URL returns **404**. The repository moved to the `nona-ipi` organisation, and while
GitHub redirects the repository itself, **GitHub Pages does not redirect the old
`quin-admin.github.io` address**.

The working URL is:

```
https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg
```

Verified: HTTP 200, `Content-Type: image/svg+xml`, byte-identical to
`ipi-bimi-logo.svg` in this repository.

**Fix:** update the `l=` value in both TXT records to the URL above. Until then, IPI mail
has no BIMI logo.

```bash
# check the records
dig +short TXT default._bimi.iperformancei.com
dig +short TXT default._bimi.ipinstitutes.com

# check the file is being served
curl -sI https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg | head -3
```

## Contents

| File | What it is |
| --- | --- |
| `ipi-bimi-logo.svg` | SVG Tiny PS, square (591×591), titled "Inspired Performance Institute" |

## Changing the logo

The SVG must stay inside the **SVG Tiny 1.2 Portable/Secure** profile or mail providers
reject it and show nothing. The rules that matter:

- `version="1.2"` and `baseProfile="tiny-ps"` on the root element
- a `<title>` element naming the brand
- a **square** `viewBox`
- no `x` or `y` attribute on the root `<svg>`
- no `<script>`, no animation, no external references — everything self-contained

CI checks all of these on every push and pull request, so a non-compliant logo fails
before it can reach the live URL. It cannot check whether the result *looks* right —
preview it before merging.

After merging, GitHub Pages redeploys automatically. Confirm the served file changed
before assuming inboxes will update; providers cache aggressively.

## A VMC is required for Gmail

Publishing the record and serving the SVG is only half of BIMI. Gmail and several other
providers also require a **Verified Mark Certificate** (or Common Mark Certificate),
issued against a registered trademark and referenced from the same TXT record with an
`a=` value. Neither record above has one, so display will be limited to providers that
accept BIMI without a certificate.

The sending domain also needs DMARC at `p=quarantine` or `p=reject` with sufficient
coverage before any provider will show the logo.

## This repository is public

It has to be — mail providers fetch the logo anonymously, so the URL must be reachable
without authentication. Two consequences worth being deliberate about:

- Keep everything here publishable. Nothing else belongs in this repository.
- The logo is Inspired Performance Institute's trademark. There is no license file, so
  the default applies: all rights reserved, no permission granted for reuse. Whether to
  state that explicitly is a decision for IPI, not one to make on their behalf.
