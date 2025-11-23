"""Small CLI to fetch a URL, parse product data, and push to WooCommerce."""
import argparse
import requests
from parser.example_adapter import ExampleStoreAdapter
from woocommerce.client import WooClient


def fetch_html(url: str, timeout: int = 30) -> str:
    r = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0 (compatible)"})
    r.raise_for_status()
    return r.text


def run_for_urls(urls, adapter_name: str = "example"):
    # Choose adapter
    adapter = ExampleStoreAdapter()
    woo = WooClient()

    for url in urls:
        print(f"Processing: {url}")
        try:
            html = fetch_html(url, timeout=woo.timeout)
            parsed = adapter.parse_product(html, url)
            print("Parsed:", parsed.get("title"))
            resp = woo.create_or_update_product(parsed)
            print("Woo result id:", resp.get("id"))
        except Exception as e:
            print(f"Error processing {url}: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse product pages and upload to WooCommerce")
    parser.add_argument("--url", help="Single product URL to fetch", required=False)
    parser.add_argument("--urls-file", help="File with one URL per line", required=False)
    args = parser.parse_args()

    urls = []
    if args.url:
        urls.append(args.url)
    if args.urls_file:
        with open(args.urls_file, "r", encoding="utf-8") as f:
            urls.extend([l.strip() for l in f if l.strip()])

    if not urls:
        print("Provide --url or --urls-file")
    else:
        run_for_urls(urls)
