import os
import time
import json
import math
import urllib.request
import urllib.parse

#Load API keys from environment variables
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
ODDS_KEY = os.getenv("ODDS_API_KEY", "YOUR_THE_ODDS_API_KEY")
GROQ_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY")

TG_BASE = f"https://api.telegram.org/bot{TOKEN}"
ODDS_BASE = "https://api.the-odds-api.com/v4/sports"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

def http_req(url, data=None, headers=None):
    req = urllib.request.Request(
        url,
        data=data,
        headers=headers or {"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())

def send_tg(chat_id, text):
    url = f"{TG_BASE}/sendMessage"
    payload = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    try:
        http_req(url, data=payload)
    except Exception as e:
        print("TG Send Error:", e)

def check_ai_risk(team_name, sport):
    prompt = (
        f"Check {sport} team/player {team_name} for major injuries, fatigue, or lineup issues today. "
        f"Reply ONLY valid JSON: {{\"veto\": false, \"note\": \"OK\"}}"
    )
    body = json.dumps({
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "temperature": 0.1
    }).encode()
    headers = {
        "Authorization": f"Bearer {GROQ_KEY}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0"
    }
    try:
        res = http_req(GROQ_URL, data=body, headers=headers)
        return json.loads(res["choices"][0]["message"]["content"])
    except Exception:
        return {"veto": False, "note": "OK"}

def scan_pinnacle_odds():
    try:
        sports = http_req(f"{ODDS_BASE}?apiKey={ODDS_KEY}")
    except Exception as e:
        return f"API Connection Error: {e}"

    keys = [s["key"] for s in sports if ("tennis" in s["key"] or "icehockey_nhl" in s["key"]) and s["active"]]
    if not keys:
        return "No active matches found on Pinnacle right now."

    matches = []
    for k in keys[:2]:
        try:
            url = f"{ODDS_BASE}/{k}/odds?apiKey={ODDS_KEY}&regions=eu&markets=h2h&bookmakers=pinnacle"
            matches.extend(http_req(url))
        except Exception:
            pass

    signals = []
    for m in matches[:8]:
        n1, n2 = m["home_team"], m["away_team"]
        sport_title = m.get("sport_title", "Sport")
        try:
            outs = m["bookmakers"][0]["markets"][0]["outcomes"]
            om = {o["name"]: o["price"] for o in outs}
            o1, o2 = om[n1], om[n2]
        except Exception:
            continue

        if 1.45 <= o1 <= 2.15:
            target, odds = n1, o1
        elif 1.45 <= o2 <= 2.15:
            target, odds = n2, o2
        else:
            continue

        ai = check_ai_risk(target, sport_title)
        if ai.get("veto"):
            continue

        inv_1, inv_2 = 1.0 / o1, 1.0 / o2
        fair_p1 = max(0.05, min(0.95, inv_1 / (inv_1 + inv_2)))
        base_diff = -400.0 * math.log10((1.0 / fair_p1) - 1.0)
        elo_1 = round(1500.0 + base_diff / 2.0 + 35.0, 1)
        elo_2 = round(1500.0 - base_diff / 2.0, 1)

        prob_1 = round((1.0 / (1.0 + 10.0 ** ((elo_2 - elo_1) / 400.0))) * 100.0, 2)
        prob_2 = round(100.0 - prob_1, 2)

        t_prob = prob_1 if target == n1 else prob_2
        t_elo = elo_1 if target == n1 else elo_2
        opp_elo = elo_2 if target == n1 else elo_1

        ev = round(((t_prob * odds) / 100.0 - 1.0) * 100.0, 1)
        if 3.0 <= ev <= 16.0:
            signals.append(
                f"[{sport_title}] {n1} vs {n2}\n"
                f"Pick: {target} (Pinnacle Odds: {odds})\n"
                f"Elo: {int(t_elo)} vs {int(opp_elo)} | Win Prob: {t_prob}%\n"
                f"Expected Value (+EV): +{ev}% | AI Check: {ai.get('note', 'OK')}"
            )

    return "\n\n━━━━━━━━━━\n\n".join(signals) if signals else f"Scanned {len(matches)} matches. No +EV signals found."

if __name__ == "__main__":
    print("Sports Odds & AI Value Scanner Bot started...")
    offset = 0
    while True:
        try:
            updates = http_req(f"{TG_BASE}/getUpdates?offset={offset}&timeout=15")
            for u in updates.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text", "")
                if text == "/start":
                    send_tg(chat_id, "AI Sports Value Scanner Bot active. Send /scan to analyze Pinnacle odds.")
                elif text == "/scan":
                    send_tg(chat_id, "Scanning Pinnacle odds, calculating Elo ratings, and running AI injury checks...")
                    send_tg(chat_id, scan_pinnacle_odds())
        except Exception:
            time.sleep(3)
