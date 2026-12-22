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


# KNOWN DATA EXCEPTIONS

# Known data exceptions

data_exceptions = [
    {
        "Player": "Giannis Antetokounmpo",
        "Year": 2016,
        "Issue": "Missing season record",
        "Status": "Needs external verification"
    },
    {
        "Player": "Klay Thompson",
        "Year": 2020,
        "Issue": "No playing season due to injury",
        "Status": "Expected absence"
    },
    {
        "Player": "Klay Thompson",
        "Year": 2021,
        "Issue": "No playing season due to injury",
        "Status": "Expected absence"
    },
    {
        "Player": "Nikola Jokic",
        "Year": 2023,
        "Issue": "Missing season record",
        "Status": "Needs external verification"
    },
    {
        "Player": "Nikola Jokic",
        "Year": 2024,
        "Issue": "Missing season record",
        "Status": "Needs external verification"
    }
]

exceptions_df = pd.DataFrame(data_exceptions)

print("\n--- DATA EXCEPTIONS ---")
print(exceptions_df.to_string(index=False))


# Identify career gaps
print("\n--- INTERNAL CAREER GAPS ---")

for player in sorted(player_data["Player"].unique()):

    player_years = sorted(
        player_data.loc[
            player_data["Player"] == player, "Year"
        ].tolist()
    )

    first_year = min(player_years)
    last_year = max(player_years)

    expected_years = set(range(first_year, last_year + 1))
    actual_years = set(player_years)

    missing_years = sorted(expected_years - actual_years)

    if missing_years:
        print(f"{player}: {missing_years}")
    else:
        print(f"{player}: No internal gaps")


# VERIFY EXISTENCE OF TOT RECORDS
# Inspect available season values
print("\n--- DATASET SEASON VALUES ---")

print(sorted(df["Year"].unique().tolist()))

# Check for combined-team records (tot)
print("\n--- COMBINED TEAM RECORDS ---")
tot_records = df[
    df["Team"].astype("string").str.strip().str.upper() == "TOT"
]
print("Total TOT records:", len(tot_records))

if not tot_records.empty:
    print(tot_records[
        ["player", "Year", "Team"]
          ].head(20).to_string(index=False))

# Find players wiht multiple team records in one year
print("\n--- MULTIPLE TEAM RECORDS ACROSS DATASET")

team_counts = (
    df.groupby(["Player", "Year"])["Team"]
    .nunique()
)

multi_team = team_counts[team_counts > 1]
print("Player-season combinations with multiple teams:", len(multi_team))

if not multi_team.empty:
    multi_team_keys = multi_team.reset_index()[
        ["Player", "Year"]
    ]
    multi_team_details = df.merge(
        multi_team_keys,
        on=["Player", "Year"],
        how="inner"
    ).sort_values(["Player", "Year", "Team"])

    print(
        multi_team_details[
            ["Player", "Year", "Team"]
        ].head(40).to_string(index=False)
    )


# Checking season year convention

print("\n--- SEASON LABEL VERIFICATION ---")

verification_players = [
    "Stephen Curry",
    "Giannis Antetokounmpo",
    "Nikola Jokic",
    "Klay Thompson"
]

for player in verification_players:

    records = player_data[
        player_data["Player"] == player
    ].sort_values("Year")

    print(f"\n{player}")

    print(
        records[
            ["Year", "Age", "Team", "G", "PTS"]
        ].to_string(index=False)
    )


# Create a working copy of selected player data
analysis_df = player_data.copy()

# Convert ending-year labels into NBA season labels
analysis_df["Season"] = (
    (analysis_df["Year"] - 1).astype(str)
    + "-"
    + analysis_df["Year"].astype(str).str[-2:]
)
# Inspect dataset structure
print("\n--- DATASET STRUCTURE ---")

print("\nColumn names:")
print(analysis_df.columns.tolist())

print("\nData types:")
print(analysis_df.dtypes)

print("\nDataset information:")
analysis_df.info()

# Reset index for the working dataset
analysis_df = analysis_df.reset_index(drop=True)

# Remove columns not needed for initial player development analysis
analysis_df = analysis_df.drop(columns=["Salary"])

# Display cleaned dataset dimensions
print("\n--- PREPARED DATASET ---")
print("Dataset shape:", analysis_df.shape)

# Confirm index starts at zero
print("\nFirst five records:")
print(analysis_df.head().to_string(index=False))

# Display standardized season labels
print("\n--- STANDARDIZED NBA SEASONS ---")

print(
    analysis_df[
        ["Player", "Year", "Season"]
    ].head(15).to_string(index=False)
)

# ---------------------- STATISTICAL CATEGORIES FOR PLAYER DEVELOPMENT ------------------
development_categories = {
    "Scoring": [
        "PTS",
        "FGA",
        "FTA"
    ],
    "Shooting": [
        "FG%",
        "3P%",
        "2P%",
        "eFG%",
        "FT%",
        "3PA"
    ],
    "Playmaking": [
        "AST",
        "TOV"
    ],
    "Rebounding": [
        "ORB",
        "DRB"
    ],
    "Defense": [
        "STL",
        "BLK",
        "PF"
    ],
    "Role & Usage": [
        "MP",
        "GS",
        "G",
        "Pos",
        "Team"
    ]
}
# ---------------------------- PER 36 Calculations -------------------------
per_36_stats = [
    "PTS",
    "FGA",
    "FTA",
    "3PA",
    "AST",
    "TOV",
    "ORB",
    "DRB",
    "STL",
    "BLK",
    "PF"
]
# calculate each stat relative to 36 min.
for stat in per_36_stats:
    analysis_df[f"{stat}_36"] = (
        analysis_df[stat] / analysis_df["MP"]
    ) * 36
# sort records by player and season
analysis_df = analysis_df.sort_values(
    by=["Player", "Year"]
).reset_index(drop=True)
#Display per-36 stats
print("\n--- PER 36-MINUTE STATISTICS ---")
print(
    analysis_df[
        ["Player", "Season", "MP", "PTS_36", "AST_36", "TRB", "STL_36", "BLK_36"]
    ].head(15).round(2).to_string(index=False)
)



# Display category structure
print("\n--- DEVELOPMENT CATEGORIES ---")
for category, stats in development_categories.items():
    print(f"\n{category}:")
    for stat in stats:
        print(f"  - {stat}")
