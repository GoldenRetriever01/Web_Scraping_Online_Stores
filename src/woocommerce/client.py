import os
import requests
from typing import Any, Dict, Optional
from urllib.parse import urljoin
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv

load_dotenv()

class WooClient:
    def __init__(self, api_url: Optional[str] = None, consumer_key: Optional[str] = None, consumer_secret: Optional[str] = None, timeout: int = 30):
        self.api_url = api_url or os.getenv("WOO_API_URL")
        self.consumer_key = consumer_key or os.getenv("WOO_CONSUMER_KEY")
        self.consumer_secret = consumer_secret or os.getenv("WOO_CONSUMER_SECRET")
        self.timeout = int(os.getenv("REQUEST_TIMEOUT", timeout))
        if not (self.api_url and self.consumer_key and self.consumer_secret):
            raise ValueError("Missing WooCommerce API configuration. Set WOO_API_URL, WOO_CONSUMER_KEY, WOO_CONSUMER_SECRET.")
        self.base = self.api_url.rstrip("/") + "/wp-json/wc/v3/"
        self.auth = HTTPBasicAuth(self.consumer_key, self.consumer_secret)

    def _get(self, path: str, params: Dict[str, Any] = None):
        url = urljoin(self.base, path)
        r = requests.get(url, params=params, auth=self.auth, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def _post(self, path: str, json_data: Dict[str, Any]):
        url = urljoin(self.base, path)
        r = requests.post(url, json=json_data, auth=self.auth, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def _put(self, path: str, json_data: Dict[str, Any]):
        url = urljoin(self.base, path)
        r = requests.put(url, json=json_data, auth=self.auth, timeout=self.timeout)
        r.raise_for_status()
        return r.json()

    def find_product_by_sku(self, sku: str):
        if not sku:
            return None
        results = self._get("products", params={"sku": sku})
        return results[0] if results else None

    def create_product(self, product_payload: Dict[str, Any]):
        return self._post("products", product_payload)

    def update_product(self, product_id: int, product_payload: Dict[str, Any]):
        return self._put(f"products/{product_id}", product_payload)

    def create_or_update_product(self, product: Dict[str, Any]):
        """Upsert a product by SKU if provided, else create a new product.

        The `product` dict should follow WooCommerce product fields. We map commonly used keys below.
        """
        payload = self._map_product(product)
        sku = payload.get("sku")
        existing = None
        if sku:
            try:
                existing = self.find_product_by_sku(sku)
            except Exception:
                existing = None

        if existing:
            print(f"Updating product SKU={sku} id={existing.get('id')}")
            return self.update_product(existing.get("id"), payload)
        else:
            print(f"Creating product sku={sku}")
            return self.create_product(payload)

    def _map_product(self, product: Dict[str, Any]) -> Dict[str, Any]:
        """Convert parsed product dict into a WooCommerce product payload (simple product).

        This is intentionally simple—extend this to handle variations, attributes, categories mapping, images upload, etc.
        """
        payload: Dict[str, Any] = {
            "name": product.get("title") or product.get("meta_title") or "",
            "type": "simple",
            "regular_price": str(product.get("price")) if product.get("price") is not None else None,
            "description": product.get("description_html") or "",
            "short_description": product.get("meta_description") or "",
            "sku": product.get("sku") or None,
            "categories": [{"name": c} for c in (product.get("categories") or [])],
            # Images: WooCommerce expects objects with src
            "images": [{"src": src} for src in (product.get("images") or [])],
            "meta_data": [],
        }
        # Remove None values
        return {k: v for k, v in payload.items() if v is not None}
