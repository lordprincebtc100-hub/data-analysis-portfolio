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
