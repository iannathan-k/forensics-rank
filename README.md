# Overview

Forensics-Rank is a ranking program to assign ratings to NPDA debaters over the year. It uses [OpenSkill](https://github.com/vivekjoshy/openskill.py) behind the scenes, along with pulling data from FTN.

## Operation

Currently a work in progress, Forensics-Rank doesn't have much of a way to interact with the user, but you can refer to the ratings.csv or rounds.csv to see currently compliations.

## Rating Estimations

Ratings are currently a work in progress, as debaters don't do many rounds, it is difficult to accurately gauge a scale. The "ELO" has been determined by converting the ordinal with an alpha value of 67 and target of 800. This means that new debaters will have a baseline rating of 800, and a multiplier of 67.

This does not reflect real life Glicko, Glicko-2 or ELO ratings, but the probabilities are still correct when calculating through OpenSkill.

## Todo

1. Tabroom.com Crawling
2. Speechwire Crawling
3. Round Probabilities
4. Tournament Predictions
5. Name/Data Cleaner

##### Ian Nathan Kusmiantoro, 2026