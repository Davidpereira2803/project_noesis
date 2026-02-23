class SemanticMemory:
    """
    Stores general facts about environment, objects, and people.
    """
    def __init__(self):
        # Example: {"object": {"laptop": {"seen_count": 3}}, "person": {"Alice": {}}}
        self.facts = {}

    def remember_fact(self, category, name, info=None):
        if category not in self.facts:
            self.facts[category] = {}
        if name not in self.facts[category]:
            self.facts[category][name] = info or {}
        else:
            if info:
                self.facts[category][name].update(info)

    def get_facts(self, category, name=None):
        if category not in self.facts:
            return {}
        if name:
            return self.facts[category].get(name, {})
        return self.facts[category]