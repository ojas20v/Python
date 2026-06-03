

AniWorld - Gojo Chatbot
========================

Group Members: Ojas Vaidya & Alan  Vaughn Liberman
Course: Knowledge Based Systems
Submission Date: 19/05/2025


Description
-----------
AniWorld is an anime-focused chatbot designed with a Gojo Satoru persona. It provides interactive responses based
on user input, including anime summaries, ratings, recommendations, quotes, trivia, and more — powered by a CSV-based
 anime dataset and built with Python and Streamlit.


How to Run the Program
----------------------
1. **Install Required Packages**
   Before running the project, install the necessary dependencies:
   ```
   pip install -r requirements.txt
   ```

   If `requirements.txt` is not provided, install manually:
   ```
   pip install streamlit pandas nltk rapidfuzz
   ```
also to ask questions to the chatbot u need to put the anime words in the "", for eg
   ```
   "What is the summary of "Naruto"?"
   ```
2. **Download NLTK Data (First Run Only)**
   ```
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('omw-1.4'); nltk.download('words'); nltk.download('averaged_perceptron_tagger')"
   ```

3. **Start the Chatbot**
   Run the Streamlit UI from the terminal:
   ```
   streamlit run ui.py
   ```

4. **Interact**
   A browser window will open. You can now chat with the Gojo chatbot and test different anime queries.


Included Files
--------------
- `ui.py`: The main Streamlit app (user interface)
- `inference_engine.py`: Handles the chatbot's logic and intent recognition
- `reading_csv.py`: Manages all data interactions using `anime-dataset-2023.csv`
- `preprocessing.py`: NLP helper functions (tokenizing, lemmatizing, etc.)
- `anime-dataset-2023.csv`: Main dataset used for responses
We did a total of 17 different unique responses.


Testing Suggestions
-------------------
Try asking the bot questions like:
- "What is the summary of Naruto?"
- "Recommend me a sad anime"
- "How long is each episode of Bleach?"
- "Tell me a fun fact"
- "Which anime has the highest score?"

Enjoy chatting with Gojo in AniWorld!