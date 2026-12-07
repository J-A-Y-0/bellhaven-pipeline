<h1 align="center">Bellhaven ownership sync</h1>

<p align="center"><b>CRM ownership kept in line with the real world, without breaking billing</b><br>
The website says who owns each facility. The pipeline proposes the fix. A person approves every write.</p>

<p align="center">
  <a href="https://github.com/J-A-Y-0/bellhaven-pipeline/actions/workflows/ci.yml"><img src="https://github.com/J-A-Y-0/bellhaven-pipeline/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/FastAPI-review%20app-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/audit-35%2F35%20locations%20correct-1167a8" alt="Audit: 35 of 35 locations correct">
</p>

![Demo: filtering to ownership changes, approving one, bulk-approving low-risk fixes, then re-running the pipeline](docs/img/demo.gif)

<p align="center"><sub>Offline demo on the pre-sync snapshots. High-risk changes are approved one by one; a re-run proposes nothing already on file.</sub></p>

## The business case

**The problem.** Bellhaven Senior Living has been buying facilities from other operators. Sales works from the CRM, so every facility must sit under its real parent. Billing works from the same CRM, and an account with open invoices must not move.

**What the sync found**, comparing 35 website locations with 121 CRM accounts:

| Proposal | Count | What gets written |
| --- | --- | --- |
| Fix | 13 | wrong parent, name, street or ZIP, corrected in place |
| Duplicate | 7 | extra account at the same address, retired and linked to the survivor |
| Create | 4 | on the website, missing from the CRM |
| Change of ownership | 2 | revenue **and** open AR: old account kept for billing, new account under Bellhaven |
| Divested or removed | 3 | sold to another owner or delisted: linked or flagged, never deleted |

**Result.** All 35 locations map to exactly one active account under Bellhaven. No account with revenue and open AR was re-parented. A second run proposes nothing, and an independent audit confirms the end state.

## Who does what

| Job | Who |
| --- | --- |
| Read the website directory and homepage | **Scraper** |
| Match by address, classify, check the billing SOP, attach evidence | **Matcher** |
| Approve or reject each change | **Reviewer**, in the review app |
| Re-check the live account and the SOP, then write | **Write-back** |
| Check the CRM against the website with separate logic | **Audit** |

## How it works

```mermaid
flowchart LR
    A["Website<br/>35 locations"] --> C["Match by address<br/>classify + evidence"]
    B["CRM<br/>121 accounts"] --> C
    C --> D["Proposals<br/>SOP checked"]
    D --> E["Review app<br/>approve / reject"]
    E --> F["Write-back<br/>SOP re-checked"]
    F --> G["Independent audit"]
```

- **Address is the identity.** Names change in acquisitions; addresses don't. A wrong ZIP becomes a fix, not a new account.
- **Billing first.** The SOP is checked when proposing and again against the live account before writing.
- **Safe to run daily.** Every decision is stored; a known proposal is never raised again. A suspicious scrape stops the run.
- **Risk-tiered review.** Name and address fixes can be approved in bulk. Ownership changes are approved one by one.

## Quick start

Runs offline on the committed snapshots. No token needed.

```sh
git clone https://github.com/J-A-Y-0/bellhaven-pipeline.git
cd bellhaven-pipeline
pip install -r requirements.txt
DEMO=1 uvicorn review_app.app:app --port 8000   # open http://localhost:8000
python -m pytest -q tests                        # 35 tests, incl. a full offline run + audit
```

Against the live CRM: put `CRM_TOKEN` in `.env`, run `python -m pipeline.run`, then start the review app without `DEMO=1`. `python verify_end_state.py` audits the result. The daily schedule is in `schedule/crontab`.

## Project structure

| | |
| --- | --- |
| `pipeline/` | scraper, matcher and billing SOP, proposal store, write-back, offline demo |
| `review_app/` | FastAPI and a one-page review UI |
| `verify_end_state.py` | independent audit of the CRM against the website |
| `fixtures/` | website, CRM and contact snapshots from before the sync |
| `tests/` | unit tests and the offline end-to-end run |

## Limitations

- **Website as the source of truth.** A facility that leaves the website with no successor can't be told apart from a closure, so it is flagged for review, not retired.
- **Not synced.** Phone numbers differ everywhere with no way to tell which is right. Contacts on retired duplicates are not moved.
- **Data.** Bellhaven and all CRM records are fictional, from a CRM sandbox.

---

By [Jay Yu](https://jayyu.me/) · [More work](https://jayyu.me/work/)
