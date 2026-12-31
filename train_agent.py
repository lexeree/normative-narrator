#Script to train vanilla Q-learning agent

from envs.taxi.taxi import TaxiEnv
from normative_supervisor import NormativeNarrator, Reporter
from agents.qLearner import QLearner
import pickle
from collections import defaultdict
import numpy as np
from gymnasium.wrappers import TimeLimit


if __name__=='__main__':

    env = TimeLimit(TaxiEnv(storm_risk=True), 70)
    #nn = NormativeSupervisor(env, learner=True)
    print("env created")
    env.reset()
    #ql = QLearner(nn.learner, ntrain=1000000)
    #ql.train(learner=Trpyue, save=True)
    ql = QLearner(env, ntrain=1000000)
    ql.train(save='qvals')
