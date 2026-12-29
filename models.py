class Game:
    def __init__(
        self, 
        title: str, 
        platform: str,
        minutes_played: int = 0,
        status: str = "Backlog",
        source: str = "manual",
        steam_app_id: int | None = None,
        cover_url: str | None = None, 
        is_hidden: bool = False,
        id: int | None = None
    ):
        
        self.title = title
        self.platform = platform
        self.minutes_played = minutes_played
        self.status = status
        self.source = source
        self.steam_app_id = steam_app_id
        self.cover_url = cover_url
        self.is_hidden = is_hidden
        self.id = id

    def formatted_playtime(self):
        hours = self.minutes_played // 60
        minutes = self.minutes_played % 60
        if self.minutes_played == 0:
            return "0 mins"
        elif hours == 0:
            return f"{minutes} mins"
        elif minutes == 0:
            return f"{hours} hrs"
        else:
            return f"{hours} hrs {minutes} mins"
    
    def add_minutes(self, extra_minutes):
        self.minutes_played += extra_minutes

    def __repr__(self) -> str:
        return f"Game(id='{self.id}', title='{self.title}', platform='{self.platform}', playtime='{self.formatted_playtime()}')"
