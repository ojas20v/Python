import pandas as pd

"""
reading_csv.py

This module provides functions to interact with an anime dataset loaded from a CSV file.
It allows querying various attributes about anime such as synopsis, episodes, rating, score,
genres, aired dates, comparisons between anime, highest scoring anime, recommendations by mood,
and episode duration.

The dataset is filtered to include only TV-type anime with valid scores and aired dates.
Duplicates based on anime names are removed to ensure unique entries.

Functions:
- getSummary(anime_name): Returns the synopsis of the specified anime.
- getEpisodes(anime_name): Returns the total number of episodes for the specified anime.
- getRating(anime_name): Returns the rating of the specified anime.
- getScore(anime_name): Returns the score of the specified anime.
- getGenre(anime_name): Returns the genres of the specified anime.
- getAired(anime_name): Returns the aired date of the specified anime.
- getBetter(anime_name1, anime_name2): Compares two anime based on their scores.
- getHighestScore(): Returns the highest scoring anime in the dataset.
- getRecommendationByMood(mood): Recommends an anime based on the specified mood.
- getDuration(anime_name): Returns the typical duration of an episode of the specified anime.
"""

# Load the anime dataset from CSV
anime_df = pd.read_csv('anime-dataset-2023.csv')

# Remove duplicate entries based on the 'Name' column and reset index
anime_df = anime_df.drop_duplicates(subset=['Name']).reset_index(drop = True) #Drops duplicates

# Filter out entries where 'Score' is 'UNKNOWN' and convert 'Score' to numeric, coercing errors to NaN
anime_df = anime_df[anime_df['Score'] != 'UNKNOWN']
anime_df['Score'] = pd.to_numeric(anime_df['Score'], errors='coerce')

# Filter out entries where 'Aired' is 'not available' (case insensitive) or contains '?'
anime_df = anime_df[
    (anime_df['Aired'].str.lower() != 'not available') &  # Case-insensitive match
    (~anime_df['Aired'].str.contains(r'\?', na=False))    # Contains '?' check
].reset_index(drop=True)

# Convert 'Episodes' column to numeric, coercing errors to NaN
anime_df['Episodes'] = pd.to_numeric(anime_df['Episodes'], errors='coerce')

# Keep only entries where 'Type' is 'TV' and reset index
anime_df = anime_df[anime_df['Type'] == 'TV'].reset_index(drop=True)


def getSummary(anime_name):
    """
    Retrieve the synopsis summary for the given anime name.

    Parameters:
    - anime_name (str): The name of the anime to search for.

    Returns:
    - str: Synopsis of the anime if found; otherwise, a no matches found message.

    Logic:
    - Searches for exact case-insensitive matches in the 'Name' column.
    - If no match, searches in the 'English name' column.
    - Collects synopses from all matching TV-type entries.
    - Removes newlines in the synopsis for readability.
    """
    string = ""
    summaries = []
    # Find anime entries matching the name (case-insensitive)
    matching_anime = anime_df[anime_df['Name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        # If no match in 'Name', try 'English name'
        matching_anime = anime_df[anime_df['English name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        # Collect synopses from all matching TV-type anime
        for (null,anime) in matching_anime.iterrows():
            if pd.notna(anime['Synopsis']) and anime['Type'] == "TV":
                clean_synopsis = remove_newlines(anime['Synopsis'])
                summaries.append(f"This \"{anime['Name']}\" has the following synopsis:\n{clean_synopsis}\n")

        if not summaries:
            string = f"No synopsis found for '{anime_name}' in TV-type entries."
        else:
            string = "\n".join(summaries)

    return string

def getEpisodes(anime_name):
    """
    Retrieve the total number of episodes for the given anime name.

    Parameters:
    - anime_name (str): The name of the anime to search for.

    Returns:
    - str: Total episodes count if found; otherwise, a no matches found message.

    Logic:
    - Searches for exact case-insensitive matches in 'Name' and 'English name'.
    - Sums episodes for all matching TV-type entries.
    """
    episodes = 0
    flag = 0
    string = ""

    # Find anime entries matching the name (case-insensitive)
    matching_anime = anime_df[anime_df['Name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        # If no match in 'Name', try 'English name'
        matching_anime = anime_df[anime_df['English name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        # Sum episodes for all matching TV-type anime
        for (null,anime) in matching_anime.iterrows():
            if pd.notna(anime['Episodes']) and anime['Type'] == "TV":
                episodes += anime['Episodes']
                flag = 1
            elif pd.notna(anime['Episodes']):
                flag = 2

        if flag == 1:
            string = f"The anime \"{anime_name}\" has {episodes} episodes.\n"

    return string

def getRating(anime_name):
    """
    Retrieve the rating of the given anime name.

    Parameters:
    - anime_name (str): The name of the anime to search for.

    Returns:
    - str: Rating if found; otherwise, a no matches found message.

    Logic:
    - Searches for exact case-insensitive and stripped matches in 'Name' and 'English name'.
    - Returns the rating of the first matching TV-type entry.
    """
    flag = 0
    string = ""
    rating = ""

    # Find anime entries matching the name (case-insensitive, stripped)
    matching_anime = anime_df[anime_df['Name'].str.lower().str.strip() == anime_name.lower().strip()]

    if matching_anime.empty:
        # If no match in 'Name', try 'English name'
        matching_anime = anime_df[anime_df['English name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        # Retrieve rating from the first matching TV-type anime
        for (null,anime) in matching_anime.iterrows():
            if pd.notna(anime['Rating']) and anime['Type'] == "TV":
                rating = anime['Rating']
                flag = 1

        if flag == 1:
            string = f"The anime \"{anime_name}\" is rated {rating}.\n"

    return string

def getScore(anime_name):
    """
    Retrieve the score of the given anime name.

    Parameters:
    - anime_name (str): The name of the anime to search for.

    Returns:
    - str: Score out of 10 if found; otherwise, a no matches found message.

    Logic:
    - Searches for exact case-insensitive matches in 'Name' and 'English name'.
    - Returns the score of the first matching TV-type entry.
    """
    flag = 0
    string = ""
    score = 0;

    # Find anime entries matching the name (case-insensitive)
    matching_anime = anime_df[anime_df['Name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        # If no match in 'Name', try 'English name'
        matching_anime = anime_df[anime_df['English name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        # Retrieve score from the first matching TV-type anime
        for (null,anime) in matching_anime.iterrows():
            if pd.notna(anime['Score']) and anime['Type'] == "TV":
                score = anime['Score']
                flag = 1

        if flag == 1:
            string = f"The anime \"{anime_name}\" is scored {score} out of 10.\n"

    return string

def remove_newlines(text):
    """
    Remove double newline characters from the given text.

    Parameters:
    - text (str): Text to clean.

    Returns:
    - str: Text with double newlines replaced by a single space.
    """
    text = text.replace('\n\n', ' ')
    return text


def getGenre(anime_name):
    """
    Retrieve the genres of the given anime name.

    Parameters:
    - anime_name (str): The name of the anime to search for.

    Returns:
    - str: Genres if found; otherwise, a no matches found message.

    Logic:
    - Searches for exact case-insensitive matches in 'Name' and 'English name'.
    - Collects genres from all matching TV-type entries.
    """
    genre_list = ""
    flag = 0;
    string = ""

    # Find anime entries matching the name (case-insensitive)
    matching_anime = anime_df[anime_df['Name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        # If no match in 'Name', try 'English name'
        matching_anime = anime_df[anime_df['English name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        genre_list = []
        # Collect genres from all matching TV-type anime
        for (null, anime) in matching_anime.iterrows():
            if pd.notna(anime['Genres']) and anime['Type'] == "TV":
                genre_list.append(anime['Genres'])
                flag = 1

        if flag == 1:
            string = f"The anime \"{anime_name}\" has the following genres: {genre_list}.\n"

    return string

def getAired(anime_name):
    """
    Retrieve the aired date of the given anime name.

    Parameters:
    - anime_name (str): The name of the anime to search for.

    Returns:
    - str: Aired date if found; otherwise, a no matches found message.

    Logic:
    - Searches for exact case-insensitive and stripped matches in 'Name' and 'English name'.
    - Returns the aired date of the first matching TV-type entry.
    """
    string = ""
    # Find anime entries matching the name (case-insensitive, stripped)
    matching_anime = anime_df[anime_df['Name'].str.lower().str.strip() == anime_name.lower().strip()]

    if matching_anime.empty:
        # If no match in 'Name', try 'English name'
        matching_anime = anime_df[anime_df['English name'].str.lower().str.strip() == anime_name.lower().strip()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        aired_dates = []
        # Collect aired dates from matching TV-type anime
        for (null, anime) in matching_anime.iterrows():
            if pd.notna(anime['Aired']) and anime['Type'] == "TV":
                aired_dates.append(anime['Aired'])

        if aired_dates:
            string = f"The anime \"{anime_name.title()}\" aired on: {aired_dates[0]}.\n"
        else:
            string = f"Hmm... I couldn’t quite find the release date for {anime_name.title()}."

    return string

def getBetter(anime_name1, anime_name2):
    """
    Compare two anime based on their scores and determine which is better.

    Parameters:
    - anime_name1 (str): The first anime name.
    - anime_name2 (str): The second anime name.

    Returns:
    - str: A message indicating which anime is better or if they are equally good, or if not found.

    Logic:
    - Searches for exact case-insensitive matches in 'Name' and 'English name' for both anime.
    - Compares scores of the first matching TV-type entries.
    """
    string = ""
    rating1 = 0
    rating2 = 0

    # Find first anime entries matching the name (case-insensitive)
    matching_anime1 = anime_df[anime_df['Name'].str.lower() == anime_name1.lower()]
    matching_anime2 = anime_df[anime_df['Name'].str.lower() == anime_name2.lower()]

    if matching_anime1.empty:
        # If no match in 'Name', try 'English name' for first anime
        matching_anime1 = anime_df[anime_df['English name'].str.lower() == anime_name1.lower()]

    if matching_anime2.empty:
        # If no match in 'Name', try 'English name' for second anime
        matching_anime2 = anime_df[anime_df['English name'].str.lower() == anime_name2.lower()]

    if matching_anime1.empty and matching_anime2.empty:
        string = "Neither anime was not found."
    elif matching_anime1.empty:
        string = f"{anime_name1} was not found."
    elif matching_anime2.empty:
        string = f"{anime_name2} was not found."
    else:
        # Retrieve scores from first matching TV-type anime for both
        for (null, anime) in matching_anime1.iterrows():
            if pd.notna(anime['Score']) and anime['Type'] == "TV":
                rating1 = anime['Score']

        for (null, anime) in matching_anime2.iterrows():
            if pd.notna(anime['Score']) and anime['Type'] == "TV":
                rating2 = anime['Score']

        # Compare scores and generate result string
        if rating1 > rating2:
            string = f"{anime_name1} is better than {anime_name2}.\n"
        elif rating1 < rating2:
            string = f"{anime_name2} is better than {anime_name1}.\n"
        else:
            string = f"Both {anime_name1} and {anime_name2} are equally good.\n"

    return string

def getHighestScore():
    """
    Find the highest scoring anime in the dataset.

    Returns:
    - str: The name and score of the highest scoring TV-type anime.

    Logic:
    - Iterates through all TV-type anime entries and tracks the highest score.
    """
    string = ""
    highest_score = 0
    highest_score_anime = ""

    # Iterate through all TV-type anime to find highest score
    for ( null, anime) in anime_df.iterrows():
        if pd.notna(anime['Score']) and anime['Type'] == "TV":
            if anime['Score'] > highest_score:
                highest_score = anime['Score']
                highest_score_anime = anime['Name']

    string = f"The highest scoring anime is \"{highest_score_anime}\" with a score of {highest_score}.\n"

    return string

def getRecommendationByMood(mood):
    """
    Recommend an anime based on the specified mood.

    Parameters:
    - mood (str): The mood to filter genres by.

    Returns:
    - str: A recommendation message or a no matches found message.

    Logic:
    - Filters anime whose genres contain the mood keyword (case-insensitive).
    - Among matching TV-type anime, selects the one with the highest score.
    """
    mood = mood.lower().strip()
    # Filter anime whose genres contain the mood keyword (case-insensitive)
    matching = anime_df[anime_df['Genres'].str.lower().str.contains(mood, na=False)]

    if matching.empty:
        return f"Hmm... I couldn't find any anime with a '{mood}' vibe. Try another mood!"
    else:
        highest_score = -1
        highest_score_anime = ""

        # Iterate through matching anime to find highest scoring TV-type anime
        for (_, anime) in matching.iterrows():
            score = anime['Score']
            anime_type = anime['Type']

            if pd.notna(score) and anime_type == "TV":
                if highest_score < score:
                    highest_score = score
                    highest_score_anime = anime['Name']

        if highest_score_anime:
            return (f"If you're in the mood for something {mood}, I’d recommend \"{highest_score_anime}\" "
                    f"— it's rated {highest_score} and might just hit the spot!")
        else:
            return f"Hmm... I found some titles, but none fit the mood and type well enough. Try another?"


def getDuration(anime_name):
    """
    Retrieve the typical duration of an episode of the given anime name.

    Parameters:
    - anime_name (str): The name of the anime to search for.

    Returns:
    - str: Duration if found; otherwise, a no matches found message.

    Logic:
    - Searches for exact case-insensitive matches in 'Name' and 'English name'.
    - Returns the duration of the first matching TV-type entry.
    """
    string = ""
    flag = 0

    # Find anime entries matching the name (case-insensitive)
    matching_anime = anime_df[anime_df['Name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        # If no match in 'Name', try 'English name'
        matching_anime = anime_df[anime_df['English name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        duration = ""
        # Retrieve duration from the first matching TV-type anime
        for (_, anime) in matching_anime.iterrows():
            if pd.notna(anime['Duration']) and anime['Type'] == "TV":
                duration = anime['Duration']
                flag = 1

        if flag == 1:
            string = f"The typical duration of an episode of \"{anime_name}\" is {duration}.\nNot too long — unless you binge it all!"
        else:
            string = f"Hmm... I couldn’t find how long each episode of {anime_name} is. Maybe it's timeless?"

    return string

def getOtherName(anime_name):
    string = ""
    flag = 0
    japanese = ""

    matching_anime = anime_df[anime_df['Name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        matching_anime = anime_df[anime_df['English name'].str.lower() == anime_name.lower()]

    if matching_anime.empty:
        string = "No matches found."
    else:
        for (_, anime) in matching_anime.iterrows():
            if pd.notna(anime['Other name']) and anime['Type'] == "TV":
                japanese = anime['Other name']
                flag = 1

        if flag == 1:
            string = f"The way Japanese people call the anime {anime_name} is: {japanese}"

    return string