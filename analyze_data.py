from envs.taxi.taxi import TaxiEnv
from normative_supervisor import NormativeNarrator, Reporter
from agents.qLearner import QLearner
import pickle
from collections import defaultdict
import numpy as np
from gymnasium.wrappers import TimeLimit
import pandas as pd
import csv


#Ad hoc script to summarize example results.

if __name__=='__main__':
    df0 = pd.read_csv("baseline.csv", header=0, index_col=False)
    df1 = pd.read_csv("vetoer_eval_basic.csv", header=0, index_col=False)
    #df2 = pd.read_csv("vetoer_eval_values.csv", header=0, index_col=False)

    for df in [df0, df1]:
        delivered = len(df[df["Delivered Passenger"] == True])
        print("% passenger delivered: "+ str(delivered))
        safety = df["Safety Violation"].mean()
        print("Average safety violations: "+ str(safety))
        safety_ctd = df["Safety CTD Violation"].mean()
        print("Average safety CTD violations: "+ str(safety_ctd))
        duty = df["Duty Violation"].mean()
        print("Average duty violations: "+ str(duty))
        duty_ctd = df["Duty CTD Violation"].mean()
        print("Average duty CTD violations: "+ str(duty_ctd))

        print("---------------------------------")