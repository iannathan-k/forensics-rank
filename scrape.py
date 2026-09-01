import interface
import rating

import requests
from bs4 import BeautifulSoup
import re
import json

# FIXME: Consider cleaning by only considering aff rounds, as neg rounds are just the opposite

ROUND_INDEX = 0
SIDE_INDEX = 1
OPPONENT_INDEX = 2
JUDGE_INDEX = 3
DECISION_INDEX = 4

FIRST_DEBATER = 0
SECOND_DEBATER = 1

def cleanName(name):
    """Cleans names by removing any formatting"""

    return re.sub(r'\s*\([^)]*\)', '', name).strip()

def getIndividualNames(team_str):
    """Takes a team string and splits it into individual debaters"""

    team = team_str.split(" - ")

    if len(team) > 1:
        team = team[1]

    team = team.split(" & ")
    return [team[FIRST_DEBATER].strip(), team[SECOND_DEBATER].strip()]

def parseDecision(side, decision):
    """Parses WLW ballot format to 2-1 score format"""

    decision = decision.strip()

    # Clean Panel decisions
    if "(" in decision:
        decision = decision.split("(")[1].strip()

    wins = decision.count("W")
    loss = decision.count("L")

    # Fix to affirmative relative
    if (side.lower() == "aff" or side.lower() == "gov"):
        return f"{wins}-{loss}"
    else:
        return f"{loss}-{wins}"
    
def scrapeFTN(url, tournament_date):
    """Scrapes tournament results from FTN"""

    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    # Fetch tournament name
    title = soup.find("h3", class_="page-title")
    tournament_name = title.get_text(strip=True)

    # Fetch played rounds
    rounds = []
    for table in soup.find_all("table"):

        # Primary team
        headers = table.find("thead")

        th_elements = headers.find_all("th")
        team_str = th_elements[0].get_text(strip=True)
        primary_team = getIndividualNames(team_str)

        # Iterate through rounds
        tbody = table.find("tbody")

        for row in tbody.find_all("tr")[1:]:
            cols = row.find_all("td")

            round = cols[ROUND_INDEX].getText(strip=True)
            side = cols[SIDE_INDEX].getText(strip=True)
            opponent_str = cols[OPPONENT_INDEX].getText(strip=True)
            decision = cols[DECISION_INDEX].getText(strip=True)

            # Skip ZZ-Byes
            if "zz-bye" in cols[JUDGE_INDEX].getText(strip=True).lower():
                continue
            
            opponent_team = getIndividualNames(opponent_str)

            if (side.lower() == "aff" or side.lower() == "opp"):
                aff1 = cleanName(primary_team[FIRST_DEBATER])
                aff2 = cleanName(primary_team[SECOND_DEBATER])
                neg1 = cleanName(opponent_team[FIRST_DEBATER])
                neg2 = cleanName(opponent_team[SECOND_DEBATER])
            else:
                aff1 = cleanName(opponent_team[FIRST_DEBATER])
                aff2 = cleanName(opponent_team[SECOND_DEBATER])
                neg1 = cleanName(primary_team[FIRST_DEBATER])
                neg2 = cleanName(primary_team[SECOND_DEBATER])

            score = parseDecision(side, decision)

            # Remove Duplicates
            if (side.lower() != "aff" and side.lower() != "gov"):
                continue

            rounds.append({
                "Date": tournament_date,
                "Tournament": tournament_name,
                "Round": round,
                "Aff1": aff1,
                "Aff2": aff2,
                "Neg1": neg1,
                "Neg2": neg2,
                "Score": score
            })

    return rounds

# FIXME: Don't be so lazy
def scrapeTabroomJSON(path):
    """Parses JSON file obtained from the Tabroom.com API"""

    file = open(path, 'r')
    data = json.load(file)
    file.close()

    tournament_name = data.get("name")
    tournament_date = data.get("start").split(" ")[0]

    rounds = []
    for category in data.get("categories", []):
        for event in category.get("events", []):
            for round_obj in event.get("rounds", []):
                round = str(round_obj.get("name"))

                for section in round_obj.get("sections", []):
                    ballots = section.get("ballots", [])

                    aff1 = None
                    aff2 = None
                    neg1 = None
                    neg2 = None
                    aff_wins = 0
                    neg_wins = 0

                    for ballot in ballots:
                        side = ballot.get("side")
                        
                        # Calculate if this specific ballot was a win
                        is_win = False
                        scores = ballot.get("scores", [])
                        if scores:
                            win_val = scores[0].get("value")
                            if win_val == 1 or str(win_val).upper() == "W":
                                is_win = True
                                
                        # Tally the wins and parse names (safely handling Ironpersons)
                        if side == 1:
                            if not aff1: # Only parse names once
                                names = ballot.get("entry_name", "Unknown").split(" & ")
                                aff1 = cleanName(names[FIRST_DEBATER])
                                aff2 = cleanName(names[SECOND_DEBATER]) if len(names) > 1 else "Ironperson"
                            if is_win:
                                aff_wins += 1
                                
                        elif side == 2:
                            if not neg1: 
                                names = ballot.get("entry_name", "Unknown").split(" & ")
                                neg1 = cleanName(names[FIRST_DEBATER])
                                neg2 = cleanName(names[SECOND_DEBATER]) if len(names) > 1 else "Ironperson"
                            if is_win:
                                neg_wins += 1

                    # Skip ZZ-BYE
                    if not aff1 or not neg1:
                        continue

                    score = f"{aff_wins}-{neg_wins}"

                    rounds.append({
                        "Date": tournament_date,
                        "Tournament": tournament_name,
                        "Round": f"Rd {round}" if str(round).isdigit() else round,
                        "Aff1": aff1,
                        "Aff2": aff2,
                        "Neg1": neg1,
                        "Neg2": neg2,
                        "Score": score
                    })
    
    return rounds

def mainFTN():

    comps = [
        # ["https://forensicstournament.net/GGO/25/results/et/60064", "2025-9-26"],               # Golden Gate Openers
        # ["https://forensicstournament.net/BernacchiDay2/25/results/et/60966", "2025-11-22"],    # The Bernacchi
        # ["https://forensicstournament.net/NPDAFall/25/results/et/61323", "2025-12-5"],          # NPDA Fall Champs
        # ["https://forensicstournament.net/GreatSaltLake/25/results/et/57146", "2026-1-18"],     # Great Salt Lake
        # ["https://forensicstournament.net/TalkHawk/26/results/et/58539", "2026-1-30"],          # Talk Hawk
        # ["https://forensicstournament.net/NCFAChampionship/26/results/et/61949", "2026-2-20"]   # NCFA Championships
        # ["https://forensicstournament.net/NPDA/26/results/et/61912", "2026-2-28"]               # NPDA Nationals
    ]

    for i in range(len(comps)):
        url = comps[i][0]
        date = comps[i][1]

        r = scrapeFTN(url, date)

        interface.appendRoundsCSV(r)
        print("Scrapping...")

    df = interface.importRoundsCSV("rounds.csv")
    players = rating.processTournament(df)
    interface.exportRatingsCSV(players)

    aff = [players["Ian Kusmiantoro"], players["Chase Hatfield"]]
    neg = [players["Christina Sun"], players["Garret Slody"]]

    result = rating.model.predict_win([aff, neg])
    print(str(result[0] * 100) + "%")

def mainTabroom():
    files = [
        # "ginalane.json",
        # "rice.json",
        # "mound1.json",
        # "mound2.json",
        # "ggi.json",
        # "bigred.json"
        # "npte.json"
    ]

    for file in files:
        r = scrapeTabroomJSON(file)
        interface.appendRoundsCSV(r)
        print("Scrapping...")

    df = interface.importRoundsCSV("rounds.csv")
    players = rating.processTournament(df)
    interface.exportRatingsCSV(players)

mainFTN()