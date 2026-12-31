import flet as ft
from database import DatabaseManager
from models import Game
from steam_service import SteamService

def create_game_card(game: Game) -> ft.Container:
    if game.cover_url:
        cover = ft.Image(
            src=game.cover_url,
            height=300,
            fit=ft.BoxFit.COVER,
            border_radius=ft.BorderRadius.only(top_left=10, top_right=10),
            error_content=ft.Container(
                height=265,
                bgcolor=ft.Colors.BLUE_GREY_900,
                alignment=ft.Alignment.CENTER,
                content=ft.Icon(ft.Icons.VIDEOGAME_ASSET, size=48, color=ft.Colors.WHITE_54),
            ),
        )
    else:
        cover = ft.Container(
            height=220,
            bgcolor=ft.Colors.BLUE_GREY_900,
            border_radius=ft.BorderRadius.only(top_left=10, top_right=10),
            alignment=ft.Alignment.CENTER,
            content=ft.Icon(ft.Icons.VIDEOGAME_ASSET, size=48, color=ft.Colors.WHITE_54),   
        )

    details = ft.Container(
        padding=12,
        content=ft.Column(
            spacing=6,
            controls=[
                ft.Text(
                    game.title,
                    size=15,
                    weight=ft.FontWeight.BOLD,
                    max_lines=1,
                    overflow=ft.TextOverflow.ELLIPSIS,
                ),

                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Container(
                            padding=ft.Padding.symmetric(horizontal=8, vertical=3),
                            bgcolor=ft.Colors.BLUE_900,
                            border_radius=6,
                            content=ft.Text(game.platform, size=11, weight=ft.FontWeight.W_600),   
                        ),
                        ft.Text(game.status, size=11, color=ft.Colors.WHITE_70),
                    ],
                ),
                ft.Row(
                    spacing=4,
                    controls=[
                        ft.Icon(ft.Icons.ACCESS_TIME, size=14, color=ft.Colors.AMBER_400),
                        ft.Text(game.formatted_playtime(), size=13, color=ft.Colors.AMBER_300),
                    ],
                ),
            ],
        ),
    )

    return ft.Container(
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border_radius=10,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        content=ft.Column(
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[cover, details],
        ),
    )

def main(page: ft.Page):
    page.title = "Hobby Tracker"
    page.theme_mode = ft.ThemeMode.DARK
    page.window.width = 1150
    page.window.height = 800
    page.padding = 20

    db = DatabaseManager("hobby_tracker.db")
    steam = SteamService()
    all_games: list[Game] = db.get_all_games()

    total_games_text = ft.Text(f"Showing {len(all_games)} games", size=14, color=ft.Colors.WHITE_70)

    games_grid = ft.GridView(
        expand=True,
        runs_count=5,
        max_extent=220,
        child_aspect_ratio=0.50,
        spacing=16,
        run_spacing=16,
    )

    def refresh_grid(e=None):
        query = (search_field.value or "").strip().lower()
        selected_platform = platform_dropdown.value
        selected_sort = sort_dropdown.value

        filtered = []
        for g in all_games:
            matches_search = query in g.title.lower()
            matches_platform = (selected_platform == "All") or (g.platform == selected_platform)
            if matches_search and matches_platform:
                filtered.append(g)

        if selected_sort == "Most Played":
            filtered.sort(key=lambda g: g.minutes_played, reverse=True)
        elif selected_sort == "Least Played":
            filtered.sort(key=lambda g: g.minutes_played)
        elif selected_sort == "A - Z":
            filtered.sort(key=lambda g: g.title.lower())

        games_grid.controls = [create_game_card(g) for g in filtered]
        total_games_text.value = f"Showing {len(filtered)} of {len(all_games)} games"
        page.update()
    
    def handle_steam_sync(e):
        nonlocal all_games
        sync_button.disabled = True
        sync_button.content = "Syncing..."
        page.update()

        try:
            count = steam.sync_to_database(db)
            all_games = db.get_all_games()
            refresh_grid()
            page.show_dialog(ft.SnackBar(ft.Text(f"Synced {count} Steam games!")))
        except Exception as err:
            page.show_dialog(ft.SnackBar(ft.Text(f"Sync failed: {err}")))
        finally:
            sync_button.disabled = False
            sync_button.content = "Sync Steam"
            page.update()

    search_field = ft.TextField(
        hint_text="Search games...",
        prefix_icon=ft.Icons.SEARCH,
        expand=True,
        height=45,
        on_change=refresh_grid,
    )

    platform_dropdown = ft.Dropdown(
        label="Platform",
        width=150,
        value="All",
        options=[
            ft.dropdown.Option("All"),
            ft.dropdown.Option("Steam"),
            ft.dropdown.Option("Switch"),
            ft.dropdown.Option("3DS"),
            ft.dropdown.Option("Mobile"),
            ft.dropdown.Option("PC"),
        ],
        on_select=refresh_grid,
    )

    sort_dropdown = ft.Dropdown(
        label="Sort By",
        width=165,
        value="Most Played",
        options=[
            ft.dropdown.Option("Most Played"),
            ft.dropdown.Option("Least Played"),
            ft.dropdown.Option("A - Z"),
        ],
        on_select=refresh_grid,
    )

    sync_button = ft.Button(
        content="Sync Steam",
        icon=ft.Icons.REFRESH,
        height=45,
        on_click=handle_steam_sync,
    )

    toolbar = ft.Row(
        spacing=12,
        controls=[search_field, platform_dropdown, sort_dropdown, sync_button],
    )

    refresh_grid()
    
    tabs = ft.Tabs(
        selected_index=0,
        expand=True,
        length=3,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Video Games", icon=ft.Icons.SPORTS_ESPORTS),
                        ft.Tab(label="Books", icon=ft.Icons.MENU_BOOK),
                        ft.Tab(label="Music", icon=ft.Icons.LIBRARY_MUSIC),
                    ]
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        ft.Container(
                            padding=ft.Padding.only(top=15),
                            content=ft.Column(
                                expand=True,
                                spacing=15,
                                controls=[toolbar, games_grid],
                            ),
                        ),
                        ft.Container(
                            alignment=ft.Alignment.CENTER,
                            content=ft.Text("Books Tracker - Coming Soon!", size=20, color=ft.Colors.WHITE_54),
                        ),
                        ft.Container(
                            alignment=ft.Alignment.CENTER,
                            content=ft.Text("Music Tracker - Coming Soon!", size=20, color=ft.Colors.WHITE_54),
                        ),
                    ],
                ),
            ],
        ),
    )

    page.add(
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text("My Hobby Tracker", size=26, weight=ft.FontWeight.BOLD),
                total_games_text,
            ],
        ),
        tabs,
    )

if __name__ == "__main__":
    ft.run(main)