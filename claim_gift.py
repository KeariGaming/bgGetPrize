py
import asyncio
from playwright.async_api import async_playwright

async def run():
    user_id = "1310896112"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Use a real browser context
        context = await browser.new_context(viewport={'width': 1280, 'height': 800})
        page = await context.new_page()

        print("Navigating to store...")
        await page.goto("https://store.blockmango.com/en", wait_until="networkidle")

        # 1. Login Process
        print("Opening Login Modal...")
        await page.click('button:has-text("Login")')
        
        print(f"Entering User ID: {user_id}")
        await page.fill('input[placeholder="Enter user id"]', user_id)
        
        # Click the Login button in the modal
        await page.click('div[role="dialog"] button:has-text("Login")')
        
        # Wait for login to complete
        await page.wait_for_timeout(3000)

        # 2. Navigate to Welfare Center
        print("Opening Welfare Center...")
        # Welfare Center is a div that acts like a button
        await page.click('text=Welfare Center')
        
        # 3. Claim the Reward
        print("Clicking Claim Reward...")
        # Wait for the modal and button to be visible/enabled
        claim_btn = page.locator('button:has-text("Claim Reward")')
        
        try:
            # Check if button is disabled (already claimed)
            is_disabled = await claim_btn.is_disabled()
            if is_disabled:
                print("Status: Reward already claimed today.")
            else:
                await claim_btn.click()
                print("Status: Reward claimed successfully!")
        except Exception as e:
            print(f"Could not click claim button: {e}")
        
        # Give it a moment to finish
        await page.wait_for_timeout(2000)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
