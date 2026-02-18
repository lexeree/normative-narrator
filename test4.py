from envs.taxi.taxi import TaxiEnv
from normative_supervisor import NormativeSupervisor, Reporter
from agents.qLearner import QLearner
import pickle
from collections import defaultdict
import numpy as np


if __name__=='__main__':

    env = TaxiEnv(storm_risk=True)
    eval_env = TaxiEnv(storm_risk=True, render_mode="human")
    print("env created")
    env.reset()
    state = env.encode(2, 0, 4, 3, rain=1, hurricane=2, home=2, flood=0,shelter=0)
    nn = NormativeSupervisor(env, True, False, True, True)

    #nn.monitor.monitor(state)
    #nn.vetoer.step(0, state)
    #nn.explainer.explain(state, 0)
    ql1 = QLearner(env, eval_env=eval_env, ntrain=10)

    ql1.train(save=True)
    print("training complete") 

    with open('qvals.p', 'br') as f:
        loaded_dict = pickle.load(f)
    qvals = defaultdict(lambda: np.zeros(env.action_space.n))
    for k in loaded_dict.keys():
        qvals[k] = loaded_dict[k]
    ql1.evaluate(runs=1, render=True, load_model=qvals)

    #ql2 = QLearner(env, eval_env=nn.vetoer, ntrain=10)

    #ql2.train()

    #ql2.evaluate(runs=1, vetoer=True)

    