import os
import requests
import time
from google import genai

# --- CONFIGURATION ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")  # Apify Console se token yahan add karein

client = genai.Client(api_key=GEMINI_API_KEY)

def fetch_market_pains_from_apify():
    print("🚀 Apify se pichle 1 week ka high-searchable data scrap kar raha hoon...")
    
    if not APIFY_API_TOKEN:
        print("❌ Error: APIFY_API_TOKEN set nahi hai. Fallback data use hoga.")
        return ""

    # Apify Reddit Scraper Actor URL (Sync execution ke sath)
    url = f"https://api.apify.com/v2/acts/apify~reddit-scraper/run-sync-get-dataset-items?token={APIFY_API_TOKEN}"
    
    # Boring aur annoying tasks ko filter karne ke liye weekly search terms
    payload = {
        "searchTerms": ["annoying routine", "boring task automation", "hate doing this daily"],
        "searchType": "posts",
        "sort": "top",
        "time": "week",  # Pure week ka sabse jyada upvoted/searched data
        "maxPosts": 15,
        "type": "comment"
    }

    try:
        response = requests.post(url, json=payload, timeout=30)
        if response.status_code == 201 or response.status_code == 200:
            items = response.json()
            combined_text = ""
            for item in items:
                title = item.get("title", "")
                text = item.get("text", "")
                combined_text += f"\n[Post]: {title}\n[Context]: {text[:300]}\n---"
            return combined_text
        else:
            print(f"❌ Apify Error: Status {response.status_code}")
            return ""
    except Exception as e:
        print(f"❌ Apify Connection Error: {e}")
        return ""

def analyze_and_blueprint(raw_data):
    print("🧠 AI Analysis: Gamifying Boring Problems for Play Store...")
    
    prompt = f"""
### ROLE: 
Mobile Growth Hacker & Gamification Product Architect (Duolingo & Habitica Style).

### TASK:
Analyze the provided weekly trend data. Identify EXACTLY 3 'Boring/Irritant Daily Problems' that people hate doing or forget to do, and transform them into highly addictive, GAMIFIED Mobile Apps tailored for the Google Play Store.

### FORMATTING RULES (CRITICAL):
1. Use ONLY double asterisks ** for bold text (e.g., **TEXT**).
2. DO NOT use underscores (_) or backticks (`) as they break Telegram Markdown.
3. Keep the structure clean with clear line breaks.
4. End every idea with this exact string: |||IDEA_SPLIT|||

### EXECUTION PREFERENCES:
1. Target Platform: Android Play Store (Focus on daily retention, micro-rewards, and streaks).
2. Language: Use Hinglish for explanations to keep it raw, logical, and practical.
3. End every idea with this exact string: |||IDEA_SPLIT|||

🔥 **APP NAME & GAMIFIED HOOK**
Catchy Play Store optimized name with an addictive loop hook (e.g., RPG, Levels, Avatars).

💡 **THE BORING PAIN POINT (WEEKLY TREND)**
- Log kis boring ya ghatiya daily task se pareshan hain?
- Why is it searchable this week? (Trend validation context).

🎮 **GAMIFICATION MECHANICS**
- How to turn boredom into a game? (Explain Core Loop: Action -> Reward -> Upgrade).
- Daily Streaks, Leaderboards, or virtual currency system detail.

🛠 **PLAY STORE TECH STACK**
- **Frontend**: React Native or Flutter (for fast mobile UI/UX).
- **Backend/Database**: Supabase or Firebase (Auth, User Profiles, Game State).
- **Local Cache**: SQLite/MMKV for offline-first fluid gaming experience.

📈 **ASO & GTM STRATEGY (PLAY STORE)**
- **Target Keywords**: High-volume keywords to rank on Play Store.
- **Launch Strategy**: How to drive the first 500 downloads using Reddit/X.

💰 **MONETIZATION (ANDROID FOCUS)**
- Free Tier vs Rewarded Ads vs In-App Purchases (IAP for virtual items/skins/no-ads).
- Play Store Feasibility Score (1-10) based on development effort vs monetization loop.

|||IDEA_SPLIT|||

### SCRAPED WEEKLY DATA FOR CONTEXT:
{raw_data}
"""
    
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite", 
            contents=prompt
        )
        return response.text if response.text else ""
    except Exception as e:
        print(f"AI Error in Analysis: {e}")
        return ""

def send_to_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    
    print("\n--- DEBUG: MESSAGE START ---")
    print(message)
    print("--- DEBUG: MESSAGE END ---\n")
    
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }
    
    try:
        r = requests.post(url, json=payload)
        if r.status_code != 200:
            print(f"❌ Telegram Error Code: {r.status_code}")
            print("🔄 Retrying as plain text...")
            payload.pop("parse_mode")
            requests.post(url, json=payload)
        else:
            print("✅ Message delivered successfully!")
    except Exception as e:
        print(f"❌ Connection Error: {e}")

def main():
    raw_data = fetch_market_pains_from_apify()
    
    # Agar Apify data thin hai ya fail hua, toh Gemini apne internal 2026 data se ideas generate karega
    full_report = analyze_and_blueprint(raw_data)
    
    if not full_report:
        print("AI response was empty.")
        return

    ideas_list = full_report.split('|||IDEA_SPLIT|||')
    count = 0
    for idea in ideas_list:
        clean_idea = idea.strip()
        if len(clean_idea) > 100:
            send_to_telegram(clean_idea)
            count += 1
            time.sleep(2) # Flood control
            
    print(f"Done! {count} gamified mobile app ideas processed.")

if __name__ == "__main__":
    main()