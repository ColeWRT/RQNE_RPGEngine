# RQNE_RPGEngine
Repository for the Regional Quest and Navigation Engine developed for CSE20312 Data Structures

End goal: Produce a text-adventure game engine that makes use of a custom Graph data structure, implemented in Python, to handle map navigation, quest dependencies, and NPC dialogue. Additional features include item obtaining and crafting.

Author: Cole Ude

Date: 12/09/2026

---
---

## Bootstrap Project:
Produce a DialogueNode and DialogueGraph quest that allow for easy navigation of NPC dialogue trees from within main.py, driven by player action. The classes should have the following attributes:
- DialogueGraph should be able to load all its information from a separate JSON file
    - No story data stored in the Python code
- DialogueGraph takes the form of a directed graph that allows for (escapeable) cycles but no islands.
- DialogueGraph can save the break point in the conversation when a player leaves (say, to go complete a quest)
- DialogueNodes should be able to gate player responses based on whether certain quests are completed or items are obtained.

In other words, from the Project Proposal:
- Build a custom DialogueTree / DialogueNode class loaded from JSON. Integrate a Hash Table trigger processor that evaluates node prerequisites (required_quest, requires_items) and executes state mutations (add_quest, complete_quest, add_inventory) in O(1) time.
- Concepts Demonstrated: Extends tree traversal mechanics (zyBook Ch 9) and hash table dictionary lookups (zyBook Ch 7) to drive the main player interaction loop.

---
---

## Files and Programs:
This project is composed of several main parts that were completed in stages. These parts are as follows:
- GitHub setup and Unittest Practice
    - Relevant files are stored in the unittest_practice folder. They are unrelated to the project as a whole and served as a way to familiarize myself with the unittest Python module.

- BOOTSTRAP PROJECT: rpgdialogue.py and rpgdialogue_test.py
    - This was the bootstrap project for this project, serving as a way to expand upon my existing knowledge of data structures and familiarize myself closely with a core element of my project. Backend, the dialogue system is responsible for handling quest completion, some item distribution, and quest assignment. It also maintains memory of where each NPC conversation was left off and keeps O(1) access complexity for a variety of properties by using a series of nested hash tables within each node. 
    - As my bootstrap project, the dialogue classes and the surrounding system in main.py proved to be an exercise in integrating two different data structures, connecting each node of a directed graph with a complex series of hash tables.
    - See more details regarding bootstrap subproject above. This was not the original bootstrap project, but as I began development I realized how core this part was to the project, and thus adjusted to make it more central in formality as well as in code.

- rpgraph.py and rpgraph_test.py
    - The classes and test file for Map and Quest Nodes and Graphs. This was initially intended as the bootstrap project, but they proved a bit too simple and the dialogue system proved a bit too interesting. RPGraph.py provides graph construction from schema JSON files and basic safety features (island detection for map, loop detection for quests). RPGraph_test.py makes sure these features are working (and also serves somewhat as verification for the world_map.json and quests.json files, though any problems caught by the test file would be caught first by RPGraph.py.)

- resources directory
    - Provides world_map.json, quests.json, and dialogue.json. All necessary files and the sort of "inputs" to the RQNE that make the game what it is. 
    - Each file has a custom JSON schema that is parsed by the initialization function of Map, Quest and Dialogue Graph classes.
    - The "testing_resources" subfolder contains intentionally broken copies of the main files that are used for unittesting

- main.py and utils.py
    - The keystone. Takes all the other parts of the project as loose data structures and binds them together into a storytelling game. 
    - Tracks player state through a set of internal hash tables for O(1) access complexity for any given detail (current location, active quests, etc.)
    - Takes a bunch of impressive backend code and actually makes it a game.

---
---

## Note on AI Use:
AI was used throughout the creation of this project for technical purposes only. All story text is concepted and written by me. 

The AI used was Gemini Notebook, provided by Professor Jay Brockman for the Data Structures class, and it was primarily used for sanity checking structural decisions and explaining bugs that happened to arise. It also found heavy use in developing the unittests for each custom class. The unittests are written perhaps 80-90% by AI, though looked over and verified by myself. 

At the very beginning of the project, GitHub Copilot was on in VSCode by accident. I deactivated it once I began using Gemini Notebook. I believe most of the code it contributed has been pruned over the course of the project, but there may still be some remenants. 
