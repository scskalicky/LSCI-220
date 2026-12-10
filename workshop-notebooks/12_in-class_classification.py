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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **In-class: classifying satire**

    Today's plan:

    1. Review: baselines, training and test sets, and z-scores
    2. Activities: build your own satire detector, and fool the classifier
    3. Critical reflection
    """)
    return


@app.cell
def _():
    # all the libraries this notebook uses
    import io
    import os
    import zipfile
    import requests
    import polars as pl
    import nltk
    from glob import glob
    import random
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import confusion_matrix
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import StandardScaler
    import warnings

    # on molab, hide NLTK's (harmless) warning about the download folder
    if os.path.expanduser('~') == '/home/marimo':
      warnings.filterwarnings('ignore', message = 'NLTK will not authorize')

    nltk.download(['punkt_tab', 'vader_lexicon'])
    return (
        LogisticRegression,
        SentimentIntensityAnalyzer,
        StandardScaler,
        confusion_matrix,
        glob,
        io,
        nltk,
        os,
        pl,
        random,
        requests,
        train_test_split,
        zipfile,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Review: classification - key concepts**

    - a classifier learns which **features** go with which **label**, from examples where we already know the label (supervised learning)
    - we train on the **training set**, and check how good the classifier is on the **test set**, which it has never seen
    - the **baseline** is the accuracy we would get without learning anything
    - **z-scores** put features on the same scale, so that their weights can be compared
    """)
    return


@app.cell
def _():
    return


@app.cell
def _(nltk):
    #train and test

    # pretend stopwords is our corpus
    sw = nltk.corpus.stopwords.words('english')
    len(sw)

    return (sw,)


@app.cell
def _(sw):
    # 80% for training, 20% for split
    train_prop = 0.8
    test_prop = 0.2

    # round to remove decimal
    train_len = round(train_prop * len(sw))
    test_len = round(test_prop * len(sw))

    print(f'total length of data: {len(sw)}\ntraining size = {train_len}\ntesting size = {test_len}')
    return test_len, train_len


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    how to select the train/test data?

    - first 80% of cases?
    - randomly select them?
    """)
    return


@app.cell
def _(sw, train_len):
    # could just index...

    # first 158 items
    sw[:train_len]
    return


@app.cell
def _(sw, train_len):
    # final 40 items
    sw[train_len:]
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    potential problems?

    - ordering bias, mainly
    - one solution: shuffle the lists first
    """)
    return


@app.cell
def _(random, sw):
    # or do random sampleing
    random.sample(sw, 10)
    return


@app.cell
def _(random, sw, train_len):
    # different results each time
    random.sample(sw, train_len)
    return


@app.cell
def _(random, sw, train_len):
    # use a seed to maintain same results
    random.seed(220)
    sw_train = random.sample(sw, train_len)
    sw_train
    return (sw_train,)


@app.cell
def _(random, sw, test_len):
    # how to get the train set? 
    random.sample(sw, test_len) #?
    return


@app.cell
def _(random, sw, sw_train, test_len):
    # overlap...
    print(set(random.sample(sw, test_len)) & set(sw_train))

    print(len(set(random.sample(sw, test_len)) & set(sw_train)))
    return


@app.cell
def _(sw, sw_train):
    # can use set subtraction
    print(set(sw) - set(sw_train))
    print(len(set(sw) - set(sw_train)))
    return


@app.cell
def _(sw, sw_train):
    # make test set whatever is not in train set
    sw_test = set(sw) - set(sw_train)
    return (sw_test,)


@app.cell
def _(sw_test, sw_train):
    # returns zero because no shared words
    set(sw_train) & set(sw_test)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    fortunately, the `scikit-learn` and other libraries do all this for us much easier.

    our main metric here is accuracy from train to test:
    """)
    return


@app.cell
def _():
    # imagine we have 375 texts with label A and 375 texts with label B.
    # what accuracy would we get if we always guessed 'A'?
    375 / (375 + 375)
    return


@app.cell
def _():
    # we care about accuracy from model trained on training data applied to test data
    # but, imagine a classifier gets these scores.
    # what might be a problem?

    training_accuracy = 1.0
    test_accuracy = 0.88

    training_accuracy - test_accuracy
    return


@app.cell
def _(StandardScaler):
    # finally...we care about z-scores -why?
    tiny_scaler = StandardScaler()
    tiny_scaler.fit_transform([[2], [4], [6]])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Review answers": mo.md(r'''
    - if the data has balanced labels, always guessing one label gives 50%: this is our baseline
    - a classifier that does much better on its training data than on its test data has **overfitted**: it has partly memorised the training examples instead of learning patterns which work on new examples
    - the average score (4) gets a z-score of 0; the other scores are 1.22 standard deviations above and below the average- z-scoring puts everything on the same measurement scale. 
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **data for our model**

    We use the Amazon reviews from the sentiment notebook. For each review, the file name tells us the star rating and the label (e.g., `001-5-satire.txt` is review 1, 5 stars, satire).
    """)
    return


@app.cell
def _(glob, io, os, requests, zipfile):
    resources = 'https://raw.githubusercontent.com/scskalicky/LSCI-220/main/resources/'

    def download_corpus(url, folder):
      # download the zip file and unzip everything into the folder
      response = requests.get(url)
      zip_file = zipfile.ZipFile(io.BytesIO(response.content))
      zip_file.extractall(folder)
      return folder

    reviews_folder = download_corpus(resources + 'amazon%20reviews.zip', 'amazon reviews')

    review_texts = []
    review_stars = []
    review_labels = []

    for review_file in sorted(glob(reviews_folder + '/*.txt')):
      # e.g., ['001', '5', 'satire']
      name_parts = os.path.basename(review_file).replace('.txt', '').split('-')
      # skip any file which doesn't have a star rating in its name
      if len(name_parts) == 3 and name_parts[1].isdigit():
        with open(review_file, encoding = 'utf-8') as review_handle:
          review_texts.append(review_handle.read())
        review_stars.append(int(name_parts[1]))
        review_labels.append(name_parts[2])

    len(review_texts)
    return resources, review_labels, review_stars, review_texts


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Lexicon features**

    Load the lexicons from the lexical sophistication and sentiment notebooks.

    Write a function to collect each feature from each review.
    """)
    return


@app.cell
def _(SentimentIntensityAnalyzer, requests, resources):
    # bring in the lexicons and vader.
    def get_word_rating_resource(url):
      ratings = {}
      for line in requests.get(url).text.split('\n'):
        pair = line.split('\t')
        if len(pair) == 2:
          ratings[pair[0]] = float(pair[1])
      return ratings

    afinn_dict = get_word_rating_resource(resources + 'AFINN-111.txt')
    aoa_dict = get_word_rating_resource(resources + 'AoA_Brysbart.txt')
    concrete_dict = get_word_rating_resource(resources + 'concreteness.txt')
    freq_dict = get_word_rating_resource(resources + 'subtlxus_frequency.txt')

    vader = SentimentIntensityAnalyzer()
    return afinn_dict, aoa_dict, concrete_dict, freq_dict, vader


@app.cell
def _(
    afinn_dict,
    aoa_dict,
    concrete_dict,
    freq_dict,
    nltk,
    pl,
    review_stars,
    review_texts,
    vader,
):
    # function to get averages of lexicon scores
    def average_rating(tokens, lexicon):
      ratings = [lexicon[token] for token in tokens if token in lexicon]
      # avoid dividing by zero
      if len(ratings) == 0:
        return 0
      return round(sum(ratings) / len(ratings),3)

    # function to return scores from reviews
    def review_features(text, stars):
      tokens = [token for token in nltk.word_tokenize(text.lower()) if token.isalpha()]
      sentences = nltk.sent_tokenize(text)

      # avoid dividing by zero for empty texts
      if len(tokens) == 0 or len(sentences) == 0:
        tokens = ['']
        sentences = ['']

      # these are all the features I will use. review them.
      return {
        'VADER (sentence average)': round(sum([vader.polarity_scores(sentence)['compound'] for sentence in sentences]) / len(sentences), 3),
        'AFINN average': average_rating(tokens, afinn_dict),
        'age of acquisition': average_rating(tokens, aoa_dict),
        'concreteness': average_rating(tokens, concrete_dict),
        'frequency': average_rating(tokens, freq_dict),
        'review length': len(tokens),
        'average sentence length': round(len(tokens) / len(sentences),3),
        'exclamation marks': round(text.count('!') / len(tokens),3),
        'I / me / my': round(len([token for token in tokens if token in ['i', 'me', 'my', 'mine', 'myself']]) / len(tokens),3),
        'star rating': stars,
      }

    # a table with every feature for every review
    features_table = pl.DataFrame([review_features(text, stars) for text, stars in zip(review_texts, review_stars)])
    feature_options = features_table.columns
    features_table
    return feature_options, features_table, review_features


@app.cell
def _(features_table, pl, review_labels):
    # get the averages of the values, just for reference
    labelled_features = features_table.with_columns(pl.Series('label', review_labels))
    labelled_features.group_by("label").agg(pl.all().exclude("label").mean().round(3)).sort("label")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Create training and test sets by using position of the texts (0, 1, 2, ...)
    """)
    return


@app.cell
def _(review_labels, review_texts, train_test_split):
    train_positions, test_positions = train_test_split(list(range(len(review_texts))), test_size = 0.2, random_state = 220)

    y_train = [review_labels[position] for position in train_positions]
    y_test = [review_labels[position] for position in test_positions]

    print(f'all the train positions are: {train_positions}\n')

    print(len(train_positions), 'training reviews')
    print(len(test_positions), 'test reviews')
    return test_positions, train_positions, y_test, y_train


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Activity: satire detector**

    Use logistic regression as a classifier, with these features.

    Returns accuracy on the test set, the weights of the features, and a confusion matrix.

    Your challenge: get the **highest accuracy** with the **fewest features**.

    - Which single feature works best on its own?
    - Do more features always mean higher accuracy?
    - Should `star rating` be allowed? Is it a *linguistic* feature?
    """)
    return


@app.cell
def _(feature_options, mo):
    chosen_features = mo.ui.multiselect(options = feature_options, value = [], label = 'features:')
    chosen_features
    return (chosen_features,)


@app.cell(hide_code=True)
def _(
    LogisticRegression,
    StandardScaler,
    chosen_features,
    features_table,
    mo,
    test_positions,
    train_positions,
    y_test,
    y_train,
):
    # stop here if no features are chosen
    mo.stop(len(chosen_features.value) == 0, mo.md('**Choose at least one feature!**'))

    # only the chosen features, as lists of numbers
    chosen_rows = features_table.select(chosen_features.value).rows()
    lexicon_X_train = [chosen_rows[position] for position in train_positions]
    lexicon_X_test = [chosen_rows[position] for position in test_positions]

    # z-score, using the training data only
    lexicon_scaler = StandardScaler()
    lexicon_scaler.fit(lexicon_X_train)

    # train and test the classifier
    lexicon_classifier = LogisticRegression()
    lexicon_classifier.fit(lexicon_scaler.transform(lexicon_X_train), y_train)
    lexicon_predictions = lexicon_classifier.predict(lexicon_scaler.transform(lexicon_X_test))
    lexicon_train_accuracy = lexicon_classifier.score(lexicon_scaler.transform(lexicon_X_train), y_train)
    lexicon_accuracy = lexicon_classifier.score(lexicon_scaler.transform(lexicon_X_test), y_test)

    mo.md(f'### train accuracy: {round(lexicon_train_accuracy * 100, 1)}%\n\n### test accuracy: {round(lexicon_accuracy * 100, 1)}%\n')
    return lexicon_classifier, lexicon_predictions, lexicon_scaler


@app.cell
def _(chosen_features, lexicon_classifier, pl):
    # positive weights point towards satire, negative weights towards normal
    pl.DataFrame({'feature': chosen_features.value, 'weight': [round(weight, 2) for weight in lexicon_classifier.coef_[0]]}).sort('weight')
    return


@app.cell
def _(confusion_matrix, lexicon_predictions, pl, y_test):
    lexicon_matrix = confusion_matrix(y_test, lexicon_predictions, labels = ['normal', 'satire'])

    pl.DataFrame({
      'true label': ['normal', 'satire'],
      'predicted normal': [lexicon_matrix[0][0], lexicon_matrix[1][0]],
      'predicted satire': [lexicon_matrix[0][1], lexicon_matrix[1][1]],
    })
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Discussion notes": mo.md(r'''
    - sentiment seems to work best - but how good is it? what is the accuracy?
    - using all of the lexicon features together gives us a higher accuracy, but is it "better?" to do this?
    - what do the weights tell us?W e can see which type has more/less of a feature. Does that tell us ABOUT that type of text?
        - something used for prediction might identify in this context - but we need to keep extrapolating. 
    - star rating is not a linguistic feature, but it can still be added here. it is limited to this data though - would only work on other data if it also had similar star ratings. 
    ''')})
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # **Activity: garbage in, magic out?**

    Write or copy in your own text below, and give it a star rating. The classifier will guess whether it is satire or normal, using the features you chose in the first activity.
    """)
    return


@app.cell
def _(mo):
    my_review = mo.ui.text_area(value = 'If you really like waiting in line for 45 minutes to be seated at a dirty table and then receive poor service, I highly recommend eating at this restaurant.', label = 'your review:', full_width = True, rows = 5)
    my_stars = mo.ui.slider(start = 1, stop = 5, value = 5, label = 'stars:')
    mo.vstack([my_review, my_stars])
    return my_review, my_stars


@app.cell
def _(
    chosen_features,
    lexicon_classifier,
    lexicon_scaler,
    mo,
    my_review,
    my_stars,
    review_features,
):
    # the lexicon classifier: describe the review with the chosen features
    my_features = review_features(my_review.value, my_stars.value)
    my_lexicon_row = [[my_features[feature] for feature in chosen_features.value]]
    my_lexicon_guess = lexicon_classifier.predict(lexicon_scaler.transform(my_lexicon_row))[0]

    mo.md(f'### the classifier thinks this review is: {my_lexicon_guess}')
    return


@app.cell
def _(my_review, nltk, vader):
    # the vader score
    round(sum([vader.polarity_scores(sentence)['compound'] for sentence in nltk.sent_tokenize(my_review.value)]) / len(nltk.sent_tokenize(my_review.value)), 3)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.callout(mo.md(r'''
    # **Critical reflection**

    1. Our classifier does better than the baseline. Has it learned what satire *is*?
    2. What do you think would happen if we used this classifier on satirical reviews of new products, or on satire from somewhere else (e.g., news satire)?
    3. As a human reader, how do *you* recognise satire? Which of those clues could our features capture, and which could they not?
    4. Satire and humour can be hard for people to recognise too. What does it mean for a classifier to be "right" when people might disagree about whether something is satirical?
    '''), kind = 'info')
    return


@app.cell(hide_code=True)
def _(mo):
    mo.accordion({"Critical reflection notes": mo.md(r'''
    - a classifier learns whatever patterns separate the labels in its training data, whether or not they are the patterns we care about; our features capture some traces of satire (e.g., less positive sentiment, more storytelling with *I*), but they don't capture what makes something satirical
    - on new products or other kinds of satire (e.g., news satire, which is not written in the first person), the patterns could be quite different, so the classifier would probably do worse
    - people use exaggeration, absurdity, mismatches between tone and content, knowledge of the world, and knowledge of the genre; word counts and lexicon averages only capture traces of these (e.g., less positive sentiment, more storytelling with *I*)
    - the labels in our data came from people, and recognising satire depends on knowledge, culture, and context; a classifier can only be as "right" as the labels it was trained on, and accuracy hides the cases where the labels themselves are debatable
    ''')})
    return


if __name__ == "__main__":
    app.run()
