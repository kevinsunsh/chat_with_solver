"""
Test script for Poker GTO Solver
Demonstrates the functionality of the solver without GUI
"""
from poker_solver import GTOSolver, parse_cards, Card, HandEvaluator
from voice_processor import VoiceProcessor
from nlp_interface import NLPInterface


def test_hand_evaluation():
    """Test hand evaluation functionality"""
    print("=" * 60)
    print("Testing Hand Evaluation")
    print("=" * 60)
    
    evaluator = HandEvaluator()
    
    # Test Royal Flush
    cards = parse_cards("AsKsQsJsTs")
    rank, _ = evaluator.evaluate_hand(cards)
    print(f"Royal Flush: {evaluator.hand_strength_name(rank)}")
    
    # Test Four of a Kind
    cards = parse_cards("AsAhAdAcKs")
    rank, _ = evaluator.evaluate_hand(cards)
    print(f"Quad Aces: {evaluator.hand_strength_name(rank)}")
    
    # Test Full House
    cards = parse_cards("AsAhAdKsKh")
    rank, _ = evaluator.evaluate_hand(cards)
    print(f"Aces Full: {evaluator.hand_strength_name(rank)}")
    
    print()


def test_equity_calculation():
    """Test equity calculation"""
    print("=" * 60)
    print("Testing Equity Calculation")
    print("=" * 60)
    
    solver = GTOSolver()
    
    # Test pocket aces pre-flop
    hole_cards = parse_cards("AsAh")
    board_cards = []
    
    print("Pocket Aces Pre-flop vs 1 opponent:")
    equity = solver.calculate_equity(hole_cards, board_cards, num_opponents=1, num_simulations=1000)
    print(f"Equity: {equity['equity']*100:.2f}%")
    print(f"Wins: {equity['wins']}/{equity['simulations']}")
    print()
    
    # Test on the flop
    board_cards = parse_cards("KsQsJs")
    print("Pocket Aces on Ks Qs Js flop:")
    equity = solver.calculate_equity(hole_cards, board_cards, num_opponents=1, num_simulations=1000)
    print(f"Equity: {equity['equity']*100:.2f}%")
    print()


def test_gto_recommendation():
    """Test GTO action recommendation"""
    print("=" * 60)
    print("Testing GTO Recommendation")
    print("=" * 60)
    
    solver = GTOSolver()
    
    # Test scenario
    hole_cards = parse_cards("AsKh")
    board_cards = parse_cards("AhKsQd")
    pot_size = 100
    bet_to_call = 50
    stack_size = 1000
    
    print(f"Hand: As Kh")
    print(f"Board: Ah Ks Qd")
    print(f"Pot: ${pot_size}, Bet to Call: ${bet_to_call}")
    print()
    
    recommendation = solver.recommend_action(
        hole_cards, board_cards, pot_size, bet_to_call, stack_size
    )
    
    print(f"Recommendation: {recommendation['action']}")
    print(f"Bet Size: ${recommendation['bet_size']}")
    print(f"Reasoning: {recommendation['reasoning']}")
    print(f"Equity: {recommendation['equity']}%")
    print(f"Hand Strength: {recommendation['hand_strength']}")
    print()


def test_position_ranges():
    """Test position-based opening ranges"""
    print("=" * 60)
    print("Testing Position Ranges")
    print("=" * 60)
    
    solver = GTOSolver()
    positions = ["UTG", "MP", "CO", "BTN", "SB", "BB"]
    
    for position in positions:
        range_hands = solver.analyze_range(position)
        print(f"{position}: {len(range_hands)} hands")
        print(f"  Top 5: {', '.join(range_hands[:5])}")
    
    print()


def test_voice_processing():
    """Test voice text processing"""
    print("=" * 60)
    print("Testing Voice Text Processing")
    print("=" * 60)
    
    processor = VoiceProcessor()
    
    test_phrases = [
        "my hole cards are ace of spades king of hearts",
        "board is queen diamonds jack hearts ten spades",
        "pot is 100 bet to call is 50",
        "position is button with 2 opponents"
    ]
    
    for phrase in test_phrases:
        print(f"Input: '{phrase}'")
        hand_data = processor.parse_poker_hand(phrase)
        print(f"Parsed: {hand_data}")
        print()


def test_nlp_interface():
    """Test natural language query interface"""
    print("=" * 60)
    print("Testing NLP Interface")
    print("=" * 60)
    
    nlp = NLPInterface()
    
    # Set up a hand context
    hand_data = {
        "hole_cards": ["As", "Kh"],
        "board_cards": ["Ah", "Ks", "Qd"],
        "pot_size": 100,
        "bet_to_call": 50,
        "num_opponents": 1,
        "position": "BTN"
    }
    
    nlp.set_hand_context(hand_data)
    
    # Test various queries
    queries = [
        "What should I do?",
        "What's my equity?",
        "What are the pot odds?",
        "What's my hand strength?"
    ]
    
    for query in queries:
        print(f"Query: {query}")
        response = nlp.process_query(query)
        print(f"Response:\n{response}")
        print("-" * 60)
        print()


def interactive_mode():
    """Interactive testing mode"""
    print("=" * 60)
    print("Interactive Poker GTO Solver")
    print("=" * 60)
    print()
    
    nlp = NLPInterface()
    
    print("Enter hand information:")
    hole = input("Hole cards (e.g., AsKh): ").strip()
    board = input("Board cards (e.g., QdJhTs, or press Enter for pre-flop): ").strip()
    pot = float(input("Pot size: ") or "100")
    bet = float(input("Bet to call: ") or "0")
    
    hand_data = {
        "hole_cards": [hole[i:i+2] for i in range(0, len(hole), 2)] if hole else [],
        "board_cards": [board[i:i+2] for i in range(0, len(board), 2)] if board else [],
        "pot_size": pot,
        "bet_to_call": bet,
        "num_opponents": 1,
        "position": "BTN"
    }
    
    nlp.set_hand_context(hand_data)
    
    print("\nHand context set. Now you can ask questions.")
    print("Examples: 'What should I do?', 'What's my equity?', 'quit' to exit")
    print()
    
    while True:
        query = input("Your question: ").strip()
        if query.lower() in ['quit', 'exit', 'q']:
            break
        
        if query:
            response = nlp.process_query(query)
            print(f"\n{response}\n")


def main():
    """Run all tests"""
    print("\n🎲 Poker GTO Solver - Test Suite\n")
    
    test_hand_evaluation()
    test_equity_calculation()
    test_gto_recommendation()
    test_position_ranges()
    test_voice_processing()
    test_nlp_interface()
    
    print("=" * 60)
    print("All tests completed!")
    print("=" * 60)
    print()
    
    # Ask if user wants interactive mode
    response = input("Would you like to try interactive mode? (y/n): ")
    if response.lower() in ['y', 'yes']:
        interactive_mode()


if __name__ == "__main__":
    main()
