"""Example entry: the shipped projection itself (scores exactly 0 change). Copy this file's shape for your own."""
from harness import shipped_predict


def predict(train, test, college, teams, pos):
    return shipped_predict(train, test, college, teams, pos)
