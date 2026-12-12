"""Map projections retain the room's authored actions and saved-menu ownership."""
from types import SimpleNamespace

import pytest

from tests.test_tavern_renovations_runtime import _exec_definitions


MAP_SOURCE = "Utilities/General/Screens/OutdoorMap.rpy"


def menu_type():
    namespace = {}
    _exec_definitions("screens.rpy", {"MenuItem", "restore_menu_item_runtime"}, namespace)
    return namespace["MenuItem"], namespace["restore_menu_item_runtime"]


def map_runtime(code="StreetTavern"):
    menu_item, _ = menu_type()
    data = {}

    def room(key, **kwargs):
        result = SimpleNamespace(
            code_name=key, display_name=key, state={"visited": False},
            is_hidden=False, visible_exits=lambda: [], **kwargs,
        )
        data[key] = result
        return result

    current = room(code)
    rooms = SimpleNamespace(current=current, current_code=code, get=data.get)
    ui = SimpleNamespace(mode="scene", action_items=[], action_content=None, object_id="", overlay="")
    screens = {}
    namespace = {
        "rooms": rooms, "main_ui_runtime": ui,
        "event_runtime": SimpleNamespace(active_thread=None),
        "renpy": SimpleNamespace(get_screen=screens.get),
        "build_room_action_items": lambda current: [],
        "Notify": lambda hint: ("notify", hint),
        "NullAction": lambda: ("none",),
        "forest_return_label_text": lambda: "Return to shed",
        "forest_return_target": lambda: "Shed",
        "forest_after_dusk": lambda: False,
    }
    _exec_definitions(MAP_SOURCE, {
        "OUTDOOR_MAP_ROOMS", "OUTDOOR_MAP_PINS", "OUTDOOR_MAP_BOUNDARIES", "OUTDOOR_MAP_UNBUILT",
        "outdoor_map_routes", "outdoor_map_markers",
    }, namespace)
    return SimpleNamespace(
        menu=menu_item, namespace=namespace, rooms=rooms, ui=ui,
        room=room, screens=screens, current=current,
        routes=namespace["outdoor_map_routes"], markers=namespace["outdoor_map_markers"],
    )


def test_pin_reuses_the_exact_action_without_charging_or_running_it_during_render():
    runtime = map_runtime()
    effects = []
    action = [lambda: effects.append("charge exit minutes"), lambda: effects.append("jump destination")]
    movement = runtime.menu("To market", action, destination="MarketPlace")
    interaction = runtime.menu("Examine sign", object())
    runtime.ui.action_items = [interaction, movement]
    runtime.room("MarketPlace")

    name, routes = runtime.routes()
    assert name == "town"
    assert list(routes) == ["MarketPlace"]
    assert routes["MarketPlace"] is movement
    assert routes["MarketPlace"].action is action
    assert effects == []
    for step in routes["MarketPlace"].action:
        step()
    assert effects == ["charge exit minutes", "jump destination"]


@pytest.mark.parametrize("mode", ["event", "talk", "fight", "mc", "dog", "werecat", "tavern"])
def test_events_dialogues_and_cards_never_acquire_map_actions(mode):
    runtime = map_runtime()
    runtime.ui.action_items = [runtime.menu("Market", object(), "MarketPlace")]
    runtime.ui.mode = mode
    assert runtime.routes() is None


@pytest.mark.parametrize("field", ["action_content", "object_id", "overlay"])
def test_nested_menu_or_overlay_keeps_ownership(field):
    runtime = map_runtime()
    runtime.ui.action_items = [runtime.menu("Market", object(), "MarketPlace")]
    setattr(runtime.ui, field, "owned context")
    assert runtime.routes() is None


@pytest.mark.parametrize("screen", ["choice", "say"])
def test_native_interactions_hide_map_controls(screen):
    runtime = map_runtime()
    runtime.ui.action_items = [runtime.menu("Market", object(), "MarketPlace")]
    runtime.screens[screen] = SimpleNamespace(scope={"what": "Scene paragraph"})
    assert runtime.routes() is None


def test_active_story_and_indoor_rooms_keep_their_normal_panels():
    runtime = map_runtime()
    runtime.ui.action_items = [runtime.menu("Market", object(), "MarketPlace")]
    runtime.namespace["event_runtime"].active_thread = object()
    assert runtime.routes() is None
    runtime.namespace["event_runtime"].active_thread = None
    runtime.rooms.current_code = "TavernKitchen"
    assert runtime.routes() is None


def test_legacy_save_resolves_only_saved_visible_exit_captions():
    runtime = map_runtime()
    old_action = object()
    old_item = SimpleNamespace(caption="To market", action=old_action)
    runtime.current.exits = [SimpleNamespace(label="To market", target="MarketPlace")]
    runtime.current.visible_exits = lambda: runtime.current.exits
    runtime.ui.action_items = [old_item]
    assert runtime.routes()[1]["MarketPlace"] is old_item
    assert runtime.routes()[1]["MarketPlace"].action is old_action
    runtime.ui.action_items = [SimpleNamespace(caption="Back", action=object())]
    assert runtime.routes() is None


def test_saved_menu_prevents_hidden_or_unoffered_quest_routes_from_being_invented():
    runtime = map_runtime()
    runtime.room("BeckyHomeFront")
    runtime.current.visible_exits = lambda: [SimpleNamespace(label="Visit Becky", target="BeckyHomeFront")]
    runtime.ui.action_items = [runtime.menu("Examine sign", object())]
    assert runtime.routes() is None


def test_forest_return_preserves_its_special_call_and_actual_origin():
    runtime = map_runtime("ForestLake")
    special_call = object()
    origin = runtime.room("Shed")
    item = runtime.menu("Return to shed", special_call, "Shed")
    runtime.ui.action_items = [item]
    name, routes = runtime.routes()
    assert name == "forest"
    assert routes["Shed"].action is special_call
    markers = runtime.markers(name, routes)
    assert [(row["code"], row["caption"]) for row in markers if row["code"] == "Shed"] == [("Shed", item.caption)]
    assert not origin.state["visited"]


def test_legacy_dusk_return_keeps_forced_town_destination():
    runtime = map_runtime("Forest")
    runtime.namespace["forest_after_dusk"] = lambda: True
    item = SimpleNamespace(caption="Вернуться к трактиру", action=object())
    runtime.ui.action_items = [item]
    assert runtime.routes()[1]["StreetTavern"] is item


def test_discovery_uses_room_state_and_available_menu_without_new_flags():
    runtime = map_runtime("Forest")
    runtime.room("ForestSpring")
    lake = runtime.room("ForestLake")
    cave = runtime.room("ForestCave")
    cave.is_hidden = True
    item = runtime.menu("Spring", object(), "ForestSpring")
    runtime.ui.action_items = [item]
    name, routes = runtime.routes()
    codes = lambda: {row["code"] for row in runtime.markers(name, routes) if row["code"] != "ForestStoneCircle"}
    assert codes() == {"Forest", "ForestSpring"}
    lake.state["visited"] = True
    cave.state["visited"] = True
    assert codes() == {"Forest", "ForestSpring", "ForestLake"}
    assert "ForestStoneCircle" not in codes()


def test_new_destinations_survive_without_a_painted_pin():
    runtime = map_runtime()
    item = runtime.menu("New road", object(), "NewRoad")
    runtime.ui.action_items = [item]
    assert runtime.routes()[1]["NewRoad"] is item
    assert "NewRoad" not in runtime.namespace["OUTDOOR_MAP_PINS"]["town"]


def test_menu_metadata_roundtrips_and_accepts_two_argument_old_save_reducers():
    item_class, restore = menu_type()
    action = object()
    old = restore("Old save", action)
    assert old.destination == ""
    new = item_class("Market", action, "MarketPlace")
    constructor, arguments = new.__reduce__()
    loaded = constructor(*arguments)
    assert (loaded.caption, loaded.action, loaded.destination) == ("Market", action, "MarketPlace")
    legacy = object.__new__(item_class)
    legacy.__setstate__({"caption": "Older save", "action": action})
    assert legacy.destination == ""


def test_city_forest_link_reuses_discovery_gate_and_departure_call():
    runtime = map_runtime()
    forest = runtime.room("Forest")
    first_visit = [True]
    forest.is_first_visit = lambda: first_visit[0]
    runtime.current.visible_game_items = lambda: []
    runtime.namespace.update({
        "MenuItem": runtime.menu,
        "SetDict": lambda *args: ("set origin", args),
        "Call": lambda *args: ("call", args),
    })
    _exec_definitions("Forest/Forest.rpy", {"travel_to_forest_actions"}, runtime.namespace)
    _exec_definitions("Town/StreetTavern.rpy", {"street_tavern_action_items"}, runtime.namespace)
    assert runtime.namespace["street_tavern_action_items"]() == []
    first_visit[0] = False
    items = runtime.namespace["street_tavern_action_items"]()
    assert len(items) == 1
    assert items[0].destination == "Forest"
    assert items[0].action[0] == ("set origin", (forest.state, "return_target", "StreetTavern"))
    assert items[0].action[1] == ("call", ("TravelToForest",))


def test_locked_area_click_only_explains_gate_and_unlock_uses_existing_action():
    runtime = map_runtime("ArtisansQuarter")
    target = runtime.room("NobilityQuarters")
    exit_obj = SimpleNamespace(target="NobilityQuarters", label="Noble quarter")
    runtime.current.exits = [exit_obj]
    runtime.current.visible_exits = lambda: []
    item = runtime.menu("Return", object(), "StreetTavern")
    runtime.ui.action_items = [item]
    _, routes = runtime.routes()
    marker = next(row for row in runtime.markers("town", routes) if row["code"] == "NobilityQuarters")
    assert marker["status"] == "locked"
    assert marker["action"] == ("notify", marker["hint"])
    assert not target.state["visited"]
    # A newly fulfilled authored condition supplies the actual exit and action.
    runtime.current.visible_exits = lambda: [exit_obj]
    movement = runtime.menu(exit_obj.label, object(), exit_obj.target)
    runtime.ui.action_items.append(movement)
    marker = next(row for row in runtime.markers("town", runtime.routes()[1]) if row["code"] == target.code_name)
    assert marker["status"] == "available"
    assert marker["action"] is movement.action


def test_stale_saved_route_cannot_bypass_a_now_locked_room():
    runtime = map_runtime()
    target = runtime.room("MarketPlace")
    target.is_locked = True
    movement = runtime.menu("Market", object(), "MarketPlace")
    runtime.ui.action_items = [movement]
    marker = next(row for row in runtime.markers("town", runtime.routes()[1]) if row["code"] == "MarketPlace")
    assert marker["status"] == "locked"
    assert marker["action"] != movement.action
    assert marker["action"][0] == "notify"


def test_unbuilt_ruins_are_a_locked_information_pin_until_a_room_exists():
    runtime = map_runtime("Forest")
    marker = next(row for row in runtime.markers("forest", {}) if row["code"] == "ForestStoneCircle")
    assert marker["status"] == "locked"
    assert marker["action"] == ("notify", marker["hint"])
    assert runtime.rooms.get("ForestStoneCircle") is None


def test_old_saved_exit_rechecks_its_current_story_gate_before_travel():
    runtime = map_runtime("ArtisansQuarter")
    runtime.room("NobilityQuarters")
    runtime.current.exits = [SimpleNamespace(label="Noble quarter", target="NobilityQuarters")]
    runtime.current.visible_exits = lambda: []
    old_item = SimpleNamespace(caption="Noble quarter", action=object())
    runtime.ui.action_items = [old_item]
    routes = runtime.routes()[1]
    assert routes["NobilityQuarters"] is old_item
    marker = next(row for row in runtime.markers("town", routes) if row["code"] == "NobilityQuarters")
    assert marker["status"] == "locked"
    assert marker["action"][0] == "notify"
