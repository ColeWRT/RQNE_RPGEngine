import json

class DialogueNode:
    # Initialize with fields from JSON schema
    def __init__(self, node_id : str, text : str, triggers : dict, options : list):
        self.node_id = node_id
        self.text = text
        self.triggers = triggers
        self.options = options


class DialogueGraph:
    # Initialize from JSON file
    def __init__(self, dialogue_file : str, character_id : str):
        self.start_node : str = ""
        self.dialogue_nodes = {}

        # Load quests from JSON file into quest_nodes dictionary
        with open("resources/"+dialogue_file, "r") as file:
            dialogue_dict = json.load(file)["dialogue"][character_id]

        self.start_node = dialogue_dict["start_node"]
        for node_id, data in dialogue_dict["nodes"].items():
            # Create dialogue node for each id
            self.add_dialogue_node(node_id, data["text"], data["triggers"], data["options"])

    def add_dialogue_node(self, node_id : str, text: str, triggers: dict, options: list):
        self.dialogue_nodes[node_id] = DialogueNode(node_id, text, triggers, options)

    # Navigation Methods:
    def apply_triggers(self, node_id : str, player_info : dict):
        for key, value in self.dialogue_nodes[node_id].triggers.items():
            if key == "complete_quest" and player_info["quest_status"][value] == "active":
                player_info["quest_status"][value] = "completed"
            elif key == "activate_quest":
                player_info["quest_status"][value] = "active"
            elif key == "give_item":
                player_info["inventory"][value] += 1
            elif key == "take_item" and player_info["inventory"][value] > 0:
                player_info["inventory"][value] -= 1

    def print_node(self, node_id : str, player_info : dict):
        node = self.dialogue_nodes[node_id]
        return_string = node.text + "\n\n---\n\n"
        for index, option in enumerate(node.options):
            if "required_quest" in option["properties"]:
                if not option["properties"]["required_quest"] in player_info["active_quests"]:
                    continue
            if "required_item" in option["properties"]:
                if not option["properties"]["required_item"] in player_info["inventory"]:
                    continue
            return_string += str(index+1) + ". " + option["text"]
        
class CharGraph:
    def __init__(self, dialogue_file : str):
        self.character_dict = {}

        with open("resources/" + dialogue_file, "r") as file:
            dialogue_dict = json.load(file)
    
        for character in dialogue_dict["dialogue"]:
            self.character_dict[character] = DialogueGraph(dialogue_file, character)

    def get_character(self, target_char):
        return self.character_dict[target_char]
