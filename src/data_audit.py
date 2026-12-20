from multiprocessing.reduction import duplicate

import pandas as pd

# Load dataset
df = pd.read_csv(
    "../data/NBA Player Stats and Salaries_2010-2025.csv")

# My selected players
players = [
    "Stephen Curry",
    "Trae Young",
    "Nikola Jokic",
    "Giannis Antetokounmpo",
    "Kyrie Irving",
    "Klay Thompson",
    "Jaylen Brown",
    "CJ McCollum",
    "Draymond Green",
    "Brook Lopez",
    "Danny Green",
    "Derrick White"
]


# Filter the dataset to the selected players
player_data = df[df["Player"].isin(players)].copy() #.isin(players) checks whether each value belongs to the player list
                                                    #.copy() creates an independent filtered df

# Count the number of seasons for each player
season_counts = (
    player_data.groupby("Player")["Year"]
    .nunique()    # counts distinct values. (counts seasons, not rows)
    .sort_values(ascending=False) # sorts the resulting counts
)

print("\n--- SEASONS AVAILABLE PER PLAYER ---")
print(season_counts)

# Check for duplicate player-season records
duplicates = player_data[
    player_data.duplicated(
        subset=["Player", "Year"],
        keep=False
    )
].sort_values(["Player", "Year"])

print("\n--- DUPLICATE PLAYER-SEASON RECORDS ---")
if duplicates.empty:
    print("No duplicate player-season records found.")
else:
    print(duplicates[["Player", "Year", "Team"]].to_string(index=False))


#Check missing values in important columns
important_columns = [
    "Age", "G", "GS", "MP", "PTS", "FG%",
    "3P%", "FT%", "TRB", "AST", "STL", "BLK", "TOV"
]
missing_values = player_data[important_columns].isna().sum()

print("\n--- MISSING VALUES ---")
print(missing_values)

# Missing shooting percentages for 3p and FT
print("\n--- RECORDS WITH MISSING SHOOTING PERCENTAGES ---")

missing_shooting = player_data[
    player_data[["3P%", "FT%"]].isna().any(axis=1)
]

print(
    missing_shooting[
        ["Player", "Year", "Team", "3PA", "3P%", "FTA", "FT%"]
    ].to_string(index=False)
)

# CHECK FOR TEAM CHANGES
print("\n--- TEAM VALUES IN SELECTED PLAYER DATA ---")

print(
    player_data["Team"]
    .value_counts()
    .to_string()
)

print("\n--- PLAYERS WITH MULTIPLE TEAM RECORDS ---")

team_counts = (
    player_data.groupby(["Player", "Year"])["Team"]
    .nunique()
)

multi_team = team_counts[team_counts > 1]

print(multi_team if not multi_team.empty else "None found")


#Season coverage by player (to identify gaps in data)
print("\n--- SEASON COVERAGE BY PLAYER ---")

for player in sorted(player_data["Player"].unique()):
    seasons = sorted(
        player_data.loc[
            player_data["Player"] == player, "Year"
        ].unique().tolist()
    )

    print(f"{player}: {seasons}")

# IDENTIFY MISSING SEASONS
all_years = set(range(2010, 2026))

for player in sorted(player_data["Player"].unique()):
    player_years = set(
        player_data.loc[
            player_data["Player"] == player, "Year"       # This will identify every year from 2010-2025 where player doesn't have a record
        ].tolist()
    )

    missing_years = sorted(all_years - player_years)
    print(f"{player}: {missing_years}")