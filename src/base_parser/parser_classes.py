from typing import Any

from src.constants import keywords as KW

def leading_spaces(text: str):
    return len(text) - len(text.lstrip(' '))

class Node:
    def __init__(self, data: str):
        self.data = data.strip().rstrip(":")
        self.starting_spaces = leading_spaces(data)
        self.children = []  # type: list[Node]

        if ":" in data.rstrip(":"):
            self.data = data.split(":")[0].strip()
            child_starting_spaces = self.starting_spaces+2
            child_node = child_starting_spaces * " " + data.split(":", 1)[1].strip()
            self.children.append(Node(child_node))

    def __repr__(self):
        return self.data


class HierarchicalAnchor:

    def __init__(self, node: Node):
        self.name = node.data.split(" at ")[0]  # type: str
        self.pos = node.data.split(" at ")[1] if " at " in node.data else ""  # type: str

        self.nospawn = False
        self.tprestriction = None  # type: HierarchicalTpRestriction | None
        self.refills = []  # type: list[HierarchicalRefill]

        self.doors = []  # type: list[HierarchicalDoor]
        self.states = []  # type: list[HierarchicalState]
        self.quests = []  # type: list[HierarchicalQuest]
        self.connections = []  # type: list[HierarchicalConnection]
        self.pickups = []  # type: list[HierarchicalPickup]

        for nc in node.children:
            if nc.data.startswith(KW.NOSPAWN):
                self.nospawn = True
            elif nc.data.startswith(KW.REFILL):
                self.refills.append(HierarchicalRefill(nc))
            elif nc.data.startswith(KW.TPRESTRICTION):
                self.tprestriction = HierarchicalTpRestriction(nc)
            elif nc.data.startswith(KW.DOOR):
                self.doors.append(HierarchicalDoor(nc))
            elif nc.data.startswith(KW.STATE):
                self.states.append(HierarchicalState(nc))
            elif nc.data.startswith(KW.PICKUP):
                self.pickups.append(HierarchicalPickup(nc))
            elif nc.data.startswith(KW.CONNECTION):
                self.connections.append(HierarchicalConnection(nc))
            elif nc.data.startswith(KW.QUEST):
                self.quests.append(HierarchicalQuest(nc))

    def __repr__(self):
        return self.name

    def to_dict(self):
        d = {'name': self.name.lstrip(KW.ANCHOR).lstrip()}  # type: dict[str, Any]
        if self.pos:
            d['pos'] = self.pos

        if self.nospawn:
            if not d.get('flags'):
                d['flags'] = set()
            d['flags'].add(KW.NOSPAWN)
        if self.tprestriction:
            d['tprestriction'] = self.tprestriction.to_dict()
        for refill in self.refills:
            if 'refills' not in d:
                d['refills'] = []
            d['refills'].append(refill.to_dict())
        for door in self.doors:
            if 'doors' not in d:
                d['doors'] = []
            d['doors'].append(door.to_dict())
        for state in self.states:
            if 'states' not in d:
                d['states'] = []
            d['states'].append(state.to_dict())
        for pickup in self.pickups:
            if 'pickups' not in d:
                d['pickups'] = []
            d['pickups'].append(pickup.to_dict())
        for connection in self.connections:
            if 'connections' not in d:
                d['connections'] = []
            d['connections'].append(connection.to_dict())
        for quest in self.quests:
            if 'quests' not in d:
                d['quests'] = []
            d['quests'].append(quest.to_dict())

        if 'flags' in d:
            d['flags'] = list(d['flags'])
        return d


class HierarchicalPath:
    def __init__(self, node: Node | None = None, path: str = ""):
        self.path = node.data if node else path

    def __repr__(self):
        return self.path

    @staticmethod
    def from_node(node: Node) -> list:
        paths = []
        base_path = node.data
        if node.children:
            for nc in node.children:
                for subpath in HierarchicalPath.from_node(nc):
                    paths.append(subpath.path + ", " + base_path)
        else:
            paths.append(base_path)

        unfolded_paths = []
        for p in paths:
            if ' OR ' in p:
                *mandatory, pick_one = p.split(", ")
                for opt in pick_one.split(' OR '):
                    unfolded_paths.append(", ".join([*mandatory, opt]))
            else:
                unfolded_paths.append(p)

        return [HierarchicalPath(path=s) for s in unfolded_paths]

class HierarchicalDifficulty:
    def __init__(self, node: Node):
        self.name = node.data.split(",")[0].strip()  # type: str
        self.grouped_reqs = node.data.split(",", 1)[1] if ", " in node.data else ""  # type: str
        self.paths = []  # type: list[HierarchicalPath]
        for nc in node.children:
            if self.grouped_reqs:
                nc.children.append(Node(self.grouped_reqs))
            for nodepath in HierarchicalPath.from_node(nc):
                self.paths.append(nodepath)
        if not node.children:  # Cases where requirements are directly listed without difficulties e.g. GladesTown.MotayHut->GladesTown.West
            self.name = KW.DIFF_MOKI
            self.grouped_reqs = ""
            for nodepath in HierarchicalPath.from_node(node):
                self.paths.append(nodepath)

    def __repr__(self):
        return self.name

    def to_dict(self):
        return [p.path for p in self.paths]

class HierarchicalNodeWithDifficulties:
    def __init__(self, node: Node):
        self.name = node.data.split(",")[0]  # type: str
        self.difficulties = []  # type: list[HierarchicalDifficulty]
        for nc in node.children:
            self.difficulties.append(HierarchicalDifficulty(nc))

    def get_name_for_dict(self):
        return self.name

    def __repr__(self):
        return self.name

    def to_dict(self):
        nd = {'name': self.get_name_for_dict()}  # type: dict[str, str|list[str]]
        nd.update({d.name: d.to_dict() for d in self.difficulties})
        return nd

class HierarchicalConnection(HierarchicalNodeWithDifficulties):
    def get_name_for_dict(self):
        return self.name.lstrip(KW.CONNECTION).lstrip()

class HierarchicalDoor:
    def __init__(self, node: Node):
        self.name = "door " + node.children[1].children[0].data
        self.difficulties = [HierarchicalDifficulty(node.children[2].children[0])]

    def __repr__(self):
        return self.name

    def to_dict(self):
        nd = {'name': self.name.lstrip(KW.DOOR).lstrip()}  # type: dict[str, str|list[str]]
        nd.update({d.name: d.to_dict() for d in self.difficulties})
        return nd

class HierarchicalState(HierarchicalNodeWithDifficulties):
    def get_name_for_dict(self):
        return self.name.lstrip(KW.STATE).lstrip()

class HierarchicalQuest(HierarchicalNodeWithDifficulties):
    def get_name_for_dict(self):
        return self.name.lstrip(KW.QUEST).lstrip()

class HierarchicalPickup(HierarchicalNodeWithDifficulties):
    def get_name_for_dict(self):
        return self.name.lstrip(KW.PICKUP).lstrip()

class HierarchicalRefill(HierarchicalNodeWithDifficulties):
    def get_name_for_dict(self):
        return self.name.lstrip(KW.REFILL).lstrip()

class HierarchicalTpRestriction(HierarchicalNodeWithDifficulties):
    def to_dict(self):
        dct = {k.name: k.to_dict() for k in self.difficulties}
        return dct

class HierarchicalRegion(HierarchicalNodeWithDifficulties):
    def get_name_for_dict(self):
        return self.name.lstrip(KW.REGION).lstrip()

class HierarchicalRequirement(HierarchicalNodeWithDifficulties):
    def get_name_for_dict(self):
        return self.name.lstrip(KW.REQUIREMENT).lstrip()
