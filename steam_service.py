import os
import requests
from dotenv import load_dotenv
from models import Game
from database import DatabaseManager

load_dotenv()

class SteamService:
    def __init__(self):
        self.api_key = os.getenv("STEAM_API_KEY")
        self.steam_id = os.getenv("STEAM_ID")
        domain = "https://api." + "steampowered.com"
        endpoint = "/IPlayerService/GetOwnedGames/v0001"
        self.base_url = domain + endpoint

    def fetch_owned_games(self) -> list[Game]:
        if not self.api_key or not self.steam_id:
            raise ValueError("Missing STEAM_API_KEY or STEAM_ID in your .env file!")

        params = {
            "key": self.api_key,
            "steamid": self.steam_id,
            "include_appinfo": True,
            "include_played_free_games": True,
            "format": "json"
        }

        response = requests.get(self.base_url, params=params)
        response.raise_for_status()

        data = response.json()

        raw_games = data.get("response", {}).get("games", [])

        game_objects = []
        for item in raw_games:
            app_id = item["appid"]
            title = item.get("name", f"Unknown Game ({app_id})")
            minutes = item.get("playtime_forever", 0)

            cdn = "https://steamcdn-a." + "akamaihd.net"
            cover_url = f"{cdn}/steam/apps/{app_id}/library_600x900.jpg"            
            
            game = Game(
                title=title,
                platform="Steam",
                minutes_played=minutes,
                status="Backlog" if minutes == 0 else "Playing",
                source="steam",
                steam_app_id=app_id,
                cover_url=cover_url
            )
            game_objects.append(game)

        return game_objects

    def sync_to_database(self, db: DatabaseManager) -> int:
        steam_games = self.fetch_owned_games()
        for game in steam_games:
            db.upsert_steam_game(game)
        return len(steam_games)

# test
if __name__ == "__main__":
    db = DatabaseManager("hobby_tracker.db")
    steam = SteamService()

    print("Syncing Steam library...")
    count = steam.sync_to_database(db)
    print(f"Successfully synced {count} Steam games!\n")

    all_games = db.get_all_games()
    print("--- Top 10 Most Played Games ---")
    for g in all_games[:10]:
        print(g)