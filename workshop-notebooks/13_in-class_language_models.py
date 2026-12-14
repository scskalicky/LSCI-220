# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.25.2",
#     "nltk==3.10.4",
#     "matplotlib==3.11.2",
#     "polars==2.1.0",
#     "requests==2.34.2",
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
    # **In-class: language models**

    Today's plan:

    1. Review: conditional probabilities, chained probabilities, and generating text
    2. Forward and backward probabilities
    3. Generating text from a single text
    4. Activities: build your own autocomplete and a generation playground
    5. oh no it's christmas
    6. Critical reflection
    """)
    return


@app.cell
def _():
    # all the libraries this notebook uses
    import random
    import requests
    import polars as pl
    import nltk
    from nltk import FreqDist
    from nltk.collocations import BigramCollocationFinder
    from collections import defaultdict
    import os
    import warnings

    # on molab, hide NLTK's (harmless) warning about the download folder
    if os.path.expanduser('~') == '/home/marimo':
      warnings.filterwarnings('ignore', message = 'NLTK will not authorize')

    nltk.download(['punkt_tab', 'state_union', 'brown', 'gutenberg'])
    return (
        BigramCollocationFinder,
        FreqDist,
        defaultdict,
        nltk,
        pl,
        random,
        requests,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Review: language models - key concepts**

    - the **conditional probability** of a word given the previous word is $P(w_2 | w_1) = \frac{c(w_1 w_2)}{c(w_1)}$
    - the probability of a phrase is the probability of each bigram in it, **chained** (multiplied) together
    - to **generate** text, we keep choosing a next word, based on the words which followed the current word in the training text
    """)
    return


@app.cell
def _(FreqDist, nltk):
    # create some tokens from a string using .split()
    review_tokens = 'these pretzels are making me thirsty they are also making me tired i love pretzels because they make me thirsty'.split()

    # create freqdist of TOKENS
    review_words = FreqDist(review_tokens)

    # create freqdist of BIGRAMS
    review_bigrams = FreqDist(nltk.bigrams(review_tokens))

    # what is P(thirsty | me)?
    # divide the BIGRAM by the FIRST TOKEN
    review_bigrams[('me', 'thirsty')] / review_words['me']
    return review_bigrams, review_words


@app.cell
def _(review_bigrams, review_words):
    # multiple probabilities to get longer predictions. 
    # what is the prob of "are making me tired", starting with "are"
    # what is P(making | are) x P(me | making) x P(tired | me)?

    (review_bigrams[('are', 'making')] / review_words['are']) * (review_bigrams[('making', 'me')] / review_words['making']) * (review_bigrams[('me', 'tired')] / review_words['me'])
    return


@app.cell
def _(review_bigrams, review_words):
    # what is P(hungry | me)?
    # doesn't exist in the data, so we get...
    review_bigrams[('me', 'hungry')] / review_words['me']
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Forward and backward probabilities**

    - what is the likelihood of seeing word b after word a?
    - this is a measure of forward-looking collocation/probability
    - recall the collocation notebook?

    Summary:

    1. calculate the frequency of the target word in a text
    2. calculate the frequency of all bigrams in a text
    3. calculate the frequency of all bigrams with the target word in a text
    4. for each bigram with the target word, divide their count by the total frequency of the target word

    ### Creating a function to calculate forward probabilities
    """)
    return


@app.cell
def _(BigramCollocationFinder, nltk):
    # prob of w2 given w1
    def forward_probs(word, text):
      """
      print forward bigram probabilities P( w2 | w1 )
      probability of word2 given word1
      """

      # create a bigram finder from the tokens
      tokens = nltk.word_tokenize(text.lower())
      finder = BigramCollocationFinder.from_words(tokens)

      # bigram finder actually has a built-in fdist
      fdist = finder.word_fd

      # make sure our target word occurs at least once:
      if fdist[word] < 1:
        print(f'frequency for "{word}" too low: {fdist[word]}')
        return

      # this is the ngram fdist
      bfd = finder.ngram_fd

      # loop through the bigrams:
      for (w1, w2), bigram_freq in bfd.items():
        if w1 == word:
          # if the bigram contains the word:
          # divide the bigram frequency by the word frequency
          prob = bigram_freq / fdist[word]
          print(f'P({w2} | {word}) = {bigram_freq}/{fdist[word]} = {round(prob,3)}')

    return (forward_probs,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Remember the probability notation will be:

    $$
    P(\text{ outcome } | \text{ condition })
    $$
    """)
    return


@app.cell
def _(forward_probs):
    forward_probs('wood', 'how much wood could a wood chuck chuck if a wood chuck could chuck wood?')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    We can easily flip this and ask:

    Given a target word, what words tend to come *before* it?
    """)
    return


@app.cell
def _(BigramCollocationFinder, nltk):
    # prob of w1 given w2
    def backward_probs(word, text):
      """
      print backward bigram probabilities P( w1 | w2 )
      probability of word1 given word2
      """

      # create a bigram finder from the tokens
      tokens = nltk.word_tokenize(text.lower())
      finder = BigramCollocationFinder.from_words(tokens)

      # remember that the bigram finder has built-in fdist
      fdist = finder.word_fd

      # make sure our target word occurs at least once:
      if fdist[word] < 1:
        print(f'frequency for "{word}" too low: {fdist[word]}')
        return

      # this is the ngram fdist
      bfd = finder.ngram_fd

      # loop through the bigrams:
      for (w1, w2), bigram_freq in bfd.items():
        if w2 == word:
          # if the bigram contains the word:
          # divide the bigram frequency by the word frequency
          prob = bigram_freq / fdist[word]
          print(f'P({w1} | {word}) = {bigram_freq}/{fdist[word]} = {round(prob,3)}')

    return (backward_probs,)


@app.cell
def _(backward_probs):
    backward_probs('wood', 'how much wood could a wood chuck chuck if a wood chuck could chuck wood?')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Try this out on a longer text:
    """)
    return


@app.cell
def _(requests):
    # download a text
    tmoom = requests.get('https://raw.githubusercontent.com/scskalicky/LSCI-220/main/resources/tmoom.txt').text
    return (tmoom,)


@app.cell
def _(forward_probs, tmoom):
    forward_probs('the', tmoom)
    return


@app.cell
def _(FreqDist, nltk, tmoom):
    # the 42 is the total sample space of bigrams with 'the'
    # sentence boundaries may be an issue
    FreqDist(nltk.word_tokenize(tmoom.lower()))['the']
    return


@app.cell
def _(backward_probs, tmoom):
    backward_probs('the', tmoom)
    return


@app.cell
def _(FreqDist, nltk, tmoom):
    # easier to see with a smaller sample space
    FreqDist(nltk.word_tokenize(tmoom.lower()))['radio']
    return


@app.cell
def _(forward_probs, tmoom):
    forward_probs('radio', tmoom)
    return


@app.cell
def _(backward_probs, tmoom):
    backward_probs('radio', tmoom)
    return


@app.cell
def _(nltk, tmoom):
    # another way to sense check what is going on
    # just to wrap our heads around forward/backward
    tmoom_tokens = nltk.word_tokenize(tmoom.lower())

    print('forwards:')
    for position, tmoom_token in enumerate(tmoom_tokens):
      if tmoom_token == 'radio':
        print(tmoom_token, tmoom_tokens[position + 1])

    print('\nbackwards:')
    for position, tmoom_token in enumerate(tmoom_tokens):
      if tmoom_token == 'radio':
        print(tmoom_tokens[position - 1], tmoom_token)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Generating text from a single text**

    - predicting the *next* word in a sequence is a very useful ability. Do you not use this technology every day?
    - The text generation function does this using nothing more than forward probabilities:

    1. Take an input word
    2. Locate all bigrams where that word is the first word of the bigram
    3. calculate the probability of all possible words after the first word (using 2)
    4. randomly sample a new word
    5. Using that new word, repeat 1-4
    """)
    return


@app.cell
def _(random):
    # we need to randomly sample
    random.sample('hello', 5)
    return


@app.cell
def _(BigramCollocationFinder, nltk, random):
    # create text generation function
    def generate_text(text, word, num = 15, samples = 5, verbose = False):
      """
      Generate a sequence of words starting from a given word

      Parameters:
      - text: raw string
      - word: starting word
      - num: number of words to generate (default 15)
      - samples: number of potential next words to choose from (default 5)
      - verbose: set to True to see the text being constructed (default False)
      """

      # our text we are going to create:
      output = ''

      # create a bigram finder from the tokens
      tokens = nltk.word_tokenize(text.lower())
      finder = BigramCollocationFinder.from_words(tokens)

      # don't proceed if word not in here
      if finder.word_fd[word] < 1:
        print(f'frequency for "{word}" too low: {finder.word_fd[word]}')
        return

      # here is where the text generation starts
      # this for loop will run as many times as you specify (default 15)
      for i in range(num):

        # start the output with the word..., adding a space.
        output = output + ' ' + word

        # create all bigrams, .most_common() sorts by frequency
        word_bigrams = [bigram for bigram, bigram_freq in finder.ngram_fd.most_common() if word == bigram[0]]

        if word_bigrams:

          # now randomly sample a bigram from that word's bigrams
          next_bigram = random.sample(word_bigrams[:samples], 1)[0]

          # and set the next word to be the 2nd word of the bigram (using the [1] index)
          word = next_bigram[1]

        if verbose == True:
          print(output) # to see text being created

      # return the generated text:
      return output.strip()

    return (generate_text,)


@app.cell
def _():
    # start with an easy text
    turtles = """
    Teenage Mutant Ninja Turtles
    Teenage Mutant Ninja Turtles
    Teenage Mutant Ninja Turtles
    Heroes in a half shell turtle power
    """
    return (turtles,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Try:

    - words: turtles, mutant, heroes
    - num: 5, 10, 15
    """)
    return


@app.cell
def _(generate_text, turtles):
    # try with / without verbose = False
    generate_text(turtles, 'a', num = 10, verbose = False)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    How about a longer text?
    """)
    return


@app.cell
def _(generate_text, tmoom):
    generate_text(tmoom, 'the', samples = 15, num = 20, verbose = False)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Try:

    - 'i', 'the', 'meat', 'planet'
    - what happens to the text as samples increase? (specifically, with one sample?)
    """)
    return


@app.cell
def _(generate_text, tmoom):
    # fluctuating the sample size (the number of bigrams allowed to search)
    for sample_size in range(1, 11):
      sample_text = generate_text(tmoom, 'the', samples = sample_size)
      print(f'with {sample_size} samples: {sample_text}\n')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Play around a bit more:
    """)
    return


@app.cell
def _(generate_text, tmoom):
    # 5 samples
    generate_text(tmoom, 'the', samples = 5)
    return


@app.cell
def _(generate_text, tmoom):
    generate_text(tmoom, 'the', num = 30, samples = 10)
    return


@app.cell
def _(generate_text, tmoom):
    # why is this deterministic?
    generate_text(tmoom, 'the', num = 15, samples = 1)
    return


@app.cell
def _(generate_text, tmoom):
    # different seed words
    for seed_word in ['meat', 'the', 'planet', 'cold']:
      print(generate_text(tmoom, seed_word, samples = 10, verbose = False))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    What do we see?

    - Increasing the size of the samples allows for less deterministic text
    - different seed words lead to different outcomes
    - How naturalistic is this text? What would you change if you could?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **More models**

    Now let's train bigram models on four different corpora:

    - the **Big Salad** (Seinfeld scripts)
    - every **State of the Union** speech in NLTK
    - the **news** category of Brown
    - three **Jane Austen** novels from Gutenberg

    For each corpus, the `train_model()` function counts the words and makes a dictionary of the words which come after each word (just like in the word probabilities and generating text notebooks). To keep things simple, it lowercases everything and only keeps alphabetic words. This cell might take a little while to run.
    """)
    return


@app.cell
def _(FreqDist, defaultdict, nltk, requests):
    def train_model(tokens):
      # lowercase and keep only alphabetic words
      words = [token.lower() for token in tokens if token.isalpha()]

      # each word gets a FreqDist of the words which come after it
      next_words = defaultdict(FreqDist)
      for (w1, w2) in nltk.bigrams(words):
        next_words[w1][w2] += 1
      return next_words

    # now create a dictionary of trained models. 
    big_salad = requests.get('https://raw.githubusercontent.com/scskalicky/LSCI-220/main/resources/big_salad.txt').text

    models = {
      'Big Salad (Seinfeld)': train_model(nltk.word_tokenize(big_salad)),
      'State of the Union': train_model(nltk.corpus.state_union.words()),
      'Brown news': train_model(nltk.corpus.brown.words(categories = 'news')),
      'Jane Austen': train_model(nltk.corpus.gutenberg.words('austen-emma.txt') + nltk.corpus.gutenberg.words('austen-persuasion.txt') + nltk.corpus.gutenberg.words('austen-sense.txt')),
    }
    return (models,)


@app.function
def next_word_probability(model, w1, w2):
  # P(w2 | w1): how often w2 came after w1, out of all the words which came after w1
  if model[w1].N() == 0:
    return 0
  return model[w1][w2] / model[w1].N()


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Activity: building an autocomplete**

    Type the start of a sentence, and choose a model. The table shows the 10 most likely next words, based on the *last* word you typed. This is basically how the autocomplete on your phone works (although your phone's model is much bigger and learns from your typing habits).

    Then play **follow the suggestion**: add the top suggestion to your sentence, and keep going. Where does the sentence end up in each model?
    """)
    return


@app.cell(hide_code=True)
def _(mo, models):
    autocomplete_text = mo.ui.text(value = 'do you know', label = 'start of a sentence:', full_width = True)
    autocomplete_model = mo.ui.dropdown(options = list(models.keys()), value = 'Big Salad (Seinfeld)', label = 'model:')
    mo.vstack([autocomplete_text, autocomplete_model])
    return autocomplete_model, autocomplete_text


@app.cell(hide_code=True)
def _(autocomplete_model, autocomplete_text, mo, models, pl):
    # the last word of the sentence
    typed_words = autocomplete_text.value.lower().split()
    mo.stop(len(typed_words) == 0, mo.md('**Type something!**'))
    last_word = typed_words[-1]

    chosen_model = models[autocomplete_model.value]
    suggestions = chosen_model[last_word].most_common(10)

    mo.vstack([
      mo.md(f'**most likely words after "{last_word}":**'),
      pl.DataFrame({
        'next word': [next_word for (next_word, count) in suggestions],
        'probability': [round(next_word_probability(chosen_model, last_word, next_word), 3) for (next_word, count) in suggestions],
      }),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Some things to think about:

    - Try the same sentence start in all four models. How do the suggestions differ? Why?
    - What happens when the last word is a word the model has never seen?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Discussion notes": mo.md(r'''
    - each model only knows the words and patterns in its training corpus, so the same start gives conversational suggestions in Seinfeld, political ones in the State of the Union, and 19th century ones in Austen
    - if the last word was never seen in training, the model has no suggestions at all; 
    - because the model only looks at the *last* word of the sentence, its suggestions are limited
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Activity: generation playground**

    This is a demonstration of the different methods to generate text in the text generation notebook.

    Choose a model, a seed word, and the method for choosing a next word:

    - **most frequent**: always choose the most frequent next word (version 1 in the generating text notebook)
    - **random**: choose any next word at random (version 2)
    - **top-k**: choose at random from the *k* most frequent next words (version 3); this is what the `samples` setting did in our `generate_text()` function above
    - **weighted**: choose in proportion to how often each word came next (version 4)

    Click the button to generate new text. Consider the quality of the output depending on the options chosen.
    """)
    return


@app.cell
def _(mo, models):
    generate_model_choice = mo.ui.dropdown(options = list(models.keys()), value = 'Big Salad (Seinfeld)', label = 'model:')
    generate_seed = mo.ui.text(value = 'the', label = 'seed word:')
    generate_method = mo.ui.dropdown(options = ['most frequent', 'random', 'top-k', 'weighted'], value = 'weighted', label = 'method:')
    generate_length = mo.ui.slider(start = 5, stop = 50, value = 20, label = 'number of words:')
    generate_k = mo.ui.slider(start = 1, stop = 20, value = 5, label = 'k (for top-k):')
    generate_button = mo.ui.run_button(label = 'generate!')
    mo.vstack([generate_model_choice, generate_seed, generate_method, generate_length, generate_k, generate_button])
    return (
        generate_button,
        generate_k,
        generate_length,
        generate_method,
        generate_model_choice,
        generate_seed,
    )


@app.cell(hide_code=True)
def _(random):
    def generate(model, word, num, method, k):
      output = []
      for i in range(num):
        output.append(word)
        # stop if this word never had a next word
        if model[word].N() == 0:
          break
        # the most frequent one
        if method == 'most frequent':
          word = model[word].max()
        # randomly select from all options
        elif method == 'random':
          word = random.choice(list(model[word]))
        # sample from top-k most frequent
        elif method == 'top-k':
          word = random.choice([next_word for (next_word, count) in model[word].most_common(k)])
        # weighted - use probs
        else:
          word = random.choices(list(model[word].keys()), weights = list(model[word].values()))[0]
      return ' '.join(output)

    return (generate,)


@app.cell
def _(
    generate,
    generate_button,
    generate_k,
    generate_length,
    generate_method,
    generate_model_choice,
    generate_seed,
    mo,
    models,
):
    mo.stop(not generate_button.value, mo.md('*Click the button to generate some text.*'))

    generated = generate(models[generate_model_choice.value], generate_seed.value.lower().strip(), generate_length.value, generate_method.value, generate_k.value)
    mo.md(f'### {generated}')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Some things to think about:

    - Which method gives the most realistic text? Which gives the most interesting text?
    - Did the generated text ever create something true or meaningful?
    - DOES THE MODEL UNDERSTAND WHAT IT IS SAYING?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Discussion notes": mo.md(r'''
    - *most frequent* quickly gets stuck in loops, *random* is gibberish, and *top-k* and *weighted* are usually the most realistic; real language models use methods like top-k and weighted sampling (with a "temperature" setting)
    - any meaning in the generated text comes from the training texts and from *us* as readers: the model only knows which words tend to follow which
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Discussion notes": mo.md(r'''
    - the model often agrees with our intuitions for common phrases, because natural phrases are frequent ones
    - but any creative, new, or rare phrase quickly gets a probability of 0, because even one unseen bigram makes the whole phrase impossible; real models use smoothing so that unseen phrases get a small probability instead
    - probability is not the same as correctness or quality: rare phrases can be perfectly good (poetry, jokes, new ideas), and frequent phrases can be clichés
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **oh no it's christmas**

    Let's go back to our `generate_text()` function from earlier, and try it on a new text: the lyrics from about 25 Christmas songs.
    """)
    return


@app.cell
def _(requests):
    # download text data - a simple text file with lyrics from ~25 Christmas songs
    xmas_songs = requests.get('https://raw.githubusercontent.com/scskalicky/LSCI-220/main/resources/xmas_songs.txt').text
    return (xmas_songs,)


@app.cell
def _(xmas_songs):
    xmas_songs
    return


@app.cell
def _(generate_text, xmas_songs):
    generate_text(xmas_songs, 'batmobile', num = 15, samples = 15)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    if we want to really make it random and more christmas-y...
    """)
    return


@app.cell
def _(generate_text, nltk, random, xmas_songs):
    # do you get what I'm doing here?
    xmas_song_tokens = nltk.word_tokenize(xmas_songs.lower())

    for xmas_round in range(5):
      target_word = random.sample(xmas_song_tokens, 1)[0]
      print(generate_text(xmas_songs, target_word, samples = 5))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## So what?

    - Frequency of co-occurrence, even crudely used, creates quasi-probable text
    - How could this be improved? What would you do/explore?

    If you find this interesting, you should read: [https://web.stanford.edu/~jurafsky/slp3/3.pdf](https://web.stanford.edu/~jurafsky/slp3/3.pdf)
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.callout(mo.md(r'''
    # **Critical reflection**

    1. In Searle's "Chinese Room", someone who doesn't know Chinese follows rules to give perfect Chinese answers. Is our language model like the person in the room? Is predicting the next word the same as understanding?
    2. The same algorithm sounded like Seinfeld or like a president, depending on the training data. What does that mean for large language models which are trained on huge amounts of text from the internet?
    3. Our models give a probability of zero to anything new, but language is creative. What would a model trained only on the past miss about the future?
    4. Large language models are based on the same idea of predicting the next word, at a much larger scale. If a model can produce fluent text that is wrong, how should we decide what to trust?
    '''), kind = 'info')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Critical reflection notes": mo.md(r'''
    - the model manipulates word patterns without any connection to what the words refer to. Does a much bigger model (with much better patterns) *understand*?
    - a model reproduces the language, topics, opinions, and biases of its training data; internet text over-represents some people, languages, and views, and under-represents others
    - a model trained on past text will be worse at new words, new events, and new ways of speaking, and it may treat unusual (but perfectly fine) language as unlikely or wrong
    - fluency comes from frequent patterns, not from checking facts, so fluent text can be confidently wrong; claims from a language model should be checked against reliable sources
    ''')})
    return


if __name__ == "__main__":
    app.run()
