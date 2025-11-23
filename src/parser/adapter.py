from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseAdapter(ABC):
    """Base adapter for site-specific parsing.

    Implementations should parse a product page HTML and return a dict with keys:
    - `title`, `meta_title`, `meta_description`, `tags`, `headings` (h2/h3/h4 lists)
    - `description_html`, `categories` (list), `images` (list of image URLs)
    - `price`, `sku`, `attributes` (dict), `filters` (dict), `similar_products` (list of urls)
    - `url`
    """

    @abstractmethod
    def parse_product(self, html: str, url: str) -> Dict[str, Any]:
        raise NotImplementedError()
