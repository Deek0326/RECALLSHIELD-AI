from __future__ import annotations

import os
from typing import Any

import pandas as pd


class SnowflakeUnavailable(RuntimeError):
    pass


def active_snowpark_session() -> Any | None:
    try:
        from snowflake.snowpark.context import get_active_session

        return get_active_session()
    except Exception:
        return None


def snowflake_configured() -> bool:
    required = ["SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD", "SNOWFLAKE_WAREHOUSE"]
    return all(os.getenv(name) for name in required)


def query_dataframe(sql: str) -> pd.DataFrame:
    session = active_snowpark_session()
    if session is not None:
        return session.sql(sql).to_pandas()

    if not snowflake_configured():
        raise SnowflakeUnavailable("Snowflake credentials are not configured.")

    import snowflake.connector

    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        role=os.getenv("SNOWFLAKE_ROLE"),
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.getenv("SNOWFLAKE_DATABASE", "RECALLSHIELD_AI"),
        schema=os.getenv("SNOWFLAKE_SCHEMA", "QUALITY"),
    )
    try:
        return pd.read_sql(sql, conn)
    finally:
        conn.close()


def load_snowflake_watchlist() -> pd.DataFrame:
    return query_dataframe(
        """
        SELECT *
        FROM RECALLSHIELD_AI.QUALITY.VW_RECALL_RISK_WATCHLIST
        ORDER BY recall_risk_probability DESC, units_shipped DESC
        """
    )
