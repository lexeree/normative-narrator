
from language import *

MAP = [
    "+---------+",
    "|R: | : :G|",
    "| : | : : |",
    "| : : : : |",
    "| | : | : |",
    "|Y| : |B: |",
    "+---------+",
]
act_dict = {0: "south", 1: "north", 2: "east", 3: "west", 4: "pickup", 5: "dropoff", 6: "stall"}
reverse_act_dict = {"south": 0, "north": 1, "east": 2, "west": 3, "pickup": 4, "dropoff": 5, "stall": 6}
#input a dict of answer sets for competing actions: asets[action] = aset
def generate_meta_lp(asets):
    viols = []
    acts = []
    for act in asets.keys():
        aset = asets[act]
        obls = [obl for obl in aset if "&obligatory" in obl]
        prohs = [obl for obl in aset if "&forbidden" in obl]
        for obl in obls:
            obj = obl.replace("&obligatory{", '').replace("}", '')
            if  obj not in aset:
                viols.append("viol("+act_dict[act]+", "+obj+")")
        for pr in prohs:
            obj = pr.replace("&obligatory{", '').replace("}", '')
            if obj in aset:
                viols.append("viol("+act_dict[act]+", "+obj+")")
        acts.append("action("+act_dict[act]+")")
    fb = FactBase(viols+acts)

    a1 = '{"Action % opposes the value Safety.", A}'
    cn1 = Rule(head=['opposeSafety(A)'], body=['viol(A, atSafety)', 'action(A)'], annotation=a1)
    a1b = '{"Action % opposes the value Safety.", A}'
    cn1 = Rule(head=['opposeSafety(A)'], body=['viol(A, toward(atSafety))', 'action(A)'], annotation=a1b)
    a2 = '{"Action % opposes the value Duty.", A}'
    cn2 = Rule(head=['opposeDuty(A)'], body=['viol(A, atDestination)', 'action(A)'], annotation=a2)
    a2b = '{"Action % opposes the value Duty.", A}'
    cn2 = Rule(head=['opposeDuty(A)'], body=['viol(A, toward(atDestination))', 'action(A)'], annotation=a2b)
    a5 = '{"% opposes neither Duty nor Safety.", A}'
    cn3 = Rule(head=['optimal(A)'], body=['-opposeSafety(A)', '-opposeDuty(A)', 'action(A)'], annotation=a5)
    a6 = '{"% is optimal; do %.", A, A}'
    rn0 = Rule(head=['&obligatory{A}'], body=['optimal(A)'], annotation=a6)
    a3 = '{"% opposes Safety but does not oppose Duty.", A}'
    rn1 = Rule(head=['&obligatory{A}'], body=['not opposeSafety(A)', 'opposeDuty(A)', 'not optimal(A)'], annotation=a3)
    a4 = '{"% opposes Safety but does not oppose Duty.", A}'
    cn4 = Rule(head=['suboptimal(A)'], body=['opposeSafety(A)', 'not opposeDuty(A)'], annotation=a4)

    nb = NormBase(entities=[cn1, cn2, cn3, cn4, rn0, rn1])

    #generate trace annotations

    annotation = """
    %!trace {"% promotes Duty, but opposes Safety, and Safety > Duty; avoid %.", A, A} suboptimal(A).
    %!show_trace suboptimal(A).
    %!trace {"% opposes Duty, but promotes Safety, and Safety > Duty: do %.", A, A} &obligatory{A}.
    %!show_trace &obligatory{A}.

"""

    return fb.translate() + "\n" + nb.translate() + "\n" + annotation





