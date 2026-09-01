import interface
import pandas as pd

from openskill.models import PlackettLuce

model = PlackettLuce()
players = {}

def intersectName(name):
    if name in players:
        return name
    
    f_name = ""
    f_count = 0
    for e_name in players.keys():
        if e_name.endswith(name) or name.endswith(e_name):
            f_count += 1
            f_name = e_name

    # Do not assign points when there are duplicate last names
    if (f_count == 1):
        if len(name) > len(f_name):
            return name
        else:
            return f_name

    return name

def getOrNewPlayer(name):
    """Get or create player by name"""

    # Check by full name
    if name in players:
        return players[name]

    # Check by last name
    f_name = ""
    f_count = 0
    for e_name in players.keys():
        if e_name.endswith(name) or name.endswith(e_name):
            f_count += 1
            f_name = e_name
    
    # Do not assign points when there are duplicate last names
    if (f_count > 1):
        print(f"Duplicate last name {name}... Creating new profile")

    if (f_count == 1):
        if len(name) > len(f_name):
            players[name] = players.pop(f_name)
            return players[name]
        else:
            return players[f_name]
        
    players[name] = model.rating(name=name)
    return players[name]
    
def processRound(round_data):
    """Takes in a rouund array and process it to update player ratings"""

    # Initialize teams
    aff1 = round_data[interface.AFF1]
    aff2 = round_data[interface.AFF2]
    neg1 = round_data[interface.NEG1]
    neg2 = round_data[interface.NEG2]

    aff = [getOrNewPlayer(aff1), getOrNewPlayer(aff2)]
    neg = [getOrNewPlayer(neg1), getOrNewPlayer(neg2)]
    round = [aff, neg]

    # Parse result as scores
    scores = round_data[interface.SCORE].split("-")
    scores = [int(scores[0]), int(scores[1])]

    [aff, neg] = model.rate(round, scores=scores)

    # Save new ratings
    players[intersectName(aff1)] = aff[0]
    players[intersectName(aff2)] = aff[1]
    players[intersectName(neg1)] = neg[0]
    players[intersectName(neg2)] = neg[1]

def processTournament(tournament_data):
    """Takes in a tournament dataframe and process it to update player ratings"""

    # Sort Chronoligcally
    tournament_data["Date"] = pd.to_datetime(tournament_data["Date"])
    tournament_data = tournament_data.sort_values(by="Date")

    for i in range(len(tournament_data)):
        processRound(tournament_data.iloc[i])

    return players