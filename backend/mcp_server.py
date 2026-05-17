import httpx
import os
import json
from mcp.server.fastmcp import FastMCP
from typing import Dict, List
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastMCP server
mcp = FastMCP("GitHub Dev Card Generator")

GITHUB_API_URL = "https://api.github.com"

@mcp.tool()
async def scrape_github(username: str) -> dict:
    """Calls the GitHub REST API to fetch user profile and top repositories."""
    headers = {"Accept": "application/vnd.github.v3+json"}
    # Optional: Use token if available in env
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"

    async with httpx.AsyncClient() as client:
        # Fetch user profile
        user_res = await client.get(f"{GITHUB_API_URL}/users/{username}", headers=headers)
        if user_res.status_code != 200:
            return {"error": f"User {username} not found"}
        
        user_data = user_res.json()
        
        # Fetch repos (filtering for owned repos and sorting by stars)
        repos_res = await client.get(
            f"{GITHUB_API_URL}/users/{username}/repos?sort=stars&per_page=100&type=owner", 
            headers=headers
        )
        repos_data = repos_res.json() if repos_res.status_code == 200 else []

    # Process repos
    top_repos = []
    languages = {}
    
    # Sort repos by stars again just in case the API returned them differently
    sorted_repos = sorted(repos_data, key=lambda x: x.get("stargazers_count", 0), reverse=True)
    
    for repo in sorted_repos:
        if len(top_repos) < 6:
            top_repos.append({
                "name": repo["name"],
                "stars": repo["stargazers_count"],
                "language": repo["language"] or "Other",
                "description": repo["description"] or "No description provided."
            })
        
        lang = repo["language"]
        if lang:
            languages[lang] = languages.get(lang, 0) + 1

    return {
        "name": user_data.get("name") or username,
        "avatar_url": user_data.get("avatar_url"),
        "bio": user_data.get("bio") or "Passionate developer.",
        "location": user_data.get("location"),
        "public_repos": user_data.get("public_repos"),
        "followers": user_data.get("followers"),
        "top_repos": top_repos,
        "languages": list(dict(sorted(languages.items(), key=lambda item: item[1], reverse=True)).keys())[:5]
    }

@mcp.tool()
async def analyze_profile(github_data: dict) -> dict:
    """Uses Groq (Llama 3) to analyze the profile data and determine a developer vibe and theme."""
    api_key = os.getenv("GROQ_API_KEY")
    
    # Fallback structure
    fallback = {
        "developer_vibe": "A dedicated code enthusiast.",
        "top_skills": github_data.get("languages", ["Coding"])[:3],
        "fun_fact": "Has a secret love for clean commits.",
        "card_theme": "builder"
    }

    if not api_key:
        print("GROQ_API_KEY not found, using fallback")
        return fallback
    
    client = Groq(api_key=api_key)
    
    prompt = f"""
    You are a developer personality analyst. 
    Analyze this GitHub data and return a JSON object:
    {json.dumps(github_data)}
    
    Return EXACTLY a JSON object with:
    - developer_vibe: 1 sentence personality.
    - top_skills: list of 3 skills based on languages and descriptions.
    - fun_fact: something clever inferred from their repos.
    - card_theme: one of ["hacker", "builder", "researcher", "designer", "open-source-hero"].
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant that outputs only JSON.",
                },
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama-3.1-8b-instant",
            response_format={"type": "json_object"},
        )
        raw_content = chat_completion.choices[0].message.content
        data = json.loads(raw_content)
        
        return {
            "developer_vibe": data.get("developer_vibe", fallback["developer_vibe"]),
            "top_skills": data.get("top_skills", fallback["top_skills"]),
            "fun_fact": data.get("fun_fact", fallback["fun_fact"]),
            "card_theme": data.get("card_theme", fallback["card_theme"])
        }
    except Exception as e:
        print(f"Groq Analysis failed: {e}")
        return fallback

@mcp.tool()
async def generate_card_html(username: str, github_data: dict, analysis: dict) -> str:
    """Generates a light-themed Neo-brutalist card with cream background and bold brown accents."""
    theme = analysis.get("card_theme", "builder")
    
    # Universal Neo-brutalist Palette
    # Cream: #FEFCE8, Yellow: #FACC15, Brown: #451A03
    
    themes = {
        "hacker": {"accent": "bg-[#FACC15]", "badge": "bg-black text-white"},
        "builder": {"accent": "bg-[#FACC15]", "badge": "bg-white text-[#451A03]"},
        "researcher": {"accent": "bg-[#60A5FA]", "badge": "bg-white text-black"},
        "designer": {"accent": "bg-[#F472B6]", "badge": "bg-white text-black"},
        "open-source-hero": {"accent": "bg-[#FB923C]", "badge": "bg-white text-black"}
    }
    
    t = themes.get(theme, themes["builder"])
    border = "border-[#451A03]"
    shadow = "shadow-[8px_8px_0px_0px_rgba(69,26,3,1)]"
    inner_shadow = "shadow-[4px_4px_0px_0px_rgba(69,26,3,1)]"
    
    top_repos = github_data.get("top_repos", [])
    repos_html = "".join([
        f"""<div class="p-3 border-[3px] {border} bg-white mb-3 {inner_shadow}">
            <div class="font-black uppercase text-sm mb-1">{r.get("name", "Project")}</div>
            <div class="flex justify-between items-center text-[10px] font-black">
                <span class="px-2 py-0.5 border-2 {border} {t['accent']}">{r.get("language", "Code")}</span>
                <span>{r.get("stars", 0)} STARS</span>
            </div>
        </div>"""
        for r in top_repos[:3]
    ])
    
    top_skills = analysis.get("top_skills", [])
    skills_html = "".join([
        f'<span class="px-3 py-1 border-[3px] {border} {t["accent"]} font-black uppercase text-xs mr-2 mb-2 inline-block {inner_shadow}">{skill}</span>'
        for skill in top_skills
    ])

    html = f"""
    <div class="max-w-md mx-auto bg-[#FEFCE8] border-[4px] {border} {shadow} p-8 text-left font-sans text-[#451A03] relative overflow-hidden">
        <!-- Archetype Tag Badge -->
        <div class="absolute top-6 right-[-45px] rotate-45 {t['accent']} border-[3px] {border} px-14 py-1.5 font-black text-[10px] uppercase {inner_shadow} z-10">
            {theme.replace("-", " ")}
        </div>

        <div class="flex items-center space-x-6 mb-8">
            <div class="relative">
                <img class="w-24 h-24 border-[4px] {border} {inner_shadow}" src="{github_data.get('avatar_url', '')}" alt="{username}">
            </div>
            <div class="flex-grow">
                <h2 class="text-3xl font-black uppercase tracking-tighter leading-none mb-1">{github_data.get('name', username)}</h2>
                <p class="text-xs font-black opacity-60">ID: {username.upper()}</p>
                <div class="mt-3 inline-block px-3 py-1 border-[3px] {border} bg-[#FACC15] text-[10px] font-black uppercase {inner_shadow}">
                    LVL. {min(99, (github_data.get('followers', 0) // 10) + 1)} DEVELOPER
                </div>
            </div>
        </div>
        
        <div class="mb-8 p-4 border-[3px] {border} bg-white font-bold text-sm leading-relaxed {inner_shadow}">
            "{analysis.get('developer_vibe', 'Coding with passion.')}"
        </div>
        
        <div class="flex flex-wrap mb-6">
            {skills_html}
        </div>
        
        <div class="grid grid-cols-3 gap-5 mb-10">
            <div class="p-3 border-[3px] {border} bg-white text-center {inner_shadow}">
                <div class="text-xl font-black">{github_data.get('public_repos', 0)}</div>
                <div class="text-[9px] font-black uppercase tracking-tighter">Repositories</div>
            </div>
            <div class="p-3 border-[3px] {border} bg-white text-center {inner_shadow}">
                <div class="text-xl font-black">{github_data.get('followers', 0)}</div>
                <div class="text-[9px] font-black uppercase tracking-tighter">Followers</div>
            </div>
            <div class="p-3 border-[3px] {border} bg-white text-center {inner_shadow}">
                <div class="text-xl font-black">{len(github_data.get('languages', []))}</div>
                <div class="text-[9px] font-black uppercase tracking-tighter">Core Langs</div>
            </div>
        </div>
        
        <div class="mb-8">
            <h3 class="text-sm font-black uppercase mb-4 tracking-widest border-b-[3px] {border} pb-1 inline-block">Active Missions</h3>
            {repos_html}
        </div>
        
        <div class="p-4 border-[3px] {border} bg-[#FACC15] font-black text-[10px] uppercase text-center {inner_shadow}">
            INTEL: {analysis.get('fun_fact', 'Enjoys building cool things.')}
        </div>
    </div>
    """
    return html
        
        <div class="mb-6 p-4 border-[3px] {t['border']} bg-white italic font-bold text-sm">
            "{analysis.get('developer_vibe', 'Coding with passion.')}"
        </div>
        
        <div class="flex flex-wrap mb-4">
            {skills_html}
        </div>
        
        <div class="grid grid-cols-3 gap-4 mb-8">
            <div class="p-2 border-[3px] {t['border']} {t['accent']} text-center">
                <div class="text-xl font-black">{github_data.get('public_repos', 0)}</div>
                <div class="text-[10px] font-black uppercase">Repos</div>
            </div>
            <div class="p-2 border-[3px] {t['border']} {t['accent']} text-center">
                <div class="text-xl font-black">{github_data.get('followers', 0)}</div>
                <div class="text-[10px] font-black uppercase">Fans</div>
            </div>
            <div class="p-2 border-[3px] {t['border']} {t['accent']} text-center">
                <div class="text-xl font-black">{len(github_data.get('languages', []))}</div>
                <div class="text-[10px] font-black uppercase">Langs</div>
            </div>
        </div>
        
        <div class="mb-6">
            <h3 class="text-lg font-black uppercase mb-4 underline decoration-[3px]">Top Missions</h3>
            {repos_html}
        </div>
        
        <div class="p-3 border-[3px] {t['border']} bg-[#FACC15] font-black text-xs uppercase text-center">
            Fact: {analysis.get('fun_fact', 'Enjoys building cool things.')}
        </div>
    </div>
    """
    return html

@mcp.tool()
async def save_card(username: str, html: str) -> str:
    """Saves the generated HTML to a file and returns the path."""
    os.makedirs("static/cards", exist_ok=True)
    file_path = f"static/cards/{username}.html"
    
    # Wrap in a full HTML document for standalone viewing
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdn.tailwindcss.com"></script>
        <title>{username}'s Dev Card</title>
    </head>
    <body class="bg-gray-100 flex items-center justify-center h-screen">
        {html}
    </body>
    </html>
    """
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(full_html)
    
    return f"/static/cards/{username}.html"

if __name__ == "__main__":
    mcp.run()
