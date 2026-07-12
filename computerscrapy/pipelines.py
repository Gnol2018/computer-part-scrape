from datetime import datetime, timezone

from sqlalchemy import select

from backend.app.db import SessionLocal
from backend.app.models import (
    Store,
    Product,
    StoreListing,
    PriceHistory,
)

from scrapy import Spider


def utc_now():
    return datetime.now(timezone.utc)


class ComputerscrapyPipeline:
    def open_spider(self, spider: Spider):
        self.session = SessionLocal()
        spider.logger.info("Database session opened.")

    def close_spider(self, spider: Spider):
        self.session.commit()
        self.session.close()
        spider.logger.info("Database session closed.")

    def process_item(self, item, spider: Spider):

        store = self.get_store(item)

        product = self.get_product(item)

        store_listing = self.get_store_listing(
            product=product,
            store=store,
            item=item,
        )

        self.update_price(
            store_listing=store_listing,
            item=item,
        )
        spider.logger.info(
            f"Processed item: {item['title']} from store: {store.name} with price: {item['price']}"
        )

        return item

    # --------------------------------------------------

    def get_store(self, item):

        store = self.session.scalar(select(Store).where(Store.name == item["store"]))

        if store:
            return store

        store = Store(
            name=item["store"],
            website=item["website"],
        )

        self.session.add(store)
        self.session.flush()

        return store

    # --------------------------------------------------

    def get_product(self, item):

        product = self.session.scalar(
            select(Product).where(Product.handle == item["handle"])
        )

        if product:

            product.title = item["title"]
            product.sku = item.get("sku")
            product.brand = item.get("brand")
            product.category = item.get("category")
            product.image_url = item.get("image_url")

            return product

        product = Product(
            title=item["title"],
            handle=item["handle"],
            sku=item.get("sku"),
            brand=item.get("brand"),
            category=item.get("category"),
            image_url=item.get("image_url"),
        )

        self.session.add(product)
        self.session.flush()

        return product

    # --------------------------------------------------

    def get_store_listing(
        self,
        product,
        store,
        item,
    ):

        store_listing = self.session.scalar(
            select(StoreListing).where(
                StoreListing.product_id == product.id,
                StoreListing.store_id == store.id,
            )
        )

        if store_listing:

            store_listing.stock = item.get("stock")
            store_listing.url = item["url"]
            store_listing.last_seen = utc_now()

            return store_listing

        store_listing = StoreListing(
            product_id=product.id,
            store_id=store.id,
            url=item["url"],
            stock=item.get("stock"),
            price=item["price"],
            last_seen=utc_now(),
        )

        self.session.add(store_listing)
        self.session.flush()

        history = PriceHistory(
            store_listing_id=store_listing.id,
            price=item["price"],
        )

        self.session.add(history)

        return store_listing

    # --------------------------------------------------

    def update_price(
        self,
        store_listing,
        item,
    ):

        new_price = item["price"]

        if store_listing.price == new_price:
            return

        store_listing.price = new_price
        store_listing.last_seen = utc_now()

        history = PriceHistory(
            store_listing_id=store_listing.id,
            price=new_price,
        )

        self.session.add(history)
