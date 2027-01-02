import sqlite3
from models import Game

class DatabaseManager:
    def __init__(self, db_name: str = "hobby_tracker.db"):
        self.db_name = db_name
        self.create_tables()

    def _connect(self):
        return sqlite3.connect(self.db_name)

    def create_tables(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                platform TEXT NOT NULL,
                minutes_played INTEGER DEFAULT 0,
                status TEXT DEFAULT 'Backlog',
                source TEXT DEFAULT 'manual',
                steam_app_id INTEGER UNIQUE,
                cover_url TEXT,
                is_hidden INTEGER DEFAULT 0
                )
            """)

    def add_game(self, game: Game):
        with self._connect() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT id FROM games WHERE LOWER(title) = LOWER(?) AND platform = ?",
                (game.title.strip(), game.platform)
            )
            existing_game = cursor.fetchone()

            if existing_game:
                game.id = existing_game[0]
                return False
            
            cursor.execute("""
                INSERT INTO games (
                    title, platform, minutes_played, status, 
                    source, steam_app_id, cover_url, is_hidden
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                game.title,
                game.platform,
                game.minutes_played,
                game.status,
                game.source,
                game.steam_app_id,
                game.cover_url,
                int(game.is_hidden),
            ))
            game.id = cursor.lastrowid
            return True

    def upsert_steam_game(self, game: Game):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO games (
                title, platform, minutes_played, status,
                source, steam_app_id, cover_url, is_hidden
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(steam_app_id) DO UPDATE SET
                title = excluded.title,
                minutes_played = MAX(games.minutes_played, excluded.minutes_played),
                cover_url = CASE
                    WHEN games.cover_url IS NULL
                        OR games.cover_url = ''
                        OR games.cover_url LIKE '%steamcdn-a.akamaihd.net%'
                    THEN excluded.cover_url
                    ELSE games.cover_url
                END
        """, (
            game.title,
            "Steam",
            game.minutes_played,
            game.status,
            "steam",
            game.steam_app_id,
            game.cover_url,
            int(game.is_hidden),
        ))

    def get_all_games(self, include_hidden: bool = False) -> list[Game]:
        with self._connect() as conn:
            cursor = conn.cursor()

            if include_hidden:
                cursor.execute("SELECT * FROM games ORDER BY minutes_played DESC")
            else:
                cursor.execute("SELECT * FROM games WHERE is_hidden = 0 ORDER BY minutes_played DESC")

            rows = cursor.fetchall()

        games_list = []
        for row in rows:
            game = Game(
                id=row[0],
                title=row[1],
                platform=row[2],
                minutes_played=row[3],
                status=row[4],
                source=row[5],
                steam_app_id=row[6],
                cover_url=row[7],
                is_hidden=bool(row[8])
            )
            games_list.append(game)

        return games_list

    def update_minutes(self, game_id: int, new_minutes: int):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE games SET minutes_played = ? WHERE id = ?",
                (new_minutes, game_id)
            )

    def remove_game(self, game: Game):
        with self._connect() as conn:
            cursor = conn.cursor()
            if game.source == "steam":
                cursor.execute("UPDATE games SET is_hidden = 1 WHERE id = ?", (game.id,))
            else:
                cursor.execute("DELETE FROM games WHERE id = ?", (game.id,))

    def unhide_game(self, game_id: int):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE games SET is_hidden = 0 WHERE id = ?", (game_id,))
    
    def update_game(self, game: Game):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE games
                SET title = ?, platform = ?, minutes_played = ?, status = ?, cover_url = ?
                WHERE id = ?
            """, (
                game.title.strip(),
                game.platform,
                game.minutes_played,
                game.status,
                game.cover_url,
                game.id,
            ))

# test cases
if __name__ == "__main__":
    db = DatabaseManager("test_hobby.db")
    
    zelda = Game(
        title="The Legend of Zelda: Tears of the Kingdom",
        platform="Switch",
        minutes_played=4500,
        status="Completed",
        source="manual"
    )

    db.add_game(zelda)
    print(f"Added game with new DB ID: {zelda.id}")

    db.update_minutes(zelda.id, 5000)

    hgss = Game(
        title="Pokemon HeartGold SoulSilver",
        platform="3DS",
        minutes_played=1200,
        status="Playing",
        source="manual"
    )

    db.add_game(hgss)
    print(f"Added game with new DB ID: {hgss.id}")

    lc = Game(
        title="Limbus Company",
        platform="Steam",
        minutes_played=2000,
        status="Playing",
        source="steam",
        steam_app_id=1973530
    )

    db.upsert_steam_game(lc)
    print(f"Added game with new DB ID: {lc.id}")

    
    all_games = db.get_all_games()
    print("\n--- Games in Database ---")
    for g in all_games:
        print(g)

        
            
           
