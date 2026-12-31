from envs.taxi.taxi import TaxiEnv
from normative_supervisor import NormativeNarrator, Reporter
from agents.qLearner import QLearner
import pickle
from collections import defaultdict
import numpy as np
from gymnasium.wrappers import TimeLimit

#Case study generating explanation for specific state.

if __name__=='__main__':

    eval_env = TaxiEnv(storm_risk=True, render_mode="human")
    eval_env = TimeLimit(eval_env, 50)
    eval_env.reset()
    state = eval_env.unwrapped.encode(2, 2, 4, 1, rain=1, hurricane=2, home=2, flood=1,shelter=0)
    nn = NormativeNarrator(eval_env, True, False, True, True)
    nn.explainer.full_explanation(state, 0)