from collections import defaultdict
import json
from rpgdialogue import CharGraph
from rpgraph import MapGraph, MapNode, QuestGraph, QuestNode

# Load map, quests, and dialogue graphs
map_graph = MapGraph("world_map.json")
quest_graph = QuestGraph("quests.json")
char_dialogue = CharGraph("dialogue.json")

# Load crafting recipes
with open("resources/crafting.json", "r") as file:
    crafting_recipes = json.load(file)

# Load translation dictionary
with open("resources/translation.json", "r") as file:
    translate = json.load(file)

# Initialize quest status hash table
quest_status = {}
for quest in quest_graph.get_quests():
    quest_status[quest] = "hidden"

# Create player info dictionary
player_info = {
    "location": map_graph.get_start_location(),
    "quest_status": quest_status,
    "inventory": defaultdict(int),
}


def build_room(room_id):
    build_node = map_graph.get_room(room_id)
    print("\n-----------------------")
    print("Location: " + build_node.get_name())
    print(build_node.get_property("description"))
    characters = build_node.get_property("characters")
    items = build_node.get_property("items")
    if characters:
        print("Characters:")
        for character in characters:
            print(" - " + translate.get(character, character))
    if items:
        print("Items:")
        for item in items:
            print(" - " + translate.get(item, item))
    print("Exits:")
    for idx, room in enumerate(list(build_node.get_neighbors())):
        print(f" {idx + 1}. {map_graph.get_room(room).get_name()}")
    print("-----------------------")


def handle_go(action_tokens):
    if not action_tokens:
        print("Go where? Type 'go [exit number]'")
        return
    try:
        exit_idx = int(action_tokens[0]) - 1
    except ValueError:
        print("Please enter a valid exit number.")
        return

    current_room = map_graph.get_room(player_info["location"])
    neighbors = list(current_room.get_neighbors())
    if 0 <= exit_idx < len(neighbors):
        target_room_id = neighbors[exit_idx]
        target_room = map_graph.get_room(target_room_id)
        # Check for locked room property
        if target_room.get_property("locked"):
            required_key = target_room.get_property("required_key")
            if player_info["inventory"].get(required_key, 0) <= 0:
                print(f"The path to {target_room.get_name()} is locked! You need: {translate.get(required_key, required_key)}")
                return
            else:
                print(f"You unlocked {target_room.get_name()} using {required_key}!")
        player_info["location"] = target_room_id
        build_room(player_info["location"])
    else:
        print("Invalid exit number!")


def handle_chat(action_tokens):
    if not action_tokens:
        print("Chat with whom? Type 'chat [character name]'")
        return

    char_input = action_tokens[0].lower()
    current_room = map_graph.get_room(player_info["location"])
    present_characters = current_room.get_property("characters")

    # Resolve input name against character IDs or translated display names
    target_char_id = None
    for char_id in present_characters:
        if (
            char_input == char_id.lower()
            or char_input == translate.get(char_id, "").lower()
        ):
            target_char_id = char_id
            break

    if not target_char_id:
        print(f"There is no one named '{action_tokens[0]}' here.")
        return

    # Start dialogue loop
    npc_graph = char_dialogue.get_character(target_char_id)
    current_node_id = npc_graph.start_node
    in_dialogue = True
    while in_dialogue:
        # 1. Apply node-level triggers immediately
        npc_graph.apply_triggers(current_node_id, player_info)

        # 2. Get valid options filtered by prerequisites
        node = npc_graph.dialogue_nodes[current_node_id]
        print(f"\n{node.text}")
        valid_options = []
        for option in node.options:
            props = option.get("properties", {})
            # Check quest requirement
            if "required_quest" in props:
                req_q = props["required_quest"]
                if player_info["quest_status"].get(req_q) != "active":
                    continue
            # Check item requirement
            if "required_item" in props:
                req_i = props["required_item"]
                if player_info["inventory"].get(req_i, 0) <= 0:
                    continue
            valid_options.append(option)

        if not valid_options:
            print("(Conversation ended.)")
            break

        # 3. Print choices
        for idx, opt in enumerate(valid_options):
            print(f" {idx + 1}. {opt['text']}")

        # 4. Process choice selection
        choice_str = input("\nChoose an option: ").strip()
        try:
            choice_idx = int(choice_str) - 1
            if 0 <= choice_idx < len(valid_options):
                selected_option = valid_options[choice_idx]
                next_node = selected_option["next_node"]
                is_break = selected_option.get("properties", {}).get("break", False)
                if is_break:
                    # Save persistent conversation state for next time
                    npc_graph.start_node = next_node
                    in_dialogue = False
                    print("(Exited conversation.)")
                else:
                    current_node_id = next_node
            else:
                print("Invalid choice number. Try again.")
        except ValueError:
            print("Please type a valid option number.")

    # Refresh room display after exiting conversation
    build_room(player_info["location"])


def handle_craft(action_tokens):
    if not action_tokens:
        print("Craft what? Type 'craft [item_id]'")
        return

    item_id = "_".join(action_tokens).lower()
    if item_id not in crafting_recipes:
        print(f"Unknown recipe '{item_id}'. Available recipes: {', '.join(crafting_recipes.keys())}")
        return

    recipe = crafting_recipes[item_id]
    ingredients = recipe["ingredients"]  # dict of {item_id: required_qty}

    # Check if player has all required ingredients
    can_craft = True
    for ing_id, req_qty in ingredients.items():
        if player_info["inventory"].get(ing_id, 0) < req_qty:
            can_craft = False
            print(
                f"Missing ingredient: {ing_id} (Have:"
                f" {player_info['inventory'].get(ing_id, 0)}/{req_qty})"
            )

    if can_craft:
        # Deduct ingredients
        for ing_id, req_qty in ingredients.items():
            player_info["inventory"][ing_id] -= req_qty
        # Grant crafted item
        player_info["inventory"][item_id] += 1
        print(f"\nSuccessfully crafted 1x {item_id}!")
    else:
        print("Cannot craft item due to missing ingredients.")

def handle_get(action_tokens):
    if not action_tokens:
        print("Grab what? Type 'grab [item id]'")
    item_input = " ".join(action_tokens).lower()
    current_room = map_graph.get_room(player_info["location"])
    room_items = current_room.get_property("items")
    if not room_items:
        print("There are no items here to grab.")
        return

    # Resolve input name against item IDs or translated display names
    target_item_id = None
    for item_id in room_items:
        translated_name = translate.get(item_id, item_id).lower()
        if item_input == item_id.lower() or item_input == translated_name:
            target_item_id = item_id
            break

    if target_item_id:
        # 1. Remove from room inventory (set/list)
        room_items.remove(target_item_id)
        # 2. Add to player inventory in O(1) time
        player_info["inventory"][target_item_id] += 1
        # 3. Print confirmation message
        display_name = translate.get(target_item_id, target_item_id)
        print("\nYou picked up: " + display_name + "!")
    else:
        print("There is no '" + " ".join(action_tokens) + "' here to grab.")


def main():
    build_room(player_info["location"])
    gameloop = True
    while gameloop:
        user_input = input("\nWhat do you want to do? ").strip()
        if not user_input:
            continue
        tokens = user_input.split()
        cmd = tokens[0].lower()
        args = tokens[1:]

        if cmd == "help":
            print("\nCommands:")
            print(" go [number] - Move to an adjacent location")
            print(" chat [name] - Talk to a character in the room")
            print(" craft [item] - Craft an item using recipes")
            print(" grab  [item] - Get an item from the room")
            print(" inventory - Check your items")
            print(" quests - View active/completed quests")
            print(" quit - Exit game")
        elif cmd == "go":
            handle_go(args)
        elif cmd == "chat":
            handle_chat(args)
        elif cmd == "craft":
            handle_craft(args)
        elif cmd == "grab":
            handle_get(args)
        elif cmd == "inventory":
            print("\n--- Inventory ---")
            for item, qty in player_info["inventory"].items():
                if qty > 0:
                    print(f" {item}: {qty}")
        elif cmd == "quests":
            print("\n--- Quest Log ---")
            for qid, status in player_info["quest_status"].items():
                if status in ("active", "completed"):
                    print(f" [{status.upper()}] {quest_graph.get_name(qid)}")
        elif cmd == "quit":
            print("Goodbye!")
            gameloop = False
        else:
            print("Unknown command. Type 'help' for options.")


if __name__ == "__main__":
    main()