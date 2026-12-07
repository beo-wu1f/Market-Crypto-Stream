# Market-Crypto-Stream: Data Coverage Report

**Project:** Crypto Market Microstructure Analysis  
**Instrument:** BTCUSDT  
**Reporting basis:** Minute-level data in the dbt/DuckDB analytical models  
**Observed data window:** 4–13 October 2026 (IST, UTC+05:30)

## 1. Executive summary

This report evaluates the temporal coverage and source overlap of the BTCUSDT trade and order-book data available in the analytical models. It documents data availability and limitations, not trading-strategy performance.

The unified market microstructure model contains **2,570 distinct observed minutes** between the first observed minute, **4 October 2026 at 02:30 IST**, and the last observed minute, **13 October 2026 at 13:32 IST**. There are **13,623 minutes** in that inclusive first-to-last span, giving observed-minute coverage of **18.87%**. The remaining **11,053 minutes** have no row in the unified model.

Among observed minutes, **2,268 (88.25%)** have both trade and order-book data, **198 (7.70%)** have trade data only, and **104 (4.05%)** have order-book data only.

The data is intermittent rather than continuous across the full reporting window. Downstream analyses should preserve missingness and avoid treating absent minutes as zero activity.

## 2. Overall time coverage

| Metric | Result |
|---|---:|
| First observed minute | 2026-10-04 02:30 IST |
| Last observed minute | 2026-10-13 13:32 IST |
| Observed minutes in unified model | 2,570 |
| Expected minutes in inclusive span | 13,623 |
| Missing minutes in span | 11,053 |
| Observed-minute coverage | 18.87% |
| Collection-gap intervals reported | 17 |
| Largest gap (difference between adjacent observed timestamps) | 5,569 minutes |
| Missing minutes inside the largest gap | 5,568 minutes |

**Interpretation:** 18.87% is coverage within the elapsed span from the first to last observed minute. It is not a measure of collector uptime, nor does it establish why data is absent.

## 3. Source overlap

Minute timestamps were compared using the staging models `stg_crypto_trades` and `stg_order_book_snapshots`. A minute is classified as `both` when both sources have at least one record in that minute; otherwise it is classified as `trade_only` or `order_book_only`.

| Coverage category | Observed minutes | Share of observed minutes |
|---|---:|---:|
| Both sources | 2,268 | 88.25% |
| Trade only | 198 | 7.70% |
| Order book only | 104 | 4.05% |
| **Total** | **2,570** | **100.00%** |

The source comparison agrees with the unified model's coverage classification. Most observed minutes contain both sources, but this should not be confused with full-span coverage: most minutes in the overall time span are missing from the unified model.

## 4. Continuous source-coverage intervals

The interval analysis groups consecutive observed minutes with the same coverage category. A new interval begins when a minute is missing from the observed sequence or when the coverage category changes.

| Coverage category | Number of intervals | Observed minutes across intervals | Longest interval |
|---|---:|---:|---:|
| Both sources | 3 | 2,268 | 1,899 minutes (31 h 39 min) |
| Trade only | 12 | 198 | 157 minutes |
| Order book only | 6 | 104 | 81 minutes |
| **Total** | **21** | **2,570** | — |

### Notable intervals

Times below are in IST (UTC+05:30).

| Coverage | Start | End | Observed minutes |
|---|---|---|---:|
| Trade only | 2026-10-04 02:30 | 2026-10-04 02:37 | 8 |
| Order book only | 2026-10-04 16:47 | 2026-10-04 16:49 | 3 |
| Order book only | 2026-10-04 19:42 | 2026-10-04 19:55 | 14 |
| Trade only | 2026-10-05 10:51 | 2026-10-05 13:27 | 157 |
| Order book only | 2026-10-07 20:21 | 2026-10-07 21:41 | 81 |
| Both sources | 2026-10-08 01:30 | 2026-10-08 01:49 | 20 |
| Both sources | 2026-10-08 03:15 | 2026-10-08 09:03 | 349 |
| Both sources | 2026-10-12 05:54 | 2026-10-13 13:32 | 1,899 |

The longest interval with both sources is 31 hours and 39 minutes, from 12 October 2026 at 05:54 IST to 13 October 2026 at 13:32 IST. Every minute in this inclusive interval is represented by both sources in the minute-level model.

## 5. Largest collection gaps

The collection-gap report identified 17 gaps between adjacent observed minutes. The largest gaps below show the previous observed timestamp, the next observed timestamp, the timestamp difference, and the number of missing minutes between those endpoints.

| Previous observed minute (IST) | Next observed minute (IST) | Difference (minutes) | Missing minutes |
|---|---|---:|---:|
| 2026-10-08 09:04 | 2026-10-12 05:53 | 5,569 | 5,568 |
| 2026-10-05 13:27 | 2026-10-07 20:21 | 3,294 | 3,293 |
| 2026-10-04 02:37 | 2026-10-04 16:47 | 850 | 849 |
| 2026-10-04 21:35 | 2026-10-05 10:44 | 789 | 788 |
| 2026-10-07 21:41 | 2026-10-08 01:30 | 229 | 228 |
| 2026-10-04 16:49 | 2026-10-04 18:34 | 105 | 104 |
| 2026-10-08 01:49 | 2026-10-08 03:14 | 85 | 84 |
| 2026-10-04 18:58 | 2026-10-04 19:42 | 44 | 43 |
| 2026-10-04 19:55 | 2026-10-04 20:29 | 34 | 33 |
| 2026-10-04 20:56 | 2026-10-04 21:16 | 20 | 19 |

The largest gap spans more than three and a half days between observed minute timestamps. The timestamps show that there are no observed rows for those intervening minutes; they do not reveal whether collection was stopped intentionally, interrupted, or affected by another issue.

## 6. Source-level observations by date

| Date | Both sources | Trade only | Order book only |
|---|---:|---:|---:|
| 2026-10-04 | 0 | 36 | 23 |
| 2026-10-05 | 0 | 159 | 0 |
| 2026-10-07 | 0 | 0 | 81 |
| 2026-10-08 | 369 | 2 | 0 |
| 2026-10-12 | 1,086 | 1 | 0 |
| 2026-10-13 | 813 | 0 | 0 |

The reported daily rows show separate source-only coverage on 4, 5, and 7 October, followed by substantial overlap on 8, 12, and 13 October. Dates absent from this table have no observed minutes in either source according to this comparison.

These differences may reflect separate start times, collection interruptions, or periods without recorded events. The timestamp analysis does not determine the cause.

## 7. Data quality and interpretation

The project's dbt test suite previously completed with **73 passing tests, 0 warnings, 0 errors, and 0 skipped tests**. These tests validate configured structural and data-quality rules; they do not make the collection continuous or guarantee that every real-world market event was captured.

Important limitations:

- **Intermittent coverage:** only 18.87% of minutes in the inclusive first-to-last span are represented in the unified model.
- **Uneven source overlap:** 7.70% of observed minutes are trade-only and 4.05% are order-book-only.
- **Unknown cause of gaps:** timestamps alone cannot determine why records are absent.
- **Minute-level granularity:** a minute with at least one record counts as observed; this does not measure event-level completeness within that minute.
- **Single instrument:** this report covers BTCUSDT only.
- **No trading conclusion:** these coverage statistics do not demonstrate predictive power, profitability, or a tradable market signal.

Analyses that depend on consecutive observations should explicitly filter for contiguous intervals, account for missing minutes, and avoid forward-filling or replacing absent activity with zero unless the method is justified and documented.

## 8. Reproducibility

The report was assembled from the project's dbt/DuckDB analytical models and the following diagnostic scripts:

- `run_coverage_report.py` — overall time span, missing minutes, and largest gaps.
- `run_source_coverage.py` — per-source coverage statistics.
- `run_source_comparison.py` — source overlap totals and daily source differences.
- `run_coverage_intervals.py` — consecutive intervals grouped by coverage category.

Run the scripts from the `crypto_analytics` directory with the project virtual environment activated. This report reflects the outputs recorded during this analysis; rerun the scripts if the underlying database or models change.

## 9. Conclusion

Market-Crypto-Stream has a working analytical foundation for BTCUSDT: trade and order-book data are transformed into staging and mart models, unified at minute granularity, and checked with dbt tests. The coverage analysis makes the principal limitation explicit: the dataset is sparse across its full observed time span, despite having long stretches where both sources overlap.

The most defensible next step is to preserve these diagnostics, document the pipeline and data limitations, and present the work as a data engineering and market-data quality project—not as evidence of a validated trading strategy.
