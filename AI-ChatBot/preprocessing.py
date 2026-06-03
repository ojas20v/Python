# preprocessing.py

import nltk
from nltk.corpus import stopwords, wordnet, words
from nltk.stem import PorterStemmer, LancasterStemmer, WordNetLemmatizer, SnowballStemmer
from rapidfuzz import process, fuzz

def nlp_init():
    """
    Downloads necessary NLTK data resources for tokenization, stopword removal,
    lemmatization, stemming, and POS tagging.
    This function should be called before using other NLP functions to ensure required resources are available.
    """
    # Download necessary NLTK resources quietly
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
    nltk.download('words', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)

def tokenize(text):
    """
    Tokenizes input text using NLTK's ToktokTokenizer.

    Args:
        text (str): Input string to tokenize.
    Returns:
        list: List of tokens (words/punctuation) from the input text.
    """
    tokenizer = nltk.ToktokTokenizer()
    tokens = tokenizer.tokenize(text)
    return tokens


def filter_stop_words(tokens, stop_words):
    """
    Removes stopwords from a list of tokens, but retains question words (wh-words).

    Args:
        tokens (list): List of tokens (words).
        stop_words (set): Set of stopwords to remove.
    Returns:
        list: Filtered list of tokens with stopwords removed, except for wh-question words.
    """
    filtered = []
    # Retain wh-question words even if they are in stopwords for question analysis.
    for word in tokens:
        if word not in stop_words:
            filtered.append(word)
        # Retain question words (wh-words) for potential question classification
        elif "which" in word or "what" in word or "who" in word or "how" in word or "when" in word or "where" in word or "why" in word:
            filtered.append(word)
    return filtered


def lemmatize_verb(words):
    """
    Lemmatizes a list of words as verbs using WordNetLemmatizer.
    This reduces each word to its dictionary verb form (e.g., 'running' -> 'run').

    Args:
        words (list): List of words to lemmatize.
    Returns:
        list: List of lemmatized words (verb form).
    """
    lemma = WordNetLemmatizer()
    # Using pos="v" for verbs; adjust as needed for other parts of speech.
    words = [lemma.lemmatize(word, pos="v") for word in words]
    return words

def lemmatize_noun(words):
    """
    Lemmatizes a list of words as nouns using WordNetLemmatizer.
    This reduces each word to its dictionary noun form (e.g., 'cars' -> 'car').

    Args:
        words (list): List of words to lemmatize.
    Returns:
        list: List of lemmatized words (noun form).
    """
    lemma = WordNetLemmatizer()
    words_lemma = []
    for word in words:
        words_lemma.append(lemma.lemmatize(word))
    return words_lemma


def stem_words(words, method="porter"):
    """
    Stems a list of words using the specified stemming algorithm.
    Stemming reduces words to their root form (e.g., 'running' -> 'run').

    Args:
        words (list): List of words to stem.
        method (str): Stemming method: 'porter', 'lancaster', or 'snowball' (default is 'porter').
    Returns:
        list: A list of stemmed words.
    Raises:
        ValueError: If an invalid stemming method is specified.
    """
    if method == "porter":
        stemmer = PorterStemmer()
    elif method == "lancaster":
        stemmer = LancasterStemmer()
    elif method == "snowball":
        stemmer = SnowballStemmer("english")
    else:
        raise ValueError("Invalid stemming method. Choose 'porter', 'lancaster', or 'snowball'.")
    return [stemmer.stem(word) for word in words]

def fuzzy_correct(word, vocab, threshold=85):
    """
    Attempts to correct a potentially misspelled word using fuzzy string matching.
    If a close match in the vocabulary is found above the threshold, returns the corrected word.
    Otherwise, returns the original word.

    Args:
        word (str): Word to correct.
        vocab (iterable): Vocabulary to match against.
        threshold (int): Minimum similarity score (0-100) to accept a correction.
    Returns:
        str: Corrected word if found, otherwise the original word.
    """
    match = process.extractOne(word, vocab, scorer=fuzz.ratio)
    if match and match[1] >= threshold:
        return match[0]  # Return best match
    return word

# Example usage of preprocessing functions:
if __name__ == "__main__":
    # Initialize required NLTK resources
    nlp_init()

    # Example input text
    text = "Running runners run and ran swiftly."

    # Convert text to lowercase and tokenize
    tokens = tokenize(text.lower())

    # Part-of-speech tagging of tokens
    tags = nltk.pos_tag(tokens)

    # Extract nouns, verbs, and adverbs using POS tags
    nouns = [token for token, pos in tags if pos.startswith('N')]
    verbs = [token for token, pos in tags if pos.startswith('V')]
    adverbs = [token for token, pos in tags if pos.startswith('W')]

    # Lemmatize verbs to their base form
    lemmas = lemmatize_verb(verbs)

    # Print results to demonstrate preprocessing steps
    print("Original text:", text)
    print("Tokens:", tokens)
    print("Nouns:", nouns)
    print("Verbs:", verbs)
    print("Adverbs:", adverbs)
    print("Lemmatized verbs:", lemmas)