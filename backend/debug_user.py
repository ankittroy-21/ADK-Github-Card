import asyncio
import os
import json
from dotenv import load_dotenv
from mcp_server import scrape_github, analyze_profile, generate_card_html, save_card

# Load environment variables
load_dotenv()

async def test_user():
    username = "ankittroy-21"
    print(f"--- Testing user: {username} ---")

    # Step 1: Scrape
    github_data = await scrape_github(username)
    if "error" in github_data:
        print(f"Scrape Error: {github_data['error']}")
        return
    print("Scrape Successful")

    # Step 2: Analyze
    try:
        analysis = await analyze_profile(github_data)
        print("Analysis Successful")
        print(json.dumps(analysis, indent=2))
    except Exception as e:
        print(f"Analysis Error: {e}")
        return

    # Step 3: Generate
    try:
        html = await generate_card_html(username, github_data, analysis)
        print("HTML Generation Successful")
    except Exception as e:
        print(f"HTML Generation Error: {e}")
        return

    # Step 4: Save
    try:
        path = await save_card(username, html)
        print(f"Save Successful: {path}")
    except Exception as e:
        print(f"Save Error: {e}")
        return

if __name__ == "__main__":
    asyncio.run(test_user())
