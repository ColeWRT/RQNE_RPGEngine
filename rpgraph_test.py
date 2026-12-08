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
        map_graph = MapGraph("directed_map.json")
        self.assertFalse(map_graph.is_bidirectional())
        

    def test_BFS_island_detection(self):
        # Disconnected map reports islands
        map_graph = MapGraph("disconnected_map.json")
        self.assertTrue(map_graph.has_islands())

        # World map should not
        map_graph = MapGraph("world_map.json")
        self.assertFalse(map_graph.has_islands())


    def test_parse_quest_json(self):
        quest_graph = QuestGraph("quests.json")
        self.assertGreater(len(quest_graph.quest_nodes), 0)

        for quest_id, node in quest_graph.quest_nodes.items():
            self.assertEqual(node.node_id, quest_id)
            self.assertIsInstance(node.get_name(), str)
            self.assertIsInstance(node.get_prerequisites(), set)

    def test_quest_in_degreeS(self):
        quest_graph = QuestGraph("quests.json")
        degrees = quest_graph.computer_degrees()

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
        quest_graph = QuestGraph("cycle_quests.json")
        self.assertTrue(quest_graph.detect_cycles())

        quest_graph = QuestGraph("quests.json")
        self.assertFalse(quest_graph.detect_cycles())


if __name__ == "__main__":
    unittest.main()

    