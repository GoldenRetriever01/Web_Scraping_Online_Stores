# Web Scraping -> WooCommerce

This project provides a minimal scaffold to parse product pages from online stores and transfer products to a WooCommerce store using the REST API.

Quick start

1. Create a Python virtual environment and install deps:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and fill in your WooCommerce credentials.

3. Run the CLI for a single product URL:

```powershell
python -m src.cli --url "https://example.com/product/slug"
```

What is included

- `src/parser` — base adapter and example adapter using BeautifulSoup
- `src/woocommerce` — WooCommerce REST client to create or update products
- `src/cli.py` — small command-line runner to fetch, parse, and upload
