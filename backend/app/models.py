from datetime import datetime, timezone

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


def utc_now():
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


# ==========================================================
# Store
#
# One retailer.
#
# Milestone 1:
#   - TinhocNgoiSao
#
# Milestone 2:
#   - GearVN
#   - MemoryZone
#   - An Phát
# ==========================================================


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
    )

    website: Mapped[str] = mapped_column(String(255))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
    )

    store_listings: Mapped[list["StoreListing"]] = relationship(
        back_populates="store",
        cascade="all, delete-orphan",
    )


# ==========================================================
# Product
#
# IMPORTANT
#
# During Milestone 1 this is simply the product scraped
# from ONE store.
#
# In Milestone 2 this table can become the canonical
# product table while StoreListing stores each retailer's listing.
# ==========================================================


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(
        String(255),
        index=True,
    )

    # Haravan product handle
    handle: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
    )

    sku: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    brand: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    category: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        index=True,
    )

    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
    )

    store_listings: Mapped[list["StoreListing"]] = relationship(
        back_populates="product",
        cascade="all, delete-orphan",
    )

    # ======================================================
    # Future expansion
    #
    # specifications
    #
    # relationship("Specification")
    #
    # canonical_name
    #
    # socket
    #
    # chipset
    #
    # ======================================================


# ==========================================================
# Store Listing
#
# Current listing from ONE store.
#
# Only ONE active listing exists for
# (product, store)
#
# Every price change is stored separately
# in PriceHistory.
# ==========================================================


class StoreListing(Base):
    __tablename__ = "store_listings"

    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "store_id",
            name="uq_product_store",
        ),
        Index("ix_store_listing_price", "price"),
        Index("ix_store_listing_last_seen", "last_seen"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        index=True,
    )

    store_id: Mapped[int] = mapped_column(
        ForeignKey("stores.id"),
        index=True,
    )

    url: Mapped[str] = mapped_column(String(500))

    price: Mapped[int] = mapped_column(Integer)

    stock: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    last_seen: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
    )

    product: Mapped["Product"] = relationship(
        back_populates="store_listings",
    )

    store: Mapped["Store"] = relationship(
        back_populates="store_listings",
    )

    price_history: Mapped[list["PriceHistory"]] = relationship(
        back_populates="store_listing",
        cascade="all, delete-orphan",
    )


# ==========================================================
# Price History
#
# Every time the crawler detects a price
# change, insert a new row.
#
# This table should NEVER be updated.
#
# Insert only.
# ==========================================================


class PriceHistory(Base):
    __tablename__ = "price_history"

    __table_args__ = (
        Index(
            "ix_store_listing_timestamp",
            "store_listing_id",
            "timestamp",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    store_listing_id: Mapped[int] = mapped_column(
        ForeignKey("store_listings.id"),
        index=True,
    )

    price: Mapped[int] = mapped_column(Integer)

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
    )

    store_listing: Mapped["StoreListing"] = relationship(
        back_populates="price_history",
    )
