import flet as ft
from database import DatabaseManager
from models import Game
from steam_service import SteamService

def create_game_card(game: Game, on_card_click) -> ft.Container:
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
        ink=True,
        on_click=lambda e: on_card_click(game),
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

    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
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

    def open_edit_dialog(game: Game):
        nonlocal all_games

        hours_field = ft.TextField(label="Hours", value=str(game.minutes_played // 60), width=110)
        mins_field = ft.TextField(label="Minutes", value=str(game.minutes_played % 60), width=110)

        status_dropdown = ft.Dropdown(
            label="Status",
            value=game.status,
            width=230,
            options=[
                ft.dropdown.Option("Backlog"),
                ft.dropdown.Option("Playing"),
                ft.dropdown.Option("Completed"),
                ft.dropdown.Option("Dropped"),
            ],
        )

        cover_field = ft.TextField(
            label="Cover Image URL or Local Path",
            value=game.cover_url or "",
            hint_text="https://... or /path/to/image.jpg",
        )

        def add_quick_time(extra_mins: int):
            current_hrs = int(hours_field.value or 0)
            current_mins = int(mins_field.value or 0)
            total = (current_hrs * 60) + current_mins + extra_mins
            hours_field.value = str(total // 60)
            mins_field.value = str(total % 60)
            page.update()

        def save_changes(e):
            nonlocal all_games
            try:
                hrs = max(0, int(hours_field.value or 0))
                mins = max(0, int(mins_field.value or 0))
            except ValueError:
                page.show_dialog(ft.SnackBar(ft.Text("Please enter valid numbers for hours and minutes.")))
                return

            game.minutes_played = (hrs * 60) + mins
            game.status = status_dropdown.value or "Backlog"
            game.cover_url = cover_field.value.strip() or None

            db.update_game(game)
            all_games = db.get_all_games()
            page.pop_dialog()
            refresh_grid()
            page.show_dialog(ft.SnackBar(ft.Text(f"Updated {game.title}!")))

        def toggle_hide_or_delete(e):
            nonlocal all_games
            if game.is_hidden:
                db.unhide_game(game.id)
                msg = f"Restored {game.title}!"
            else:
                db.remove_game(game)
                msg = "Hidden" if game.source == "steam" else "Removed"
                msg = f"{msg} {game.title}."
            all_games = db.get_all_games(include_hidden=show_hidden_switch.value)
            page.pop_dialog()
            refresh_grid()
            page.show_dialog(ft.SnackBar(ft.Text(msg)))

        dialog = ft.AlertDialog(
            title=ft.Text(f"{game.title} ({game.platform})", weight=ft.FontWeight.BOLD),
            content=ft.Column(
                tight=True,
                spacing=14,
                width=400,
                controls=[
                    ft.Row(spacing=10, controls=[hours_field, mins_field]),
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Button(content="+30 mins", on_click=lambda e: add_quick_time(30)),
                            ft.Button(content="+1 hr", on_click=lambda e: add_quick_time(60)),
                        ],
                    ),
                    status_dropdown,
                    cover_field,
                ],
            ),
            actions=[
                ft.TextButton(
                    content="Unhide Game" if game.is_hidden else ("Remove" if game.source == "manual" else "Hide Steam Game"),
                    style=ft.ButtonStyle(color=ft.Colors.GREEN_400 if game.is_hidden else ft.Colors.RED_400),
                    on_click=toggle_hide_or_delete,
                ),
                ft.TextButton(content="Cancel", on_click=lambda e: page.pop_dialog()),
                ft.Button(content="Save", on_click=save_changes),
            ],
            actions_alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        )
        page.show_dialog(dialog)

    def open_add_dialog(e):
        nonlocal all_games

        title_field = ft.TextField(label="Game Title", hint_text="e.g., Mario Kart 8 Deluxe", autofocus=True)
        platform_select = ft.Dropdown(
            label="Platform",
            value="Switch",
            width=200,
            options=[
                ft.dropdown.Option("Switch"),
                ft.dropdown.Option("3DS"),
                ft.dropdown.Option("Mobile"),
                ft.dropdown.Option("PC"),
                ft.dropdown.Option("Steam"),
            ],
        )
        status_select = ft.Dropdown(
            label="Status",
            value="Playing",
            width=200,
            options=[
                ft.dropdown.Option("Backlog"),
                ft.dropdown.Option("Playing"),
                ft.dropdown.Option("Completed"),
                ft.dropdown.Option("Dropped"),
            ],
        )
        hours_field = ft.TextField(label="Hours", value="0", width=110)
        mins_field = ft.TextField(label="Minutes", value="0", width=110)
        cover_field = ft.TextField(
            label="Cover Image URL or Path (Optional)",
            hint_text="https://... or /Users/ryan/Pictures/cover.jpg",
        )

        def save_new_game(e):
            nonlocal all_games
            title = (title_field.value or "").strip()
            if not title:
                page.show_dialog(ft.SnackBar(ft.Text("Please enter a game title!")))
                return

            try:
                hrs= max(0, int(hours_field.value or 0))
                mins= max(0, int(hours_field.value or 0))
            except ValueError:
                page.show_dialog(ft.SnackBar(ft.Text("Hours and minutes must be whole numbers.")))
                return

            new_game = Game(
                title=title,
                platform=platform_select.value or "Switch",
                minutes_played=(hrs * 60) + mins,
                status=status_select.value or "Playing",
                source="manual",
                cover_url=(cover_field.value or "").strip() or None,
            )

            added = db.add_game(new_game)
            if not added:
                page.show_dialog(ft.SnackBar(ft.Text(f"'{title}' is already in your {new_game.platform} library!")))
                return

            all_games = db.get_all_games()
            page.pop_dialog()
            refresh_grid()
            page.show_dialog(ft.SnackBar(ft.Text(f"Added {title}!")))

        dialog = ft.AlertDialog(
            title=ft.Text("Add Manual Game", weight=ft.FontWeight.BOLD),
            content=ft.Column(
                tight=True,
                spacing=14,
                width=420,
                controls=[
                    title_field,
                    ft.Row(spacing=10, controls=[platform_select, status_select]),
                    ft.Row(spacing=10, controls=[hours_field, mins_field]),
                    cover_field,
                ],
            ),
            actions=[
                ft.TextButton(content="Cancel", on_click=lambda e: page.pop_dialog()),
                ft.Button(content="Add Game", on_click=save_new_game),            
            ],
        )
        page.show_dialog(dialog)

    def reload_and_refresh():
        nonlocal all_games
        all_games = db.get_all_games(include_hidden=show_hidden_switch.value)
        refresh_grid()
    
    def refresh_grid(e=None):
        query = (search_field.value or "").strip().lower()
        selected_platform = platform_dropdown.value
        selected_sort = sort_dropdown.value

        filtered = [
            g for g in all_games
            if (query in g.title.lower())
            and (selected_platform == "All" or g.platform == selected_platform)
        ]

        if selected_sort == "Most Played":
            filtered.sort(key=lambda g: g.minutes_played, reverse=True)
        elif selected_sort == "Least Played":
            filtered.sort(key=lambda g: g.minutes_played)
        elif selected_sort == "A - Z":
            filtered.sort(key=lambda g: g.title.lower())

        games_grid.controls = [create_game_card(g, open_edit_dialog) for g in filtered]
        total_mins = sum(g.minutes_played for g in filtered)
        total_hrs = total_mins // 60
        total_games_text.value = f"Showing {len(filtered)} games • {total_hrs:,} total hrs"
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

    add_button = ft.Button(
        content="Add Game",
        icon=ft.Icons.ADD,
        height=45,
        on_click=open_add_dialog,
    )

    sync_button = ft.Button(
        content="Sync Steam",
        icon=ft.Icons.REFRESH,
        height=45,
        on_click=handle_steam_sync,
    )

    show_hidden_switch = ft.Switch(
        label="Show Hidden",
        value=False,
        on_change=lambda e: reload_and_refresh()
    )

    toolbar = ft.Row(
        spacing=12,
        controls=[search_field, platform_dropdown, sort_dropdown, show_hidden_switch, add_button, sync_button],
        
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