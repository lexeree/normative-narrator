#Building blocks for writing logic programs


class Rule:
    def __init__(self, head=None, body=None, annotation=None):
        self.head = head
        self.body = body
        self.annotation = annotation

    def translate(self):
        a = ''
        if self.annotation is not None:
            a = "%!trace_rule " + self.annotation + "\n"
        return a + " | ".join(self.head) + " :- " + ", ".join(self.body) + ". "
    
class FactBase:
    def __init__(self, facts=None):
        self.facts = [] if facts is None else facts

    def translate(self):
        return ". ".join(self.facts) + "."
    

class KnowledgeBase:
    def __init__(self, entities=None):
        self.entities = [] if entities is None else entities
    
    def translate(self):
        es = [e.translate() for e in self.entities]
        return "\n".join(es)
    

class NormBase:
    def __init__(self, entities=None):
        self.entities = [] if entities is None else entities
    
    def translate(self):
        es = [e.translate() for e in self.entities]
        return "\n".join(es)
