# The map owns artwork and pin placement. Current room menus own every action.
init -5 python:
    OUTDOOR_MAP_ROOMS = {
        "StreetTavern": "town",
        "MarketPlace": "town",
        "ArtisansQuarter": "town",
        "NobilityQuarters": "town",
        "PortStreets": "town",
        "Forest": "forest",
        "ForestSpring": "forest",
        "ForestWaterfall": "forest",
        "ForestClearing": "forest",
        "ForestHiddenPath": "forest",
        "ForestLake": "forest",
        "ForestDarkWoods": "forest",
        "ForestCave": "forest",
        "BlackwoodRoad": "forest",
    }

    # Fractions of the painted image, independent of the display resolution.
    OUTDOOR_MAP_PINS = {
        "town": {
            "StreetTavern": (0.645, 0.315),
            "TavernMain": (0.700, 0.175),
            "MarketPlace": (0.460, 0.475),
            "GroceryStore": (0.355, 0.365),
            "BeckyHomeFront": (0.360, 0.235),
            "BeckyHome": (0.360, 0.235),
            "WineStore": (0.460, 0.325),
            "HunterClub": (0.550, 0.310),
            "CityGuard": (0.310, 0.590),
            "Church": (0.270, 0.150),
            "ArtisansQuarter": (0.800, 0.695),
            "StolyarWorkshop": (0.710, 0.585),
            "BarberShop": (0.810, 0.575),
            "DressShop": (0.905, 0.575),
            "NobilityQuarters": (0.850, 0.480),
            "NostarHouse": (0.800, 0.390),
            "TieflingHouse": (0.952, 0.380),
            "PortStreets": (0.670, 0.875),
            "EllonaTemple": (0.570, 0.675),
            "Forest": (0.075, 0.860),
        },
        "forest": {
            "Forest": (0.160, 0.550),
            "ForestSpring": (0.190, 0.740),
            "ForestWaterfall": (0.430, 0.165),
            "ForestClearing": (0.445, 0.790),
            "ForestHiddenPath": (0.260, 0.295),
            "ForestLake": (0.175, 0.160),
            "ForestDarkWoods": (0.585, 0.210),
            "ForestCave": (0.730, 0.180),
            "BlackwoodRoad": (0.855, 0.625),
            "ForestStoneCircle": (0.480, 0.475),
            "StreetTavern": (0.095, 0.925),
            "TavernMain": (0.095, 0.925),
            "TavernMyRoom": (0.095, 0.925),
            "Shed": (0.095, 0.925),
        },
    }
    OUTDOOR_MAP_UNBUILT = {
        "ForestStoneCircle": ("Неизвестные руины", "Путь к этим руинам ещё не открыт."),
    }
    OUTDOOR_MAP_BOUNDARIES = ("StreetTavern", "TavernMain", "TavernMyRoom", "Shed")

    def outdoor_map_routes():
        """Project the exact live menu; never synthesize a travel action."""
        room = rooms.current
        map_name = OUTDOOR_MAP_ROOMS.get(str(rooms.current_code or ""), "")
        if not map_name or room is None or main_ui_runtime.mode != "scene":
            return None
        if main_ui_runtime.action_content or main_ui_runtime.object_id or main_ui_runtime.overlay:
            return None
        if event_runtime.active_thread is not None or renpy.get_screen("choice") is not None:
            return None
        say = renpy.get_screen("say")
        if say is not None and say.scope.get("what", ""):
            return None

        items = list(main_ui_runtime.action_items or [])
        if not items:
            items = build_room_action_items(room)
        # Older saves have two-field MenuItems. Recognize their authored exits
        # without rebuilding actions. Markers recheck the current access gates.
        legacy_targets = {exit_obj.label: exit_obj.target for exit_obj in getattr(room, "exits", [])}
        if map_name == "forest" and rooms.current_code != "BlackwoodRoad":
            legacy_targets[forest_return_label_text()] = forest_return_target()
            if forest_after_dusk():
                legacy_targets["Вернуться к трактиру"] = "StreetTavern"
        routes = {}
        for item in items:
            target = str(getattr(item, "destination", "") or legacy_targets.get(item.caption, ""))
            if target:
                routes[target] = item
        if not routes:
            return None
        return map_name, routes

    def outdoor_map_markers(map_name, routes):
        markers = []
        current_room = rooms.current
        declared_targets = {exit_obj.target for exit_obj in getattr(current_room, "exits", [])}
        visible_targets = {exit_obj.target for exit_obj in current_room.visible_exits()}
        for code, position in OUTDOOR_MAP_PINS[map_name].items():
            room = rooms.get(code)
            if room is None:
                if code in OUTDOOR_MAP_UNBUILT:
                    caption, hint = OUTDOOR_MAP_UNBUILT[code]
                    markers.append({
                        "code": code, "position": position, "caption": caption,
                        "status": "locked", "hint": hint, "action": Notify(hint),
                    })
                continue
            if bool(room.is_hidden):
                continue
            current = code == rooms.current_code
            available = code in routes
            locked = bool(getattr(room, "is_locked", False)) or (
                code in declared_targets and code not in visible_targets
            )
            if map_name == "forest" and code in OUTDOOR_MAP_BOUNDARIES and not available:
                continue
            if not current and not available and not locked and not bool(room.state.get("visited", False)):
                continue
            caption = str(room.display_name or code)
            if map_name == "forest" and code in OUTDOOR_MAP_BOUNDARIES:
                caption = str(routes[code].caption)
            if current:
                status, hint, action = "current", "Вы здесь", NullAction()
            elif locked:
                status = "locked"
                hint = "Доступ пока закрыт. Откройте путь по сюжету или выполните условия места."
                action = Notify(hint)
            elif available:
                status, hint, action = "available", routes[code].caption, routes[code].action
            else:
                status = "route"
                hint = "Сейчас нет прямого перехода. Пройдите через соединяющие места."
                action = Notify(hint)
            markers.append({
                "code": code, "position": position, "caption": caption,
                "status": status, "hint": hint, "action": action,
            })
        return markers

screen outdoor_map_panel(room_name, desc, map_name, routes):
    default _pressed_code = ""
    default _pressed_action = None
    $ _panel_width = int((config.screen_width - 36) * 0.72)
    $ _panel_height = max(360, int(config.screen_height) - int(getattr(gui, "textbox_height", 278))) - 24
    $ _map_height = max(100, min(int(_panel_width * 941.0 / 1672.0), _panel_height - 176))
    $ _map_width = int(_map_height * 1672.0 / 941.0)
    $ _map_left = (_panel_width - _map_width) // 2
    $ _pin_text_size = max(12, min(19, int(config.screen_width / 100)))
    $ _markers = outdoor_map_markers(map_name, routes)

    vbox:
        xsize _panel_width
        ysize _panel_height
        spacing 8
        hbox:
            xfill True
            text ("ГОРОД" if map_name == "town" else "ЛЕС И БЛЭКВУД") size 22 color "#d4b978"
            null width 20
            text room_name size 20 color "#f3ead7"

        fixed:
            xsize _panel_width
            ysize _map_height
            add Transform("images/maps/" + map_name + ".webp", xysize=(_map_width, _map_height)) xpos _map_left
            for _marker in _markers:
                $ _code = _marker["code"]
                $ _position = _marker["position"]
                $ _status = _marker["status"]
                $ _caption = _marker["caption"]
                $ _current = _status == "current"
                $ _locked = _status == "locked"
                $ _pressed = _pressed_code == _code
                textbutton (("• " if _current else "") + _caption + ("\n{size=11}ЗАКРЫТО{/size}" if _locked else "")):
                    id ("outdoor_map_" + _code)
                    alt (("Вы здесь. " if _current else "Доступ закрыт. " if _locked else "") + _caption)
                    xpos _map_left + int(_map_width * _position[0])
                    ypos int(_map_height * _position[1])
                    xanchor 0.5
                    yanchor 0.5
                    xmaximum max(100, int(_map_width * 0.22))
                    style ("outdoor_map_locked_pin" if _locked else "outdoor_map_pin")
                    text_style "outdoor_map_pin_text"
                    text_size _pin_text_size
                    text_color ("#e9ccba" if _locked else "#b8c0b3" if _status == "route" else "#f5ecd7")
                    text_insensitive_color ("#fff5d8" if _pressed or _current else "#c0c7b5")
                    background Solid("#382a25e8" if _locked else "#29332de0" if _status == "route" else "#16251de8")
                    hover_background Solid("#714334f5" if _locked else "#475448f5" if _status == "route" else "#4b5d36f5")
                    insensitive_background Solid("#a54f39" if _pressed and _locked else "#bc9145" if _pressed else "#182119b8")
                    selected _current
                    sensitive not _current and _pressed_action is None
                    tooltip _marker["hint"]
                    action [
                        SetLocalVariable("_pressed_code", _code),
                        SetLocalVariable("_pressed_action", _marker["action"]),
                    ]

        # Render click feedback once before executing the original room action.
        if _pressed_action is not None:
            timer 0.12 action [
                SetLocalVariable("_pressed_code", ""),
                SetLocalVariable("_pressed_action", None),
                _pressed_action,
            ]

        # A newly authored exit remains usable before it receives painted pins.
        for _target, _route in routes.items():
            if _target not in OUTDOOR_MAP_PINS[map_name]:
                textbutton _route.caption:
                    style "mui_action_button"
                    text_style "mui_action_button_text"
                    action _route.action

        frame:
            xfill True
            yfill True
            yminimum 80
            padding (14, 10)
            background Solid("#151b17")
            vbox:
                spacing 6
                $ _map_tooltip = GetTooltip()
                text (_map_tooltip or "Выберите доступное место на карте.") size 17 color "#d4b978"
                viewport:
                    xfill True
                    yfill True
                    mousewheel True
                    draggable True
                    text desc size 19 color "#e2dfd4"

style outdoor_map_pin is button:
    padding (9, 6)
    background Solid("#16251de8")
    hover_background Solid("#4b5d36f5")
    insensitive_background Solid("#182119b8")
    selected_insensitive_background Solid("#9b7832ed")

style outdoor_map_pin_text is button_text:
    color "#f5ecd7"
    hover_color "#ffffff"
    insensitive_color "#c0c7b5"
    selected_insensitive_color "#fff5d8"
    text_align 0.5
    outlines [(1, "#101810", 0, 0)]

style outdoor_map_locked_pin is outdoor_map_pin:
    hover_background Solid("#714334f5")
