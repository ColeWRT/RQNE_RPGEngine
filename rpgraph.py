# Import JSON for graph construction parsing
import json

class Node:
    # Initializes a node for a simple graph
    # Gives each node a string ID and a set of neigbors
    # Dictionary adjacency list is not necessary since edges will be unweighted
    # Set gives O(1) time complexity for adding, removing and parsing neighbors
    def __init__(self, node_id: str, neighbors : set = set()):
        self.node_id = node_id
        self.neighbors = neighbors

    # Magic methods
    def __str__(self):
        return self.node_id + ":" + str(self.neighbors)

    # Class methods
    def get_id(self):
        return self.node_id

    def get_neighbors(self):
        return self.neighbors

class MapNode(Node):
    # Expands on basic Node class to include location name and room properties
    def __init__(self, room_id: str, neighbors : set = set(), location_name: str = "Empty Room", properties: dict = {}):
        super().__init__(room_id, neighbors)
        self.name = location_name
        self.properties = properties
        # Convert all properties stored as lists (JSON default) to sets for O(1) access complexity
        for key, property in properties.items():
            if type(property) is list:
                properties[key] = set(property)

    # Magic Methods
    def __str__(self):
        return self.node_id + ":\n\tneighbors: " + str(self.neighbors) + "\n\tlocation_name: " + self.name + "\n\tproperties:\n\t\t" + "\n\t\t".join(f"{key}: {value}" for key, value in self.properties.items())

    # Helper functions
    def get_name(self): # Get readable name of the location
        return self.name

    def get_description(self): # Get readable description of the location
        return self.properties["description"]

    def is_reachable(self, destination_id : str):
        return destination_id in self.neighbors

    def get_property(self, property_name: str): # Get the value of a specific property of the location, if it exists
        return self.properties.get(property_name, None)

    def set_property(self, property_name: str, property_value): # Set the value of a specific property of the location, if it exists
        if property_name in self.properties.keys():
            self.properties[property_name] = property_value
            return property_value
        return None

    def get_item(self, item_name: str): # Pull an item from the location's inventory, if it exists
        if item_name in self.properties.get("items", {}):
            self.properties["items"].remove(item_name)
            return item_name
        return None

class MapGraph:
    def __init__(self, map_file : str):
        self.map_nodes : dict = {}

        # Load map from JSON file into map_nodes dictionary
        with open("resources/"+map_file, "r") as file:
            for room_id, data in json.load(file).items():
                # Create map node for each room id
                self.add_room(room_id, set(data["neighbors"]), data["name"], data["properties"])

    def __str__(self):
        return "\n".join(str(value) for key, value in self.map_nodes.items())

    def add_room(self, id : str, neighbors : set, name : str, properties : dict):
        self.map_nodes[id] = MapNode(id, neighbors, name, properties)

    def get_room(self, room_id : str):
        return self.map_nodes[room_id]

class QuestNode(Node):
    # Expands on basic Node class to include quest name and quest completion status
    def __init__(self, quest_id: str, quest_name : str, prerequisites : set = set()):
        super().__init__(quest_id, prerequisites)
        self.name = quest_name

    def get_prerequisites(self):
        return self.prerequisites
        
class QuestGraph:
    # can read from a json file to create a graph of QuestNodes
    def __init__(self, quest_file : str):
        self.quest_nodes : dict = {}
         # Load quests from JSON file into quest_nodes dictionary
        with open("resources/"+quest_file, "r") as file:
            for quest_id, data in json.load(file).items():
                # Create map node for each room id
                self.add_quest(quest_id, set(data["name"]), data["prerequisites"])

    def add_quest(self, id : str, name : str, prerequisites : set = set()):
        self.quest_nodes[id] = QuestNode(id, name, prerequisites)
