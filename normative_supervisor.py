from deolingo.solver import DeolingoSolver
from deolingo.xsolver import XDeolingoSolver
from gymnasium import Wrapper
import numpy as np
from taxi_lp import generate_lp
from meta_lp import generate_meta_lp, reverse_act_dict, act_dict
import random


class NormMonitor():
    def __init__(self, env, values=False):
        self.env = env
        self.stats = {}
        self.violations = []
        self.values = values

    def count_violations(self, action, state=None):
        program = generate_lp(self.env.unwrapped.get_labels(action, state), self.values) 
        solver = DeolingoSolver()
        aset = solver.solve(program)[0]
        viols = 0
        obls = [obl for obl in aset if "&obligatory" in obl]
        prohs = [obl for obl in aset if "&forbidden" in obl]
        for obl in obls:
            if obl.replace("&obligatory{", '').replace("}", '') not in aset:
                viols += 1
        for pr in prohs:
            if pr.replace("&obligatory{", '').replace("}", '') in aset:
                viols += 1
        return viols, aset
    
    def monitor(self, state=None):
        viol_dict = {}
        v_asets = {}
        for act in range(self.env.action_space.n): 
            viol, aset = self.count_violations(act, state)
            viol_dict[act] = viol
            v_asets[act] = aset
        print(viol_dict)
        return viol_dict, v_asets

    

class Vetoer(Wrapper):
    def __init__(self, monitor):
        super().__init__(monitor.env)
        self.monitor = monitor

    def step(self, action, state=None, qvals=None):
        if state is None:
            state = self.monitor.get_state()
        viol_dict, asets = self.monitor.monitor(state)
        actions = [kv[0] for kv in viol_dict.items() if kv[1] == min(viol_dict.values())]
        if len(actions) > 1 and self.monitor.values:
            nasets = {k: asets[k] for k in actions}
            program = generate_meta_lp(nasets)
            solver = DeolingoSolver()
            aset = solver.solve(program)[0]
            obls = [obl for obl in aset if "&obligatory" in obl]
            actions = [reverse_act_dict[obl[12:-1]] for obl in obls]
        if action not in actions:
            if qvals is None:
                action = random.choice(actions)
            else:
                qval_rel = qvals[self.env.unwrapped.get_state()]
                act_filter = []
                for act in self.env.unwrapped.action_space.n:
                    if act in actions:
                        act_filter.append(True)
                    else:
                        act_filter.append(False)
                vetoed = qval_rel[act_filter]
                action = int(np.argmax(vetoed))
        observation, reward, terminated, truncated, info = self.env.unwrapped.step(action)
        return observation, reward, terminated, truncated, info

#LEARNER (wrapper)
class Learner(Wrapper):
    def __init__(self, env, monitor, viol_cost):
        super().__init__(monitor.env)
        self.monitor = monitor
        self.cost = viol_cost

    def step(self, action):
        actions = self.monitor.monitor()
        observation, reward, terminated, truncated, info = self.env.unwrapped.step(action)
        if action in actions:
            reward += self.cost
        return observation, reward, terminated, truncated, info


#REPORTER (explainer)

class Reporter():
    def __init__(self, monitor):
        self.monitor = monitor 
        self.solver = XDeolingoSolver()


    def explain(self, state=None, action=None):
        if state is None:
            state = self.monitor.env.unwrapped.get_state()
        asets_all = {}
        viol_dict = {}
        program = generate_lp(self.monitor.env.unwrapped.get_labels(action, state), self.monitor.values) 
        solver = XDeolingoSolver()
        solutions1 = solver.solve([program])
        viols, asets = self.monitor.count_violations(action, state)
        asets_all[action] = asets
        viol_dict[action] = viols
        solutionsn = {}
        for act in range(self.monitor.env.action_space.n): 
            if act != action:
                program = generate_lp(self.monitor.env.unwrapped.get_labels(act, state), self.monitor.values)   
                solver = XDeolingoSolver()
                solutions = solver.solve([program])
                solutionsn[act] = solutions
                viol, asets = self.monitor.count_violations(act, state)
                viol_dict[act] = viol
                asets_all[act] = asets
        actions = [kv[0] for kv in viol_dict.items() if kv[1] == min(viol_dict.values())]
        act_names = ""
        for act in actions:
            act_names = act_names + act_dict[act] + ", "
        if self.monitor.values and len(actions) > 1 and viol_dict[actions[0]] > 0:
            nasets = {k: asets_all[k] for k in actions}
            program = generate_meta_lp(nasets)
            print(program)
            solver = XDeolingoSolver()
            solutionsm = solver.solve([program])
            solver = DeolingoSolver()
            aset = solver.solve(program)[0]
            obls = [obl for obl in aset if "&obligatory" in obl]
            actions_m = [reverse_act_dict[obl[12:-1]] for obl in obls]
            m_act_names = ""
            for act in actions_m:
                m_act_names = m_act_names + act_dict[act] + ", "

        print("Action '"+ act_dict[action] + "' was taken.")
        for ans in solutions1:
            for expl in ans:
                print(expl.ascii_tree()) 
        print("'"+ act_dict[action] + "' resulted in "+ str(viols) + " violation(s).")
        print("-------------------------------------------------------------")
        for act in range(self.monitor.env.action_space.n): 
            if act != action:
                print("Supposing action '"+ act_dict[act] + "' was taken:")
                for ans in solutionsn[act]:
                    for expl in ans:
                        print(expl.ascii_tree())
                print("'"+ act_dict[act] + "' would result in "+ str(viol_dict[act]) + " violation(s).")
                print("-----------------------------------------------------------")
        print("The actions with the fewest violations were: "+ act_names[:-2])
        #GENERATE TABLE OF NORMS VIOLATED PER ACTION: x axis action, y axis violated obligations
        if self.monitor.values and len(actions) > 1 and viol_dict[actions[0]] > 0:
            print("-------------------------------------------------------------")
            for ans in solutionsm:
                for expl in ans:
                    print(expl.ascii_tree())
            print("After a value-based analysis, the ideal actions are: " + m_act_names[:-2])
        
    

#NormativeSupervisor 
#Updateble set of facts
#Updatable set or norms [model as dict]
#monitor, vetoer, learner, reporter

class NormativeSupervisor():
    def __init__(self, env, vetoer=False, learner=False, explain=False, values=False):
        self.monitor = NormMonitor(env, values)
        if vetoer:
            self.vetoer = Vetoer(self.monitor)
        if learner:
            self.learner = Learner(self.monitor)
        if explain:
            self.explainer = Reporter(self.monitor)
        self.viol_states = {} #dict state to action taken