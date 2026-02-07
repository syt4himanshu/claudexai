"""
Enhanced ZooAI - Intelligent Zoo Guide Chatbot
Main entry point with improved UX and logging.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

from agent import ZooAgent
from wikipedia_tool import WikipediaTool


def setup_logging(log_level=logging.INFO):
    """
    Set up logging configuration.
    
    Args:
        log_level: Logging level (default: INFO)
    """
    # Create logs directory if it doesn't exist
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Create log filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"zooai_{timestamp}.log"
    
    # Configure logging
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized. Log file: {log_file}")
    
    return logger


def print_banner():
    """Print welcome banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║                  🦁 Welcome to ZooAI! 🦁                  ║
    ║                                                           ║
    ║          Your Intelligent Zoo Guide Assistant            ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    
    I'm here to answer all your animal-related questions!
    Ask me about habitats, diets, behaviors, conservation status,
    and much more about animals from around the world.
    
    Type 'help' for suggestions, 'exit' or 'quit' to leave.
    ───────────────────────────────────────────────────────────
    """
    print(banner)


def print_help(agent: ZooAgent):
    """
    Print help information and suggestions.
    
    Args:
        agent: ZooAgent instance
    """
    help_text = """
    ╔═══════════════════════════════════════════════════════════╗
    ║                      How to Use ZooAI                     ║
    ╚═══════════════════════════════════════════════════════════╝
    
    Simply ask me questions about animals! I understand natural language.
    
    📝 Example Questions:
    """
    print(help_text)
    
    suggestions = agent.get_conversation_suggestions()
    for i, suggestion in enumerate(suggestions, 1):
        print(f"    {i}. {suggestion}")
    
    print("\n    Type 'exit' or 'quit' to end the conversation.")
    print("    ───────────────────────────────────────────────────────────\n")


def get_user_input() -> str:
    """
    Get user input with error handling.
    
    Returns:
        User input string
    """
    try:
        user_input = input("\n🎤 You: ").strip()
        return user_input
    except EOFError:
        return "exit"
    except KeyboardInterrupt:
        print("\n\nReceived interrupt signal. Exiting...")
        return "exit"


def main():
    """Main application loop."""
    # Setup logging
    logger = setup_logging(log_level=logging.INFO)
    
    try:
        # Print welcome banner
        print_banner()
        
        # Initialize components
        logger.info("Initializing ZooAI components...")
        wikipedia_tool = WikipediaTool()
        agent = ZooAgent(wikipedia_tool)
        logger.info("ZooAI initialized successfully!")
        
        # Track conversation statistics
        question_count = 0
        
        # Main conversation loop
        while True:
            try:
                # Get user input
                question = get_user_input()
                
                # Handle empty input
                if not question:
                    print("💭 ZooAI: Please ask me a question!")
                    continue
                
                # Handle exit commands
                if question.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                    print(f"\n👋 Thanks for chatting! We discussed {question_count} animal question(s).")
                    print("🦁 Come back anytime to learn more about wildlife! Goodbye!\n")
                    logger.info(f"Session ended. Total questions: {question_count}")
                    break
                
                # Handle help command
                if question.lower() in ['help', '?', 'help me']:
                    print_help(agent)
                    continue
                
                # Process the question
                logger.info(f"User question: {question}")
                question_count += 1
                
                print("🔍 [Zoo AI] Thinking...", end='', flush=True)
                
                # Get answer from agent
                answer = agent.answer(question)
                
                # Clear the "Thinking..." message
                print("\r" + " " * 30 + "\r", end='')
                
                # Display answer
                print(f"🦁 ZooAI:\n{answer}\n")
                logger.info("Answer provided successfully")
                
            except KeyboardInterrupt:
                print("\n\n⚠️  Interrupted. Type 'exit' to quit or continue asking questions.")
                continue
                
            except Exception as e:
                logger.error(f"Error in conversation loop: {e}", exc_info=True)
                print(f"\n❌ Oops! Something went wrong: {e}")
                print("Let's try again with a different question!\n")
                continue
    
    except Exception as e:
        logger.critical(f"Critical error in main: {e}", exc_info=True)
        print(f"\n❌ Critical error occurred: {e}")
        print("Please check the logs for more details.")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())