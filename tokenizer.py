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

# Takes word, breaks it into a list of chars and updates based on rules
def encode(word, merge_rules):
    word_chars = word_to_chars(word)
    for rule in merge_rules:
        word_chars = merge_pair(word_chars, rule)
    return word_chars
        
def decode(word):
    return "".join(word) v

if __name__ == "__main__":
    corpus = load_corpus("alice.txt")
    print(f"Loaded corpus: {len(corpus)} characters")
    words = pre_tokenize(corpus)

    # Creates list of list of characters for each word in corpus
    word_chars = [word_to_chars(word) for word in words]

    final_words, merge_rules = repeat_merge(word_chars, 300)
    #print(repeat_merge(word_chars, 300))
    #print (merge_rules)

    print(f"Encoded words: {encode("Rabbit" ,v merge_rules)}")
    print(f"Encoded words: {encode("Chilling" , merge_rules)}")
    print(final_words[:5])
    print(merge_rules[:5])
    print(f"Decoded word: {decode(["dia" , "bl" , "o"])}")



    # ASSERTIONS / TESTINGS

    # What you've been doing:
    print(decode(encode("rabbit", merge_rules)) == "rabbit")  # have to read "True"/"False" yourself

    # Using assert instead:
    assert decode(encode("rabbit", merge_rules)) == "rabbit" , "Rabbit round-trip failed!"
    assert decode(encode("dreams", merge_rules)) == "dreams"  # silent if correct, CRASHES with an error if wrong
    assert decode(encode("overthinking", merge_rules)) == "overthinking"  # silent if correct, CRASHES with an error if wrong
    assert decode(encode("lucid", merge_rules)) == "lucid"  # silent if correct, CRASHES with an error if wrong
    assert decode(encode("arguably", merge_rules)) == "arguably"  # silent if correct, CRASHES with an error if wrong
    assert decode(encode("present", merge_rules)) == "present"  # silent if correct, CRASHES with an error if wrong
