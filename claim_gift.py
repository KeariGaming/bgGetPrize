import asyncio
from playwright.async_api import async_playwright

async def run():
    user_id = "1310896112"
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        print("Navigating to store...")
        await page.goto("https://store.blockmango.com/en", wait_until="networkidle")

        # 1. Login Process
        print("Opening Login Modal...")
        await page.locator('button:has-text("Login")').first.click()
        
        print(f"Entering User ID: {user_id}")
        user_input = page.locator('input[placeholder*="user id"]')
        await user_input.wait_for(state="visible")
        await user_input.fill(user_id)
        
        print("Submitting Login...")
        await page.locator('button:has-text("Login")').last.click()
        
        # Wait for login confirmation
        welfare_btn = page.locator('text=Welfare Center')
        await welfare_btn.wait_for(state="visible", timeout=10000)

        # 2. Open Welfare Center
        print("Opening Welfare Center...")
        await welfare_btn.click()
        
        # 3. Claim the Reward
        print("Waiting for Welfare Modal...")
        await page.wait_for_timeout(3000) # Ensure animation is finished

        print("Checking Reward Status...")
        
        # Check if already claimed
        claimed_text = page.get_by_text("Claimed", exact=True)
        claim_btn = page.locator('button').filter(has_text="Claim Reward")

        if await claimed_text.is_visible():
            print("Status: Already claimed today.")
        elif await claim_btn.is_visible():
            if await claim_btn.is_disabled():
                print("Status: Reward button visible but disabled (likely already claimed).")
            else:
                await claim_btn.click()
                print("Status: Reward claimed successfully!")
        else:
            # Final fallback check of all text in the modal
            modal_content = await page.locator('.max-w-3xl').inner_text()
            if "Claimed" in modal_content:
                print("Status: Already claimed today (detected via modal text).")
            else:
                print("Status: Could not find Claim button or Claimed status.")
        
        await page.wait_for_timeout(2000)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
