# Prince Festus Irenesale

**Data analytics · Financial technology · Business intelligence**  
London, UK

I build small, testable models for decisions that depend on how you count things. An excluded order can reverse a sales trend. Two overlapping incidents can exaggerate downtime. A positive closing balance can hide an earlier cash shortage.

## Start here

| Project | Question | Inspect |
| --- | --- | --- |
| [Sales analysis](#sales-analysis) | Why did revenue fall while completed orders rose? | [SQL](sales.sql) · [Python check](check_sales.py) |
| [Downtime Calculator](https://github.com/lordprincebtc100-hub/outage-atlas) | How much time did customers actually lose when incidents overlapped? | [TypeScript engine](https://github.com/lordprincebtc100-hub/outage-atlas/blob/main/src/engine.ts) |
| [Weekly Cash Flow](https://github.com/lordprincebtc100-hub/weekly-cash-flow) | How much cash would have kept the business above its reserve? | [Calculation](https://github.com/lordprincebtc100-hub/weekly-cash-flow/blob/main/site/engine.js) |
| [Apex-Pay](https://github.com/lordprincebtc100-hub/Apex-Pay) | How should a wallet demo distinguish a payment request from settlement? | [Python sandbox branch](https://github.com/lordprincebtc100-hub/Apex-Pay/tree/review/apex-stripe-sandbox/backend) |

Apex-Pay uses simulated balances. Its separate sandbox branch contains experimental integrations. No live remittance or Nigerian payout is demonstrated here.

## Project directory

| Area | Repositories |
| --- | --- |
| Service performance | [Peak Traffic Finder](https://github.com/lordprincebtc100-hub/burst-ledger) · [Downtime Calculator](https://github.com/lordprincebtc100-hub/outage-atlas) · [Cache Size Comparison](https://github.com/lordprincebtc100-hub/cache-contour) · [Response Time Checker](https://github.com/lordprincebtc100-hub/tail-gauge) |
| Financial analysis | [Largest Loss Finder](https://github.com/lordprincebtc100-hub/drawdown-scope) · [Weekly Cash Flow](https://github.com/lordprincebtc100-hub/weekly-cash-flow) · [Invoice Aging Report](https://github.com/lordprincebtc100-hub/invoice-aging-report) · [Job Quote Builder](https://github.com/lordprincebtc100-hub/job-quote-builder) |
| Procurement and stock | [Inventory Reorder Planner](https://github.com/lordprincebtc100-hub/inventory-reorder-planner) · [Supplier Bid Comparison](https://github.com/lordprincebtc100-hub/supplier-bid-comparison) · [Grocery Pack Comparison](https://github.com/lordprincebtc100-hub/grocery-pack-comparison) |
| Household planning | [Home Energy Budget](https://github.com/lordprincebtc100-hub/home-energy-budget) · [Move-In Budget](https://github.com/lordprincebtc100-hub/move-in-budget) · [Water Reserve Planner](https://github.com/lordprincebtc100-hub/water-reserve-planner) · [Clinic Visit Planner](https://github.com/lordprincebtc100-hub/clinic-visit-planner) |

## Sales analysis

**February revenue fell 10% even though order volume grew 50%.** A lower average order value explains the gap in this fictional sales dataset.

| Metric | January | February | Change |
| --- | ---: | ---: | ---: |
| Completed orders | 4 | 6 | +50% |
| Revenue | $400 | $360 | −10% |
| Average order value | $100 | $60 | −40% |

### What I would investigate

At January’s average order value, six orders would have generated $600. The two additional orders contributed $200 at that rate. The $40 drop in average value across six orders offset that gain by $240, leaving a $40 decline.

Before changing prices, I would compare units per order, product mix, and discounts across months. The order totals alone cannot distinguish those explanations. Ten completed fictional orders illustrate the calculation and provide no basis for a sales forecast.

### Reproduce the analysis

Run `python3 check_sales.py` with Python 3.11 or later. The script loads [sales.sql](sales.sql) into an in-memory SQLite database and checks both versions of the calculation. No external packages or credentials are required.

| Order filter | February revenue | Change from January |
| --- | ---: | ---: |
| Completed only | $360 | −10% |
| All orders, including one cancellation | $460 | +15% |

The filter changes the reported growth rate by **25 percentage points**. I would show the order status filter beside the revenue figure and reconcile cancellations before circulating the report.

## When do refunds reverse a growth story?

Run `python3 net_sales.py < sample_orders.csv` and `python3 -m unittest`. In this fictional snapshot, Web gross sales rise from 85 to 100 while net sales fall from 85 to 75. A partial refund removes 25. A cancelled 70 stays separate and a fully refunded Store order contributes zero net sales.

Use one row per order and one currency per file. Refunds are cumulative and attributed to the original order month. This measures order cohorts. For cash timing, obtain actual refund dates. Preserve the header, use ISO dates and integer cents, and keep private exports outside Git.

## Merchant controls reconciliation · Detect mismatches before sharing a sales dashboard

A merchant's exported order snapshot and independent monthly control report can disagree because of cancellations, refunds, reporting periods or missing groups. This offline prototype compares the two on the same explicit order-month basis before the analyst circulates the dashboard. It does not connect to a merchant account, move money, certify financial records or claim a real customer result.

### Try the fictional example

```sh
python3 merchant_reconcile.py > reconciliation.json
```

The default files [merchant_orders_demo.csv](merchant_orders_demo.csv) and [merchant_controls_demo.csv](merchant_controls_demo.csv) are fictional. The demo deliberately reports two matched groups and three exceptions:

- February Web: independently supplied refund total differs by 500 minor units; derived net sales differ by -500 computed minus control. Cancelled order value remains separate.
- March Web: order group has no control row.
- April Store: control group has no computed order row.

A missing group is *not* assumed to equal zero. The JSON includes matched groups, both sides' comparable aggregates, and differences by field. A nonzero result is a reconciliation finding, not failure to run. Exit codes: **0** all matched; **1** valid input with exceptions requiring review; **2** invalid or unavailable input (no report). No order reference appears in the report.

### Prepare a normalized export and an independent control file

Run only on fictional data or a locally authorized, redacted export. Do not put live customer records, names, emails, addresses, transaction identifiers or other personal data into Git. Create a nonidentifying order token and use nonpersonal channel labels. Store both input files and the report outside this repository. Unexpected headers are rejected, rather than silently ingesting extra columns.

| File | Exact columns |
| --- | --- |
| Orders | `order_ref,order_date,channel,currency,status,gross_cents,refund_cents` |
| Controls | `month,channel,currency,completed,gross_cents,refund_cents,net_cents,cancelled_cents` |

The schema is a documented normalization target, **not** a claim of compatibility with a specific merchant platform's native export. Prepare the order rows and independent controls under the same definitions:

- Use one row per order, a unique redacted order token, ISO dates, and one uppercase three-letter currency code across both files. This is a consistency check, not a currency conversion or registry lookup.
- Integer `*_cents` fields denote the selected currency's minor units (for GBP, pence); no conversion or rounding is performed. Do not mix currency or amount units.
- Orders are `completed` or `cancelled`. Refunds are cumulative on the completed order and cannot exceed gross. Cancelled gross is excluded from completed gross and net; cancelled orders cannot carry refunds in this schema.
- Controls have precisely one row per `YYYY-MM` and channel with completed-order count, gross, cumulative refund, net (gross minus refund), and separately cancelled value.
- This is an **order-cohort** measure; do not compare to cash settlement or refund-date financial reports unless those are independently reconciled to the same definitions. Limit each file to 100,000 rows. Missing groups need a reviewer to resolve; the control file is an independent claim, not authoritative truth.

```sh
python3 merchant_reconcile.py --orders /local/redacted-orders.csv --controls /local/monthly-control.csv > /local/reconciliation.json
python3 -m unittest -v
```

Proposed pilot: ask an opt-in merchant analyst to reconcile a controlled sample against their independent spreadsheet, locate seeded discrepancies, record completion time, and repeat in the next reporting period. No participants or adoption are claimed yet. Compare the expected figures with the report before considering production integration.
