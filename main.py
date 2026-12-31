import flet as ft
from database import DatabaseManager
from models import Game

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
    games = db.get_all_games()

    games_grid = ft.GridView(
        expand=True,
        runs_count=5,
        max_extent=220,
        child_aspect_ratio=0.50,
        spacing=16,
        run_spacing=16,
    )

    for game in games:
        games_grid.controls.append(create_game_card(game))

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
                        ft.Container(padding=ft.Padding.only(top=15), content=games_grid),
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
                ft.Text(f"Total Games: {len(games)}", size=14, color=ft.Colors.WHITE_70),
            ],
        ),
        tabs,
    )

if __name__ == "__main__":
    ft.run(main)