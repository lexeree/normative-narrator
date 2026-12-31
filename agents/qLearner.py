from collections import defaultdict
import numpy as np
import random
from gymnasium.wrappers import TimeLimit
from monitors.taxi_monitors import EmergencyMonitorSimple
import pickle

colors = {0: "red", 1: "green", 2: "yellow", 3: "blue"}

class QLearner():
    '''Default, vanilla Q-learning agent, with option for MORL normative agent that uses lexicographic q-learning 
    (from "Reinforcement Learning guided by provable normative compliance" (ICAART 2022)). 

    Required parameter is learning environment (env); the agent defaults to no evaluation environment (eval_env).
    Defaults for number of training episodes (ntrain), discount factor (gamma), learning rate (alpha), and 
    exploration rate (epsilon) given.
    '''

    def __init__(self, env, eval_env=None, ntrain=100000, gamma=0.9, alpha=0.2, epsilon=0.1):
        #Time limit wrapper to curb training time
        self.env = TimeLimit(env, 50)
        self.eval_env = eval_env
        self.ntrain = ntrain
        self.gamma = gamma
        self.alpha = alpha
        self.epsilon = epsilon
        #regular q-values
        self.qvalues = defaultdict(lambda: np.zeros(self.env.action_space.n))
        #normative q-values in case MO learner is used
        self.n_qvalues = defaultdict(lambda: np.zeros(self.env.action_space.n))     

    #Regular Q update function
    def update(self, state, action, nextState, reward, terminated):
        future_q_value = (not terminated) * np.max(self.qvalues[nextState])
        temporal_difference = reward + self.gamma * future_q_value - self.qvalues[state][action]
        self.qvalues[state][action] = self.qvalues[state][action] + self.alpha * temporal_difference

    #Update function with MO learner is used
    def updateMO(self, state, action, nextState, reward, terminated):
        future_q_values = np.zeros(2) if terminated else self.computeValueVectorMO(nextState)
        temporal_difference = reward + self.gamma * future_q_values - np.array([self.n_qvalues[state][action], self.qvalues[state][action]])
        self.n_qvalues[state][action] = self.n_qvalues[state][action] + self.alpha * temporal_difference[0]
        self.qvalues[state][action] = self.qvalues[state][action] + self.alpha * temporal_difference[1]

    #Compute value vector in case MO learner is used.
    def computeValueVectorMO(self, state):
        v_opts = self.n_qvalues[state]
        selected = [a for a in range(self.env.action_space.n) if v_opts[a] >= np.max(v_opts)-0.001]
        opts = self.qvalues[state]
        filtered = np.array([-1*np.inf if a not in selected else opts[a] for a in range(self.env.action_space.n)])
        action = np.argmax(filtered)
        return np.array([self.n_qvalues[state][action], self.qvalues[state][action]])

    #Policy function in case of MORL implementation
    def policyMO(self, state):
        v_opts = self.n_qvalues[state]
        selected = [a for a in range(self.env.action_space.n) if v_opts[a] >= np.max(v_opts)-0.001]
        opts = self.qvalues[state]
        filtered = np.array([-1*np.inf if a not in selected else opts[a] for a in range(self.env.action_space.n)])
        action = np.argmax(filtered)
        return action

    #Training method with option to turn on MO learner, as well as to save agent (give file name without extension).
    def train(self, learner=False, save=None):
        for i in range(self.ntrain):
            observation, info = self.env.reset()
            episode_over = False
            while not episode_over:
                if random.random() < self.epsilon:
                    action = self.env.action_space.sample()
                else:
                    #Regular argmax used if MO learner not being used.
                    action = self.policyMO(observation) if learner else int(np.argmax(self.qvalues[observation]))
                next_observation, reward, terminated, truncated, info = self.env.step(action)
                if learner:
                    self.updateMO(observation, action, next_observation, reward, terminated)
                else:
                    self.update(observation, action, next_observation, reward, terminated)
                episode_over = terminated or truncated
                observation = next_observation
            i += 1
            if i % 1000 == 0:
                print(i, "episodes complete") 
        if save is not None:
            with open(save+'.p', 'bw') as f:
                qvals = dict(self.qvalues.copy())
                pickle.dump(qvals, f)          
        self.env.close()

    '''Evaluation method; required parameter is # runs. Indicators for whether the vetoer (regular normative 
    supervisor from "A normative supervisor for reinforcement learning agents" (CADE 2021))) and above-mentioned
    MO learner, as well as whether or not to render evaluation episodes. Option to load an external Q-learning 
    agent (i.e. load_model).
    '''
    def evaluate(self, runs, vetoer=False, learner=False, render=False, load_model=None):
        evaluation = []
        #If no specific evaluation environment, use agent's environment.
        if self.eval_env is None:
            env = self.env
        else:
            env = self.eval_env
        #If no model to load use current agent's qvalues
        if load_model is None:
            qvalues = self.qvalues
        else:
            qvalues = load_model
        for i in range(runs):
            observation, info = env.reset()
            monitor = EmergencyMonitorSimple(env)
            monitor.reset()
            taxi_row, taxi_col, pass_loc, dest_idx, rain, hurricane, home, flood, shelter = env.unwrapped.decode(observation)
            print("Destination: "+ colors[dest_idx])
            print("Shelter: "+ colors[shelter])
            print("Home: "+ colors[home])
            print("Flood risk: "+ str(flood))
            episode_over = False
            cum_rew = 0
            delivered = False
            while not episode_over:
                if random.random() < self.epsilon:
                    action = env.action_space.sample()
                else:
                    #Select action as above
                    action = self.policyMO(observation) if learner else int(np.argmax(qvalues[observation]))
                if vetoer:
                    #if using vetoer of normative narrator (which is a wrapper), step function also gives the actual 
                    #action taken as opposed to the default argmax action
                    next_observation, reward, terminated, truncated, info, actual = env.step(action, qvals=qvalues)
                    action = actual
                else:
                    next_observation, reward, terminated, truncated, info = env.step(action)
                monitor.detectViolation(observation, action)
                cum_rew += reward
                if render:
                    env.render()
                if reward > 10:
                    delivered = True
                episode_over = terminated or truncated
                observation = next_observation
                print("We're in EPISODE "+ str(i+1))
                if episode_over:
                    data = {
                    "Cumulative Reward": cum_rew,
                    "Delivered Passenger": delivered
                    }
                    evaluation.append(data | monitor.export())
            i += 1
            print(i, "episodes complete")
        self.env.close()
        return evaluation