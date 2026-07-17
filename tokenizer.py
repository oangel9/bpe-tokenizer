import random
import math

# Loads corpus from a text file
def load_corpus(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    return text

# Break the text into words based on whitespace
def pre_tokenize(text):
    words = text.split()
    return words

# Create a list of characters for each word
def word_to_chars(word):
    return list(word)

# Count the frequency of each pair of adjacent characters in a list of lists of characters
def get_pair_count(list_of_chars): 
    pair_count = {}
    for inner_list in list_of_chars:
        for i in range(len(inner_list) - 1):
            pair = (inner_list[i], inner_list[i + 1])
            if pair in pair_count:
                pair_count[pair] += 1
            else:
                pair_count[pair] = 1
    return pair_count

# Takes a list of characters (word) and a pair of characters (pair), and merges the pair in the word wherever it occurs
def merge_pair(word, pair):
    new_word = []          # the list we're building up
    i = 0                  # our current position in `word`
    while i < len(word):
        # Check: are we NOT at the last position, AND does (word[i], word[i+1]) match `pair`?
        if i + 1 < len(word) and (word[i], word[i + 1]) == pair:
            # It's a match — glue the two tokens together and add as ONE new token
            new_word.append(word[i] + word[i + 1])
            i += 2         # skip both tokens we just consumed
        else:
            # No match — just copy this single token through unchanged
            new_word.append(word[i])
            i += 1         # move forward by one
    
    return new_word

# Set an amount of iterations to repeat through the process of pairing, finding most frequent pair, and merging. 
def repeat_merge(word_chars, num_iterations):
    merge_rule = []
    for _ in range(num_iterations):
        pair_counts = get_pair_count(word_chars)
        if not pair_counts:
            break  # No more pairs to merge
        most_common_pair = max(pair_counts, key=pair_counts.get)
        #print(f"Most common pair: {most_common_pair} with count {pair_counts[most_common_pair]}")
        merge_rule.append(most_common_pair)
        word_chars = [merge_pair(word, most_common_pair) for word in word_chars]
    return word_chars , merge_rule    

# Takes word, breaks it into a list of chars and applies merged rules 
def encode(word, merge_rules):
    word_chars = word_to_chars(word)
    for rule in merge_rules:
        word_chars = merge_pair(word_chars, rule)
    return word_chars
        
def decode(word):
    return "".join(word) 

# { ("t" , "h") : {"e" : 1 }}

# Builds an ngram model to determines which third letters letter are likely to appear after a pair
def build_ngram_model(token_list , n =3):
    pair_count = {}
    #pair_count = {(token_list[i], token_list[i + 1]) : {token_list[n] : 1}}
    
    for i in range(len(token_list) - 2):
            pair = (token_list[i], token_list[i + 1])
            next_token = token_list[i + (n - 1)]
            if pair in pair_count and next_token in pair_count[pair]:
                pair_count[pair][next_token] += 1
            elif pair in pair_count and next_token not in pair_count[pair]:
                pair_count[pair][next_token] = 1
            else:
                #pair_count = {pair : { next_token  : 1 }}
                pair_count[pair] = {next_token : 1}
    return pair_count


# Takes an ngram model to determines which third letter is most probable to appear next in a sequence of chars
def convert_to_probability(ngram_model, V):
    pair_count_probabilities = { }
    for pair in ngram_model:
        pair_count_probabilities[pair] = {}
        total_count = sum(ngram_model[pair].values())
        for next_token in ngram_model[pair]:  
            pair_count_probabilities[pair][next_token] = (ngram_model[pair][next_token] + 1) / (total_count + V)
    return pair_count_probabilities


# Determines third letter to appear based on context and weight of each third letter appearing
def sample_next_token(context, prob_model, vocabulary):
    if context in prob_model:
        tokens = list(prob_model[context].keys())
        weights = list(prob_model[context].values())
    else:
        return random.choice(vocabulary)

    return random.choices(tokens, weights = weights, k=1)[0]

# Generates text
def generate(seed, length, merge_rules, prob_model, vocabulary):
    words = pre_tokenize(seed)
    word_tokens = [encode(word, merge_rules) for word in words]  # encode each seed word
    token_sequence = [token for word in word_tokens for token in word]  # flatten into one list

    for _ in range(length):
        context = ( token_sequence[-2] , token_sequence[-1] )
        sample_text = sample_next_token(context, prob_model, vocabulary)
        token_sequence.append(sample_text)
    #decoded_text = decode(token_sequence)
    return " ".join(token_sequence)


# Takes A flatten list and the prob model and determines perplexity.
def compute_perplexity(test_token_list, prob_model, V, n=3):
    total_log_prob = 0
    N = len(test_token_list) - 2
    for i in range(len(test_token_list) - 2):

        context = (test_token_list[i], test_token_list[i + 1])
        next_token = test_token_list[i + (n - 1)]

        if context in prob_model and next_token in prob_model[context]:
            probability_lookup = prob_model[context][next_token] 
            total_log_prob += math.log(probability_lookup)
        else:
            total_log_prob += math.log(1/V)

    perplexity = math.exp(-total_log_prob / N)
    return perplexity

        

if __name__ == "__main__":
    corpus = load_corpus("alice.txt")
    print(f"Loaded corpus: {len(corpus)} characters")
    words = pre_tokenize(corpus)

    # Train/test split — 90% train, 10% test
    split_index = int(len(words) * 0.9)
    train_words = words[:split_index]
    test_words = words[split_index:]
    print(f"Train: {len(train_words)} words, Test: {len(test_words)} words")

    # Creates list of list of characters for each word in corpus
    word_chars = [word_to_chars(word) for word in train_words]

    final_words, merge_rules = repeat_merge(word_chars, 300)

    # NGRAM_MODEL on flattened list of final words
    token_list = [token for word in final_words for token in word]
    print(f"Total tokens: {len(token_list)}")
    V = len(set(token_list))

    #ngram model when n = 2 

    bigram_model = build_ngram_model(token_list, n=2)
    print(f"Unique contexts: {len(bigram_model)}")
    prob_model_bigram = convert_to_probability(bigram_model, V)

    #ngram model when n = 3

    ngram_model = build_ngram_model(token_list, n=3)
    print(f"Unique contexts: {len(ngram_model)}")
    prob_model = convert_to_probability(ngram_model, V)

    vocabulary = list(set(token_list))

    # Encode test words for perplexity (coming next)
    test_word_chars = [word_to_chars(word) for word in test_words]
    test_final_words, _ = repeat_merge(test_word_chars, 300)
    test_token_list = [token for word in test_final_words for token in word]


    perplexity = compute_perplexity(test_token_list, prob_model, V)
    bigram_perplexity = compute_perplexity(test_token_list, prob_model_bigram, V)
    print(f"Trigram Perplexity: {perplexity:.2f}")
    print(f"Bigram Perplexity: {bigram_perplexity:.2f}")

    # Assertions
    assert decode(encode("dreams", merge_rules)) == "dreams"
    assert decode(encode("overthinking", merge_rules)) == "overthinking"
    assert decode(encode("lucid", merge_rules)) == "lucid"
    assert decode(encode("arguably", merge_rules)) == "arguably"
    assert decode(encode("present", merge_rules)) == "present"
    print("All assertions passed!")

    # Generation
    trigram_result = generate("Alice was", 40, merge_rules, prob_model, vocabulary)
    bigram_result = generate("Alice was", 40, merge_rules,  prob_model_bigram, vocabulary)
    print(trigram_result)
    print(bigram_result)