# IPI BIMI logo

**What this is, in one paragraph.** This repository holds one picture: the Inspired
Performance Institute logo, in the exact file format that email providers require before
they will show a company's logo next to its messages in the inbox. Gmail, Yahoo, Apple
Mail and others look up a special DNS record on the sending domain, follow the web address
inside it, download that picture, and draw it beside the email. This repository is the
place that web address points to. It is hosted free on GitHub Pages. There is no app, no
server, no database and no build step. The whole product is a single `.svg` file served
over HTTPS, plus a Python script that inspects that file and *reports* problems. Read that
last word carefully: the script reports, it does not block. Nothing in this repository or
in its GitHub settings can stop a broken logo from going live. See
[Nothing here blocks a bad deploy](#nothing-here-blocks-a-bad-deploy).

**Who it is for.** Inspired Performance Institute (IPI). Their two email-sending domains
are `iperformancei.com` and `ipinstitutes.com`. The repository lives in the `nona-ipi`
GitHub organisation. What the relationship between `nona-ipi` and IPI is, contractually or
organisationally, is **not recorded anywhere in this repository or in the GitHub org
metadata** — see [What this repository cannot tell you](#what-this-repository-cannot-tell-you).

**Why it matters more than its size suggests.** This is live infrastructure. If the file
moves, is renamed, stops being served, or is replaced with something the providers reject,
the logo silently vanishes from every inbox. Nobody gets an error. Nothing alerts. It just
stops looking branded.

**If you read only one thing:** the logo is broken in production right now, and the fix is
not in this repository. It is two DNS records at GoDaddy. Jump to
[The one blocking action](#the-one-blocking-action-fix-two-dns-records).

---

## Table of contents

- [Status right now](#status-right-now)
- [The one blocking action: fix two DNS records](#the-one-blocking-action-fix-two-dns-records)
- [Nothing here blocks a bad deploy](#nothing-here-blocks-a-bad-deploy)
- [This README is the public website](#this-readme-is-the-public-website)
- [Who has access, and who does not](#who-has-access-and-who-does-not)
- [How it works end to end](#how-it-works-end-to-end)
- [Getting it running locally](#getting-it-running-locally)
- [Repository map](#repository-map)
- [Configuration](#configuration)
- [Data and external services](#data-and-external-services)
- [Branches](#branches)
- [Changing the logo](#changing-the-logo)
- [Rolling back a bad logo](#rolling-back-a-bad-logo)
- [Known problems, traps, and gotchas](#known-problems-traps-and-gotchas)
- [What this repository cannot tell you](#what-this-repository-cannot-tell-you)
- [Licensing and ownership](#licensing-and-ownership)
- [Glossary](#glossary)

---

## Status right now

Checked and re-verified on **2026-08-06**. Every claim in this section was confirmed by
running the command shown, not by reading a previous doc. Where a fact could not be
established, this document says so rather than guessing.

### Working

| Thing | Evidence |
| --- | --- |
| The logo file itself passes the local checks | `python3 scripts/validate_bimi_svg.py ipi-bimi-logo.svg` → `valid SVG Tiny PS BIMI logo.`, exit 0 |
| The logo is being served live | `curl -sI https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg` → `HTTP/2 200`, `content-type: image/svg+xml` |
| The served file matches this repo exactly | SHA-256 of the downloaded file equals SHA-256 of `ipi-bimi-logo.svg` (`f8919c5f…81a3ae`) |
| GitHub Pages is switched on and healthy | `gh api repos/nona-ipi/IPI-bimi/pages` → `"status":"built"`, source `main` branch at `/`, `"build_type":"legacy"`, `https_enforced: true` |
| DMARC is in place on both domains, at a policy strong enough for BIMI | `dig +short TXT _dmarc.iperformancei.com` and `…ipinstitutes.com` → both `v=DMARC1; p=quarantine; adkim=r; aspf=r; rua=mailto:dmarc_rua@onsecureserver.net;` |
| The logo is well under the BIMI size ceiling | 11,580 bytes against the BIMI Group's stated 32 KB maximum. About 35% of budget. |

### Broken right now: this is the one thing that needs doing

**The DNS records still point at a dead URL, so IPI mail currently shows no BIMI logo at
all.** This is not a theory; it was re-checked today:

```
$ dig +short TXT default._bimi.iperformancei.com
"v=BIMI1; l=https://quin-admin.github.io/ipi-bimi/ipi-bimi-logo.svg;"

$ dig +short TXT default._bimi.ipinstitutes.com
"v=BIMI1; l=https://quin-admin.github.io/ipi-bimi/ipi-bimi-logo.svg;"

$ curl -sI https://quin-admin.github.io/ipi-bimi/ipi-bimi-logo.svg | head -1
HTTP/2 404
```

Full instructions, including who hosts the DNS and how to confirm the fix worked, are in
[The one blocking action](#the-one-blocking-action-fix-two-dns-records).

### Half-built / in progress

- **The docs, the validator and CI are sitting in an unmerged pull request.** PR #1,
  "Standardize GitHub repository presentation", branch
  `chore/github-repository-standardization`, opened 2026-08-06 by the GitHub account
  `nonadevai`, still **OPEN**, no reviewer requested, no review submitted. That branch is
  what you are reading. The `main` branch contains only the original commit: a 7-line
  README and the SVG. Confirmed with `git ls-tree -r main --name-only`, which returns
  exactly `README.md` and `ipi-bimi-logo.svg`. `scripts/validate_bimi_svg.py` and
  `.github/workflows/ci.yml` **do not exist on `main` yet**, so nothing at all runs on a
  push to `main` today.
- **Merging PR #1 does not change the logo, but it does change the public web page.** The
  PR does not touch `ipi-bimi-logo.svg`, so the bytes mail providers fetch will not change.
  But GitHub Pages here is the legacy Jekyll build, which renders `README.md` into the site
  root, so merging replaces the current 7-line public page with this entire document. Read
  [This README is the public website](#this-readme-is-the-public-website) before merging.

### Not started / plan only

- **No branch protection and no rulesets on `main`.** Verified:
  `gh api repos/nona-ipi/IPI-bimi/branches/main/protection` returns HTTP 404 "Branch not
  protected", and `gh api repos/nona-ipi/IPI-bimi/rulesets` returns `[]`. Turning on branch
  protection for `main` with the `validate` job as a **required status check** is the piece
  of work that would turn the validator from a report into an actual safety net. It is not
  done. See [Nothing here blocks a bad deploy](#nothing-here-blocks-a-bad-deploy).
- **No Verified Mark Certificate (VMC).** Neither DNS record has an `a=` value. Google's
  published BIMI requirements call for a VMC (or a Common Mark Certificate for a mark that
  is in use but not registered) before Gmail will display a logo, and the BIMI Group's own
  implementation guide states that self-asserted BIMI records "have limited support across
  the various Mailbox Providers". Buying a certificate is a legal and procurement task, not
  a code task. Check the current requirements of the specific providers IPI cares about
  before spending money; provider policies change and this document does not track them.
- **No license file.** `gh repo view … --json licenseInfo` returns `null`. See
  [Licensing and ownership](#licensing-and-ownership).
- **No monitoring.** Nothing watches the live URL, the DNS records, or the served file's
  checksum. If any of them breaks again, the failure mode is silence. Nobody would find out
  from this repository.
- **No CODEOWNERS file.** `gh api repos/nona-ipi/IPI-bimi/contents/.github/CODEOWNERS`
  returns 404. Nobody is named as the reviewer for changes to the logo.
- **No `<desc>` element in the SVG.** The BIMI Group recommends one for accessibility. It
  is not required, and its absence does not break anything.

### Abandoned

Nothing. The repository has two commits and no dead code, no stale directories, no
commented-out blocks. A grep for `TODO`, `FIXME`, `HACK`, `XXX`, "not implemented" and
"coming soon" across every tracked file returns zero hits outside of this README's own
prose about that grep.

---

## The one blocking action: fix two DNS records

This is the single thing standing between IPI and a working BIMI logo. It takes about five
minutes for whoever holds the GoDaddy login.

### What broke, and why

The repository was moved from the personal GitHub account `quin-admin` into the `nona-ipi`
organisation on 2026-08-05. GitHub forwards the *repository* URL after a move: the API call
`gh api repos/quin-admin/ipi-bimi` still resolves, and returns `nona-ipi/IPI-bimi`. GitHub
Pages does **not** forward the old `quin-admin.github.io` *Pages* hostname. So the DNS
records are pointing at an address that no longer exists anywhere.

**Restoring the old URL is not an option.** `gh api users/quin-admin` returns HTTP 404, so
that GitHub account no longer exists under that name, and `https://quin-admin.github.io/`
itself returns 404, not just the sub-path. There is no old site to switch back on. The DNS
change is the only route.

### Where the DNS lives

This was determined from public DNS and WHOIS, not from anything in the repository:

| Fact | Value | How it was verified |
| --- | --- | --- |
| Registrar for both domains | **GoDaddy.com, LLC** | `whois iperformancei.com`, `whois ipinstitutes.com` → `Registrar: GoDaddy.com, LLC` |
| Authoritative nameservers | `ns69/ns70.domaincontrol.com` (iperformancei.com), `ns65/ns66.domaincontrol.com` (ipinstitutes.com) | `dig +short NS <domain>`. `domaincontrol.com` is GoDaddy's nameserver estate. |
| SOA contact | `dns.jomax.net` | `dig +short SOA <domain>`. `jomax.net` is GoDaddy's. |
| Registrant on record | **Domains By Proxy, LLC** (GoDaddy's privacy service) | `whois iperformancei.com`. The real registrant is masked, so WHOIS will not give you a person. |
| Domains created | 2026-05-08 (both) | `whois`, `Creation Date` |
| DMARC aggregate reports go to | a mailbox at `onsecureserver.net`, GoDaddy's mail domain | the `rua=` value in both DMARC records |

So: **the records are edited in GoDaddy's DNS manager, on the GoDaddy account that owns
`iperformancei.com` and `ipinstitutes.com`.** Who holds that login is not knowable from
this repository. See [What this repository cannot tell you](#what-this-repository-cannot-tell-you).

### The change

In GoDaddy DNS management, for **each** of the two domains, find the TXT record with the
name `default._bimi` and replace its value with:

```
v=BIMI1; l=https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg;
```

The only thing changing is the `l=` web address. It becomes:

```
https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg
```

**Copy that URL, do not retype it.** GitHub Pages paths are case-sensitive and the new
repository is `IPI-bimi` with two capitals, while the old one was `ipi-bimi` all lowercase.
`https://nona-ipi.github.io/ipi-bimi/…` returns 404.

Nothing in this repository can make this change. There is no script, no API call, no CI job
that touches DNS. It is manual, in GoDaddy, twice.

### Confirming it worked

The BIMI TXT records currently carry a **3600 second (1 hour) TTL** at the authoritative
nameservers, confirmed with
`dig @ns69.domaincontrol.com TXT default._bimi.iperformancei.com`. Public resolvers may
hold the old value for up to that hour. Do not conclude the edit failed inside the first
hour.

Run these in order:

```bash
# 1. Did the record actually change at the source? (bypasses your local resolver cache)
dig @ns69.domaincontrol.com TXT default._bimi.iperformancei.com +noall +answer
dig @ns65.domaincontrol.com TXT default._bimi.ipinstitutes.com  +noall +answer
# expect: "v=BIMI1; l=https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg;"

# 2. Has it propagated to a normal resolver? (wait out the 1 hour TTL if not)
dig +short TXT default._bimi.iperformancei.com
dig +short TXT default._bimi.ipinstitutes.com

# 3. Does the URL in the record actually serve the logo?
curl -sI "$(dig +short TXT default._bimi.iperformancei.com \
  | sed -E 's/.*l=([^;]*);.*/\1/' | tr -d '"')"
# expect: HTTP/2 200 and content-type: image/svg+xml

# 4. Is it the same file that is in this repository?
curl -s https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg | shasum -a 256
shasum -a 256 ipi-bimi-logo.svg
# expect: identical hashes
```

Then check the whole chain with an external tool that reads DNS, the SVG and the
certificate state together, rather than trusting the script in this repository:

- **BIMI Inspector** — <https://bimigroup.org/bimi-generator/>. The BIMI Group's own tool.
  Note it validates the **record** and the DMARC policy, not the SVG.
- **BIMI SVG Assistant** — <https://bimigroup.org/bimi-svg-assistant-tool/>. The BIMI
  Group's tool for validating and normalising the **SVG** itself.
- **URIports BIMI Validator** — <https://www.uriports.com/tools/bimi-validator>. Checks the
  DNS record, the SVG against the specification, and VMC configuration in one pass.

All three URLs returned HTTP 200 on 2026-08-06.

**Finally, look at an actual inbox.** No tool proves display. Send a message from
`iperformancei.com` (or `ipinstitutes.com`) to accounts you control on more than one
provider, and look at the message list. Expect **Gmail to keep showing nothing** until a
VMC exists; that is the certificate gap, not a DNS mistake. Providers also cache logos
hard, so give it days rather than minutes before treating a non-appearance as a failure.
There is no automated end-to-end test of this anywhere, and building one would mean sending
real mail and looking at it.

---

## Nothing here blocks a bad deploy

This is the most commonly misunderstood thing about this repository, so it gets its own
section.

`scripts/validate_bimi_svg.py` and the CI workflow are **advisory only**. They tell you
something is wrong. They cannot prevent it from happening. Three separate facts combine to
make that true, and all three were verified today:

1. **There is no branch protection on `main`.**
   `gh api repos/nona-ipi/IPI-bimi/branches/main/protection` → HTTP 404, `"Branch not
   protected"`.
2. **There are no repository rulesets.** `gh api repos/nona-ipi/IPI-bimi/rulesets` → `[]`.
3. **CI is not a required status check**, because there is nothing configured to require
   it. A pull request with a red `CI` run can be merged with the normal green merge button.

And even if CI were required, it would not gate publication. A push to `main` triggers
GitHub's own `pages-build-deployment` workflow, which is generated by GitHub and is
entirely independent of the `CI` workflow in this repository. It does not wait for `CI` and
does not read its result. Evidence: `gh run list` shows `pages-build-deployment` runs with
event `dynamic` on `main`, including a successful build on 2026-08-05 at a time when `main`
contained no CI workflow file at all.

**The practical consequence.** If someone commits a broken SVG to `main`, GitHub Pages
publishes it immediately. The `CI` workflow (once PR #1 is merged, so that it exists on
`main`) will go red a few seconds later, in a tab nobody is looking at, after the broken
file is already live and already being cached by mail providers.

**What would fix it.** In repository Settings → Branches (or Rules), protect `main` and
require the status check named `validate` (the job name in `.github/workflows/ci.yml`) to
pass before merging, and disallow direct pushes to `main`. This has not been done. It is
listed under [Not started](#not-started--plan-only) alongside the VMC, the license and
monitoring. Note that even with that in place, `pages-build-deployment` still deploys
whatever lands on `main`; branch protection prevents the bad commit from landing, it does
not gate the deploy step itself.

---

## This README is the public website

**Everything you write in this file becomes a public, search-indexable web page.** Nobody
had documented this, and it is easy to walk into.

GitHub Pages for this repository uses the **legacy Jekyll build**
(`gh api repos/nona-ipi/IPI-bimi/pages` → `"build_type":"legacy"`). There is no
`index.html` and no `.nojekyll` file, so Jekyll renders `README.md` into the site root.
Verified:

```
$ curl -s https://nona-ipi.github.io/IPI-bimi/ | head -12
<!DOCTYPE html>
…
<title>IPI BIMI logo | IPI-bimi</title>
<meta name="generator" content="Jekyll v3.10.0" />
…
```

The page currently served is the 7-line README from `main`, wrapped in Jekyll's default
theme with an SEO tag block and a canonical URL. If PR #1 is merged, **this entire document
replaces it**, and that means the following become a public web page at
`https://nona-ipi.github.io/IPI-bimi/`:

- IPI's live BIMI and DMARC DNS record values
- the statement that IPI's BIMI is currently broken
- the name of the previous owning GitHub account
- the registrar and nameserver details for both domains

None of that is secret. All of it is already readable by anyone who runs `dig` or `whois`
against the two domains, which is why it is safe to write down here. But putting it on an
indexed page is a **deliberate choice**, not an accident, and whoever merges PR #1 should
make it knowingly. There are three options:

1. **Merge as-is.** Accept that the handover doc is public. Defensible: the repository must
   be public anyway for mail providers to fetch the logo anonymously, and nothing here is
   confidential.
2. **Add an `index.html`** with a one-line description. Jekyll serves it in preference to
   the rendered README, so the README stops being the front page while staying in the repo.
3. **Add an empty `.nojekyll`** file. Pages then stops running Jekyll and serves raw files;
   the site root would 404 and only `/ipi-bimi-logo.svg` would be reachable. That is
   arguably the cleanest outcome for a repository whose only product is one file.

**Whichever of 2 or 3 you pick, you must also edit the CI allowlist.** The
"Check nothing unpublishable was added" step in `.github/workflows/ci.yml` rejects both
`index.html` and `.nojekyll` today. Confirmed by running the allowlist pattern against
those filenames: both are printed as unexpected, which means CI fails.

---

## Who has access, and who does not

The honest answer is: almost nothing about people is recorded, and this section exists to
say that clearly rather than leave you guessing.

| Question | What is verifiable | Where checked |
| --- | --- | --- |
| Who owns the repository? | The GitHub organisation `nona-ipi`, created 2026-08-05. It has **no display name, no description, no email and no website set**, and **one member**: the account `nonadevai` ("Nona Admin Account"). | `gh api orgs/nona-ipi`, `gh api orgs/nona-ipi/members` |
| Who opened PR #1? | `nonadevai`. No reviewer was requested and no review has been submitted. | `gh pr list --repo nona-ipi/IPI-bimi --state all --json author,reviewRequests,reviewDecision` |
| Who reviews changes to the logo? | **Nobody.** There is no CODEOWNERS file and no branch protection requiring a review. | `gh api repos/nona-ipi/IPI-bimi/contents/.github/CODEOWNERS` → 404 |
| Who committed the logo originally? | Git author `quin-admin`, 2026-06-09. That GitHub account no longer exists under that name. | `git log`, `gh api users/quin-admin` → 404 |
| Who holds the GoDaddy account for the two domains? | **Unknown.** WHOIS registrant is masked behind Domains By Proxy. Nothing in the repository records it. | `whois iperformancei.com` |
| Who receives the DMARC aggregate reports? | They are sent to a mailbox at `onsecureserver.net`, a GoDaddy-operated domain. Whether anyone at IPI or `nona-ipi` reads them is **unknown**. | the `rua=` value in both DMARC records |
| Who at IPI is the business contact? | **Unknown.** No contact, ticket, escalation path or client-side name appears anywhere in the repository. | full-repo grep |

**If you are picking this up cold and need the DNS changed**, the only lead this repository
gives you is: it is a GoDaddy account, and the one GitHub identity with write access here is
`nonadevai`. Start there.

---

## How it works end to end

There is no application runtime here. The "runtime" is what a mail provider does when an
IPI email lands in somebody's inbox. In order:

1. An email is sent from `iperformancei.com` or `ipinstitutes.com`.
2. The receiving provider authenticates it (SPF/DKIM) and checks DMARC. Both domains
   publish `p=quarantine`, which meets BIMI's requirement that DMARC be at enforcement.
3. The provider looks up the TXT record at `default._bimi.<domain>`.
4. It reads the `l=` value out of that record: the web address of the logo.
5. It fetches that address over HTTPS.
6. If the response is a valid SVG Tiny PS image, and (for providers that require it) a
   valid VMC is referenced by `a=`, the provider caches it and draws it next to the
   message. If any step fails, the provider shows nothing and reports nothing.

Step 5 is the only step this repository owns. The chain today:

```
IPI sends mail
      │
      ▼
Mail provider (Gmail / Yahoo / Apple Mail …)
      │
      ├─► DMARC check:  _dmarc.iperformancei.com  →  p=quarantine        ✅ passes
      │
      ├─► BIMI lookup:  default._bimi.iperformancei.com
      │                 "v=BIMI1; l=https://quin-admin.github.io/…"      ❌ dead address
      │                 (no a= value, so no VMC)                         ❌ Gmail also needs this
      │
      ▼
   HTTPS GET
      │
      ├─► https://quin-admin.github.io/ipi-bimi/ipi-bimi-logo.svg   →  404   ← what DNS says
      │
      └─► https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg     →  200   ← what actually works
                    │                                                   image/svg+xml
                    ▼
          GitHub Pages, serving the `main` branch of this repo at `/`
                    │
                    ▼
             ipi-bimi-logo.svg   (the file in this repository)
```

### The developer-side path, when the logo changes

```
edit ipi-bimi-logo.svg on a branch
      │
      ▼
open a pull request
      │
      ▼
.github/workflows/ci.yml  ── job `validate` on ubuntu-latest, Python 3.12
      │                        (exists on the PR branch only; not yet on main)
      │
      ├─ step 1: python3 scripts/validate_bimi_svg.py ipi-bimi-logo.svg
      │            → check() in scripts/validate_bimi_svg.py
      │            → parses the XML, asserts the SVG Tiny PS rules, exits 1 on any problem
      │
      └─ step 2: inline shell — `git ls-files | grep -vE '<allowlist>'`
                   → fails the build if any file outside the allowlist is tracked
      │
      │   ⚠ NOT a required check. A red run does not block the merge button.
      ▼
merge to main   (or push straight to main; nothing prevents that either)
      │
      ▼
GitHub Actions workflow `pages-build-deployment`
      │   GitHub's own, generated, not in this repo, event `dynamic`.
      │   Runs on any push to main. Does NOT wait for or read the CI result.
      ▼
new bytes at https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg     (~1 minute)
      │
      ▼
mail providers pick it up  ← slowly; they cache aggressively, expect days not minutes
```

The two functions worth knowing by name, both in `scripts/validate_bimi_svg.py`:

- `check(path) -> list[str]` — does all the work. Returns a list of human-readable
  problems; an empty list means the file passed every check the script knows about.
- `main() -> int` — argument handling and exit codes. `0` = passed, `1` = problems found
  (and it prints each one), `2` = wrong number of arguments (and it prints the module
  docstring as usage).

---

## Getting it running locally

There is nothing to "run" in the usual sense: no server, no install, no dependencies. What
you can do locally is check the logo file and check the live state of the world.

### Prerequisites

| Tool | Version | Why, and where that version comes from |
| --- | --- | --- |
| Python 3 | **3.9 or newer**; CI uses **3.12** | `.github/workflows/ci.yml` pins `python-version: "3.12"`. The script uses only the standard library (`re`, `sys`, `xml.etree.ElementTree`) but relies on built-in generic type hints (`list[str]`), which need Python 3.9+. Verified working on Python 3.9.6. |
| `git` | any | to clone |
| `dig` | any | optional, for checking DNS. Ships with macOS and most Linux. |
| `curl` | any | optional, for checking the live URL. |
| `whois` | any | optional, for identifying the registrar. |
| `gh` (GitHub CLI) | any, authenticated | optional, for checking Pages status, branch protection, PRs and CI runs. Verified on 2.96.0. |

No `package.json`, no `requirements.txt`, no `pyproject.toml`, no Dockerfile, no lockfile.
There is genuinely nothing to install.

### Verified commands

Each of these was executed while writing this README, and the stated result is the result
that came back.

```bash
# Validate the logo. This is the exact command CI runs.
python3 scripts/validate_bimi_svg.py ipi-bimi-logo.svg
# → "ipi-bimi-logo.svg: valid SVG Tiny PS BIMI logo."   exit 0
```

```bash
# Print usage. Any argument count other than exactly one prints the docstring.
python3 scripts/validate_bimi_svg.py
# → prints the module docstring                          exit 2
```

```bash
# Validate some other file (the script takes any path).
python3 scripts/validate_bimi_svg.py /path/to/other.svg
# → on a bad file, prints one bullet per problem         exit 1
#   verified example: "- viewBox is 100.0x50.0, must be square"
```

```bash
# Is the logo actually being served?
curl -sI https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg | head -3
# → HTTP/2 200 / server: GitHub.com / content-type: image/svg+xml
```

```bash
# Is what is served identical to what is in the repo?
curl -s https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg | shasum -a 256
shasum -a 256 ipi-bimi-logo.svg
# → both f8919c5f8c9a081f566ce3163ef00cbdba627af9918a0574538bffca0281a3ae
```

```bash
# What does the public web page look like? (this is the rendered README, not the SVG)
curl -s https://nona-ipi.github.io/IPI-bimi/ | head -20
# → Jekyll-generated HTML, <title>IPI BIMI logo | IPI-bimi</title>
```

```bash
# What do the DNS records say right now?
dig +short TXT default._bimi.iperformancei.com
dig +short TXT default._bimi.ipinstitutes.com
dig +short TXT _dmarc.iperformancei.com
dig +short TXT _dmarc.ipinstitutes.com
```

```bash
# Who hosts the DNS, and what is the record TTL at the source?
dig +short NS  iperformancei.com          # → ns69/ns70.domaincontrol.com (GoDaddy)
dig +short SOA iperformancei.com          # → dns.jomax.net (GoDaddy)
whois iperformancei.com | grep -i registrar
dig @ns69.domaincontrol.com TXT default._bimi.iperformancei.com +noall +answer   # TTL 3600
```

```bash
# Is GitHub Pages on, and which branch does it publish?
gh api repos/nona-ipi/IPI-bimi/pages
# → {"status":"built","build_type":"legacy","source":{"branch":"main","path":"/"},
#    "https_enforced":true, …}
```

```bash
# Is main protected? (spoiler: no)
gh api repos/nona-ipi/IPI-bimi/branches/main/protection   # → HTTP 404 "Branch not protected"
gh api repos/nona-ipi/IPI-bimi/rulesets                   # → []
```

```bash
# What is CI doing, and is anything open?
gh run list --repo nona-ipi/IPI-bimi --limit 10
gh pr  list --repo nona-ipi/IPI-bimi --state all
```

To preview the logo, open `ipi-bimi-logo.svg` in a browser or any SVG viewer. The validator
deliberately cannot tell you whether the picture *looks* right.

### Reproducing the CI "unexpected files" check locally

CI's second step is inline shell, not a script, so there is no command to call. This is the
same check, copied out of `.github/workflows/ci.yml`:

```bash
git ls-files \
  | grep -vE '^(README\.md|ipi-bimi-logo\.svg|\.github/.+|scripts/validate_bimi_svg\.py|LICENSE|\.gitignore)$' \
  || true
# → prints nothing today. Any output means CI would fail.
```

---

## Repository map

Four tracked files. That is the whole repository: `git ls-files | wc -l` returns 4.

```
IPI-bimi/
├── README.md                        ← this file. ALSO the public web page. See the warning above.
├── ipi-bimi-logo.svg                ← THE PRODUCT. live, served publicly, fetched by mail providers
├── scripts/
│   └── validate_bimi_svg.py         ← advisory checker, run by CI. Blocks nothing.
└── .github/
    └── workflows/
        └── ci.yml                   ← runs the checker on every PR. Not a required check.
```

| Path | Status | What it is |
| --- | --- | --- |
| `ipi-bimi-logo.svg` | **live** | The actual BIMI logo, and the only artefact any external system consumes. 11,580 bytes, mode `100644`. SVG Tiny 1.2 Portable/Secure (`version="1.2"`, `baseProfile="tiny-ps"`), square `viewBox="0 0 591 591"`, `<title>Inspired Performance Institute</title>` (30 characters, against a 64-character guideline). Element census from a parse: 1 `<svg>`, 1 `<title>`, 1 `<rect>`, 1 `<g>`, 102 `<path>`. Structure: a full-bleed white `<rect>` background (BIMI wants a solid background, not transparency), then one `<g transform="translate(0 136.5)">` holding all 102 paths. The artwork is wider than tall, so it is nudged down to sit centred in a square canvas, which BIMI requires. 97 distinct hex colours, mostly blues plus some gold. No `<script>`, no animation, no external references, no `<desc>`, no `<metadata>`, no generator comment, no nested groups. See [Changing the logo](#changing-the-logo) for the provenance problem this creates. |
| `scripts/validate_bimi_svg.py` | **live on this branch only**, mode `100755` (executable) | 99 lines, standard library only. Checks the mechanical SVG Tiny PS rules and exits non-zero with a list of problems. Runnable by hand; also the first CI step. Its own docstring is honest about its limits. Function names and exit codes are in [How it works](#how-it-works-end-to-end); its verified blind spots are in [Known problems](#known-problems-traps-and-gotchas). **Does not exist on `main`.** |
| `.github/workflows/ci.yml` | **live on this branch only** | 38 lines. One job, `validate`, on `ubuntu-latest` with Python 3.12. Triggers: pushes to `main`, and all pull requests. Two steps: run the validator, then assert no unexpected files are tracked. `permissions: contents: read`, so it cannot write anything. It is **not** a required status check. **Does not exist on `main`.** |
| `README.md` | **live**, and also the published website | Documentation. On `main` this is still the original 7-line version, which is what the public page renders today. The long version you are reading is on the PR branch and, as of this writing, is an uncommitted working-tree change on top of commit `02af0ea`. |

**What is deliberately absent.** No `src/`, no `dist/`, no `node_modules/`, no `.gitignore`,
no `LICENSE`, no tests directory, no `_config.yml`, no `index.html`, no `.nojekyll`, no
`CODEOWNERS`, no issue or PR templates. No generated, vendored, cached or build-output files
are committed. Nothing here is dead.

**Repository settings that are not files.** These matter as much as the files and live only
in GitHub's UI/API: Pages source (`main` at `/`, legacy Jekyll build, HTTPS enforced),
repository visibility (public), the About description and topics
(`bimi`, `brand-assets`, `dmarc`, `email`, `email-deliverability`, `svg`), the homepage URL
(the Pages address), and branch protection (**none**). Repository created 2026-06-09; the
`nona-ipi` org created 2026-08-05.

---

## Configuration

**There are no environment variables and no config files in this repository.** This was
checked, not assumed: a grep across every tracked file for `os.environ`, `process.env`,
`getenv`, `import.meta.env`, `Deno.env` and `${{ secrets` returns zero hits. The CI workflow
uses no secrets and requests only `contents: read`.

The things that behave *like* configuration all live outside the repository:

| Knob | Where it lives | What it controls | Required? |
| --- | --- | --- | --- |
| `default._bimi.iperformancei.com` TXT record | GoDaddy DNS for `iperformancei.com` | The `l=` value is the URL providers fetch. An `a=` value would point at a VMC. | Required for BIMI to work at all. **Currently wrong — see [Status](#status-right-now).** |
| `default._bimi.ipinstitutes.com` TXT record | GoDaddy DNS for `ipinstitutes.com` | Same, for the second domain. | Same. **Currently wrong.** |
| `_dmarc.<domain>` TXT record | GoDaddy DNS for both domains | BIMI is only honoured when DMARC is at enforcement. Both read `p=quarantine; adkim=r; aspf=r`. | Required. Currently satisfied. |
| GitHub Pages source | GitHub repo settings → Pages | Which branch and folder gets published, and which build engine. Currently `main` at `/`, legacy Jekyll build, HTTPS enforced. | Required. Currently correct. |
| Repository visibility | GitHub repo settings | Must stay **public** so mail providers can fetch anonymously. | Required. Currently public. |
| Branch protection on `main` | GitHub repo settings → Branches / Rules | Whether a failing check can block a merge. | **Not configured.** Verified absent. See [Nothing here blocks a bad deploy](#nothing-here-blocks-a-bad-deploy). |
| Filename and path of the SVG | this repo | Baked into the DNS `l=` value. Renaming or moving the file breaks BIMI until DNS is updated to match. | Effectively frozen. |
| CI allowlist regex | `.github/workflows/ci.yml`, step "Check nothing unpublishable was added" | Which file paths are allowed to be tracked. Anything else fails the build. | Deliberate. Edit it if you add a legitimate file. |
| Repository About text and topics | GitHub repo settings | Public description and discovery tags. A second place that can go stale. | Cosmetic. |

The only hardcoded values inside the repository are the filename `ipi-bimi-logo.svg` (in
`ci.yml` and in the script's docstring) and the allowlist of permitted file paths in
`ci.yml`. Both are deliberate.

---

## Data and external services

No database. No API keys. No third-party SDKs. No package registry dependencies. A grep
across every tracked file for API-key, token, password and private-key patterns returns
zero hits; the only matches are this README's own prose describing that grep.

| Service | Role | What touches it |
| --- | --- | --- |
| **GitHub Pages** | The web host. Publishes the `main` branch root at `https://nona-ipi.github.io/IPI-bimi/`, HTTPS enforced, **legacy Jekyll build**, which means `README.md` is rendered as the site's front page. | Nothing in this repo configures it; it is a repository setting. GitHub's own `pages-build-deployment` workflow runs on every push to `main`. Only two builds exist, both of commit `9d6dd19`: 2026-06-09 (initial) and 2026-08-05 (rebuild triggered by the org transfer). |
| **GitHub Actions** | Runs the validator on every PR, and on pushes to `main` once the workflow exists there. | `.github/workflows/ci.yml`. Uses `actions/checkout@v4` and `actions/setup-python@v5`. |
| **GoDaddy** (registrar and DNS host) | Holds the BIMI and DMARC records that make any of this visible, for both domains. Verified via WHOIS (`Registrar: GoDaddy.com, LLC`) and NS/SOA lookups (`*.domaincontrol.com`, `dns.jomax.net`). Registrant is masked behind Domains By Proxy. | Nothing in this repo. Entirely manual. |
| **Google Workspace** | Both domains deliver mail through Google: `dig +short MX <domain>` returns `aspmx.l.google.com` and the `alt1–alt4` hosts on both. Both also publish a `google-site-verification` TXT record. | Nothing in this repo. Noted because it means Gmail is a first-class audience, and Gmail is the provider that requires a VMC. |
| **SPF, via GoDaddy's SPF-merge service** | Both domains publish `v=spf1 include:dc-…._spfm.<domain> ~all`. The `~all` is a softfail, not a hard fail. SPF or DKIM must align for DMARC to pass, and DMARC passing is a prerequisite for BIMI ever displaying. | Nothing in this repo. |
| **DMARC aggregate reporting** | Both DMARC records send `rua` reports to a mailbox at `onsecureserver.net`, GoDaddy's mail domain. That is consistent with DNS being GoDaddy-managed. **Whether anyone receives, reads or acts on those reports is unknown**, and nothing in this repository or in the DNS reveals it. If DMARC alignment ever breaks, BIMI stops working, and these reports are the only early warning that exists. | Nothing in this repo. |
| **Mail providers (Gmail, Yahoo, Apple Mail, and others)** | The consumers. They fetch the SVG anonymously over HTTPS and cache it. | They read `ipi-bimi-logo.svg`. Nothing here talks to them. |

A **VMC** (Verified Mark Certificate) would be an additional external dependency, purchased
from a certificate authority, and referenced by an `a=` value in the same two TXT records.
IPI does not have one; neither record contains an `a=` tag.

### Reading the DMARC record in full

Both domains publish exactly this, and it is worth understanding tag by tag because DMARC
is a prerequisite for BIMI:

```
v=DMARC1; p=quarantine; adkim=r; aspf=r; rua=mailto:dmarc_rua@onsecureserver.net;
```

| Tag | Value | What it means here |
| --- | --- | --- |
| `v` | `DMARC1` | Version marker. |
| `p` | `quarantine` | Unauthenticated mail claiming to be from the domain should be treated as suspicious. BIMI requires `quarantine` or `reject`; `none` is not accepted. **Satisfied.** |
| `adkim` | `r` | Relaxed DKIM alignment: the DKIM signing domain may be a subdomain of the From domain rather than an exact match. Relaxed alignment is normal and does not disqualify BIMI. |
| `aspf` | `r` | Relaxed SPF alignment, same idea. |
| `sp` | *absent* | The subdomain policy. When absent it inherits `p`, so subdomains are also at `quarantine`. BIMI requires subdomains to be at enforcement too, so this is satisfied by inheritance rather than explicitly. If anyone ever adds `sp=none`, BIMI breaks. |
| `pct` | *absent* | Defaults to 100. BIMI does not permit `pct` below 100, so leaving it absent is correct. **Do not add a `pct` value.** |
| `rua` | a mailbox at `onsecureserver.net` | Where aggregate authentication reports are sent. GoDaddy-operated. Readership unknown. |

---

## Branches

Two branches exist on the remote. There are **no tags** and **no releases**.

| Branch | Head | State | What is on it |
| --- | --- | --- | --- |
| `main` (default) | `9d6dd19` "Add IPI BIMI logo (SVG Tiny PS)", 2026-06-09, author `quin-admin` | Live. This is what GitHub Pages publishes, both the SVG and the rendered README. | Exactly two files: `ipi-bimi-logo.svg`, and a 7-line `README.md` that says what the SVG is. No CI, no validator. Confirmed with `git ls-tree -r main --name-only`. |
| `chore/github-repository-standardization` | `02af0ea` "docs: standardize GitHub repository presentation", 2026-08-05 | **Open PR #1**, mergeable, CI green on the committed tree, no reviewer requested, not merged. This is the branch you are most likely checked out on. | Adds `.github/workflows/ci.yml` and `scripts/validate_bimi_svg.py`, and expands `README.md`. Does **not** touch the SVG. |

**Do not trust a diffstat written into a document.** This README is itself a large,
uncommitted change on top of `02af0ea`, so any figure quoted here would be wrong by the time
you read it. Get the real number yourself:

```bash
git diff --stat main chore/github-repository-standardization   # what will actually merge
git status --short                                             # is this README even committed?
```

The same caveat applies to CI runs. Run `31069721786` (workflow `CI`, conclusion `success`)
validated commit `02af0ea`, **not** the version of this README. It would still pass, because
`README.md` is on the CI allowlist and the SVG is untouched, but a green run cited in prose
is not evidence about text written after that run. Check `gh run list` for the current state.

**Takeaway for whoever picks this up.** Merging PR #1 does not change the bytes mail
providers fetch. It does change the public web page, because Jekyll renders `README.md` into
the site root: see [This README is the public website](#this-readme-is-the-public-website).
Decide that deliberately. Fixing DNS is the higher priority either way.

---

## Changing the logo

### Where does a new logo come from? Nobody wrote it down

This is a genuine gap, and the honest answer is: **the SVG in this repository is the only
copy under version control, and there is no record of where it came from.**

What the file itself reveals, from a parse and a grep: no `<metadata>` element, no `<desc>`,
no generator comment, no XML processing instruction beyond the declaration, no editor
signature of any kind. 102 `<path>` elements and 97 distinct hex colours in an 11.5 KB file
is the signature of a machine conversion, most likely a raster-to-vector trace followed by
an optimiser, but the tool is not identified anywhere and this is inference, not fact. Git
history offers nothing either: the file arrived complete in the single commit `9d6dd19`
("Add IPI BIMI logo (SVG Tiny PS)", 2026-06-09) with no accompanying notes.

There is **no master AI, EPS or PDF in this repository, no brand kit, and no link to one.**
If IPI's logo ever changes, step one is finding the real master artwork from IPI, and that
means asking a human. Nothing in this repository can spare you that.

**Practical guidance until someone documents the real source:** treat
`ipi-bimi-logo.svg` as the master for BIMI purposes. It is the file that is live, it is
byte-verified against what is served, and it passes the profile checks. Do not regenerate it
from a screenshot. If you obtain proper master artwork, record where it came from in this
section so the next person is not stuck here.

### The rules a replacement must obey

The SVG must stay inside the **SVG Tiny 1.2 Portable/Secure** profile or mail providers
reject it and show nothing. From the BIMI Group's own guidance at
<https://bimigroup.org/creating-bimi-svg-logo-files/>:

| Rule | Value | Enforced by the local validator? |
| --- | --- | --- |
| `version` attribute | `"1.2"` | yes |
| `baseProfile` attribute | `"tiny-ps"` | yes |
| `<title>` element naming the company | present, non-empty; keep it under 64 characters | presence and non-emptiness, yes; length, no |
| Square aspect ratio | square `viewBox` | yes |
| No `x=` or `y=` on the root `<svg>` | absent | yes |
| No scripts, animation or interactivity | no `<script>`, `<animate>`, `<foreignObject>` | yes, by substring scan |
| No external links or references | `href` only as an internal `#fragment` | **partly** — only double-quoted attributes are checked |
| **File size at most 32 KB** | current file is 11,580 bytes | **no** — there is no size check at all |
| Solid background, not transparent | current file has a full-bleed white `<rect>` | no |
| `<desc>` for accessibility | recommended, not required; currently absent | no |

Also avoid `<style>` and `<a>` elements, and embedded raster images, even though the current
validator does not catch them.

### Process

1. Branch. Replace `ipi-bimi-logo.svg`, keeping the same filename and path. Renaming it
   breaks the live BIMI records, which hardcode the path.
2. Run `python3 scripts/validate_bimi_svg.py ipi-bimi-logo.svg` locally.
3. Check the size: `wc -c ipi-bimi-logo.svg`. Must be under 32,768 bytes. Nothing automated
   checks this.
4. Run it through an independent checker as well, because the local script has known blind
   spots: the **BIMI SVG Assistant** at <https://bimigroup.org/bimi-svg-assistant-tool/>,
   and/or the **URIports BIMI Validator** at
   <https://www.uriports.com/tools/bimi-validator>. Both returned HTTP 200 on 2026-08-06.
   Troubleshooting notes for common conversion problems are at
   <https://bimigroup.org/solving-svg-issues/>.
5. **Look at it.** Open it in a browser. Check it reads at small sizes: providers render
   BIMI logos tiny and often inside a circular crop, so keep the mark centred with margin.
   No tool can do this step for you.
6. Open a PR. CI runs the same validator. Remember that a red run does **not** block the
   merge button; you have to read it.
7. Merge. GitHub Pages redeploys automatically within a minute or two, regardless of CI.
8. Confirm the served bytes actually changed before assuming inboxes will follow:
   `curl -s https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg | shasum -a 256` and
   compare against `shasum -a 256 ipi-bimi-logo.svg`.
9. Expect inboxes to lag by days. See [Rolling back a bad logo](#rolling-back-a-bad-logo)
   for why that cuts both ways.

---

## Rolling back a bad logo

If a broken or wrong logo reaches `main`, it is already live. Nothing gates the deploy. Here
is what to do, and what it will and will not achieve.

```bash
# 1. Put the good bytes back. Revert the commit that introduced the bad file.
git checkout main && git pull
git revert <bad-commit-sha>        # or: git checkout <good-sha> -- ipi-bimi-logo.svg
python3 scripts/validate_bimi_svg.py ipi-bimi-logo.svg     # confirm before pushing
git push origin main

# 2. Wait for GitHub's own pages-build-deployment workflow. Roughly one minute.
gh run list --repo nona-ipi/IPI-bimi --workflow pages-build-deployment --limit 3

# 3. Prove the served file is the good one again. This is the only real confirmation.
curl -s https://nona-ipi.github.io/IPI-bimi/ipi-bimi-logo.svg | shasum -a 256
shasum -a 256 ipi-bimi-logo.svg
# → must match. The known-good hash as of 2026-08-06 is
#   f8919c5f8c9a081f566ce3163ef00cbdba627af9918a0574538bffca0281a3ae
```

**The part people get wrong.** Reverting fixes the file within about a minute. It does
**not** fix inboxes within a minute. Mail providers cache BIMI logos aggressively, and the
same caching that makes a good change take days to appear makes a bad logo **persist in
inboxes for days after you have reverted it.** There is no cache-purge mechanism and no way
to ask providers to refetch. Once a bad logo is published, you own the consequences for as
long as their cache lasts.

Two implications worth internalising:

- Verify the SVG **before** merging, not after. The revert is cheap; the exposure window is
  not.
- Do not judge the rollback by looking at an inbox. Judge it by the SHA-256 of the served
  file. If that matches, the rollback worked and the rest is waiting.

If the bad state is instead a *DNS* mistake (a typo in the `l=` value), the same logic
applies with a 1-hour TTL on top: fix the record in GoDaddy, confirm at the authoritative
nameserver with `dig @ns69.domaincontrol.com …`, then wait.

---

## Known problems, traps, and gotchas

Ordered roughly by how much time each one can cost you.

1. **The DNS records are wrong, and that is the entire reason BIMI is not working.** No
   amount of work in this repository will fix it. Both records must be edited in GoDaddy.
   See [The one blocking action](#the-one-blocking-action-fix-two-dns-records).

2. **Nothing blocks a bad deploy.** No branch protection, no rulesets, no required status
   check, and GitHub's Pages deployment does not read the CI result. The validator is a
   report, not a gate. This has its own section:
   [Nothing here blocks a bad deploy](#nothing-here-blocks-a-bad-deploy).

3. **This README is the public website.** Jekyll renders it into the site root. Merging a
   documentation change publishes it. See
   [This README is the public website](#this-readme-is-the-public-website).

4. **GitHub Pages does not follow a repository rename or transfer.** This is what broke
   things. Moving a repo forwards `github.com/owner/repo`, but `owner.github.io/repo` at the
   old owner simply stops existing, and there is no way to restore it once the old account
   is gone. If this repo is ever moved, renamed, or the org is renamed, the DNS records break
   again the same way, silently.

5. **The URL is case-sensitive.** The repository is `IPI-bimi` with two capitals, while the
   old one was `ipi-bimi` all lowercase. `https://nona-ipi.github.io/ipi-bimi/…` returns 404.
   Copy the URL, do not retype it.

6. **Failure is invisible.** Mail providers never report why they rejected a logo. A
   malformed SVG, a 404, a wrong content type and "BIMI was never set up" all look identical
   from the outside: no logo. There is no alerting on any of it. If you change anything here,
   verify by hand.

7. **Providers cache hard, in both directions.** After a merge, new bytes appear at the Pages
   URL within a minute or two, but inboxes can keep showing the old logo for days. The same
   caching means a **bad** logo stays in inboxes for days after you revert it. See
   [Rolling back a bad logo](#rolling-back-a-bad-logo).

8. **The validator has real blind spots.** Each of these was confirmed by feeding the script
   a deliberately broken file:
   - An external reference written with **single quotes** — `href='https://evil.example/x'`
     — **passes**. The regex only matches double-quoted attribute values. The same file with
     double quotes is correctly rejected.
   - `<style>` and `<a>` elements **pass**. The banned-element list is `<script`, `<animate`,
     `<foreignobject`, `<image`, `<use` and nothing else.
   - **There is no file-size check of any kind.** A 630 KB SVG built for this test passed
     cleanly. The BIMI Group's stated ceiling is **32 KB (32,768 bytes)**; the real file is
     11,580 bytes. Check the size by hand with `wc -c`.
   - The banned-element check is a plain substring scan over the raw text, so it does not
     understand XML comments. A commented-out `<script>` is rejected as if it were real
     (verified). That direction is harmless; it just produces a confusing failure message.
   - It does not check the `<title>` length against the 64-character guideline, does not
     check that the background is solid rather than transparent, and does not check for a
     `<desc>`.

   None of these is dangerous today, because the current file is clean and hand-checked.
   Treat a green validator as "no obvious mechanical mistake", not as "certified valid". For
   certainty, use the named external tools in [Changing the logo](#changing-the-logo).

9. **The validator only checks the file. It cannot check the world.** It says nothing about
   whether DNS points here, whether the URL serves 200, whether a VMC exists, or whether the
   logo looks right. Its own docstring says as much.

10. **CI's allowlist is exact, and it will fail on files you might reasonably add.** Adding
    `scripts/anything_else.py`, a `CONTRIBUTING.md`, a `docs/` folder, an `index.html`, a
    `.nojekyll` or a preview PNG makes the "Check nothing unpublishable was added" step fail.
    That is intentional: it guards against someone dropping a client asset or a credentials
    file into a public repository. But it will look like a mystery build failure the first
    time. The allowlist is the `grep -vE` pattern in `.github/workflows/ci.yml`. Edit it
    deliberately if you are adding something legitimate.

11. **Pages uses the legacy Jekyll build type.** `gh api …/pages` reports
    `"build_type":"legacy"`. Jekyll skips files and folders whose names begin with an
    underscore and processes Markdown. Nothing in this repo trips that today, but if you add
    assets, avoid leading underscores, or add an empty `.nojekyll` file at the root and
    update the CI allowlist to permit it.

12. **Everything here is world-readable, forever.** The repository is public by necessity:
    mail providers fetch anonymously and cannot authenticate. There is no private area. Do
    not put client data, contracts, credentials, exports or notes in it. Confirmed clean
    today: a grep for API keys, tokens, passwords, private-key headers and common vendor key
    prefixes across every tracked file returns **zero hits**.

13. **Gmail will not show this logo even after DNS is fixed**, because there is no VMC, and
    both domains route mail through Google Workspace so Gmail is a significant audience. Do
    not spend a day debugging that. If Gmail is the goal, the next step is buying a
    certificate, not touching this code.

14. **Do not add `pct=` to the DMARC records, and do not add `sp=none`.** BIMI does not
    permit a `pct` below 100, and subdomains must also be at enforcement. Today both records
    omit `pct` (defaulting to 100) and omit `sp` (inheriting `p=quarantine`), which is
    correct. A well-meaning DMARC tweak is an easy way to silently break BIMI.

15. **The repository's own metadata is a second place that can go stale.** The About
    description, the topics (`bimi`, `brand-assets`, `dmarc`, `email`,
    `email-deliverability`, `svg`) and the homepage URL are all set in GitHub's UI, not in a
    file, so no diff will ever show them drifting out of date.

---

## What this repository cannot tell you

Everything below was searched for and genuinely is not recoverable from the repository, its
git history, its GitHub settings, or public DNS and WHOIS. It is listed explicitly so that
you stop looking, and so you know exactly what to ask a human.

| Unknown | What was checked | What to do about it |
| --- | --- | --- |
| **Who can edit DNS for the two domains.** | WHOIS registrant is masked behind Domains By Proxy; nothing in the repo names an account or a person. | Find who holds the **GoDaddy** account for `iperformancei.com` and `ipinstitutes.com`. That is the only credential needed for the one blocking fix. |
| **Who at IPI is the business contact, and who to escalate to.** | Full-repo grep: no names, emails, tickets, or contract references anywhere. No CODEOWNERS. No org email on `nona-ipi`. | Ask internally. Then write the answer into this section. |
| **What the relationship between `nona-ipi` and IPI is.** | The org has no display name, description, email or website set, was created 2026-08-05, and has one member (`nonadevai`). | Ask. Record it here. |
| **Where the master logo artwork lives.** | The SVG has no metadata, no generator comment, no `<desc>`. Git history has one commit with no notes. No brand kit, no AI/EPS/PDF anywhere. | Get proper master artwork from IPI before any redesign. See [Changing the logo](#changing-the-logo). |
| **What tool produced this SVG, and with what settings.** | Same as above. 102 paths and 97 colours strongly suggests a raster trace plus an optimiser, but that is inference. | Treat the committed SVG as the master until someone can say otherwise. |
| **Whether anyone reads the DMARC aggregate reports.** | They go to a GoDaddy-operated mailbox at `onsecureserver.net`. Nothing states who has access. | Worth resolving: DMARC alignment is a prerequisite for BIMI, and those reports are the only warning if it breaks. |
| **Whether IPI intends to buy a VMC.** | No `a=` tag on either record; no note anywhere. | A procurement decision. Ask before assuming either way. |
| **Which providers currently display self-asserted BIMI.** | The BIMI Group's implementation guide says support is "limited" and does not enumerate providers; policies change. | Do not encode a provider list in this document. Check the BIMI Group's current adoption material, and test against real inboxes. |
| **Why the repository was moved from `quin-admin` to `nona-ipi`.** | No issue, no PR description, no commit message explains it. The `quin-admin` account itself returns 404. | Probably not worth chasing. The consequence is documented; the motive is not needed. |

---

## Licensing and ownership

There is no `LICENSE` file, and GitHub reports no license for the repository
(`gh repo view … --json licenseInfo` returns `null`). Under default copyright that means all
rights reserved: no permission is granted to anyone for reuse.

The logo is Inspired Performance Institute's mark. Whether it is a *registered* trademark is
not stated anywhere in this repository, and that distinction matters commercially: a
registered mark can support a VMC, while an unregistered but in-use mark can only support a
Common Mark Certificate, which fewer providers accept.

"All rights reserved" is arguably the right default for a brand mark, but it is currently
implicit rather than stated. Whether to add an explicit notice is a decision for IPI, not one
to make on their behalf. Note that adding a `LICENSE` file would pass the CI allowlist, which
already permits that exact filename.

---

## Glossary

Every project-specific term used anywhere in this repository, one line each.

| Term | Meaning |
| --- | --- |
| **BIMI** | Brand Indicators for Message Identification. The standard that lets a company's logo appear next to its emails in supporting inboxes. Configured through a DNS TXT record. |
| **`default._bimi.<domain>`** | The DNS name where a BIMI record lives. `default` is the selector; senders can use others, but `default` is what these two domains use. |
| **`v=BIMI1`** | Version marker at the start of a BIMI record. |
| **`l=`** | The "location" field in a BIMI record: the HTTPS URL of the logo SVG. This is the field that is currently wrong on both domains. |
| **`a=`** | The "authority" field in a BIMI record: the HTTPS URL of a VMC or CMC certificate. Absent on both IPI records. |
| **VMC** | Verified Mark Certificate. A certificate from a certificate authority proving the sender owns the registered trademark in the logo. Google's published requirements call for one before Gmail displays a BIMI logo. |
| **CMC** | Common Mark Certificate. A lower bar than a VMC, for marks that are in use but not registered as trademarks, accepted by a smaller set of providers. |
| **Self-asserted BIMI** | A BIMI record with no `a=` certificate. What IPI has today. The BIMI Group states support for it across mailbox providers is limited. |
| **SVG Tiny 1.2 P/S** | "Portable/Secure": a deliberately restricted subset of SVG that BIMI requires. No scripts, no animation, no external fetches, square canvas, solid background, must carry a `<title>`, at most 32 KB. Signalled by `baseProfile="tiny-ps"`. |
| **`baseProfile`** | The SVG attribute declaring which profile the file conforms to. Must be `tiny-ps` for BIMI. |
| **`viewBox`** | The SVG attribute defining the drawing's coordinate box. BIMI requires it to be square; here it is `0 0 591 591`. |
| **`<title>`** | The SVG element naming the brand. Required by BIMI; here it is `Inspired Performance Institute`. |
| **`<desc>`** | An optional SVG description element, recommended by the BIMI Group for accessibility. Absent from this file. |
| **DMARC** | Domain-based Message Authentication, Reporting and Conformance. An email anti-spoofing policy. BIMI only works when DMARC is at enforcement. |
| **"At enforcement"** | DMARC shorthand for a policy of `quarantine` or `reject`, with `pct` at 100. `none` does not count. Both IPI domains are at enforcement. |
| **`p=quarantine`** | The DMARC policy on both IPI domains: unauthenticated mail claiming to be from the domain should be treated as suspicious. Strong enough for BIMI. |
| **`sp=`** | The DMARC subdomain policy. Absent on both records, so subdomains inherit `p=quarantine`. |
| **`pct=`** | The DMARC tag setting what percentage of mail the policy applies to. Absent on both records, so it defaults to 100, which is what BIMI requires. |
| **`adkim=r` / `aspf=r`** | Relaxed DKIM and SPF alignment: the authenticating domain may be a subdomain of the From domain rather than an exact match. Normal, and fine for BIMI. |
| **`rua=`** | The DMARC field naming the mailbox that receives aggregate authentication reports. Here, a GoDaddy-operated address. |
| **SPF** | Sender Policy Framework. A DNS record listing who may send mail for a domain. Both IPI domains use GoDaddy's SPF-merge service and end in `~all` (softfail). |
| **GitHub Pages** | GitHub's free static web hosting. Publishes a branch of a repository at `<owner>.github.io/<repo>/`. It is what serves the logo. |
| **`pages-build-deployment`** | GitHub's own generated workflow that builds and publishes the Pages site on every push to `main`. Not in this repository, and independent of the `CI` workflow here. |
| **Legacy Jekyll build** | The Pages build mode this repository uses. It runs Jekyll over the repository, which is why `README.md` becomes the site's front page. |
| **`validate`** | The name of the single job in `.github/workflows/ci.yml`. This is the string you would use if you ever make CI a required status check. |
| **Branch protection / rulesets** | GitHub features that can require checks to pass before a merge. Neither is configured on this repository. |
| **IPI / Inspired Performance Institute** | The client this repository belongs to. |
| **`iperformancei.com`, `ipinstitutes.com`** | IPI's two email-sending domains. Both carry BIMI records pointing at this repository, and both deliver mail through Google Workspace. |
| **`nona-ipi`** | The GitHub organisation that currently owns this repository. Created 2026-08-05. Its relationship to IPI is not documented anywhere. |
| **`nonadevai`** | The GitHub account ("Nona Admin Account") that is the sole member of the `nona-ipi` organisation and the author of PR #1. |
| **`quin-admin`** | The personal GitHub account that originally owned this repository. It returns 404 today, its Pages site is gone, and its old Pages address is what the DNS records still point at. |
| **Domains By Proxy** | GoDaddy's WHOIS privacy service. It is listed as the registrant for these domains, which is why WHOIS names no person. |
| **`domaincontrol.com` / `jomax.net` / `onsecureserver.net`** | GoDaddy-operated domains for nameservers, SOA contact and mail respectively. Their presence is how GoDaddy was identified as the DNS host. |
| **SVG Tiny PS validator** | Informal name for `scripts/validate_bimi_svg.py` in this repository. Not an official tool, and not a gate. |
