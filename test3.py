from taxi_lp import generate_lp
from envs.taxi.labels import *
from envs.taxi.taxi import TaxiEnv
from deolingo.solver import DeolingoSolver
from deolingo.xsolver import XDeolingoSolver

env = TaxiEnv(storm_risk=True)

state = env.encode(2, 0, 4, 3, rain=1, hurricane=2, home=2, flood=0,shelter=0)
a1 = 0
a2 = 1
a3 = 2
facts1 = env.labels.getLabels(state, a1)
facts2 = env.labels.getLabels(state, a2)
facts3 = env.labels.getLabels(state, a3)

lp1 = generate_lp(factbase=facts1)
lp2 = generate_lp(factbase=facts2)
lp3 = generate_lp(factbase=facts3)

print(lp2)
solver = DeolingoSolver()
sol = solver.solve(lp1)
sol = solver.solve(lp2)
print(sol[0]) 
solver = XDeolingoSolver()
solutions = solver.solve([lp2])
i = 1
for ans in solutions:
    print(f'Answer {i}')
    for expl in ans:
        print(expl.ascii_tree())
    i += 1