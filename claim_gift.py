import os
import json
import asyncio
from playwright.async_api import async_playwright

async def run():
    user_id = "1310896112"
    
    async with async_playwright() as p:
        # Launch headless browser
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        print(f"Navigating to store...")
        await page.goto("https://store.blockmango.com/en")

        # 1. Open Login Modal
        login_btn = page.get_by_role("button", name="Login", exact=True).first
        await login_btn.click()
        
        # 2. Enter User ID
        print(f"Entering User ID: {user_id}")
        await page.wait_for_selector('input[placeholder="Enter user id"]')
        await page.fill('input[placeholder="Enter user id"]', user_id)
        
        # 3. Confirm Login
        # Targeting the login button inside the modal
        await page.click('button:has-text("Login")')
        
        # Wait for login to process and tokens to be stored
        await page.wait_for_timeout(5000)

        # 4. Extract Token from LocalStorage
        storage_data = await page.evaluate("() => localStorage.getItem('bmg-tokens')")
        if not storage_data:
            print("Failed to retrieve authentication tokens.")
            await browser.close()
            return

        tokens = json.loads(storage_data)
        access_token = tokens.get("accessToken")

        # 5. Claim the Daily Gift via API
        print("Attempting to claim daily gift...")
        claim_url = "https://store.blockmango.com/api/store/daily-gift/claim"
        
        # Perform the POST request using the browser's context to maintain headers
        response = await page.request.post(
            claim_url,
            data={
                "userId": user_id,
                "locale": "en_US",
                "isWeb": True
            },
            headers={
                "Authorization": access_token,
                "Content-Type": "application/json"
            }
        )

        result = await response.json()
        print(f"Response: {result.get('message', 'No message')}")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())