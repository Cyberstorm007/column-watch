# Column Watch

Check a vendor export before your importer runs. Two CSV files go in. A JSON report names removed columns, new columns and previously unseen kinds of values. The report omits cell contents.

## Try it

Run with Python 3.11+ from the project folder. No packages required.

```sh
python3 watch.py before.csv after.csv
```

The included example drops source, adds zone and introduces blank and text values in qty. Compare with [report.json](report.json). The sample intentionally exits with code 1.

| Exit | Meaning |
| --- | --- |
| 0 | No removed columns or new value types |
| 1 | Review the JSON before importing |
| 2 | Invalid input or file error |

## Use in a pipeline

```sh
python3 watch.py baseline.csv incoming.csv > changes.json && echo "Check passed"
```

Use UTF-8 files with unique headers and at least one complete record. Column order and additions alone pass. Values are trimmed and classified as blank, finite decimal or text. Numeric IDs count as numbers. This is a sample comparison, so rare values absent from the baseline may trigger review. It cannot detect a change of units. Memory scales with column count and the largest row.

Run tests with `python3 -m unittest -v`. See [contributing](CONTRIBUTING.md). MIT license.


## Check for missing values at scale

Use `python3 watch.py before.csv after.csv --blank-jump 10` to flag a rise of 10 percentage points or more in any shared column. Unlike a type change, this catches columns that already allowed blanks. A change from 5% blank to 15% blank triggers review. Zero flags any positive increase rounded to eight decimal places.
