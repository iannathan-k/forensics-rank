import interface

from openskill.models import PlackettLuce

model = PlackettLuce()
players = {}

def getOrNewPlayer(name):
    """Get or create player by name"""

    if name not in players:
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
    players[aff1] = aff[0]
    players[aff2] = aff[1]
    players[neg1] = neg[0]
    players[neg2] = neg[1]

def processTournament(tournament_data):
    """Takes in a tournament dataframe and process it to update player ratings"""

    for i in range(len(tournament_data)):
        processRound(tournament_data.iloc[i])

    return players