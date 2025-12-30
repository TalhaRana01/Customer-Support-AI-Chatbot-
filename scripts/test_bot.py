"""
Interactive test script for the Customer Support Bot.
Use this to test the bot in the terminal.
"""
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def main():
    """Run interactive bot test."""
    print("=" * 50)
    print("Customer Support Bot - Interactive Test")
    print("=" * 50)
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n[ERROR] OPENAI_API_KEY not found.")
        print("Please create a .env file with your OpenAI API key.")
        return
    
    print("\nInitializing bot...")
    
    try:
        from src.graph import CustomerSupportBot
        
        bot = CustomerSupportBot(use_memory=True)
        print("[SUCCESS] Bot initialized successfully!")
        
    except Exception as e:
        print(f"[ERROR] Error initializing bot: {e}")
        return
    
    print("\n" + "=" * 50)
    print("Chat with the Customer Support Bot")
    print("Type 'quit' or 'exit' to end the conversation")
    print("Type 'clear' to start a new conversation")
    print("=" * 50 + "\n")
    
    thread_id = "test-session"
    
    # Sample prompts
    print("Sample queries you can try:")
    print("  - What is your return policy?")
    print("  - Where is my order ORDER-12345?")
    print("  - I received a damaged product")
    print("  - I want to speak with a human")
    print()
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ["quit", "exit"]:
                print("\nGoodbye! Thank you for testing.")
                break
            
            if user_input.lower() == "clear":
                thread_id = f"test-session-{os.urandom(4).hex()}"
                print("\n[CLEARED] Conversation cleared. Starting fresh.\n")
                continue
            
            # Get bot response
            response = bot.chat(user_input, thread_id=thread_id)
            print(f"\nBot: {response}\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\n[ERROR] {e}\n")


if __name__ == "__main__":
    main()

