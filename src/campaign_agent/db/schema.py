"""The database schema as SQLAlchemy Core tables: the single source of truth for migrations.

Change a table here, then run `make migration m="..."` and review the generated script.
Views are not tracked here: Alembic's autogenerate ignores them, so they live in migrations.
"""

from pgvector.sqlalchemy import VECTOR
from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    MetaData,
    Numeric,
    Table,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID

# Size of the vectors BAAI/bge-small-en-v1.5 produces.
EMBEDDING_DIM = 384

# Deterministic constraint names, so a later migration can drop or alter a constraint by name.
metadata = MetaData(
    naming_convention={
        "pk": "pk_%(table_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ix": "ix_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
    }
)


def _id() -> Column[int]:
    return Column("id", BigInteger, Identity(always=True), primary_key=True)


def _money(name: str, *, nullable: bool = False) -> Column[object]:
    # numeric, not float: floats can't represent cents exactly.
    return Column(name, Numeric(12, 2), nullable=nullable)


def _created_at() -> Column[object]:
    return Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now())


customers = Table(
    "customers",
    metadata,
    _id(),
    Column("first_name", Text, nullable=False),
    Column("last_name", Text, nullable=False),
    Column("email", Text, nullable=False, unique=True),
    Column("birth_date", Date, nullable=False),
    Column("city", Text, nullable=False),
    Column("region", Text, nullable=False),
    Column("country", Text, nullable=False),
    Column("signup_date", Date, nullable=False),
    Column("loyalty_tier", Text, nullable=False),
    Column("email_opt_in", Boolean, nullable=False, server_default=text("false")),
    Column("sms_opt_in", Boolean, nullable=False, server_default=text("false")),
    Column("ads_personalization_opt_in", Boolean, nullable=False, server_default=text("false")),
    CheckConstraint(
        "loyalty_tier IN ('bronze', 'silver', 'gold', 'platinum')", name="loyalty_tier"
    ),
)

products = Table(
    "products",
    metadata,
    _id(),
    Column("sku", Text, nullable=False, unique=True),
    Column("name", Text, nullable=False),
    Column("category", Text, nullable=False, index=True),
    Column("description", Text, nullable=False),
    _money("price"),
    Column("stock", Integer, nullable=False),
    Column("season_tags", ARRAY(Text), nullable=False, server_default=text("'{}'")),
    # Filled by the embedding pipeline (step 4), after the seed inserts the products.
    # No HNSW index: an exact scan of a few hundred rows is fast and never drops filtered rows.
    Column("embedding", VECTOR(EMBEDDING_DIM)),
    CheckConstraint("price >= 0", name="price_not_negative"),
    CheckConstraint("stock >= 0", name="stock_not_negative"),
)

orders = Table(
    "orders",
    metadata,
    _id(),
    Column("customer_id", BigInteger, ForeignKey("customers.id"), nullable=False),
    Column("ordered_at", DateTime(timezone=True), nullable=False),
    Column("channel", Text, nullable=False),
    _money("discount_amount"),
    _money("total"),
    CheckConstraint("channel IN ('web', 'mobile_app', 'store')", name="channel"),
    CheckConstraint("discount_amount >= 0", name="discount_not_negative"),
    CheckConstraint("total >= 0", name="total_not_negative"),
    Index(None, "customer_id", "ordered_at"),
)

order_items = Table(
    "order_items",
    metadata,
    _id(),
    Column(
        "order_id",
        BigInteger,
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    ),
    Column("product_id", BigInteger, ForeignKey("products.id"), nullable=False, index=True),
    Column("quantity", Integer, nullable=False),
    _money("unit_price"),
    CheckConstraint("quantity > 0", name="quantity_positive"),
    CheckConstraint("unit_price >= 0", name="unit_price_not_negative"),
)

segments = Table(
    "segments",
    metadata,
    _id(),
    Column("description", Text, nullable=False),
    Column("sql", Text, nullable=False),
    Column("size", Integer, nullable=False),
    Column("aggregates", JSONB, nullable=False, server_default=text("'{}'::jsonb")),
    _created_at(),
    CheckConstraint("size >= 0", name="size_not_negative"),
)

CAMPAIGN_STATUSES = ("draft", "pending_approval", "approved", "launched", "completed")
CAMPAIGN_CHANNELS = ("email", "sms", "social", "search", "display")

campaigns = Table(
    "campaigns",
    metadata,
    # A UUID, not a sequence: it appears in API URLs and doubles as the LangGraph thread_id.
    Column("id", UUID(as_uuid=True), primary_key=True, server_default=func.gen_random_uuid()),
    Column("status", Text, nullable=False, server_default=text("'draft'")),
    # Filled in as the brief takes shape; only a draft may leave them empty (see below).
    Column("name", Text),
    Column("channel", Text),
    _money("budget_usd", nullable=True),
    Column("start_date", Date),
    Column("end_date", Date),
    Column("segment_id", BigInteger, ForeignKey("segments.id")),
    Column("plan", JSONB),
    _created_at(),
    CheckConstraint(f"status IN {CAMPAIGN_STATUSES}", name="status"),
    CheckConstraint(f"channel IN {CAMPAIGN_CHANNELS}", name="channel"),
    CheckConstraint("budget_usd > 0", name="budget_positive"),
    CheckConstraint("end_date >= start_date", name="dates_in_order"),
    CheckConstraint(
        "status = 'draft' OR num_nulls(name, channel, budget_usd, start_date, end_date) = 0",
        name="brief_complete_after_draft",
    ),
    Index(None, "status"),
)

campaign_daily_metrics = Table(
    "campaign_daily_metrics",
    metadata,
    Column(
        "campaign_id",
        UUID(as_uuid=True),
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column("date", Date, primary_key=True),
    Column("impressions", Integer, nullable=False),
    Column("clicks", Integer, nullable=False),
    Column("conversions", Integer, nullable=False),
    _money("spend"),
    _money("revenue"),
    CheckConstraint(
        "impressions >= 0 AND clicks >= 0 AND conversions >= 0", name="counts_not_negative"
    ),
    CheckConstraint("clicks <= impressions", name="clicks_within_impressions"),
    CheckConstraint("conversions <= clicks", name="conversions_within_clicks"),
    CheckConstraint("spend >= 0 AND revenue >= 0", name="money_not_negative"),
)

doc_chunks = Table(
    "doc_chunks",
    metadata,
    _id(),
    Column("source", Text, nullable=False),
    Column("chunk_index", Integer, nullable=False),
    Column("heading", Text),
    Column("content", Text, nullable=False),
    Column("embedding", VECTOR(EMBEDDING_DIM), nullable=False),
    UniqueConstraint("source", "chunk_index"),
    Index(
        "ix_doc_chunks_embedding",
        "embedding",
        postgresql_using="hnsw",
        postgresql_ops={"embedding": "vector_cosine_ops"},
    ),
)
