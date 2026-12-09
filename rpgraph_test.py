#!/usr/bin/env python3

import unittest
from rpgraph import MapGraph, QuestGraph

class TestMapAndQuestGraphs(unittest.TestCase):
    def test_parse_map_json(self):
        map_graph = MapGraph("world_map.json")
        self.assertGreater(len(map_graph.map_nodes), 0)

        for room_id, node in map_graph.map_nodes.items():
            self.assertEqual(node.node_id, room_id)
            self.assertIsInstance(node.name, str)
            self.assertIsInstance(node.neighbors, set)
            self.assertIsInstance(node.properties, dict)

    # 
    def test_valid_bidirection_navigation(self):
        # Check world map for bidirectional navigation
        map_graph = MapGraph("world_map.json")
        self.assertTrue(map_graph.is_bidirectional())

        # Ensure that a non-bidirectional graph gets flagged
        # Tested using an intentionally broken copy of world_map.json
        with self.assertRaises(ValueError) as cm:
            map_graph = MapGraph("testing_resources/directed_map.json")
        # Verify it was actually the directed edges error
        self.assertIn("Directed edges", str(cm.exception))
        

    def test_BFS_island_detection(self):
        # Check world map, make sure it has no islands
        map_graph = MapGraph("world_map.json")
        self.assertFalse(map_graph.has_islands())

        # Test island detection with a broken copy of world_map.json
        with self.assertRaises(ValueError) as cm:
            map_graph = MapGraph("testing_resources/disconnected_map.json")
        # Verify it was actually the directed edges error
        self.assertIn("islands", str(cm.exception))

    def test_parse_quest_json(self):
        quest_graph = QuestGraph("quests.json")
        self.assertGreater(len(quest_graph.quest_nodes), 0)

        for quest_id, node in quest_graph.quest_nodes.items():
            self.assertEqual(node.node_id, quest_id)
            self.assertIsInstance(node.get_name(), str)
            self.assertIsInstance(node.get_prerequisites(), set)

    def test_quest_in_degrees(self):
        quest_graph = QuestGraph("quests.json")
        degrees = quest_graph.compute_degrees()

        for qid, qnode in quest_graph.quest_nodes.items():
            self.assertEqual(degrees[qid], len(qnode.prerequisites))

        # Simulate prerequisite completion and decrement in-degree
        for qid, qnode in quest_graph.quest_nodes.items():
            if len(qnode.prerequisites) > 0:
                initial_deg = degrees[qid]
                degrees[qid] -= 1
                self.assertEqual(degrees[qid], initial_deg-1)
                break

    def test_kahn_cycle_detect(self):
        # Check the world quest file for no cycles
        quest_graph = QuestGraph("quests.json")
        self.assertFalse(quest_graph.detect_cycles())

        # Test cycle detection on a broken copy of quests.json
        with self.assertRaises(ValueError) as cm:
            quest_graph = QuestGraph("testing_resources/cycle_quests.json")
        # Verify it was actually the directed edges error
        self.assertIn("Cyclic dependency", str(cm.exception))


if __name__ == "__main__":
    unittest.main()

    