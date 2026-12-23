import re
import time
import schedule
import requests
from datetime import datetime
from sqlalchemy import text
from db2 import engine

API_URL = "https://api.divar.ir/v8/postlist/w/search"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Content-Type": "application/json",
}
PAYLOAD = {
    "city_ids": ["1"],
    "source_view":"SEARCH",
    "disable_recommendation":False,

    "search_data": {
        "form_data": {
            "data": {
                "category": {
                        "str": {
                            "value": "light"
                        }
                    }
                }
            }
        },
}


def convert_to_english_digits(value):
    if not value:
        return ""
    return str(value).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))


def extract_car_info(title, top_desc):
    title_en = convert_to_english_digits(title)
    desc_en = convert_to_english_digits(top_desc)
    full_text = f"{title_en} {desc_en}"

    mileage = "نامشخص"
    mileage_match = re.search(r"(?:کارکرد|کیلومتر)\s*([\d,]+)", full_text)
    if not mileage_match:
        mileage_match = re.search(r"([\d,]+)\s*(?:کیلومتر|کیلو)", full_text)
    if mileage_match:
        mileage = mileage_match.group(1).replace(",", "")
    elif "صفر" in full_text:
        mileage = "0"

    year = "نامشخص"
    year_match = re.search(r"\b(13[0-9]{2}|14[0-1][0-9]|[89][0-9])\b", full_text)
    if year_match:
        year = year_match.group(1)

    model_text = re.split(r"(مدل|کارکرد|کیلومتر|رنگ)", title_en)[0]
    model = model_text.strip()[:20] or "نامشخص"

    return model, year, mileage


def get_divar_api():
    cars_list = []
    prices_list = []

    try:
        response = requests.post(API_URL, headers=HEADERS, json=PAYLOAD, timeout=10)
        response.raise_for_status()
        widgets = response.json().get("list_widgets", [])

        for widget in widgets:
            if widget.get("widget_type") != "POST_ROW":
                continue

            post = widget.get("data", {})
            title = post.get("title", "")
            token = post.get("token", "")
            if not token or not title:
                continue

            raw_price = post.get("middle_description_text", "")
            clean_price = re.sub(r"[^\d]", "", convert_to_english_digits(str(raw_price)))
            price = int(clean_price) if clean_price else 0

            top_desc = post.get("top_description_text", "")
            model,year, mileage = extract_car_info(title, top_desc)

            if model == "نامشخص":
                continue

            cars_list.append({
                "year":year,
                "token": token,
                "title": title,
                "model": model,
                "mileage": mileage,
                "link": f"https://divar.ir/v/{token}",
            })
            prices_list.append({"token": token, "price": price})

    except Exception as e:
        print(f"❌ Scraping error: {e}")
        return [], []

    return cars_list, prices_list


def save_to_db(cars_list, prices_list):
    if not cars_list or not prices_list:
        print("⚠️ No ads found.")
        return

    try:
        with engine.begin() as conn:
            for car,price in zip(cars_list,prices_list):
                conn.execute(
                    text("""
                        INSERT INTO cars_pg (token, title, model, mileage,year,link)
                        VALUES (:token, :title, :model, :mileage,:year,:link)
                        ON CONFLICT (token) DO UPDATE
                        SET title = EXCLUDED.title,
                            model = EXCLUDED.model,
                            mileage = EXCLUDED.mileage;
                    """),car
                )
                
                conn.execute(
                    text("""
                        INSERT INTO price_pg (token, price)
                        VALUES (:token,:price)
                    """),price
                )
        print(f"✅ {len(cars_list)} ads saved to database.")
    except Exception as e:
        print(f"❌ DB error: {e}")


def update():
    print(f"\n[{datetime.now():%Y-%m-%d %H:%M:%S}] Starting update...")
    cars, prices = get_divar_api()
    save_to_db(cars, prices)


if __name__ == "__main__":
    update()
    schedule.every(2).days.do(update)
    print("⏳ Scraper is running (every 2 days). Press Ctrl+C to stop.")
    while True:
        schedule.run_pending()
        time.sleep(60)