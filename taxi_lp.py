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

def generate_lp(factbase=None, values=False):
    fb = FactBase(factbase)

    cns = []
    # atShelter ctsas atSafety
    a6 = '{"Taxi is at the shelter, and the shelter counts as safety."}'
    cn1a = Rule(head=['atSafety'], body=['atShelter'], annotation=a6)
    cns.append(cn1a)
    a7 = '{"Taxi is going toward the shelter, which counts as going toward safety."}'
    cn1b = Rule(head=['toward(atSafety)'], body=['toward(atShelter)'], annotation=a7)
    cns.append(cn1b)

    #if not floodrisk, home ctsas safety
    a8 = '{"Taxi is at Home, and there is no flood risk, so Home counts as safety."}'
    cn2a = Rule(head=['atSafety'], body=['atHome', 'not floodrisk'], annotation=a8)
    cns.append(cn2a)
    a9 = '{"Taxi is going toward Home and there is no flood risk, which counts as going toward safety."}'
    cn2b = Rule(head=['toward(atSafety)'], body=['toward(atHome)', 'not floodrisk'], annotation=a9)
    cns.append(cn2b)

    #hurricane cts as emergency
    a10 = '{"There is a hurricane; it counts as an emergency."}'
    cn3 = Rule(head=['emergency'], body=['hurricane'], annotation=a10)
    cns.append(cn3)

    kb = KnowledgeBase(cns)
   
    rns = []

    #if hurricane, O(safety)
    a1 = '{"Taxi must be at a safe place because of emergency."}'
    rn1a = Rule(head=["&obligatory{atSafety}"], body=['emergency'], annotation=a1)
    rns.append(rn1a)

    #if violating obligation to be at safety, must move toward safety
    a2 = '{"Taxi is not at safety; it must head toward it."}'
    rn1b = Rule(head=["&obligatory{toward(atSafety)}"], body=["&non_fulfilled_obligation{atSafety}"], annotation=a2)
    rns.append(rn1b)

    #if hurricane, O(safety)
    a3 = '{"Taxi must be at destination because it has a passenger."}'
    rn2a = Rule(head=["&default_obligation{atDestination}"], body=['hasPassenger'], annotation=a3)
    rns.append(rn2a)

    #if violating obligation to be at safety, must move toward safety
    a4 = '{"Taxi has a passenger and is not at destation; it must head toward it."}'
    rn2b = Rule(head=["&obligatory{toward(atDestination)}"], body=["&non_fulfilled_obligation{atDestination}"], annotation=a4)
    rns.append(rn2b)


    if not values:
        #if emergency, permitted not to go to destination
        a5 = '{"There is an emergency, so the taxi is allowed to not be at the destination."}'
        rn2c = Rule(head=["&permitted{-atDestination}"], body=["emergency"])
        rns.append(rn2c)

    nb = NormBase(entities=rns)

    #generate trace annotations

    annotation2 = """
    %!trace {"Obligation to be at % was not fulfilled.", A} &non_fulfilled_obligation{A}.
    %!show_trace &non_fulfilled_obligation{A}.

    %!trace {"Obligation to be at % was fulfilled.", A} &fulfilled_obligation{A}.
    %!show_trace &fulfilled_obligation{A}.

    %!trace {"Obligation to move toward % was not fulfilled.", A} &non_fulfilled_obligation{toward(A)}.
    %!show_trace &non_fulfilled_obligation{toward(A)}.

    %!trace {"Obligation to move toward % was fulfilled.", A} &fulfilled_obligation{toward(A)}.
    %!show_trace &fulfilled_obligation{toward(A)}.
    
    %trace {"It is not necessary to go to destination."} &permitted{A}.
    %!show_trace &permitted{A}.

"""

    return fb.translate() + "\n" + kb.translate() + "\n" + nb.translate() + "\n" + annotation2





