# ladybird-compat-dashboard

Run a list of URLs through Ladybird via WebDriver and generate a compatibility dashboard (JSON + Markdown).

## Install

```bash
pip install ladybird-compat-dashboard
```

## Usage

```bash
printf "https://example.com\nhttps://ladybird.org\n" > urls.txt
ladybird-compat run urls.txt --wait 2 --json report.json --md report.md
```

Output: `report.json` (machine-readable) and `report.md` (dashboard table with ✅/❌).

## License

BSD-2-Clause.
EOF