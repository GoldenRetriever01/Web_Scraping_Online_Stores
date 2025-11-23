from bs4 import BeautifulSoup
from .adapter import BaseAdapter
from typing import Dict, Any, List
import re

class ExampleStoreAdapter(BaseAdapter):
    """A best-effort scraper for common single-store product pages.

    This adapter uses common HTML patterns (meta tags, og tags, breadcrumbs,
    `.price`, etc.). Real sites will need custom adapters that match their markup.
    """

    def _get_text(self, soup, selectors: List[str]):
        for sel in selectors:
            node = soup.select_one(sel)
            if node and node.get_text(strip=True):
                return node.get_text(strip=True)
        return None

    def _get_attr_list(self, soup, selector: str, attr: str = "href"):
        nodes = soup.select(selector)
        return [n.get(attr) for n in nodes if n.get(attr)]

    def parse_product(self, html: str, url: str) -> Dict[str, Any]:
        soup = BeautifulSoup(html, "lxml")
        out = {"url": url}

        # Title
        out["title"] = (
            soup.select_one("meta[property=\"og:title\"]") and soup.select_one("meta[property=\"og:title\"]").get("content")
        ) or self._get_text(soup, ["h1", "title"]) or ""

        # Meta
        out["meta_title"] = (soup.select_one("meta[name=\"title\"]") and soup.select_one("meta[name=\"title\"]").get("content")) or out["title"]
        out["meta_description"] = (
            (soup.select_one("meta[name=\"description\"]") and soup.select_one("meta[name=\"description\"]").get("content"))
            or (soup.select_one("meta[property=\"og:description\"]") and soup.select_one("meta[property=\"og:description\"]").get("content"))
            or ""
        )

        # Tags via rel=tag or keywords
        tags = self._get_attr_list(soup, "a[rel~=tag]", "href")
        if not tags:
            keywords = soup.select_one('meta[name=\'keywords\']')
            if keywords and keywords.get("content"):
                tags = [k.strip() for k in keywords.get("content").split(",") if k.strip()]
        out["tags"] = tags

        # Headings
        out["headings"] = {
            "h2": [h.get_text(strip=True) for h in soup.find_all("h2")],
            "h3": [h.get_text(strip=True) for h in soup.find_all("h3")],
            "h4": [h.get_text(strip=True) for h in soup.find_all("h4")],
        }

        # Description HTML
        desc = soup.select_one(".product-description, #description, .description")
        out["description_html"] = str(desc) if desc else ""

        # Categories / breadcrumbs
        crumbs = [a.get_text(strip=True) for a in soup.select(".breadcrumbs a, nav.breadcrumbs a, .breadcrumb a")]
        out["categories"] = crumbs

        # Images
        imgs = self._get_attr_list(soup, ".product-images img, .woocommerce-product-gallery__image img, img.product-image", "src")
        out["images"] = imgs

        # Price (best-effort)
        price_text = self._get_text(soup, [".price", ".product-price", ".woocommerce-Price-amount"]) or ""
        if price_text:
            # extract float
            m = re.search(r"[0-9,.]+", price_text)
            if m:
                raw = m.group(0).replace(',', '')
                try:
                    out["price"] = float(raw)
                except Exception:
                    out["price"] = None
            else:
                out["price"] = None
        else:
            out["price"] = None

        # SKU
        sku = self._get_text(soup, [".sku", "span.sku"])
        out["sku"] = sku

        # Attributes (key: value pairs) - try table or list
        attrs = {}
        for tr in soup.select(".product-attributes tr, table.attributes tr"):
            tds = tr.find_all(["th", "td"])
            if len(tds) >= 2:
                k = tds[0].get_text(strip=True)
                v = tds[1].get_text(strip=True)
                attrs[k] = v
        # fallback: dl
        if not attrs:
            for dl in soup.select(".product-attributes dl, dl.attributes"):
                for dt, dd in zip(dl.find_all("dt"), dl.find_all("dd")):
                    attrs[dt.get_text(strip=True)] = dd.get_text(strip=True)
        out["attributes"] = attrs

        # Filters and similar products (links)
        out["filters"] = {}  # site-specific
        out["similar_products"] = [a.get("href") for a in soup.select(".related-products a, .upsell a, .cross-sells a") if a.get("href")]

        return out
