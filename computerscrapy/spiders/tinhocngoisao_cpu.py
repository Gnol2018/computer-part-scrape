import scrapy
from backend.app.constants import StoreName


class TinhocNgoiSaoCPUSpider(scrapy.Spider):
    name = "tinhocngoisao_cpu"
    allowed_domains = ["tinhocngoisao.com"]

    collection = "cpu-bo-vi-xu-ly"
    page = 1
    limit = 250
    store = StoreName.TINHOCNGOISAO
    website = "https://tinhocngoisao.com"

    async def start(self):
        url = (
            "https://tinhocngoisao.com/collections/"
            "cpu-bo-vi-xu-ly/products.json?limit=250&page=1"
        )

        self.logger.info(f"Starting: {url}")

        yield scrapy.Request(url, callback=self.parse)

    def parse(self, response):
        self.logger.info(f"Status: {response.status}")
        self.logger.info(f"Content-Type: {response.headers.get('Content-Type')}")
        self.logger.info(response.text[:500])
        data = response.json()
        products = data.get("products", [])

        # No more products
        if not products:
            return

        for product in products:
            variant = product.get("variants", [{}])[0]
            image = product.get("image") or {}

            yield {
                "id": product["id"],
                "title": product["title"],
                "store": self.store,
                "vendor": product.get("vendor"),
                "product_type": product.get("product_type"),
                "handle": product["handle"],
                "url": f"https://tinhocngoisao.com/products/{product['handle']}",
                "available": product.get("available"),
                "price": int(variant["price"]) if variant.get("price") else None,
                "compare_at_price": (
                    int(variant["compare_at_price"])
                    if variant.get("compare_at_price")
                    else None
                ),
                "sku": variant.get("sku"),
                "barcode": variant.get("barcode"),
                "inventory": variant.get("inventory_quantity"),
                "image": image.get("src"),
                "updated_at": product.get("updated_at"),
                "published_at": product.get("published_at"),
                "website": self.website,
            }

        # Next page
        self.page += 1

        next_url = (
            f"https://tinhocngoisao.com/collections/"
            f"{self.collection}/products.json"
            f"?page={self.page}&limit={self.limit}"
        )

        yield scrapy.Request(next_url, callback=self.parse)
