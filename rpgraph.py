# Import JSON for graph construction parsing
# Import collections defaultdict for degree counting for Kahn's
import json
from collections import defaultdict, deque

class Node:
    # Initializes a node for a simple graph
    # Gives each node a string ID and a set of neigbors
    # Dictionary adjacency list is not necessary since edges will be unweighted
    # Set gives O(1) time complexity for adding, removing and parsing neighbors
    def __init__(self, node_id: str, neighbors : set = None):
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
    def __init__(self, room_id: str, neighbors : set = None, location_name: str = "Empty Room", properties: dict = None):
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
        self.start_location = ""
        self.map_nodes : dict = {}

        # Load map from JSON file into map_nodes dictionary
        with open("resources/"+map_file, "r") as file:
            mapdict = json.load(file)
            self.start_location = mapdict["start_room"]
            for room_id, data in mapdict["rooms"].items():
                # Create map node for each room id
                self.add_room(room_id, set(data["neighbors"]), data["name"], data["properties"])

        # Checks on Map Structure
        if self.has_islands():
            raise ValueError("Isolated islands detected in " + map_file + "!")
        if not self.is_bidirectional():
            raise ValueError("Directed edges detected in " + map_file + "!")

    
    def add_room(self, id : str, neighbors : set, name : str, properties : dict):
            self.map_nodes[id] = MapNode(id, neighbors, name, properties)

    # STR method for manual debugging
    def __str__(self):
        return "\n".join(str(value) for key, value in self.map_nodes.items())

    # BFS Island Detection methods
    def has_islands(self):
        # handle empty map
        if not self.map_nodes:
            return False

        # Select start node and set up frontier/visited
        start_node = list(self.map_nodes.keys())[0]
        frontier = deque([start_node])
        visited = set()

        while frontier:
            # Get node from frontier
            curr_node = frontier.popleft()

            # Check for already visited, skip if true
            if curr_node in visited:
                continue
            visited.add(curr_node)

            # Add neighbors of curr_node to frontier 
            for neighbor_node in self.map_nodes[curr_node].neighbors:
                if neighbor_node in self.map_nodes:
                    if neighbor_node not in visited:
                        frontier.append(neighbor_node)
                else:
                    raise ValueError("Reference to nonexistent neighbor!")

        return len(visited) != len(self.map_nodes)

    # Bidirectional Verification
    def is_bidirectional(self):
        for room_id, node in self.map_nodes.items():
                for neighbor_id in node.neighbors:
                    if neighbor_id not in self.map_nodes:
                        return False
                    neighbor_node = self.get_room(neighbor_id)
                    if (room_id not in neighbor_node.neighbors):
                        return False
        return True

    # Get Room helper function
    def get_room(self, room_id : str):
        return self.map_nodes[room_id]

    def get_start_location(self):
        return self.start_location



# QUEST NODE AND GRAPH

class QuestNode(Node):
    # Expands on basic Node class to include quest name and quest completion status
    def __init__(self, quest_id: str, quest_name : str, prerequisites : set = None):
        super().__init__(quest_id, prerequisites)
        self.name = quest_name
        self.prerequisites = self.neighbors # Alias for clarity

    # STR method for manual debugging
    def __str__(self):
        return self.node_id + ": {\n\tName: " + self.name + "\n\tPrerequisites: " + str(self.neighbors) + "\n}"

    def get_prerequisites(self):
        return self.prerequisites

    def get_name(self): 
        return self.name
        
class QuestGraph:
    # can read from a json file to create a graph of QuestNodes
    def __init__(self, quest_file : str):
        self.quest_nodes : dict = {}

        # Load quests from JSON file into quest_nodes dictionary
        with open("resources/"+quest_file, "r") as file:
            for quest_id, data in json.load(file)["quests"].items():
                # Create quest node for each id
                self.add_quest(quest_id, data["name"], set(data["prerequisites"]))

        # Check for cycles upon initialization, guarentee graph is safe
        if self.detect_cycles():
            raise ValueError("Cyclic dependency in " + quest_file + "!")

    # initialization helper fx
    def add_quest(self, id : str, name : str, prerequisites : set = None):
        self.quest_nodes[id] = QuestNode(id, name, prerequisites)

    # STR method for manual debugging
    def __str__(self) :
        return "\n".join(str(value) for key, value in self.quest_nodes.items())

    # Functions for Kahn's Cycle Detection
    def compute_degrees(self):
        degrees = defaultdict(int)

        for id, node in self.quest_nodes.items():
            # Call to degrees[node] to create an entry in degrees 
            # even if there are no incoming edges
            degrees[id] = len(node.prerequisites)
        
        return degrees

    def detect_cycles(self) : 
        visited = []
        degrees = self.compute_degrees()

        # The frontier should be initialized with nodes that have in-degree 0
        frontier = [node for node in degrees if degrees[node] == 0]

        while frontier:
            # Get operating_node from frontier and add to visited
            curr_node = frontier.pop()
            visited.append(curr_node)

            # Subtract 1 from in-degree of each node the operating_node points to
            for node in degrees.keys():
                if curr_node in self.quest_nodes[node].prerequisites:
                    degrees[node] -= 1
                    if degrees[node] == 0 and node not in visited:
                        frontier.append(node)

        # A cycle exists if less nodes were visited than exist nodes total.
        return len(visited) != len(self.quest_nodes)

    # additional functions
    def get_quests(self):
        return list(self.quest_nodes.keys())

    def get_name(self, qid):
        return self.quest_nodes[qid].name

    
