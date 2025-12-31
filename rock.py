import random

# List of possible choices
choices = ["rock", "paper", "scissors"]

# Scores
user_score = 0
computer_score = 0

print("Welcome to Rock-Paper-Scissors!")
print("Type 'rock', 'paper', 'scissors', or 'quit' to stop.\n")

while True:
    # Get user input
    user_choice = input("Your choice: ").lower().strip()
    
    if user_choice == "quit":
        print("\nFinal Score:")
        print(f"You: {user_score} | Computer: {computer_score}")
        if user_score > computer_score:
            print("You win the game! 🎉")
        elif user_score < computer_score:
            print("Computer wins the game! 🤖")
        else:
            print("It's a tie overall!")
        break
    
    # Validate input
    if user_choice not in choices:
        print("Invalid choice! Please type rock, paper, or scissors.\n")
        continue
    
    # Computer random choice
    computer_choice = random.choice(choices)
    
    print(f"You chose: {user_choice}")
    print(f"Computer chose: {computer_choice}")
    
    # Determine winner
    if user_choice == computer_choice:
        print("It's a tie! 🤝\n")
    elif (user_choice == "rock" and computer_choice == "scissors") or \
         (user_choice == "paper" and computer_choice == "rock") or \
         (user_choice == "scissors" and computer_choice == "paper"):
        print("You win this round! ✅\n")
        user_score += 1
    else:
        print("Computer wins this round! ❌\n")
        computer_score += 1
    
    # Show current score
    print(f"Score → You: {user_score} | Computer: {computer_score}\n")