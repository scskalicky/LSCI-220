# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.25.2",
#     "nltk==3.10.4",
#     "matplotlib==3.11.2",
#     "polars==2.1.0",
#     "requests==2.34.2",
#     "scikit-learn==1.9.1",
#     "gensim==4.4.0",
# ]
# ///

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **In-class: word vectors and meaning**

    Today's plan:

    1. Review: vectors, cosine similarity, and analogies
    2. How word2vec learns, and training our own vectors (Seinfeld and Brown)
    3. Activities: a similarity explorer and an analogy machine
    4. Critical reflection
    """)
    return


@app.cell
def _():
    # all the libraries this notebook uses
    import matplotlib.pyplot as plt
    import numpy as np
    import requests
    import polars as pl
    import nltk
    from nltk.corpus import state_union
    from nltk.corpus import brown
    from gensim.models import Word2Vec
    import gensim.downloader
    from sklearn.decomposition import PCA
    import os
    import warnings

    # on molab, hide NLTK's (harmless) warning about the download folder
    if os.path.expanduser('~') == '/home/marimo':
      warnings.filterwarnings('ignore', message = 'NLTK will not authorize')

    nltk.download(['punkt_tab', 'state_union', 'brown'])
    return (
        PCA,
        Word2Vec,
        brown,
        gensim,
        nltk,
        np,
        pl,
        plt,
        requests,
        state_union,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Review: word vectors - key concepts**

    - a **word vector** is a list of numbers which represents how a word is used
    - words used in similar contexts get similar vectors, which we measure with **cosine similarity** (from -1 to 1)
    - we can add and subtract vectors to make inferences about word relationships
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Load the GloVe vectors from the word vectors notebook and train a small word2vec model on the State of the Union speeches.

    Reminder of difference between pre-trained and trained vectors -->
    - pre-trained, we download the vectors directly
    - trained, we use text to make our own
    """)
    return


@app.cell
def _(Word2Vec, gensim, nltk, state_union):
    glove = gensim.downloader.load('glove-wiki-gigaword-50')

    # create a word2vec model of the State of the Union speeches
    # each speech is a document.
    speeches = []
    for fileid in state_union.fileids():
      speeches.append([word.lower() for word in nltk.word_tokenize(state_union.raw(fileid)) if word.isalpha()])

    # fit the w2v model
    su_w2v = Word2Vec(sentences = speeches, 
                      vector_size = 50, 
                      epochs = 10, 
                      window = 5, 
                      min_count = 10, 
                      seed = 220, 
                      workers = 1)
    return glove, speeches, su_w2v


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    What have we created?
    """)
    return


@app.cell
def _(speeches):
    len(speeches)
    return


@app.cell
def _(speeches):
    speeches[50][:10]
    return


@app.cell
def _(su_w2v):
    # how many types are in my state union w2v model ?
    len(su_w2v.wv)
    return


@app.cell
def _(glove):
    # how about glove?
    len(glove)
    return


@app.cell
def _(su_w2v):
    # and uh, what does a vector look like? 
    su_w2v.wv['america']
    return


@app.cell
def _(glove):
    # the glove version of 'america' is different, cuz its a different model (but still has 50 dims)
    glove['america']
    return


@app.cell
def _(glove):
    # how many numbers are in each GloVe vector?
    len(glove['kiwi'])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Cosine distance measures the angle between vectors.

    It's usually rescaled so that larger = closer, and thus more similar.
    """)
    return


@app.cell
def _(glove):
    # which pair is the most similar?
    # this means the numbers above are closer/in the same space
    # is this SEMANTIC SIMILARITY?
    print('cat and dog:', glove.similarity('cat', 'dog'))
    print('cat and kitten:', glove.similarity('cat', 'kitten'))
    print('cat and banana:', glove.similarity('cat', 'banana'))
    return


@app.cell
def _(glove):
    # hot and cold are opposites. Will their similarity be high or low?
    print(glove.similarity('hot', 'cold'))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    We are able to do more complex operations as well.
    """)
    return


@app.cell
def _(glove):
    # walked - walk + swim = ?
    glove.most_similar(positive = ['walked', 'swim'], negative = ['walk'], topn = 3)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **How word2vec learns**

    The code needed to train a word2vec model using [`gensim`](https://radimrehurek.com/gensim/) is easy to write. But what is word2vec actually doing?

    Word2Vec learns word meaning by repeatedly guessing which words occur near each other and adjusting its internal representations when it guesses wrong.

    1. For each word, random values are used to generate its initial vector.

    2. The model is trained on a prediction task using a sliding context window.

        - CBOW (Continuous Bag of Words): the vectors of surrounding context words are combined (e.g. summed or averaged) to predict the target word.

        - Skip-gram: the vector of the target word is used to predict each surrounding context word.

    3. Prediction is done by comparing vectors using the [dot product](https://www.geeksforgeeks.org/maths/dot-product/), which produces similarity scores. These scores are converted into probabilities (typically using a [softmax](https://www.geeksforgeeks.org/deep-learning/the-role-of-softmax-in-neural-networks-detailed-explanation-and-applications/)).

        - "Intuitively, the Dot Product tells us how much two vectors point in the same direction" ([GFG](https://www.geeksforgeeks.org/maths/dot-product/))

        - "Softmax Activation Function transforms a vector of numbers into a probability distribution, where each value represents the likelihood of a particular class" ([GFG](https://www.geeksforgeeks.org/deep-learning/the-role-of-softmax-in-neural-networks-detailed-explanation-and-applications/))

    4. The predicted probabilities are compared to the actual words that occur in the data, and an error is computed.

    5. The word vectors are then adjusted slightly using [gradient descent](https://www.geeksforgeeks.org/data-science/what-is-gradient-descent/) to reduce this error.

        - Gradient Descent "finds the optimal values of weights and biases by gradually reducing the error between predicted and actual outputs" ([GFG](https://www.geeksforgeeks.org/data-science/what-is-gradient-descent/))

    6. This process is repeated for every word and its context words, over multiple epochs.

    Papers on Word2Vec:

    - [the original paper](https://proceedings.neurips.cc/paper/2013/file/9aa42b31882ec039965f3c4923ce901b-Paper.pdf)
    - [another paper with a funny conclusion](https://arxiv.org/pdf/1402.3722)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Here are some fake examples. The point is that we start with a vector (a list of numbers) and end up with a single value comparing them:
    """)
    return


@app.cell
def _(np):
    # a fake example
    # these are literally what all the other vectors look like
    # compare the numbers...how similar are they? 
    vector1 = np.array([0.12, -0.47, 0.33, 0.05, -0.21])
    vector2 = np.array([0.10, -0.44, 0.30, 0.07, -0.19])

    # calculate the "dot product"
    print(f'dot product:\n{np.dot(vector1, vector2)}\n')

    # normalise the dot product
    # 1 = identical direction, 0 = perpendicular, -1 = opposite
    print('normalised cosine distance:')

    # lingalg.norm is measuring the magnitude / direction of the vector
    # https://www.datacamp.com/doc/numpy/linalg-norm
    print(np.dot(vector1, vector2) / (np.linalg.norm(vector1) * np.linalg.norm(vector2)))
    return


@app.cell
def _(np):
    # these go in different directions
    # (again, compare the numbers)
    vector3 = np.array([0.40, -0.25, 0.10, 0.35, -0.20])
    vector4 = np.array([-0.30, 0.50, -0.45, 0.05, 0.25])

    # calculate the "dot product"
    print(f'dot product:\n{np.dot(vector3, vector4)}\n')

    # normalise the dot product
    print('normalised cosine distance:')
    print(np.dot(vector3, vector4) / (np.linalg.norm(vector3) * np.linalg.norm(vector4)))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **A Seinfeld vector space**

    (exactly what you hoped for.)

    Load in the Seinfeld corpus (the Big Salad):
    """)
    return


@app.cell
def _(nltk, requests):
    big_salad = requests.get('https://raw.githubusercontent.com/scskalicky/LSCI-220/main/resources/big_salad.txt').text

    # some pre processing to make a suitable input
    big_salad_sentences = big_salad.lower().split('\n')

    # create a list of lists
    big_salad_input = []

    # only keep real "words" and any sentence more than 1 word long
    for salad_line in big_salad_sentences:
      salad_tokens = [token for token in nltk.word_tokenize(salad_line) if token.isalpha()]
      if len(salad_tokens) > 1:
        big_salad_input.append(salad_tokens)
    return big_salad_input, big_salad_sentences


@app.cell
def _(big_salad_sentences):
    # these are now a series of sentences:
    # one of my favourite quotes
    big_salad_sentences[205]
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Train a word2vec model:

    - vector size: the length/number of dimensions in each word's vector
    - epochs: how many times the model will analyse the entire corpus of data
    - window: how many words to look at before/after the target word
    - min count: minimum frequency for a word to be analysed.
    - sg: 0 for CBOW, 1 for Skipgram

    (`seed` and `workers` make sure that we all get the same model.)
    """)
    return


@app.cell
def _(Word2Vec, big_salad_input):
    # train the model using our texts and specific parameters
    bs_w2v = Word2Vec(sentences = big_salad_input, vector_size = 100, epochs = 10, window = 5, min_count = 5, sg = 0, seed = 220, workers = 1)
    return (bs_w2v,)


@app.function
def w2v_printer(word, w2v_model):

  if word in w2v_model.wv.key_to_index:

    sims = w2v_model.wv.most_similar(word)

    print(f'most similar words for {word} are')

    for sim in sims:
      print(sim)
  else:
    print(f'{word} not in model!!!')


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Now we can query word similarities within the context of this vector space.
    """)
    return


@app.cell
def _(bs_w2v):
    w2v_printer('jerry', bs_w2v)
    return


@app.cell
def _(bs_w2v):
    w2v_printer('hello', bs_w2v)
    return


@app.cell
def _(bs_w2v):
    w2v_printer('what', bs_w2v)
    return


@app.cell
def _(bs_w2v):
    w2v_printer('society', bs_w2v)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    We can add and/or subtract vectors to find the vectors that are closest in the resulting space:
    """)
    return


@app.cell
def _(bs_w2v):
    bs_w2v.wv.most_similar(positive = ['yes', 'no'])
    return


@app.cell
def _(bs_w2v):
    bs_w2v.wv.most_similar(positive = ['jerry', 'elaine'], negative = ['george'])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Vectors from the Brown corpus**

    What will we get with Brown instead? Takes a moment to run...
    """)
    return


@app.cell
def _(brown):
    # brown has a heck of a lot more words
    len(brown.words())
    return


@app.cell
def _(Word2Vec, brown):
    # notice that I feed sentences to the model:
    brown_sentences = [[word.lower() for word in sent if word.isalpha()] for sent in brown.sents()]

    # train the model:
    brown_w2v = Word2Vec(sentences = brown_sentences, vector_size = 100, epochs = 10, window = 8, min_count = 5, sg = 0, seed = 220, workers = 1)
    return (brown_w2v,)


@app.cell
def _(brown_w2v):
    # most similar words to man...
    brown_w2v.wv.most_similar('man')
    return


@app.cell
def _(brown_w2v):
    # most similar words to woman
    brown_w2v.wv.most_similar('woman')
    return


@app.cell
def _(brown_w2v):
    # most similar words to man + woman
    brown_w2v.wv.most_similar(positive = ['man', 'woman'])
    return


@app.cell
def _(brown_w2v):
    # the most famous Word2Vec example...
    # what is most similar to KING + WOMAN but - MAN?
    brown_w2v.wv.most_similar(positive = ['king', 'woman'], negative = ['man'])
    return


@app.cell
def _(brown_w2v):
    # another famous example:
    # what is the closest word to LONDON + FRANCE subtracting "UNITED" (for UK)
    brown_w2v.wv.most_similar(positive = ['london', 'france'], negative = ['united'])
    return


@app.cell
def _(brown_w2v):
    # what is going on here?
    brown_w2v.wv.most_similar(positive = ['bigger', 'small'], negative = ['big'])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Comparisons?

    Look how the same word has different representations in each corpus. Some uses and/or meanings are however similar.
    """)
    return


@app.cell
def _(bs_w2v):
    # seinfeld
    w2v_printer('man', bs_w2v)
    return


@app.cell
def _(brown_w2v):
    # brown
    w2v_printer('man', brown_w2v)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Activity: similarity explorer**

    Type a word to see its 10 most similar words in three different sets of vectors:

    - the **GloVe** vectors, trained on about 6 billion words of Wikipedia and news
    - our small **State of the Union** word2vec model, trained on about 350,000 words of presidential speeches
    - our **Seinfeld** word2vec model, trained on the Big Salad scripts

    What *kinds* of similar words do you get? Synonyms? Opposites? Words from the same topic? Words that appear in the same phrases?
    """)
    return


@app.cell
def _(mo):
    similar_word = mo.ui.text(value = 'the', label = 'word:')
    similar_word
    return (similar_word,)


@app.cell(hide_code=True)
def _(bs_w2v, glove, pl, similar_word, su_w2v):
    target = similar_word.value.lower().strip()

    # grab the top similar words (ignore the scores)
    if target in glove.key_to_index:
      glove_similar = [word for (word, score) in glove.most_similar(target)]
    else:
      # fill the rows
      glove_similar = ['(not in vocabulary)'] * 10

    # grab the top similar words (ignore the scores)
    if target in su_w2v.wv.key_to_index:
      speech_similar = [word for (word, score) in su_w2v.wv.most_similar(target)]
    else:
      # fill the rows
      speech_similar = ['(not in vocabulary)'] * 10

    # grab the top similar words (ignore the scores)
    if target in bs_w2v.wv.key_to_index:
      seinfeld_similar = [word for (word, score) in bs_w2v.wv.most_similar(target)]
    else:
      # fill the rows
      seinfeld_similar = ['(not in vocabulary)'] * 10

    pl.DataFrame({'GloVe': glove_similar, 'State of the Union': speech_similar, 'Seinfeld': seinfeld_similar})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Visualise in two dimensions

    Now try making a map of some words. Type a list of words (separated by commas), and the GloVe vectors will be squashed down to two dimensions (using PCA, as in the word vectors notebook).

    Words with more similar "meanings" **should** be closer together. What do we find?
    """)
    return


@app.cell
def _(mo):
    map_words = mo.ui.text(value = 'kiwi, wellington, auckland, rugby, cricket, sheep, cow, beer, wine, coffee, happy, sad, angry', label = 'words to map:', full_width = True)
    map_words
    return (map_words,)


@app.cell
def _(PCA, glove, map_words, mo, plt):
    # keep only the words which are in the GloVe vocabulary
    chosen_map_words = [map_word.strip().lower() for map_word in map_words.value.split(',') if map_word.strip().lower() in glove.key_to_index]

    # require at least 3 words
    mo.stop(len(chosen_map_words) < 3, mo.md('**Type at least 3 words that are in the vocabulary!**'))

    # create the PCA
    map_points = PCA(n_components = 2).fit_transform([glove[map_word] for map_word in chosen_map_words])

    # create the plot:
    fig1, ax1 = plt.subplots(figsize = (8, 6))
    ax1.scatter([point[0] for point in map_points], [point[1] for point in map_points])
    for map_word, point in zip(chosen_map_words, map_points):
      ax1.annotate(map_word, (point[0], point[1]), xytext = (4, 4), textcoords = 'offset points')
    fig1
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Some things to think about:

    - Which meaning of *kiwi* do the GloVe vectors know about? What does that tell you about the training data?
    - Try the same word in each model (e.g., *freedom*, *war*, *family*, *money*). Why are the results so different?
    - Which words in your map ended up close together? Were there any surprises?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Discussion notes": mo.md(r'''
    - each word gets only *one* vector, which mixes together all of its meanings; for *kiwi*, the GloVe vectors mostly learned the sports meaning (*kiwis*, *wallaby*, *proteas*), because that is how the word is mostly used in news
    - the State of the Union model learns how words are used in presidential speeches, so its similar words are about politics and rhetoric; the Seinfeld model learns how words are used in everyday conversation (and in one TV show!); GloVe learns from a much wider (but still particular) range of texts
    - "similar" in vectors can mean many things: synonyms, opposites, co-hyponyms (*cat* and *dog*), or words from the same topic, because all of these appear in similar contexts
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **More visualising using tensorflow projector**

    Below are some visualisations of trained models. These visualisations reduce the vector space into a 2d or 3d shape (just like our PCA map above), which helps us visualise what is "going on" with vectors. The similarity is a function of how closely these items group with one another.

    There is a general [tensorflow word2vec visualisation](https://projector.tensorflow.org/) using pre-trained word2vec. We can explore this one together.

    More advanced algorithms can model entire texts as a vector (rather than individual words). I have made such a model using international treaty texts, here:

    [Document embedding visualisation](https://projector.tensorflow.org/?config=https://raw.githubusercontent.com/scskalicky/treaty-vectors/main/projector_config.json)

    (choose chapters, 21st century, label & colour by `new_name3_matt`). Compare PCA and T-SNE)

    And we can also model the Seinfeld vectors:

    [*Seinfeld* vectors](https://projector.tensorflow.org/?config=https://raw.githubusercontent.com/scskalicky/seinfeld_w2v/main/projector_config.json)

    Repository in case you want to copy it: https://github.com/scskalicky/seinfeld_w2v

    Now you should have at least a better idea of what people mean by word vectors :)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Activity: analogy machine**

    Fill in the boxes to make an analogy: **A** is to **B** as **C** is to **?** The model calculates B - A + C, and shows the 5 closest words.

    Can you find analogies that **work**, and analogies that **fail?**. Some ideas:

    - capitals: *france : paris :: japan : ?*
    - tenses: *walk : walked :: swim : ?*
    - comparatives: *good : better :: bad : ?*
    - New Zealand: *australia : sydney :: zealand : ?* (why *zealand* and not *new zealand*?)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    analogy_a = mo.ui.text(value = 'france', label = 'A:')
    analogy_b = mo.ui.text(value = 'paris', label = 'B:')
    analogy_c = mo.ui.text(value = 'japan', label = 'C:')
    mo.hstack([analogy_a, mo.md('is to'), analogy_b, mo.md('as'), analogy_c, mo.md('is to ?')], justify = 'start')
    return analogy_a, analogy_b, analogy_c


@app.cell(hide_code=True)
def _(analogy_a, analogy_b, analogy_c, glove, mo, pl):
    analogy_words = [analogy_a.value.lower().strip(), analogy_b.value.lower().strip(), analogy_c.value.lower().strip()]
    missing_words = [analogy_word for analogy_word in analogy_words if analogy_word not in glove.key_to_index]
    mo.stop(len(missing_words) > 0, mo.md(f'**Not in the vocabulary:** {", ".join(missing_words)}'))

    # B - A + C
    analogy_results = glove.most_similar(positive = [analogy_words[1], analogy_words[2]], negative = [analogy_words[0]], topn = 5)

    pl.DataFrame({
      'answer': [word for (word, score) in analogy_results],
      'similarity': [round(score, 3) for (word, score) in analogy_results],
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Some things to think about:

    - Which kinds of analogies work best? Which kinds fail?
    - When an analogy fails, is the answer completely wrong, or "nearly" right?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Discussion notes": mo.md(r'''
    - analogies about very regular, frequent relationships (capitals, tenses, plurals, comparatives) tend to work best, because these relationships appear consistently in the training data
    - analogies about less frequent or less consistent relationships often give a related word (from the right topic), but not the right answer
    - GloVe treats each token separately, so multi-word names like *new zealand* are split into *new* and *zealand*
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.callout(mo.md(r'''
    # **Critical reflection**

    1. Word vectors learn meaning from "the company a word keeps" (Firth). What can this approach capture about meaning, and what might it miss?
    2. Our Seinfeld, Brown, State of the Union and GloVe vectors all learned different things about the same words, because vectors reflect whatever texts they are trained on. If those texts contain stereotypes, the vectors will learn them too. Whose responsibility is it to deal with this: the people who wrote the texts, the people who trained the vectors, or the people who use them?
    3. Each word gets a single vector, which mixes all of its meanings together (*kiwi*, *bank*). What problems might this cause?
    4. Large language models use vectors for every word they read and write. If the vectors carry biases, what might that mean for the text that chatbots produce?
    '''), kind = 'info')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Critical reflection notes": mo.md(r'''
    - vectors capture usage, topic, and association, and can be learned for any corpus and any word that appears often enough; but they don't record precise relations like synonyms or antonyms (*hot* and *cold* come out as "similar"), and they only know words that appeared often enough in their training data
    - bias comes from the training data. what does that mean for the "source" of bias in LLMs?
    - a single vector for each word blurs different senses together, so the similarity of a word depends on which of its meanings is most common in the training data (and this can differ between, e.g., New Zealand and American English)
    - the vectors inside modern language models are more sophisticated (they change depending on the context), but they are still learned from text, so the patterns, including the biases, in that text can show up in what chatbots write
    ''')})
    return


if __name__ == "__main__":
    app.run()
