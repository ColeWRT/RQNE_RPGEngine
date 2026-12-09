import unittest 
from collections import defaultdict 
from rpgdialogue import CharGraph, DialogueGraph, DialogueNode

class TestRPGDialogue(unittest.TestCase):

    def setUp(self):
            """Sets up a fresh player_info dictionary before every test case runs."""
            self.player_info = {
                "location": "storeroom",
                "quest_status": {
                    "quest_001": "hidden",
                    "quest_002": "hidden"
                },
                "inventory": defaultdict(int)
            }

    # --- JSON PARSING TESTS ---

    def test_dialogue_json_parsing(self):
        """Verifies that dialogue.json loads into CharGraph and DialogueNode instances correctly."""
        char_graph = CharGraph("dialogue.json")

        # 1. Check character graph retrieval
        bea_graph = char_graph.get_character("bea")
        self.assertIsNotNone(bea_graph, "Character 'bea' should exist in dialogue.json")
        self.assertEqual(bea_graph.start_node, "01_greeting")

        # 2. Check node parsing and data types
        self.assertIn("01_greeting", bea_graph.dialogue_nodes)
        node = bea_graph.dialogue_nodes["01_greeting"]
        self.assertIsInstance(node.node_id, str)
        self.assertIsInstance(node.text, str)
        self.assertIsInstance(node.triggers, dict)
        self.assertIsInstance(node.options, list)
        self.assertGreater(len(node.options), 0, "01_greeting should have choice options")

    # --- TRIGGER APPLICATION TESTS ---

    def test_apply_triggers_activate_quest(self):
        """Verifies that apply_triggers updates quest_status from 'hidden' to 'active'."""
        char_graph = CharGraph("dialogue.json")
        bea_graph = char_graph.get_character("bea")

        # Node '02_warmwelcome' has trigger {"activate_quest": "quest_001"}
        self.assertEqual(self.player_info["quest_status"]["quest_001"], "hidden")
        bea_graph.apply_triggers("02_warmwelcome", self.player_info)
        self.assertEqual(
            self.player_info["quest_status"]["quest_001"],
            "active",
            "apply_triggers should change quest_001 status to 'active'"
        )

    def test_apply_triggers_complete_quest(self):
        """Verifies that apply_triggers updates quest_status to 'completed'."""
        char_graph = CharGraph("dialogue.json")
        bea_graph = char_graph.get_character("bea")

        # Manually inject a test node with a complete_quest trigger
        bea_graph.add_dialogue_node(
            node_id="test_finish",
            text="Thanks for helping!",
            triggers={"complete_quest": "quest_001"},
            options=[]
        )

        self.player_info["quest_status"]["quest_001"] = "active"
        bea_graph.apply_triggers("test_finish", self.player_info)
        self.assertEqual(
            self.player_info["quest_status"]["quest_001"],
            "completed",
            "apply_triggers should change quest_001 status to 'completed'"
        )

    def test_apply_triggers_give_and_take_item(self):
        """Verifies that give_item and take_item triggers update defaultdict inventory counts correctly."""
        char_graph = CharGraph("dialogue.json")
        bea_graph = char_graph.get_character("bea")

        # Manually inject a test node with give_item and take_item triggers
        bea_graph.add_dialogue_node(
            node_id="test_items",
            text="Here is your key, give me the note.",
            triggers={"give_item": "storeroom_key", "take_item": "callum_note"},
            options=[]
        )

        # Set initial inventory state
        self.player_info["inventory"]["callum_note"] = 1
        self.assertEqual(self.player_info["inventory"]["storeroom_key"], 0)

        # Execute triggers
        bea_graph.apply_triggers("test_items", self.player_info)

        # Assert inventory counts updated correctly
        self.assertEqual(self.player_info["inventory"]["storeroom_key"], 1)
        self.assertEqual(self.player_info["inventory"]["callum_note"], 0)