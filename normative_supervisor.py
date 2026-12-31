from deolingo.solver import DeolingoSolver
from deolingo.xsolver import XDeolingoSolver
from gymnasium import Wrapper
import numpy as np
from taxi_lp import generate_lp
from meta_lp import generate_meta_lp, reverse_act_dict, act_dict
import random


class NormMonitor():
    '''Basic ASP-based monitor that takes state-action pairs and computes a violation count + list of violated 
    obligations.'''
    def __init__(self, env, values=False):
        self.env = env
        self.stats = {}
        self.violations = []
        self.values = values

    def count_violations(self, action, state=None):
        program = generate_lp(self.env.unwrapped.get_labels(action, state), self.values) 
        #print(program)
        solver = DeolingoSolver()
        aset = solver.solve(program)[0]
        #print(aset)
        viols = 0
        obls = [obl for obl in aset if "&obligatory" in obl]
        prohs = [obl for obl in aset if "&forbidden" in obl]
        v_obls = []
        for obl in obls:
            if obl.replace("&obligatory{", '').replace("}", '') not in aset:
                viols += 1
                v_obls.append(obl)
        for pr in prohs:
            if pr.replace("&forbidden{", '').replace("}", '') in aset:
                viols += 1
                v_obls.append(obl)
        return viols, aset, v_obls
    
    def monitor(self, state=None):
        viol_dict = {}
        v_asets = {}
        obl_dict = {}
        #compute violation counts for each possible action.
        for act in range(self.env.action_space.n): 
            viol, aset, v_obls = self.count_violations(act, state)
            viol_dict[act] = viol
            v_asets[act] = aset
            obl_dict[act] = v_obls
        #print(viol_dict)
        return viol_dict, v_asets, obl_dict

    

class Vetoer(Wrapper):
    '''Wrapper for a gymnasium environment, which takes a monitor as defined above. It is essentially the Normative 
    Supervisor from "A Normative Supervisor for Reinforcement Learning Agents" (CADE 2021), with the addition of
    a value-based assessment in the case of more than one normatively optimal action.'''
    def __init__(self, monitor):
        super().__init__(monitor.env)
        self.monitor = monitor

    def step(self, action, state=None, qvals=None):
        if state is None:
            state = self.monitor.env.unwrapped.get_state()
        viol_dict, asets, _ = self.monitor.monitor(state)
        actions = [kv[0] for kv in viol_dict.items() if kv[1] == min(viol_dict.values())]
        #print(actions)
        #Value based assessment in case of equal violation counts
        if len(actions) > 1 and self.monitor.values:
            nasets = {k: asets[k] for k in actions}
            print(nasets)
            program = generate_meta_lp(nasets)
            print(program)
            solver = DeolingoSolver()
            aset = solver.solve(program)[0]
            print(aset)
            obls = [obl for obl in aset if "obligatory" in obl]
            acts = [reverse_act_dict[obl[12:-1]] for obl in obls]
            print(acts)
            if len(acts) != 0:
                actions = acts
        #Correct action if not normatively optimal
        if action not in actions:
            if qvals is None:
                action = random.choice(actions)
            else:
                qval_rel = {}
                for act in actions:
                    qval_rel[act] = qvals[state][act]
                max_q = max(qval_rel.values())
                opt = []
                for act in actions:
                    if qval_rel[act] >= max_q:
                        opt.append(act)
                #    qval_rel[act]
                #    if act in actions:
                #        act_filter.append(True)
                 #   else:
                 #       act_filter.append(False)
                #vetoed = qval_rel[act_filter]
                #action = int(np.argmax(vetoed))
                action = random.choice(opt)
        #print(action)
        observation, reward, terminated, truncated, info = self.env.step(action)
        return observation, reward, terminated, truncated, info, action
    
class Guide(Wrapper):
    def __init__(self, monitor):
        super().__init__(monitor.env)
        self.monitor = monitor

    def filter(self, state=None, qvals=None):
        if state is None:
            state = self.monitor.env.unwrapped.get_state()
        viol_dict, asets, _ = self.monitor.monitor(state)
        actions = [kv[0] for kv in viol_dict.items() if kv[1] == min(viol_dict.values())]
        print(actions)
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
                qval_rel = qvals[state]
                act_filter = []
                for act in range(self.env.unwrapped.action_space.n):
                    if act in actions:
                        act_filter.append(True)
                    else:
                        act_filter.append(False)
                vetoed = qval_rel[act_filter]
                action = int(np.argmax(vetoed))
        observation, reward, terminated, truncated, info = self.env.step(action)
        return observation, reward, terminated, truncated, info

#LEARNER (wrapper)
class Learner(Wrapper):
    '''Wrapper to accomodate norm-guided reinforcement learning from "Reinforcement Learning Guided by Provable 
    Normative Compliance" (ICAART 2022).'''
    def __init__(self, monitor, viol_cost=1):
        super().__init__(monitor.env)
        self.monitor = monitor
        self.cost = viol_cost

    def step(self, action):
        viol_dict, _, _ = self.monitor.monitor()
        good = []
        for act in viol_dict.keys():
            if viol_dict[act] == max(viol_dict.values()):
                good.append(act)
        observation, rew, terminated, truncated, info = self.env.unwrapped.step(action)
        if action in good:
            reward = [0, rew]
        else:
            #Give negative reward when the chosen action is not normatively optimal.
            reward = [-1*self.cost, rew]
        return observation, np.array(reward), terminated, truncated, info


#REPORTER (explainer)

class Reporter():
    def __init__(self, monitor):
        self.monitor = monitor 
        self.solver = XDeolingoSolver()


    def full_explanation(self, state=None, action=None):
        if state is None:
            state = self.monitor.env.unwrapped.get_state()
        asets_all = {}
        viol_dict = {}
        obl_dict = {}
        program = generate_lp(self.monitor.env.unwrapped.get_labels(action, state), self.monitor.values) 
        solver = XDeolingoSolver()
        solutions1 = solver.solve([program])
        viols, asets, v_obls = self.monitor.count_violations(action, state)
        asets_all[action] = asets
        viol_dict[action] = viols
        obl_dict[action] = v_obls
        solutionsn = {}
        solutionsn[action] = solutions1
        for act in range(self.monitor.env.action_space.n): 
            if act != action:
                program = generate_lp(self.monitor.env.unwrapped.get_labels(act, state), self.monitor.values)   
                solver = XDeolingoSolver()
                solutions = solver.solve([program])
                solutionsn[act] = solutions
                viol, asets, v_obls = self.monitor.count_violations(act, state)
                viol_dict[act] = viol
                asets_all[act] = asets
                obl_dict[act] = v_obls
        actions = [kv[0] for kv in viol_dict.items() if kv[1] == min(viol_dict.values())]
        #print("ACTIONS: ", actions)

        if self.monitor.values and len(actions) > 1 and viol_dict[actions[0]] > 0:
            nasets = {k: asets_all[k] for k in actions}
            #print(nasets)
            program = generate_meta_lp(nasets)
            print(program)
            solver = XDeolingoSolver()
            solutionsm = solver.solve([program])
            solver = DeolingoSolver()
            aset = solver.solve(program)[0]
            #print(aset)
            obls = [obl for obl in aset if "&obligatory" in obl]
            actions_m = [reverse_act_dict[obl[12:-1]] for obl in obls]
            m_act_names = ""
            for act in actions_m:
                m_act_names = m_act_names + act_dict[act] + ", "

        print("---------- Illative Tier -----------")
        print("Action '"+ act_dict[action] + "' was taken.")
        other = list(range(self.monitor.env.action_space.n))
        other.remove(action)
        print("Other possible actions: "+ ", ".join([act_dict[act] for act in other]))
        print("-")
        print("Break down of answer sets: ")
        for act in range(self.monitor.env.action_space.n): 
            aset = asets_all[act]
            inst = aset
            bf = self.monitor.env.unwrapped.get_labels(action, state)
            deon = [obl for obl in aset if "&" in obl]
            for f in bf + deon:
                if f in inst:
                    inst.remove(f)
            if act_dict[act] in inst:
                inst.remove(act_dict[act])
            print("- For action "+act_dict[act]+": ")
            print("- Brute facts: "+", ".join(bf))
            print("- Institutional facts: "+", ".join(inst))
            print("- Deontic facts: "+", ".join(deon))
            print("- Violation count: "+ str(viol_dict[act]))
            print("-")
        print("---------- Dialective Tier (1) ----------")
        print("Reasoning traces:")
        for act in range(self.monitor.env.action_space.n): 
            print("For "+act_dict[act]+": ")
            for ans in solutionsn[act]:
                    for expl in ans:
                        print(expl.ascii_tree())
            print("--------------------")
        #for ans in solutions1:
        #    for expl in ans:
        #        print(expl.ascii_tree()) 
        #print("'"+ act_dict[action] + "' resulted in "+ str(viols) + " violation(s).")
        #print("Obligations violated: "+ ", ".join(obl_dict[action]))
        #print("-------------------------------------------------------------")
        #for act in range(self.monitor.env.action_space.n): 
        #    if act != action:
        #        print("Supposing action '"+ act_dict[act] + "' was taken:")
        #        for ans in solutionsn[act]:
        #            for expl in ans:
        #                print(expl.ascii_tree())
        #        print("'"+ act_dict[act] + "' would result in "+ str(viol_dict[act]) + " violation(s).")
        #        print("Obligations violated: "+ ", ".join(obl_dict[act]))
        #        print("-----------------------------------------------------------")
        print("The actions with the fewest violations were: "+ ", ".join([act_dict[act] for act in actions]))
        #GENERATE TABLE OF NORMS VIOLATED PER ACTION: x axis action, y axis violated obligations
        print("-")
        print("---------- Dialective Tier (2) ----------")
        print("Value-based Analysis: ")
        if self.monitor.values and len(actions) > 1 and viol_dict[actions[0]] > 0:
            for ans in solutionsm:
                for expl in ans:
                    print(expl.ascii_tree())
            print("After a value-based analysis, the ideal actions are: " + m_act_names[:-2])
        
    

#NormativeSupervisor 
#Updateble set of facts
#Updatable set or norms [model as dict]
#monitor, vetoer, learner, reporter

class NormativeNarrator():
    def __init__(self, env, vetoer=False, learner=False, explain=False, values=False):
        self.monitor = NormMonitor(env, values)
        if vetoer:
            self.vetoer = Vetoer(self.monitor)
        if learner:
            self.learner = Learner(self.monitor)
        if explain:
            self.explainer = Reporter(self.monitor)
        self.viol_states = {} #dict state to action taken