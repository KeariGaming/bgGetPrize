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
        
        # Wait for Welfare Center to be visible as login confirmation
        welfare_btn = page.locator('text=Welfare Center')
        await welfare_btn.wait_for(state="visible", timeout=10000)

        # 2. Open Welfare Center
        print("Opening Welfare Center...")
        await welfare_btn.click()
        
        # 3. Claim the Reward
        print("Waiting for Welfare Modal...")
        # Small sleep to ensure modal animation completes
        await page.wait_for_timeout(2000)

        print("Looking for Claim Reward button...")
        # Use a broader selector for the claim button text
        claim_btn = page.get_by_text("Claim Reward", exact=False)
        
        try:
            # Wait for button to be present in DOM
            await claim_btn.wait_for(state="attached", timeout=10000)
            
            # Check if button is disabled (already claimed)
            # We check the parent button element since the text is inside it
            button_element = page.locator('button').filter(has_text="Claim Reward")
            
            if await button_element.is_disabled():
                print("Status: Reward already claimed today.")
            else:
                await button_element.click()
                print("Status: Reward claimed successfully!")
        except Exception as e:
            print(f"Status: Could not find or click the claim button. It may already be claimed or the modal failed to load. Error: {e}")
        
        await page.wait_for_timeout(3000)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
