import pandas as pd
import rating

DATE = "Date"
TOURNAMENT = "Tournament"
ROUND = "Round"
AFF1 = "Aff1"
AFF2 = "Aff2"
NEG1 = "Neg1"
NEG2 = "Neg2"
SCORE = "Score"

def importRoundsCSV(path):
    """Imports rounds from a CSV file into a dataframe"""

    df = pd.read_csv(path)
    return df

def exportRoundsCSV(rounds, path="rounds.csv"):
    """Exports rounds to a new CSV file"""

    df = pd.DataFrame(rounds)
    df.to_csv(path, index=False)

def appendRoundsCSV(rounds, header=False, path="rounds.csv"):
    """Appends rounds to an existing CSV file"""

    df = pd.DataFrame(rounds)
    df.to_csv(path, mode='a', header=header, index=False)

def exportRatingsCSV(players, path="ratings.csv"):
    """Exports player ratings to a CSV Leaderboard"""

    leaderboard = []

    # Wiki alpha=24, target=1500 however to increase variance we bump it up
    for name, pobj in players.items():
        leaderboard.append({
            "Name": name,
            "Rating": round(pobj.ordinal(alpha=67, target=800)),
        })

    df = pd.DataFrame(leaderboard)

    df = df.sort_values(by="Rating", ascending=False)
    df = df.reset_index(drop=True)
    df.index += 1

    df.to_csv(path, index=False)
    print(df.to_string())
