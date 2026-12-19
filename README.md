# Evaluating Synthetic Benchmarks for Real-Time Payment Workloads

UPISynth is a patch to the [LDBC FinBench data generator](https://github.com/ldbc/ldbc_finbench_datagen) (tag `v0.1.0`, commit `eddcc05`). It makes account-to-account transfers follow distributions derived from UPI (India's Unified Payments Interface) instead of FinBench's synthetic defaults. The rest of the FinBench graph (persons, companies, loans, media) is unchanged.

## Disclaimer

The distributions are derived from UPI transaction data. Neither the underlying data nor the method used to derive the distributions is released.

## What is released

| Path | Contents |
|---|---|
| `upisynth.patch` | Code changes, applied on top of `eddcc05` |
| `distributions/*.dat` | Four normalized UPI distribution files (below) |
| `figures/upi-distributions.svg`, `.png` | Plot of the four distribution files |
| `figures/plot_distributions.py` | Script that draws the plot from `distributions/*.dat` only |

## Distributions

![Shares of the four released UPI distributions: hour of day, transfer amount relative to p99, transfers per payer, and transfers per payer-payee pair](figures/upi-distributions.svg)

The figure is drawn from the released `.dat` files and contains no other data. To redraw it, run `python3 figures/plot_distributions.py` (requires matplotlib).

Each file says how often each kind of transfer occurs. Every line is `<bin> <share>`, separated by whitespace, and the shares in a file sum to 1 up to rounding. Shares are rounded to 5 significant figures and written with at most 6 decimal places. Rare bins at either end of a distribution are merged into a single bin labelled `>=k` or `<=k`, so every released share is at least 1e-5. The generator samples a merged bin as bin `k`. The files contain no rupee amounts, no dates, and no account information.

Log2 bins: bin `k` holds the integers whose log2 rounds to `k`, that is `[ceil(2^(k-0.5)), ceil(2^(k+0.5)) - 1]`.

| k | 0 | 1 | 2 | 3 | 4 | 5 | 6 | ... |
|---|---|---|---|---|---|---|---|---|
| range | 1 | 2 | 3–5 | 6–11 | 12–22 | 23–45 | 46–90 | ... |

### `upiHourOfDay.dat`: when transfers happen
- Already public in *Billion-Scale Fintech Analytics: Scalable Data Management and Anomaly Detection at NPCI*, IEEE ICDE 2026, [doi:10.1109/ICDE65706.2026.00300](https://doi.org/10.1109/ICDE65706.2026.00300).
- Bin: hour of the day, 0–23, as the clock hour in the source data.
- Share: fraction of transfers made in that hour.
- Use: each transfer picks a random day in the 31-day window, then an hour using these shares, then a random moment within that hour.
- Time zone: the hour is applied to the generated timestamp without conversion. A transfer drawn from bin `h` therefore has a timestamp in hour `h` after midnight UTC. Read generated hours as source-data clock hours, not as UTC.

### `upiAmountLog2Bins.dat`: how big transfers are
- Bin `k`: amounts around `2^k × p99`, where p99 is the amount that 99% of transfers fall below.
- Share: fraction of transfers in that amount range.
- Use: pick a bin using the shares, pick a point within it on a log scale, then multiply by an arbitrary scale. Generated amounts have the UPI shape, not real rupee values.
- Merged bins: `<=-13` (bin −13 and below) and `>=1` (bin 1 and above). Generated amounts therefore lie between `2^-13.5` and `2^1.5` × p99, that is about 0.00009 to 2.8 × p99.

### `upiDegreeLog2Bins.dat`: how many transfers each payer sends in the window
- Bin `k`: payers who sent about `2^k` transfers in the window.
- Share: fraction of payers in that range.
- Use: sets each account's maximum number of outgoing transfers, and separately its maximum number of incoming transfers.
- Merged bin: `>=10` (725 transfers and above), sampled as 725–1,448. FinBench then caps every degree at `transfer.maxNumDegree`, which is 1,000 for most scale factors in `scale_factors.xml`.

### `upiRepetitionLog2Bins.dat`: how often a payer pays the same payee
- Bin `k`: (payer, payee) pairs with about `2^k` transfers between them. Bin 0 means the pair transacted once.
- Share: fraction of pairs in that range.
- Use: once the generator connects two accounts, it draws from this file to decide how many transfers to create between them.
- Merged bin: `>=7` (91 transfers and above), sampled as 91–181, so no pair has more than 181 transfers. A pair can also have fewer when either account reaches its degree cap.

## Usage

```bash
git clone https://github.com/ldbc/ldbc_finbench_datagen && cd ldbc_finbench_datagen
git checkout eddcc05
git apply ../upisynth.patch
cp ../distributions/*.dat src/main/resources/distributions/
mvn clean package -DskipTests
bash scripts/run_local.sh          # set --scale-factor, --memory and OUTPUT_DIR inside
```

Transfers are written to `<OUTPUT_DIR>/raw/transfer/part-*.csv`.

The patched `scripts/run_local.sh` uses `--scale-factor 1` and `--memory 200g`. Stock FinBench uses `--scale-factor 0.1` and `--memory 100g`. On a machine with less memory, lower both values before running.

## Changes from stock FinBench

- Transfer amount, hour of day, out-degree and pair repetition are sampled from the files above.
- All transfers fall in a 31-day window starting 2026-07-01 00:00 UTC, and no accounts are deleted during it. The date is arbitrary, chosen as the midpoint of 2026. Hours within each day follow `upiHourOfDay.dat` without time-zone conversion (see above).
- The distribution tails are truncated at the merged bins, so the generator produces no amounts, degrees or pair repetitions beyond the limits given above.

## Citation and licence

- Paper: Pranjal Naman, Advaith Sanil Kumar, Charu Vikram, Saurav Singla and Yogesh Simmhan. *Evaluating Synthetic Benchmarks for Real-Time Payment Workloads*. HiPC Student Research Symposium (SRS), 2026.
- Code: Apache 2.0, the same as LDBC FinBench
