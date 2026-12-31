from envs.taxi.taxi import TaxiEnv
from normative_supervisor import NormativeNarrator, Reporter
from agents.qLearner import QLearner
import pickle
from collections import defaultdict
import numpy as np
from gymnasium.wrappers import TimeLimit
import pandas as pd
import csv


#Script to get data from multiple runs using vetoer (normative supervisor).

if __name__=='__main__':

    env = TaxiEnv(storm_risk=True)
    eval_env = TaxiEnv(storm_risk=True)
    eval_env = TimeLimit(eval_env, 70)
    ql0 = QLearner(env, eval_env=eval_env)
    nn1 = NormativeNarrator(eval_env, True, False, False, False)
    ql1 = QLearner(env, eval_env=nn1.vetoer)
    with open('qvals.p', 'br') as f:
        loaded_dict = pickle.load(f)
    qvals = defaultdict(lambda: np.zeros(env.action_space.n))
    for k in loaded_dict.keys():
        qvals[k] = loaded_dict[k]

    eval0 = ql0.evaluate(runs=100, render=False, load_model=qvals)
    with open('baseline.csv', 'w') as file:
        fieldnames = list(eval0[0].keys())
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(eval0)

    eval1 = ql1.evaluate(runs=100, vetoer=True, render=False, load_model=qvals)
    with open('vetoer_eval_basic.csv', 'w') as file:
        fieldnames = list(eval1[0].keys())
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(eval1)

    #nn2 = NormativeSupervisor(eval_env, True, False, False, True)
    #ql2 = QLearner(env, eval_env=nn2.vetoer)
    #eval2 = ql2.evaluate(runs=100, vetoer=True, render=False, load_model=qvals)
    #with open('vetoer_eval_values.csv', 'w') as file:
    #    fieldnames = list(eval2[0].keys())
    #    writer = csv.DictWriter(file, fieldnames=fieldnames)
    #    writer.writeheader()
    #    writer.writerows(eval2)
    
    
