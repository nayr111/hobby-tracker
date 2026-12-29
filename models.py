class Game:
    def __init__(self, title, platform, minutes_played, status, source, steam_app_id, cover_url, is_hidden=False, id=None):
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
        pass

    def add_minutes(self, extra_minutes):
        self.minutes_played += extra_minutes