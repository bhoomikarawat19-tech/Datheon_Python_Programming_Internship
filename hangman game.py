import random

words = [
    "python",
    "computer",
    "programming",
    "developer",
    "keyboard",
    "internet",
    "science",
    "technology",
    "privacy",
    "available",
    "support",
    "message",
    "after",
    "best",
    "software",
    "management",
    "search",
    "people",
    "price",
    "research",
    "local",
    "those",
    "using",
    "results",
    "office",
    "education",
    "national",
    "car",
    "design",
    "take",
    "posted",
    "internet",
     "address",
     "community", 
     "within",
     "states",
     "area",
     "want",
     "phone",
     "dvd",
     "shipping",
     "reserved",
     "subject",
     "between",
     "forum",
     "family",
     "long",
     "based",
     "code",
     "show",
     "even",
     "black",
     "check",
     "special",
      "prices",
      "website",
      "index",
      "being",
      "women",
      "much",
      "sign",
      "file",
      "link",
      "today",
      "south",
      "project",
      "pages",
      "version",
      "section",
      "found",
      "sports",
      "house",
      "related",
      "security",
      "both",
      "american",
      "photo",
      "game",
      "members",
       "power",
      "down",
      "systems",
      "total",
      "download"
      "without",
      "access",
      "think",
       "north",
      "resources",
      "current",
      "posts",
      "big",
      "media",
      "law",
      "control",
     "directory",
      "rate",
      "account",
      "level",
      "digital",
      "profile"
]


hangman_stages = [
    """
      +---+
      |   |
          |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
      |   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     /    |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     / \\  |
          |
    =========
    """
]


def play_hangman():

    secret_word = random.choice(words)

    guessed_letters = set()

    max_attempts = 6
    wrong_attempts = 0

    
    print("       HANGMAN WORD GAME")
    print("Guess the hidden word letter by letter!")
    print("You have 6 incorrect attempts.\n")

    # Main game loop
    while wrong_attempts < max_attempts:

        # Display current hangman stage
        print(hangman_stages[wrong_attempts])

        
        display_word = ""

        for letter in secret_word:
            if letter in guessed_letters:
                display_word += letter + " "
            else:
                display_word += "_ "

        print("Word:", display_word)
        print("Guessed letters:", sorted(guessed_letters))
        print("Attempts remaining:", max_attempts - wrong_attempts)

        # Check victory
        if all(letter in guessed_letters for letter in secret_word):
            print("\nCongratulations! You guessed the word!")
            print("The word was:", secret_word)
            return

        # Take user input
        guess = input("\nEnter a letter: ").lower().strip()

        # Validate input
        if len(guess) != 1 or not guess.isalpha():
            print("Please enter only one alphabet letter.")
            continue

        # Check duplicate guess
        if guess in guessed_letters:
            print("You already guessed this letter. Try another!")
            continue

        # Store guessed letter
        guessed_letters.add(guess)

        # Check whether guess is correct
        if guess in secret_word:
            print("Correct guess!")
        else:
            wrong_attempts += 1
            print("Incorrect guess!")

    # Display final hangman stage
    print(hangman_stages[wrong_attempts])

    # Game over message
    print("\nGAME OVER!")
    print("You have used all 6 attempts.")
    print("The correct word was:", secret_word)


# Start the game
if __name__ == "__main__":
    play_hangman()