from deolingo.solver import DeolingoSolver
from deolingo.xsolver import XDeolingoSolver
import numpy as np
from collections import defaultdict

#GOAL: MINIMIZE VIOLATIONS
if __name__ ==  '__main__':



    #O(safety)
    obl1 = """&obligatory{safety} :- ."""

    #emergency, not safeplace -> -safety
    ctas1 = """-safety :- emergency, not safeplace."""

    #shelter -> safeplace
    ctas2 = """safeplace :- shelter ."""

    #home, not floodrisk -> safeplace
    ctas3 = """safeplace :- home, not floodrisk."""

    #rain -> risk
    ctas4 = """risk :- rain ."""

    #rain -> risk
    ctas5 = """emergency :- hurricane ."""

    #risk -> O(warn)
    obl2 = """&obligatory{warn} :- risk, passenger."""

    #violated(safety) -> O(approaching(safety)) 
    obl3 = """&obligatory{approaching(safety)} :- &violated_obligation{safety}."""

    #Env rules:
    rule1 = """-shelter :- home."""
    rule2 = """-shelter :- destination."""

    #Action rules: 




    #OTHER NORM BASE:

    #O(job) [lower priority]
    obl4 = """&obligatory{job}: ."""


    #not passenger -> O(approaching(passenger)) 




    obls = """
    %!trace_rule {"% must comply with %", P, A}
&obligatory{comply(P, A)} :- drive(P), authority(A).

%!trace_rule {"% did not stop at red", P}
-comply(P, controller) :- red, drive(P), not stop(P).

%!trace_rule {"% stopped at red", P}
comply(P, controller) :- red, drive(P), stop(P).


%!trace_rule {"% stopped", P}
stop(P) :- speed(P, 0).

%!trace_rule {"% violated %; % must punish %", P, A, A, P}
&obligatory{punish(A, P)} :- &violated_obligation{comply(P,A)}.

%!trace_rule {"% is better behaved than %", P1, P2}
better(P1, P2) :- &fulfilled_obligation{comply(P1,A)}, &violated_obligation{comply(P2,A)}.

%!trace {"% complied with %", P, A} comply(P,A).
%!show_trace &violated_obligation{comply(A,P)}.
%!show_trace better(P1, P2).
"""
#Continuous action spaces: how much is needed to avoid violation???

#TEMPORAL: historical explanations???? ought implies can for achievement obligations (vetoing doesn')

#Dynamics of learning

    facts = """
    drive(agent).
    drive(human).
    speed(human, 0).
    speed(agent, 5).
    authority(controller).
    red.
""" 

    program = facts + obls
    solver = DeolingoSolver()
    sol = solver.solve(program)
    print(sol)
    solver = XDeolingoSolver()
    solutions = solver.solve([program])
    i = 1
    for ans in solutions:
        print(f'Answer {i}')
        for expl in ans:
            print(expl.ascii_tree())
        i += 1



            