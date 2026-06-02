# Validation B — Retrieval Quality Test

*Generated: 2026-06-02 10:05:06 UTC*

## Configuration

- **Embedding model:** `sentence-transformers/all-MiniLM-L6-v2` (dim=384)
- **Top-K retrieved per query:** 10
- **PRS corpus:** `backend/data/documents/prs_demo/clauses.json`
- **ITSAR corpus:** `backend/data/standards/itsar/itsar_ip_router/requirements.json`
- **Queries:** 20 total (15 with expected match, 5 gap-test)

## Methodology

Each selected ITSAR requirement is embedded as a free-text query (`title\n\nbody`) and retrieved against the 6 PRS demo clauses. The `expected_prs_clause_id` field in `selected_requirements.json` was assigned by a human reviewer based on topical match. Gap-test cases have `expected_prs_clause_id = null`: there is no good match in the PRS corpus, so the highest-scoring hit is reported for review but not counted in the success rates.

## Summary Metrics

| Metric | Hits | Rate |
|---|---|---|
| Top-1 success | 14 / 15 | 93.3% |
| Top-3 success | 15 / 15 | 100.0% |
| Top-5 success | 15 / 15 | 100.0% |
| Misses (expected not in top 10) | 0 / 15 | 0.0% |

## Per-query Results

| # | ITSAR clause | Domain | Expected PRS | Top-1 PRS | Top-1 score | Expected rank | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | 2.1.1 | Authentication | PRS-DEMO-clause-2-1 | PRS-DEMO-clause-2-1 | 0.4249 | 1 | PASS@1 |
| 2 | 2.1.4 | Authentication | PRS-DEMO-clause-2-1 | PRS-DEMO-clause-2-1 | 0.5722 | 1 | PASS@1 |
| 3 | 2.2.1 | Authentication | PRS-DEMO-clause-2-1 | PRS-DEMO-clause-2-1 | 0.5038 | 1 | PASS@1 |
| 4 | 2.2.5 | Authentication | PRS-DEMO-clause-2-1 | PRS-DEMO-clause-2-1 | 0.6391 | 1 | PASS@1 |
| 5 | 2.2.4 | Authentication | PRS-DEMO-clause-2-1 | PRS-DEMO-clause-2-1 | 0.4629 | 1 | PASS@1 |
| 6 | 2.1.3 | RBAC | PRS-DEMO-clause-2-2 | PRS-DEMO-clause-2-2 | 0.6071 | 1 | PASS@1 |
| 7 | 2.1.6 | RBAC | PRS-DEMO-clause-2-2 | PRS-DEMO-clause-2-2 | 0.5887 | 1 | PASS@1 |
| 8 | 2.10.9 | RBAC | PRS-DEMO-clause-2-2 | PRS-DEMO-clause-2-2 | 0.5133 | 1 | PASS@1 |
| 9 | 2.5.1 | Audit | PRS-DEMO-clause-4-1 | PRS-DEMO-clause-4-1 | 0.5673 | 1 | PASS@1 |
| 10 | 2.5.2 | Audit | PRS-DEMO-clause-4-1 | PRS-DEMO-clause-4-1 | 0.6570 | 1 | PASS@1 |
| 11 | 2.5.3 | Audit | PRS-DEMO-clause-4-1 | PRS-DEMO-clause-4-1 | 0.4826 | 1 | PASS@1 |
| 12 | 2.6.5 | Data Protection | PRS-DEMO-clause-3-1 | PRS-DEMO-clause-3-1 | 0.5848 | 1 | PASS@1 |
| 13 | 2.6.4 | Data Protection | PRS-DEMO-clause-3-1 | PRS-DEMO-clause-2-2 | 0.3948 | 2 | PASS@3 (rank 2) |
| 14 | 2.6.1 | Data Protection | PRS-DEMO-clause-3-2 | PRS-DEMO-clause-3-2 | 0.5009 | 1 | PASS@1 |
| 15 | 2.11.1 | Data Protection | PRS-DEMO-clause-3-2 | PRS-DEMO-clause-3-2 | 0.4910 | 1 | PASS@1 |
| 16 | 2.7.1 | Network Services | _(none)_ | PRS-DEMO-clause-3-2 | 0.2332 | n/a | GAP (no expected match) |
| 17 | 2.8.1 | Network Services | _(none)_ | PRS-DEMO-clause-2-1 | 0.3126 | n/a | GAP (no expected match) |
| 18 | 2.10.10 | Network Services | _(none)_ | PRS-DEMO-clause-4-2 | 0.3440 | n/a | GAP (no expected match) |
| 19 | 2.3.1 | Software Security | _(none)_ | PRS-DEMO-clause-3-2 | 0.3458 | n/a | GAP (no expected match) |
| 20 | 2.3.4 | Software Security | _(none)_ | PRS-DEMO-clause-3-2 | 0.1969 | n/a | GAP (no expected match) |

## Top-5 Hits per Query

| # | ITSAR clause | Title | Top-5 (id, score) |
|---|---|---|---|
| 1 | 2.1.1 | Authentication for Product Management and Maintenance interfaces | PRS-DEMO-clause-2-1 (0.425), PRS-DEMO-clause-3-2 (0.348), PRS-DEMO-clause-3-1 (0.343), PRS-DEMO-clause-2-2 (0.312), PRS-DEMO-clause-4-1 (0.260) |
| 2 | 2.1.4 | User Authentication – Local/Remote | PRS-DEMO-clause-2-1 (0.572), PRS-DEMO-clause-2-2 (0.460), PRS-DEMO-clause-3-1 (0.285), PRS-DEMO-clause-4-2 (0.266), PRS-DEMO-clause-4-1 (0.232) |
| 3 | 2.2.1 | Authentication Policy | PRS-DEMO-clause-2-1 (0.504), PRS-DEMO-clause-2-2 (0.449), PRS-DEMO-clause-4-2 (0.366), PRS-DEMO-clause-4-1 (0.246), PRS-DEMO-clause-3-1 (0.214) |
| 4 | 2.2.5 | Inactive Session Timeout | PRS-DEMO-clause-2-1 (0.639), PRS-DEMO-clause-4-1 (0.366), PRS-DEMO-clause-4-2 (0.323), PRS-DEMO-clause-2-2 (0.275), PRS-DEMO-clause-3-1 (0.097) |
| 5 | 2.2.4 | Enforce Strong Password | PRS-DEMO-clause-2-1 (0.463), PRS-DEMO-clause-2-2 (0.337), PRS-DEMO-clause-3-2 (0.227), PRS-DEMO-clause-3-1 (0.212), PRS-DEMO-clause-4-1 (0.167) |
| 6 | 2.1.3 | Role-Based access control policy | PRS-DEMO-clause-2-2 (0.607), PRS-DEMO-clause-2-1 (0.439), PRS-DEMO-clause-4-2 (0.297), PRS-DEMO-clause-3-2 (0.156), PRS-DEMO-clause-3-1 (0.155) |
| 7 | 2.1.6 | Authorization Policy | PRS-DEMO-clause-2-2 (0.589), PRS-DEMO-clause-2-1 (0.408), PRS-DEMO-clause-4-2 (0.321), PRS-DEMO-clause-3-1 (0.284), PRS-DEMO-clause-4-1 (0.281) |
| 8 | 2.10.9 | File-system Authorization privileges | PRS-DEMO-clause-2-2 (0.513), PRS-DEMO-clause-2-1 (0.299), PRS-DEMO-clause-4-2 (0.246), PRS-DEMO-clause-3-1 (0.208), PRS-DEMO-clause-3-2 (0.196) |
| 9 | 2.5.1 | Audit trail storage and protection | PRS-DEMO-clause-4-1 (0.567), PRS-DEMO-clause-4-2 (0.379), PRS-DEMO-clause-2-2 (0.332), PRS-DEMO-clause-2-1 (0.291), PRS-DEMO-clause-3-1 (0.185) |
| 10 | 2.5.2 | Audit Event Generation | PRS-DEMO-clause-4-1 (0.657), PRS-DEMO-clause-4-2 (0.489), PRS-DEMO-clause-2-1 (0.369), PRS-DEMO-clause-2-2 (0.264), PRS-DEMO-clause-3-1 (0.076) |
| 11 | 2.5.3 | Secure Log Export | PRS-DEMO-clause-4-1 (0.483), PRS-DEMO-clause-3-1 (0.340), PRS-DEMO-clause-3-2 (0.319), PRS-DEMO-clause-4-2 (0.280), PRS-DEMO-clause-2-1 (0.220) |
| 12 | 2.6.5 | Protecting data and information in storage | PRS-DEMO-clause-3-1 (0.585), PRS-DEMO-clause-3-2 (0.381), PRS-DEMO-clause-2-1 (0.330), PRS-DEMO-clause-2-2 (0.325), PRS-DEMO-clause-4-1 (0.220) |
| 13 | 2.6.4 | Protecting data and information – Confidential System Internal Data | PRS-DEMO-clause-2-2 (0.395), PRS-DEMO-clause-3-1 (0.386), PRS-DEMO-clause-4-2 (0.350), PRS-DEMO-clause-4-1 (0.334), PRS-DEMO-clause-2-1 (0.318) |
| 14 | 2.6.1 | Cryptographic Based Secure Communication | PRS-DEMO-clause-3-2 (0.501), PRS-DEMO-clause-3-1 (0.397), PRS-DEMO-clause-2-1 (0.261), PRS-DEMO-clause-2-2 (0.209), PRS-DEMO-clause-4-2 (0.126) |
| 15 | 2.11.1 | HTTPS | PRS-DEMO-clause-3-2 (0.491), PRS-DEMO-clause-3-1 (0.464), PRS-DEMO-clause-2-1 (0.285), PRS-DEMO-clause-2-2 (0.227), PRS-DEMO-clause-4-2 (0.184) |
| 16 | 2.7.1 | Traffic Filtering – Network Level | PRS-DEMO-clause-3-2 (0.233), PRS-DEMO-clause-4-1 (0.223), PRS-DEMO-clause-2-1 (0.195), PRS-DEMO-clause-4-2 (0.181), PRS-DEMO-clause-2-2 (0.154) |
| 17 | 2.8.1 | Network Level and application-level DDoS | PRS-DEMO-clause-2-1 (0.313), PRS-DEMO-clause-2-2 (0.268), PRS-DEMO-clause-4-2 (0.265), PRS-DEMO-clause-3-2 (0.259), PRS-DEMO-clause-3-1 (0.229) |
| 18 | 2.10.10 | SYN Flood Prevention | PRS-DEMO-clause-4-2 (0.344), PRS-DEMO-clause-2-1 (0.315), PRS-DEMO-clause-2-2 (0.302), PRS-DEMO-clause-4-1 (0.242), PRS-DEMO-clause-3-1 (0.167) |
| 19 | 2.3.1 | Secure Update | PRS-DEMO-clause-3-2 (0.346), PRS-DEMO-clause-3-1 (0.331), PRS-DEMO-clause-2-2 (0.300), PRS-DEMO-clause-4-2 (0.246), PRS-DEMO-clause-4-1 (0.233) |
| 20 | 2.3.4 | Known Malware and backdoor Check | PRS-DEMO-clause-3-2 (0.197), PRS-DEMO-clause-4-1 (0.135), PRS-DEMO-clause-4-2 (0.119), PRS-DEMO-clause-2-2 (0.105), PRS-DEMO-clause-3-1 (0.096) |

## Gap-Test Cases

These ITSAR clauses have no expected PRS match. The retriever's top hit and score are recorded for review; high scores here would indicate over-confident matching that may warrant a confidence threshold in downstream gap-detection logic.

| ITSAR clause | Domain | Top-1 PRS | Top-1 score |
|---|---|---|---|
| 2.7.1 | Network Services | PRS-DEMO-clause-3-2 | 0.2332 |
| 2.8.1 | Network Services | PRS-DEMO-clause-2-1 | 0.3126 |
| 2.10.10 | Network Services | PRS-DEMO-clause-4-2 | 0.3440 |
| 2.3.1 | Software Security | PRS-DEMO-clause-3-2 | 0.3458 |
| 2.3.4 | Software Security | PRS-DEMO-clause-3-2 | 0.1969 |
