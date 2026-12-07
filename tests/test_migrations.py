from datetime import date
from decimal import Decimal

import pytest
from pytest_alembic import MigrationContext
from pytest_alembic.tests import (
    test_model_definitions_match_ddl,
    test_single_head_revision,
    test_up_down_consistency,
    test_upgrade,
)
from sqlalchemy import Engine, column, insert, select, table
from sqlalchemy.exc import IntegrityError

from campaign_agent.db.schema import campaign_daily_metrics, campaigns

# pytest-alembic's built-in checks, collected as tests of this module:
# - single head: no two migrations claim the same parent (an unresolved merge)
# - upgrade: every migration runs, from an empty database to the latest
# - up/down consistency: every migration's downgrade runs cleanly back to empty
# - model definitions match DDL: the migrations produce exactly what schema.py describes
__all__ = [
    "test_model_definitions_match_ddl",
    "test_single_head_revision",
    "test_up_down_consistency",
    "test_upgrade",
]

campaign_performance = table(
    "campaign_performance",
    column("campaign_id"),
    column("impressions"),
    column("ctr"),
    column("cvr"),
    column("cpc"),
    column("cpm"),
    column("roas"),
)


@pytest.fixture
def migrated_engine(alembic_runner: MigrationContext, alembic_engine: Engine) -> Engine:
    alembic_runner.migrate_up_to("heads")
    return alembic_engine


def test_campaign_performance_computes_ratios(migrated_engine: Engine) -> None:
    with migrated_engine.begin() as conn:
        campaign_id = conn.execute(
            insert(campaigns).values(status="draft").returning(campaigns.c.id)
        ).scalar_one()
        conn.execute(
            insert(campaign_daily_metrics),
            [
                {
                    "campaign_id": campaign_id,
                    "date": date(2026, 1, day),
                    "impressions": 10_000,
                    "clicks": 200,
                    "conversions": 10,
                    "spend": Decimal("50.00"),
                    "revenue": Decimal("150.00"),
                }
                for day in (1, 2)
            ],
        )
        row = conn.execute(select(campaign_performance)).one()

    assert row.campaign_id == campaign_id
    assert row.impressions == 20_000
    assert row.ctr == Decimal("0.02")  # 400 clicks / 20,000 impressions
    assert row.cvr == Decimal("0.05")  # 20 conversions / 400 clicks
    assert row.cpc == Decimal("0.25")  # $100 / 400 clicks
    assert row.cpm == Decimal("5")  # $100 per 20,000 impressions, per thousand
    assert row.roas == Decimal("3")  # $300 revenue / $100 spend


def test_campaign_performance_survives_zero_impressions(migrated_engine: Engine) -> None:
    with migrated_engine.begin() as conn:
        campaign_id = conn.execute(
            insert(campaigns).values(status="draft").returning(campaigns.c.id)
        ).scalar_one()
        conn.execute(
            insert(campaign_daily_metrics).values(
                campaign_id=campaign_id,
                date=date(2026, 1, 1),
                impressions=0,
                clicks=0,
                conversions=0,
                spend=Decimal("0"),
                revenue=Decimal("0"),
            )
        )
        row = conn.execute(select(campaign_performance)).one()

    assert (row.ctr, row.cvr, row.cpc, row.cpm, row.roas) == (None, None, None, None, None)


def test_only_a_draft_campaign_may_have_an_incomplete_brief(migrated_engine: Engine) -> None:
    with (
        pytest.raises(IntegrityError, match="brief_complete_after_draft"),
        migrated_engine.begin() as conn,
    ):
        conn.execute(insert(campaigns).values(status="pending_approval", name="Winter sale"))
