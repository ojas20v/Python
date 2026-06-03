# inference_engine.py
"""
Inference engine for the Aniworld chatbot powered by Satoru Gojo persona.
Processes user input to provide anime-related information, recommendations,
and fun facts using NLP techniques and a custom anime dataset.
"""

import nltk
nltk.download('words')
import random
import re
from nltk.corpus import words,stopwords,wordnet
from preprocessing import tokenize, filter_stop_words, lemmatize_noun, lemmatize_verb, fuzzy_correct

import reading_csv as rcsv

question = 0

awaiting_preference = None  # Global flag for comparative queries

# Custom synonyms for anime-specific terms
anime_synonyms = {
    "gojo": {"gojo", "satoru", "satoru gojo", "Saturo", "Gojo"},
    "megumi": {"megumi", "fushiguro", "megumi fushiguro"},
    "nobara": {"nobara", "kugisaki", "nobara kugisaki"},

}

english_vocab = set(words.words())

def get_synonyms(word):
    """
    Retrieve a set of synonyms for the given word using custom synonyms (if available) and WordNet.
    All words are converted to lowercase.
    """
    word = word.lower()
    synonyms = set()

    # Add custom synonyms if available
    if word in anime_synonyms:
        synonyms.update(anime_synonyms[word])

    # Add WordNet synonyms
    for syn in wordnet.synsets(word):
        for lemma in syn.lemmas():
            synonyms.add(lemma.name().lower().replace('_', ' '))

    return synonyms


def get_response(user_input, threshold=80):
    """
    Processes user input and returns an appropriate response in a Satoru Gojo style.

    Steps:
      1. Convert input to lowercase.
      2. Tokenize the input.
      3. Remove greeting tokens if other meaningful words exist.
      4. Process special conditions (comparative queries, summaries, counts, etc.).
      5. If none match, fallback to token-based and fuzzy matching.

    Returns:
      A string response appropriate to the user's query or a default fallback message.
    """
    global question
    flag = 0
    string = ""
    #user_input = user_input.lower().strip()

    pattern = r'"(.*?)"'
    matches = re.findall(pattern, user_input)

    if "what about" in user_input.lower() or "how about" in user_input.lower():
        string += "To answer you previous question: "
    else:
        question = 0

    anime_names = []
    if matches:
        if len(matches) > 1:
            for match in matches:
                anime_names.append(match.lower())

        anime_name = matches[0].lower()
    else:
        anime_name = ""

    # --- 10) Token-Based Matching with Synonym and Fuzzy Matching ---
    tokens = tokenize(user_input.lower())

    corrected_tokens = [fuzzy_correct(word, english_vocab) for word in tokens]
    filtered = filter_stop_words(corrected_tokens, stopwords.words('english'))

    tags = nltk.pos_tag(filtered)
    # import streamlit as st
    # st.write("POS Tags:", tags)
    nouns = [token for token, pos in tags if pos.startswith('N')]
    verbs = [token for token, pos in tags if pos.startswith('V')]
    w_adverbs = [token for token, pos in tags if pos.startswith('W')]
    adverbs = [token for token, pos in tags if pos.startswith('R')]
    adjectives = [token for token, pos in tags if pos.startswith('J')]
    verbs_lemm = lemmatize_verb(verbs)
    nouns_lemm = lemmatize_noun(nouns)

    # st.write("Anime name: ", anime_name)
    # st.write("POS w adverbs:", w_adverbs)
    # st.write("POS nouns:", nouns_lemm)
    # st.write("POS verbs:", verbs_lemm)

    # --- Implemented Responses ---

    # 1) Greetings
    greetings = {"hey", "hello", "hi", "greetings"}
    if greetings.intersection(set(tokens + nouns_lemm)):
        string += "Oh, hey there! Satoru Gojo at your service.\n"
        flag = 1

    # 15) Gojo-style quotes intent
    # Respond with a random Gojo quote if user asks for quotes, funny or badass lines, or related keywords
    if (
            "quote" in nouns_lemm
            or "funny" in adjectives + nouns_lemm
            or "gojo" in nouns_lemm
            or "line" in nouns_lemm
            or "cool" in adjectives
            or "badass" in adjectives + nouns_lemm
            or "something" in nouns_lemm and ("funny" in adjectives + nouns_lemm or "badass" in adjectives + nouns_lemm)
            or question == 15
    ):
        quotes = [
            "Limitless power, infinite style — that's just how I roll 😎 ~ Gojo",
            "I’m the honored one. And no, you can't copy this drip.",
            "Satoru Gojo, at your service — stronger than plot armor itself.",
            "You blinked? Too late. I already flexed reality."
        ]
        string += random.choice(quotes)
        flag = 1
        question = 15

    # 2) Anime recommendation by mood intent
    # Provide anime recommendations based on mood-related adjectives or nouns
    mood_keywords = {
        "sad": "drama",
        "romantic": "romance",
        "comic": "comedy",
        "dark": "horror",
        "action": "action",
        #"relaxing": "slice"
    }

    if "recommend" in verbs_lemm or question == 2:
        for word in adjectives + nouns_lemm + verbs_lemm:
            if word in mood_keywords:
                genre = mood_keywords[word]
                string += rcsv.getRecommendationByMood(genre)
                flag = 1
                question = 2

    # 3) Comparative query: which is better?
    # Handle queries comparing two anime to determine which is better
    if 'which' in w_adverbs or question == 3:
       if 'better' in adverbs or question == 3:
           string+=rcsv.getBetter(anime_names[0], anime_names[1])
           flag = 1
           question = 3
#changes
    # 4) Summary or synopsis requests
    # Provide summary or synopsis of the specified anime
    if 'give' in verbs_lemm or 'what' in w_adverbs or question == 4:
        if 'summary' in adjectives or 'synopsis' in nouns_lemm or question == 4:
            string += rcsv.getSummary(anime_name)
            flag = 1
            question = 4

    # 5) Episode count queries
    # Return the number of episodes for the specified anime
    if 'many' in adjectives or question == 5:
        if "episode" in nouns_lemm or "episode" in verbs_lemm or question == 5:
            string += rcsv.getEpisodes(anime_name)
            flag = 1
            question = 5

    # 6) Genre queries
    # Provide genre information about the specified anime
    if 'what' in w_adverbs or question == 6:
        if "genre" in verbs_lemm or question == 6:
            string += rcsv.getGenre(anime_name)
            flag = 1
            question = 6
    if 'give' in verbs_lemm:
        if "genre" in nouns_lemm:
            string += rcsv.getGenre(anime_name)
            flag = 1
            question = 6

    # 7) Rating queries
    # Provide rating information for the specified anime
    if 'what' in w_adverbs or 'give' in verbs_lemm or question == 7:
        if "rating" in nouns_lemm or question == 7:
            string += rcsv.getRating(anime_name)
            flag = 1
            question = 7
    if 'how' in w_adverbs:
        if "rat" in verbs_lemm:
            string += rcsv.getRating(anime_name)
            flag = 1
            question = 7

    # 8) Score queries
    # Provide score information for the specified anime
    if'give' in verbs_lemm or question == 8:
        if "score" in nouns_lemm or question == 8:
            string += rcsv.getScore(anime_name)
            flag = 1
            question = 8
    if 'what' in w_adverbs:
        if "score" in verbs_lemm:
            string += rcsv.getScore(anime_name)
            flag = 1
            question = 8
    if 'how' in w_adverbs:
        if "score" in verbs_lemm:
            string += rcsv.getScore(anime_name)
            flag = 1
            question = 8

    # 9) Air date / release queries
    # Provide airing or release date information for the specified anime
    if 'when' in w_adverbs or question == 9:
        if (
            "air" in nouns_lemm
            or "release" in nouns_lemm
            or "premiere" in nouns_lemm or question == 9
        ):
            string += rcsv.getAired(anime_name)
            flag = 1
            question = 9
    if 'what' in w_adverbs:
        if 'year' in nouns_lemm:
            string += rcsv.getAired(anime_name)
            flag = 1
            question = 9

    # 10) Duration queries
    # Provide duration or length information for the specified anime
    if 'how' in w_adverbs or question == 10:
        if (
            "long" in adjectives
            or "time" in nouns_lemm or question == 10
        ):
            string += rcsv.getDuration(anime_name)
            flag = 1
            question = 10
    if 'what' in w_adverbs:
        if (
                "duration" in nouns_lemm
                or "time" in nouns_lemm
                or "length" in nouns_lemm
        ):
            string += rcsv.getDuration(anime_name)
            flag = 1
            question = 10

    # 11) Highest score queries
    # Provide information about the anime with the highest score
    if (
        ("which" in w_adverbs or "what" in w_adverbs or question == 11)
        and (
            "best" in adjectives
            or "top" in adjectives
            or "highest" in adjectives
            or "score" in nouns_lemm
            or question == 11
        )
    ):
        string += rcsv.getHighestScore()
        flag = 1
        question = 11

    # Fallback pattern for highest-rated anime phrasing
    if "highest-rated" in user_input.lower() or "highest rated anime" in user_input.lower():
        string += rcsv.getHighestScore()
        flag = 1
        question = 11

    # 16) Japanese name queries
    # Provide the Japanese name or alternate name of the specified anime
    if 'how' in w_adverbs or question == 16:
        if 'Japanese' in adjectives or question == 16:
            if 'call' in verbs_lemm or question == 16:
                string += rcsv.getOtherName(anime_name)
                flag = 1
                question = 16

    # 12) Anime trivia/fun facts intent
    # Respond with random anime trivia or fun facts when requested
    if (
        "fact" in nouns_lemm
        or "trivia" in nouns_lemm
        or "know" in verbs_lemm
        or "information" in nouns_lemm or question == 12
    ):
        facts = [
            "Spirited Away is the first anime film to win an Oscar.",
            "One Piece has sold more manga copies than Batman.",
            "Attack on Titan was originally pitched as a zombie manga.",
            "Naruto’s ramen obsession was inspired by the creator’s love for ramen.",
            "My Neighbor Totoro and Grave of the Fireflies were released as a double feature. Emotional whiplash."
        ]
        string += random.choice(facts)
        flag = 1
        question = 12

    # 13) Questions about the chatbot itself (expanded intent detection)
    # Provide information about the chatbot when users ask about it
    chatbot_keywords = {"chatbot", "chat", "bot", "aniworld", "assistant"}
    raw_tokens = set(tokens)
    if (
        ("what" in w_adverbs or "tell" in verbs_lemm or "about" in raw_tokens or "this" in raw_tokens)
        and chatbot_keywords.intersection(set(nouns_lemm + verbs_lemm + list(raw_tokens)))
    ):
        string += "You're talking to Aniworld — your anime-savvy assistant powered by none other than the strongest, Satoru Gojo!\nI help you explore anime summaries, details, and juicy facts. Just ask away!"
        flag = 1
        question = 13

    # 14) Fallback if nothing matches
    # Default response when no other intents are detected
    if flag == 0:
        string += "Oh? I might be the strongest, but even I can't read minds.\nTry the anime you fancy!"
    return string
