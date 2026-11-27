
import json

from langchain.tools import tool
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text

from app.database import SessionLocal


# ============================================
# Input Schemas
# ============================================

class FinancialSummaryInput(BaseModel):
    period: str | None = Field(
        default=None,
        description="Optional financial period, such as 2026-Q1.",
    )

    @field_validator("period")
    @classmethod
    def validate_period(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            return None

        return value


class FinancialRecordsInput(BaseModel):
    period: str | None = Field(
        default=None,
        description="Optional financial period, such as 2026-Q1.",
    )

    @field_validator("period")
    @classmethod
    def validate_period(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            return None

        return value


# ============================================
# Tool 1: Financial Summary
# ============================================

@tool(args_schema=FinancialSummaryInput)
def get_financial_summary(period: str | None = None) -> str:
    """
    Retrieve total revenue, expenses, profit, and profit margin.
    Optionally filter the summary by a financial period.
    """

    query = text("""
        SELECT
            COALESCE(SUM(revenue), 0) AS total_revenue,
            COALESCE(SUM(expenses), 0) AS total_expenses,
            COALESCE(SUM(revenue - expenses), 0) AS total_profit,

            CASE
                WHEN COALESCE(SUM(revenue), 0) = 0 THEN 0
                ELSE
                    (
                        SUM(revenue - expenses)
                        / SUM(revenue)
                    ) * 100
            END AS profit_margin,

            COALESCE(MAX(currency), 'N/A') AS currency

        FROM public.finance_records

        WHERE (
            CAST(:period AS VARCHAR) IS NULL
            OR period = CAST(:period AS VARCHAR)
        )
    """)

    try:
        with SessionLocal() as session:
            result = session.execute(
                query,
                {"period": period},
            )

            summary = result.mappings().one()

            return json.dumps(
                dict(summary),
                default=str,
                indent=2,
            )

    except Exception:
        return json.dumps({
            "error": "Unable to retrieve financial summary."
        })


# ============================================
# Tool 2: Financial Records
# ============================================

@tool(args_schema=FinancialRecordsInput)
def get_financial_records(period: str | None = None) -> str:
    """
    Retrieve quarterly financial records.
    Optionally filter records by a financial period.
    """

    query = text("""
        SELECT
            record_id,
            period,
            revenue,
            expenses,
            revenue - expenses AS profit,
            currency,
            recorded_at

        FROM public.finance_records

        WHERE (
            CAST(:period AS VARCHAR) IS NULL
            OR period = CAST(:period AS VARCHAR)
        )

        ORDER BY period
        LIMIT 100
    """)

    try:
        with SessionLocal() as session:
            result = session.execute(
                query,
                {"period": period},
            )

            records = [
                dict(row)
                for row in result.mappings().all()
            ]

            return json.dumps(
                {
                    "count": len(records),
                    "records": records,
                },
                default=str,
                indent=2,
            )

    except Exception:
        return json.dumps({
            "error": "Unable to retrieve financial records."
        })


# ============================================
# Tool 3: Business Metrics
# ============================================

@tool
def get_business_metrics() -> str:
    """
    Retrieve available business metrics such as employee count,
    customer satisfaction, customer retention, and active projects.
    """

    query = text("""
        SELECT
            metric_name,
            metric_value,
            unit,
            recorded_at

        FROM public.business_metrics

        ORDER BY metric_id
        LIMIT 100
    """)

    try:
        with SessionLocal() as session:
            result = session.execute(query)

            metrics = [
                dict(row)
                for row in result.mappings().all()
            ]

            return json.dumps(
                {
                    "count": len(metrics),
                    "metrics": metrics,
                },
                default=str,
                indent=2,
            )

    except Exception:
        return json.dumps({
            "error": "Unable to retrieve business metrics."
        })
