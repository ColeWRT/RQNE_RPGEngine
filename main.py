from rpgraph import MapNode, MapGraph, QuestNode, QuestGraph

def main():
    map = MapGraph("world_map.json")
    print(map)
    quests = QuestGraph("quests.json")
    print(quests)

if __name__ == "__main__":
    main()