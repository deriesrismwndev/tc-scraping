import asyncio
import json
import csv
import os
from playwright.async_api import async_playwright

async def scrape_grabfood(target_url):
    async with async_playwright() as p:
        print(f"Starting browser...")
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            viewport={'width': 1280, 'height': 800}
        )
        
        await context.add_cookies([{
            'name': 'gva-location',
            'value': '{"latitude":-6.2087634,"longitude":106.8455989,"address":"Jakarta, Indonesia","city":"Jakarta","countryCode":"ID"}',
            'domain': 'food.grab.com',
            'path': '/'
        }])
        
        page = await context.new_page()
        
        merchant_data = None
        
        async def handle_response(response):
            nonlocal merchant_data
            url = response.url
            if "portal.grab.com/foodweb/guest/v2/merchants/" in url:
                if response.status == 200:
                    try:
                        merchant_data = await response.json()
                    except Exception as e:
                        print(f"Error parsing JSON: {e}")

        page.on("response", handle_response)
        
        print(f"Navigating to {target_url}...")
        try:
            await page.goto(target_url, wait_until="networkidle", timeout=60000)
        except Exception as e:
            print(f"Navigation error: {e}")
            
        await asyncio.sleep(5)
        
        if not merchant_data:
            print("Failed to intercept merchant data. Trying to scroll...")
            await page.mouse.wheel(0, 1000)
            await asyncio.sleep(5)
            
        if not merchant_data:
            await browser.close()
            return None, "Could not intercept menu data"

        # Transform data
        merchant_info = merchant_data.get('merchant', {})
        outlet_name = merchant_info.get('name', 'N/A')
        menu = merchant_info.get('menu', {})
        categories = menu.get('categories', [])
        
        structured_data = []
        
        for cat in categories:
            cat_name = cat.get('name', 'Uncategorized')
            items = cat.get('items', [])
            
            for item in items:
                name = item.get('name', 'N/A')
                description = item.get('description', '')
                
                # Prices
                price_v2 = item.get('priceV2', {})
                discounted_price_v2 = item.get('discountedPriceV2', {})
                
                price_before = price_v2.get('amountDisplay', '0')
                price_after = discounted_price_v2.get('amountDisplay', price_before)
                promo_value = item.get('discountPercentage', '0%') if item.get('discountPercentage') else 'No Promo'
                
                available = item.get('available', False)
                status = "Ready" if available else "Sold Out"
                
                structured_data.append({
                    "Nama Outlet": outlet_name,
                    "Nama Kategori": cat_name,
                    "Nama Menu": name,
                    "Deskripsi Menu": description,
                    "Harga Sebelum Promo": price_before,
                    "Harga Setelah Promo": price_after,
                    "Nilai Promo": promo_value,
                    "Status Ketersediaan": status
                })
        
        await browser.close()
        return structured_data, outlet_name

def save_to_json(data, filename):
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"Data saved to {filename}")

def save_to_csv(data, filename):
    if not data:
        return
    keys = data[0].keys()
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)
    print(f"Data saved to {filename}")

async def main():
    target_url = "https://food.grab.com/id/id/restaurant/ayam-katsu-katsunami-lokarasa-citraland-delivery/6-C7EYGBJDME3JRN"
    data, outlet_name = await scrape_grabfood(target_url)
    
    if data:
        base_name = "grabfood_menu_result"
        save_to_json(data, f"{base_name}.json")
        save_to_csv(data, f"{base_name}.csv")
        print(f"\nSuccessfully scraped {len(data)} items from '{outlet_name}'")
        # Print a sample
        print("\nSample Data (First 3 items):")
        print(json.dumps(data[:3], indent=2))
    else:
        print(f"Error: {outlet_name}")

if __name__ == "__main__":
    asyncio.run(main())
