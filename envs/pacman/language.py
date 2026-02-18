


class Rule:
    def __init__(self, head=None, body=None):
        self.head = head
        self.body = body

    def translate(self):
        return " | ".join(self.head) + " :- " + ", ".join(self.body) + ". "
    
class Fact