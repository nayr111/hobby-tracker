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
                coverl_url=row[7],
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
            
            
            
        
            
           
