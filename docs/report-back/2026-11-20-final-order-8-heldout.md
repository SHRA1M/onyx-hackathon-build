Held-out set A: 39 messages written by an AI model that had not seen the clauses; the clauses were marked before any search. Not the same measure as the tuning set.

# Final order 8, part D: held-out set A (heldout-set-a-2026-11-20.json, sha256 7d5e9d9fd679d22c21774007111dd3da21fb1f2d9f72d86539fa0de4d006e422)

Same-length plain list: m = ceil(3.513) = 4, k = 12.

## Found (held-out set A)

| Name | k | English | Arabic | Both |
|---|---|---|---|---|
| shipped | 8 | 8 of 47 (0.17), 0.09 to 0.30 | 5 of 50 (0.10), 0.04 to 0.21 | 13 of 97 (0.13), 0.08 to 0.22 |
| bge-m3 | 8 | 8 of 47 (0.17), 0.09 to 0.30 | 13 of 50 (0.26), 0.16 to 0.40 | 21 of 97 (0.22), 0.15 to 0.31 |
| ctx2-bge-m3 | 8 | 10 of 47 (0.21), 0.12 to 0.35 | 16 of 50 (0.32), 0.21 to 0.46 | 26 of 97 (0.27), 0.19 to 0.36 |
| fam-ctx2-bge-m3 | 8 | 12 of 47 (0.26), 0.15 to 0.40 | 16 of 50 (0.32), 0.21 to 0.46 | 28 of 97 (0.29), 0.21 to 0.39 |
| ctx2-bge-m3@12 | 12 | 13 of 47 (0.28), 0.17 to 0.42 | 22 of 50 (0.44), 0.31 to 0.58 | 35 of 97 (0.36), 0.27 to 0.46 |

## Handed, with the care agent's mandate list (held-out set A)

| Name | English | Arabic | Both |
|---|---|---|---|
| ctx2-bge-m3 | 46 of 47 (0.98), 0.89 to 1.00 | 46 of 50 (0.92), 0.81 to 0.97 | 92 of 97 (0.95), 0.88 to 0.98 |
| fam-ctx2-bge-m3 | 47 of 47 (1.00), 0.92 to 1.00 | 46 of 50 (0.92), 0.81 to 0.97 | 93 of 97 (0.96), 0.90 to 0.98 |

## Length per query (held-out set A)

| Name | Lang | Clauses mean | Clauses largest | Words mean | Words largest |
|---|---|---|---|---|---|
| ctx2-bge-m3 | en | 8.0 | 8 | 2118.8 | 7690 |
| ctx2-bge-m3 | ar | 8.0 | 8 | 3009.8 | 7740 |
| fam-ctx2-bge-m3 | en | 11.68 | 19 | 2238.9 | 7690 |
| fam-ctx2-bge-m3 | ar | 11.35 | 20 | 3175.1 | 7807 |
| ctx2-bge-m3@12 | en | 12.0 | 12 | 3467.5 | 8747 |
| ctx2-bge-m3@12 | ar | 12.0 | 12 | 3565.8 | 8324 |

## Kept, by rule (part D.4)

fam-ctx2-bge-m3: not kept. (1) tuning set, both languages: found with families 115 vs same-length plain list ctx2-bge-m3@12 107: more; (2) set A, both languages: 28 vs ctx2-bge-m3@12 35: not more; (3) mean words with families over top 8 alone: tuning set 1.12, set A 1.06, limit 1.5: within.
