# Supplier purchase source

A VAT-inclusive supplier delivery as a person might paste or upload it: semicolon-separated, with decimal commas. [purchase.json](purchase.json) is the import document made from it.

```csv
document_number;received_at;stock_code;quantity;quantity_unit;unit_price_eur;price_vat_mode;vat_category;supplier;location
INV-001;2026-01-02T14:00:00+02:00;BTL;5;usage;12,55;vat_included;standard;Example supplier;Kitchen
```
