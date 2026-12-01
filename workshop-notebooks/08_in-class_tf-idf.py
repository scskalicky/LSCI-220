# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.25.2",
#     "nltk==3.10.4",
#     "matplotlib==3.11.2",
#     "polars==2.1.0",
#     "requests==2.34.2",
#     "scikit-learn==1.9.1",
# ]
# ///

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    # all the libraries this notebook uses
    import io
    import os
    import math
    import zipfile
    import requests
    import polars as pl
    import nltk
    from glob import glob
    from nltk import FreqDist
    from nltk.corpus import gutenberg
    from sklearn.feature_extraction.text import TfidfVectorizer
    import warnings

    # on molab, hide NLTK's (harmless) warning about the download folder
    if os.path.expanduser('~') == '/home/marimo':
      warnings.filterwarnings('ignore', message = 'NLTK will not authorize')

    nltk.download(['punkt_tab', 'gutenberg'])
    return FreqDist, glob, io, math, nltk, os, pl, requests, zipfile


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Review: tf-idf - key concepts**

    - **term frequency (tf)**: how frequent is a word in *this* document?
    - **inverse document frequency (idf)**: how many documents in the *corpus* does the word appear in? The fewer documents, the higher the idf
    - **tf-idf**: tf multiplied by idf, which is high for words that are frequent in this document but rare in the others
    """)
    return


@app.cell
def _():
    # assume 100 documents, pick one document
    # assume 2 words have equal frequency in that document

    w1_freq = 10
    w2_freq = 10
    doc_words = 1337
    total_docs = 100

    # one word occurs in half the documents, another occurs in all of them
    w1_docs = 50
    w2_docs = 100
    return doc_words, total_docs, w1_docs, w1_freq, w2_docs, w2_freq


@app.cell
def _(doc_words, w1_freq):
    # tf : term frequency (normalised)
    w1_freq/doc_words
    return


@app.cell
def _(doc_words, w2_freq):
    # same for w2, as same freq in that document. 
    w2_freq/doc_words
    return


@app.cell
def _(total_docs, w1_docs):
    # but how many documents?

    total_docs/w1_docs
    return


@app.cell
def _(total_docs, w2_docs):
    total_docs/w2_docs
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    inverse document frequency is the log of that math, and compresses large differences in IDF scores based on words which occur very rarely.
    """)
    return


@app.cell
def _(math, total_docs, w1_docs):
    # result for w1
    math.log(total_docs / w1_docs)
    return


@app.cell
def _(math, total_docs, w2_docs):
    # we get zero -why?
    math.log(total_docs / w2_docs)
    return


@app.cell
def _(doc_words, math, total_docs, w1_docs, w1_freq):
    # tf-idf is the product of these two calculations
    (w1_freq/doc_words) * (math.log(total_docs / w1_docs))
    return


@app.cell
def _(doc_words, math, total_docs, w2_docs, w2_freq):
    (w2_freq/doc_words) * (math.log(total_docs / w2_docs))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Start using `tf-idf` on some real data.

    This time, we will split each line of the scripts into the **speaker** and **what they said**, so that we can build different kinds of documents later on.
    """)
    return


@app.cell
def _(io, requests, zipfile):
    def download_corpus(url, folder):
      # download the zip file and unzip everything into the folder
      response = requests.get(url)
      zip_file = zipfile.ZipFile(io.BytesIO(response.content))
      zip_file.extractall(folder)
      return folder

    seinfeld_folder = download_corpus('https://raw.githubusercontent.com/scskalicky/LSCI-220/main/resources/seinfeld.zip', 'seinfeld')
    return (seinfeld_folder,)


@app.cell
def _(glob, os, seinfeld_folder):
    def pre_process(x):
      # lowercase and remove punctuation
      x = x.lower()
      punctuation = '.;"!\'[]{}:><-_?,'
      return ''.join([char for char in x if char not in punctuation])

    # each line becomes a tuple of (episode, speaker, what they said)
    script_lines = []

    # convoluted way of separating speakers into lines--
    for episode_file in sorted(glob(seinfeld_folder + '/*.txt')):
      episode_name = os.path.basename(episode_file).replace('_cleaned.txt', '').lower()
    
      with open(episode_file, encoding = 'utf-8') as f:
        for line in f:
            # remove trailing/leading spaces
            line = line.strip()
  
            # skip any line that DOES NOT have a space
            if ' ' in line:
                # the speaker is the first word of the line, and the rest is what they said
                # so SPLIT on whitespace, but only ONCE (' ', 1)
                line_speaker, line_speech = line.split(' ', 1)
                script_lines.append((episode_name, line_speaker, pre_process(line_speech)))

    script_lines[6:10]
    return (script_lines,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Quickly review the structure of dictionaries.
    """)
    return


@app.cell
def _():
    # a quick reminder of dictionaries...
    example_dict = {'doc1': ['the', 'fast', 'cat'], 'doc2':['the', 'slow', 'dog']}

    print(f'all of the entry names (keys) in the dictionary:\n\t{example_dict.keys()}\n')
    print(f'all of the values (in each entry) in the dictionary:\n\t{example_dict.values()}\n')
    print(f'all of the entry names + values in the dictionary:\n\t{example_dict.items()}\n')
    print(f'the size of the dictionary is:\n\t{len(example_dict)}\n')
    print(f'if i loop thru the dictionary, I get {[i for i in example_dict]}')

    # did we ever talk about .get()? 
    print(example_dict.get('doc3', 'whoops'))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Okay, now a bunch of functions to do `tf-idf`.

    Give `tf_idf_top_words()` a dictionary of documents (`name: text`), and it gives back the top most important words for every document (default is set to 10), based on `tf-idf` scores
    """)
    return


@app.cell
def _(FreqDist, math, nltk):
    # dictionary containing tokens for each document
    # the (n) tells you how many words you want returned. 
    def tf_idf_top_words(documents, n = 10):
      # tokenise every document
      document_tokens = {}

      # this will loop thru the dictionary keys.
      for name in documents:
       # print(f'calculating for {name}')
        document_tokens[name] = nltk.word_tokenize(documents[name])

      # new fdist for TERM document frequency: how many documents does each word appear in?
      # keys = types, values = number of documents
      document_frequency = FreqDist()

      # loop thru the each list of tokens (one list per document.)
      for tokens in document_tokens.values():

        # then we loop through each type, updating its value in the fdist if it exists
        # think about it - if the word is NOT in the set, it will not iterate the count. 
        for word in set(tokens):
          document_frequency[word] += 1

      # now, tf-idf for every word in every document
      # what will `len()` of the dictionary give us? 
      number_of_documents = len(document_tokens)

      # starting with an empty dictionary. 
      top_words = {}

      # do you remember what the .items() gives from a dictionary? 
      for name, tokens in document_tokens.items():

        # frequenc distribution of all tokens in the document.
        counts = FreqDist(tokens)
        scores = {}
        for word in counts:
          # FINALLY the tf-idf calculation
          tf = counts[word] / len(tokens)
          idf = math.log(number_of_documents / document_frequency[word])
          scores[word] = tf * idf
        top_words[name] = [word for (word, score) in FreqDist(scores).most_common(n)]

      return top_words

    return (tf_idf_top_words,)


@app.cell
def _(script_lines):
    # remember what we're working with:
    script_lines[10]
    return


@app.cell
def _(script_lines, tf_idf_top_words):
    # one document per episode
    episode_documents = {}

    # you have to remember that "script lines" has 3 things in each value:
    for (episode, episode_speaker, episode_speech) in script_lines:
      episode_documents[episode] = episode_documents.get(episode, '') + ' ' + episode_speech

    # the result is the TOP words for each episode, so 14 lists of words. 
    episode_top_words = tf_idf_top_words(episode_documents)
    return episode_documents, episode_top_words


@app.cell
def _(episode_top_words):
    episode_top_words
    return


@app.cell
def _(episode_top_words):
    # 'jerry' is said in every episode. Will it be in the top 10 tf-idf words of any episode?
    [episode for episode in episode_top_words if 'jerry' in episode_top_words[episode]]
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Activity: what counts as a document?**

    tf-idf finds words that are distinctive of a document *compared to the other documents*. So what happens if we change what counts as a document? Below, the same Seinfeld lines are split up in three different ways:

    - **episodes**: one document per episode (14 documents)
    - **main characters**: everything said by Jerry, George, Elaine, and Kramer, across all the episodes (4 documents)
    - **chunks**: all the lines in order, cut into chunks of 500 words (about 90 documents)
    """)
    return


@app.cell
def _(episode_documents, script_lines, tf_idf_top_words):
    # one document per main character
    character_documents = {}
    # using the same script lines object as before:
    for (character_episode, character, character_speech) in script_lines:
      if character in ['JERRY', 'GEORGE', 'ELAINE', 'KRAMER']:
        # .get() will look for character in the dictionary and if they are not there will put empty string.
        character_documents[character] = character_documents.get(character, '') + ' ' + character_speech

    # chunks - rejoin all the tokens into one list
    all_words = ' '.join([speech for (episode, speaker, speech) in script_lines]).split()

    chunk_documents = {}
    chunk_size = 500

    # slice thru the string at pre-defined chunks
    for start in range(0, len(all_words), chunk_size):
      chunk_documents['chunk ' + str(start // chunk_size + 1)] = ' '.join(all_words[start:start + chunk_size])

    # tf-idf them.
    document_choices = {
      'episodes': tf_idf_top_words(episode_documents),
      'main characters': tf_idf_top_words(character_documents),
      'chunks': tf_idf_top_words(chunk_documents),
    }
    return (document_choices,)


@app.cell
def _(document_choices, mo):
    document_type = mo.ui.dropdown(options = list(document_choices.keys()), value = 'episodes', label = 'what counts as a document?')
    document_type
    return (document_type,)


@app.cell
def _(document_choices, document_type, pl):
    chosen_top_words = document_choices[document_type.value]

    pl.DataFrame({
      'document': list(chosen_top_words.keys()),
      'top tf-idf words': [', '.join(words) for words in chosen_top_words.values()],
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Some things to think about:

    - What kinds of words are distinctive of each *episode*, compared to each *character*?
    - Look at the chunks. What happens when you adjust `chunk_size`?. Do neighbouring chunks share words? Why? What can chunks tell us that episodes can't?
    - The same text gives very different "distinctive words" depending on how we split it. What does that tell us about tf-idf?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Discussion notes": mo.md(r'''
    - by episode, the distinctive words are mostly plot words and guest characters (*mint*, *pez*, *roy*), because those are what change from episode to episode
    - by character, the distinctive words come from the storylines each character is part of (e.g., Kramer's *cubans* and *dominicans*), and from how they talk (George's *ho* and *heh*), because the four main characters are in every episode
    - chunks are smaller than episodes, so they pick up individual scenes; neighbouring chunks often come from the same scene or episode, so they share words
    - tf-idf always answers "distinctive *compared to what*?", and the answer changes with the documents and the corpus we choose
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.callout(mo.md(r'''
    # **Critical reflection**

    1. tf-idf finds what is *different* about a document, not what is *important* in it. What might it miss? (e.g., a theme that runs through every episode)
    2. A word is only "distinctive" compared to the other documents in the corpus. Who chooses the corpus, and how could that choice change the results?
    '''), kind = 'info')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Critical reflection notes": mo.md(r'''
    - words that are frequent *everywhere* get low scores, even when they are central to a text (in Seinfeld, the characters' friendship or New York itself)
    - comparing a text to a different corpus gives different distinctive words: a Seinfeld episode compared to other Seinfeld episodes vs compared to news articles would give very different results

    ''')})
    return


if __name__ == "__main__":
    app.run()
