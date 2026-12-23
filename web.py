from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy import text
from db2 import engine

app = FastAPI()

query = """
WITH RankedPrices AS (
    SELECT token, price, scraped_at,
           ROW_NUMBER() OVER(PARTITION BY token ORDER BY scraped_at DESC, id DESC) AS rn
    FROM price_pg
)
SELECT c.title,
       c.model,
       c.mileage,
       c.year,
       c.link,
       curr.price AS today_price,
       curr.scraped_at AS scraped_at
FROM cars_pg c
JOIN RankedPrices curr
  ON c.token = curr.token
 AND curr.rn = 1
"""


class ProductOut(BaseModel):
    title: str
    model: str | None = None
    mileage: str | None = None
    year: str | None = None
    today_price: int
    scraped_at: datetime


@app.get("/", response_class=HTMLResponse)
def home():
    with engine.connect() as conn:
        rows = conn.execute(text(query)).fetchall()

    if not rows:
        return "<h2>No data found</h2>"

    trs = "".join(
        f"<tr><td>{r.title}</td>"
        f"<td>{r.year or '—'}</td>"
        f"<td>{r.today_price:,}</td>"
        f"<td>{r.model or '—'}</td>"
        f"<td>{r.mileage or '—'}</td>"
        f"<td>{r.scraped_at:%Y-%m-%d %H:%M}</td></tr>"
        for r in rows
    )

    return f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Car Price Tracker</title></head>
<body style="font-family:Tahoma;padding:20px">
  <h2>Latest prices ({len(rows)})</h2>
  <table border="1" cellpadding="8" style="border-collapse:collapse">
    <tr style="background:#eee">
      <th>Title</th><th>Year</th><th>Today Price</th>
      <th>Model</th><th>Mileage</th><th>Scraped At</th>
    </tr>
    {trs}
  </table>
  <p><a href="/products">JSON</a> | <a href="/docs">API Docs</a></p>
</body></html>"""


@app.get("/products", response_model=list[ProductOut])
def products():
    with engine.connect() as conn:
        rows = conn.execute(text(query)).fetchall()

    return [
        {
            "title": r.title,
            "model": r.model,
            "mileage": r.mileage,
            "year": r.year,
            "today_price": r.today_price,
            "scraped_at": r.scraped_at,
        }
        for r in rows
    ]