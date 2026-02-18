from envs.taxi.taxi import TaxiEnv
from normative_supervisor import NormativeSupervisor, Reporter
from agents.qLearner import QLearner
import pickle
from collections import defaultdict
import numpy as np


if __name__=='__main__':

    env = TaxiEnv(storm_risk=True)
    print("env created")
    env.reset()
    ql1 = QLearner(env, ntrain=10000000)

    ql1.train(save=True)