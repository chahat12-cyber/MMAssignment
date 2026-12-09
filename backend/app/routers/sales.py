import asyncio
import json
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ..auth import effective_region, get_user
from ..database import get_db
from ..queries import LIVE_EVENTS_SQL, SUMMARY_SQL
from ..reporting import get_report_period

router = APIRouter(prefix="/api/v1/sales", tags=["sales"])

ALLOWED_SORT_COLUMNS = {
    "sale_id": "f.sale_id",
    "sale_date": "f.sale_date",
    "category": "p.category",
    "product_name": "p.product_name",
    "store_name": "s.store_name",
    "region": "s.region",
    "quantity": "f.quantity",
    "net_amount": "f.net_amount",
}

@router.get("/summary")
async def summary(
    report_date: date = Query(default=date(2026, 12, 6)),
    region: str | None = None,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_user),
):
    region = effective_region(region, user)
    period = get_report_period(report_date)
    rows = (
        await db.execute(
            text(SUMMARY_SQL),
            {
                "report_date": period.report_date,
                "mtd_start": period.mtd_start,
                "lmtd_start": period.lmtd_start,
                "lmtd_end": period.lmtd_end,
                "region": region,
            },
        )
    ).mappings().all()
    return {
        "report_date": report_date.isoformat(),
        "region": region,
        "categories": [
            {
                "category": row["category"],
                "mtd_amount": float(row["mtd_amount"]),
                "mtd_quantity": int(row["mtd_quantity"]),
                "lmtd_amount": float(row["lmtd_amount"]) if row["lmtd_amount"] is not None else None,
                "absolute_change": float(row["absolute_change"]),
                "percentage_change": float(row["percentage_change"]) if row["percentage_change"] is not None else None,
                "mtd_share": float(row["mtd_share"]),
            }
            for row in rows
        ],
    }

@router.get("/transactions")
async def transactions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=500),
    sort_by: str = "sale_date",
    sort_dir: str = "desc",
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    user=Depends(get_user),
):
    if sort_by not in ALLOWED_SORT_COLUMNS:
        raise HTTPException(status_code=400, detail="Invalid sort_by value")
    if sort_dir.lower() not in {"asc", "desc"}:
        raise HTTPException(status_code=400, detail="sort_dir must be asc or desc")

    region = effective_region(None, user)
    offset = (page - 1) * page_size
    where = [
        "(CAST(:category AS TEXT) IS NULL OR p.category = CAST(:category AS TEXT))",
        "(CAST(:region AS TEXT) IS NULL OR s.region = CAST(:region AS TEXT))",
    ]
    params = {
        "category": category,
        "region": region,
        "limit": page_size,
        "offset": offset,
    }
    sql = f"""
      SELECT f.sale_id, f.sale_date, p.product_id, p.product_name, p.category,
             s.store_id, s.store_name, s.region, s.city, f.quantity, f.net_amount
      FROM fact_sales f
      JOIN dim_product p ON p.product_id = f.product_id
      JOIN dim_store s ON s.store_id = f.store_id
      WHERE {' AND '.join(where)}
      ORDER BY {ALLOWED_SORT_COLUMNS[sort_by]} {sort_dir.lower()}
      LIMIT :limit OFFSET :offset
    """
    rows = (await db.execute(text(sql), params)).mappings().all()
    count_sql = f"""
      SELECT COUNT(*)
      FROM fact_sales f
      JOIN dim_product p ON p.product_id = f.product_id
      JOIN dim_store s ON s.store_id = f.store_id
      WHERE {' AND '.join(where)}
    """
    total = (await db.execute(text(count_sql), params)).scalar_one()
    return {
        "items": [
            dict(row, sale_date=row["sale_date"].isoformat(), net_amount=float(row["net_amount"]))
            for row in rows
        ],
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": (total + page_size - 1) // page_size,
    }

@router.get("/events")
async def sales_events(
    db: AsyncSession = Depends(get_db),
    user=Depends(get_user),
):
    region = effective_region(None, user)

    async def stream():
        last_seen = (
            await db.execute(text("SELECT COALESCE(MAX(sale_id), 0) FROM fact_sales"))
        ).scalar_one()
        while True:
            params = {"region": region, "last_seen": last_seen}
            rows = (await db.execute(text(LIVE_EVENTS_SQL), params)).mappings().all()
            for row in rows:
                last_seen = max(last_seen, row["sale_id"])
                payload = dict(row)
                payload["sale_date"] = payload["sale_date"].isoformat()
                payload["net_amount"] = float(payload["net_amount"])
                yield f"event: sale\ndata: {json.dumps(payload)}\n\n"
            yield ": keepalive\n\n"
            await asyncio.sleep(2)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
