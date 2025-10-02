#!/usr/bin/env python3
"""
Example usage of the Poker GTO Solver
Shows how to use the solver components programmatically
"""

from poker_solver import GTOSolver, parse_cards, HandEvaluator
from voice_processor import VoiceProcessor
from nlp_interface import NLPInterface


def example_1_basic_equity():
    """Example 1: Calculate basic hand equity"""
    print("=" * 60)
    print("Example 1: Basic Equity Calculation")
    print("=" * 60)
    
    solver = GTOSolver()
    
    # Parse cards
    hole_cards = parse_cards("AsKh")  # Ace of Spades, King of Hearts
    board_cards = parse_cards("AhKs")  # Ace of Hearts, King of Spades on flop
    
    print(f"Hole Cards: {' '.join(str(c) for c in hole_cards)}")
    print(f"Board: {' '.join(str(c) for c in board_cards)}")
    print()
    
    # Calculate equity
    equity = solver.calculate_equity(hole_cards, board_cards, num_opponents=1, num_simulations=1000)
    
    print(f"Equity: {equity['equity']*100:.2f}%")
    print(f"Wins: {equity['wins']}/{equity['simulations']}")
    print(f"Ties: {equity['ties']}/{equity['simulations']}")
    print()


def example_2_gto_decision():
    """Example 2: Get GTO decision recommendation"""
    print("=" * 60)
    print("Example 2: GTO Decision Making")
    print("=" * 60)
    
    solver = GTOSolver()
    
    # Set up the scenario
    hole_cards = parse_cards("JhTh")  # Jack Ten suited hearts
    board_cards = parse_cards("Qh9h2d")  # Flush draw on flop
    pot_size = 200
    bet_to_call = 100
    stack_size = 1000
    
    print(f"Hole Cards: {' '.join(str(c) for c in hole_cards)}")
    print(f"Board: {' '.join(str(c) for c in board_cards)}")
    print(f"Pot: ${pot_size}")
    print(f"Bet to Call: ${bet_to_call}")
    print()
    
    # Get recommendation
    rec = solver.recommend_action(hole_cards, board_cards, pot_size, bet_to_call, stack_size)
    
    print(f"Recommendation: {rec['action']}")
    print(f"Bet Size: ${rec['bet_size']}")
    print(f"Your Equity: {rec['equity']}%")
    print(f"Pot Odds: {rec['pot_odds']}%")
    print(f"Hand Strength: {rec['hand_strength']}")
    print(f"Reasoning: {rec['reasoning']}")
    print()


def example_3_hand_evaluation():
    """Example 3: Evaluate poker hands"""
    print("=" * 60)
    print("Example 3: Hand Evaluation")
    print("=" * 60)
    
    evaluator = HandEvaluator()
    
    test_hands = [
        ("AsKsQsJsTs", "Royal Flush"),
        ("9h8h7h6h5h", "Straight Flush"),
        ("AsAhAdAcKs", "Four of a Kind"),
        ("KsKhKdQsQh", "Full House"),
        ("Ah9h7h5h3h", "Flush"),
        ("9c8d7h6s5c", "Straight"),
        ("TsTdTh7c2s", "Three of a Kind"),
        ("JsJh7c7d3s", "Two Pair"),
        ("QsQh9c7d2s", "One Pair"),
        ("AsKhQd8c3s", "High Card")
    ]
    
    for cards_str, expected in test_hands:
        cards = parse_cards(cards_str)
        rank, _ = evaluator.evaluate_hand(cards)
        hand_name = evaluator.hand_strength_name(rank)
        print(f"{cards_str}: {hand_name}")
    print()


def example_4_position_ranges():
    """Example 4: GTO Opening Ranges by Position"""
    print("=" * 60)
    print("Example 4: GTO Position Ranges")
    print("=" * 60)
    
    solver = GTOSolver()
    
    positions = ["UTG", "MP", "CO", "BTN", "SB", "BB"]
    
    for pos in positions:
        range_hands = solver.analyze_range(pos)
        print(f"\n{pos} Opening Range ({len(range_hands)} hands):")
        print(f"Premium: {', '.join(range_hands[:5])}")
        if len(range_hands) > 5:
            print(f"Also: {', '.join(range_hands[5:10])}")
        if len(range_hands) > 10:
            print(f"...and {len(range_hands) - 10} more hands")
    print()


def example_5_voice_parsing():
    """Example 5: Parse voice text input"""
    print("=" * 60)
    print("Example 5: Voice Text Parsing")
    print("=" * 60)
    
    processor = VoiceProcessor()
    
    # Simulate voice input text
    voice_text = "my hole cards are ace of spades king of hearts board is queen diamonds jack hearts ten spades pot is 150 bet to call is 75 position is button"
    
    print(f"Voice Input: '{voice_text}'")
    print()
    
    hand_data = processor.parse_poker_hand(voice_text)
    
    print("Parsed Information:")
    if hand_data['hole_cards']:
        print(f"  Hole Cards: {' '.join(hand_data['hole_cards'])}")
    if hand_data['board_cards']:
        print(f"  Board: {' '.join(hand_data['board_cards'])}")
    if hand_data['pot_size']:
        print(f"  Pot Size: ${hand_data['pot_size']}")
    if hand_data['bet_to_call']:
        print(f"  Bet to Call: ${hand_data['bet_to_call']}")
    if hand_data['position']:
        print(f"  Position: {hand_data['position']}")
    print(f"  Opponents: {hand_data['num_opponents']}")
    print()


def example_6_nlp_queries():
    """Example 6: Natural Language Queries"""
    print("=" * 60)
    print("Example 6: Natural Language Interface")
    print("=" * 60)
    
    nlp = NLPInterface()
    
    # Set up hand context
    hand_data = {
        "hole_cards": ["As", "Kh"],
        "board_cards": ["Ah", "Ks", "Qd"],
        "pot_size": 100,
        "bet_to_call": 50,
        "num_opponents": 1,
        "position": "BTN"
    }
    
    nlp.set_hand_context(hand_data)
    
    print("Hand Context:")
    print(f"  Hole: {' '.join(hand_data['hole_cards'])}")
    print(f"  Board: {' '.join(hand_data['board_cards'])}")
    print(f"  Pot: ${hand_data['pot_size']}, To Call: ${hand_data['bet_to_call']}")
    print()
    
    # Ask various questions
    questions = [
        "What should I do?",
        "What's my equity?",
        "What are the pot odds?"
    ]
    
    for question in questions:
        print(f"Q: {question}")
        response = nlp.process_query(question)
        # Print first 3 lines of response
        lines = response.split('\n')[:3]
        for line in lines:
            if line.strip():
                print(f"   {line.strip()}")
        print()


def example_7_complete_scenario():
    """Example 7: Complete Hand Analysis Scenario"""
    print("=" * 60)
    print("Example 7: Complete Hand Analysis")
    print("=" * 60)
    
    solver = GTOSolver()
    
    # Scenario: You have pocket pairs on a draw-heavy board
    hole_cards = parse_cards("9s9h")
    board_cards = parse_cards("Ts8d7c")  # Open-ended straight possible
    pot_size = 150
    bet_to_call = 100
    
    print("Scenario: Pocket Nines on draw-heavy board")
    print(f"Your Hand: {' '.join(str(c) for c in hole_cards)}")
    print(f"Board: {' '.join(str(c) for c in board_cards)}")
    print(f"Pot: ${pot_size}, Facing Bet: ${bet_to_call}")
    print()
    
    # Calculate pot odds
    pot_odds = bet_to_call / (pot_size + bet_to_call)
    print(f"Pot Odds: {pot_odds*100:.2f}% (need to win {pot_odds*100:.2f}% to break even)")
    
    # Calculate equity
    equity_result = solver.calculate_equity(hole_cards, board_cards, num_opponents=1, num_simulations=1000)
    print(f"Your Equity: {equity_result['equity']*100:.2f}%")
    print()
    
    # Get recommendation
    rec = solver.recommend_action(hole_cards, board_cards, pot_size, bet_to_call, 1000)
    print(f"GTO Recommendation: {rec['action']}")
    print(f"Reasoning: {rec['reasoning']}")
    
    # Decision logic explained
    if equity_result['equity'] > pot_odds:
        edge = (equity_result['equity'] - pot_odds) * 100
        print(f"\n✅ This is a profitable call! You have {edge:.2f}% edge.")
    else:
        edge = (pot_odds - equity_result['equity']) * 100
        print(f"\n❌ This is an unprofitable call. You need {edge:.2f}% more equity.")
    print()


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("🎲 Poker GTO Solver - Usage Examples")
    print("=" * 60)
    print()
    
    examples = [
        example_1_basic_equity,
        example_2_gto_decision,
        example_3_hand_evaluation,
        example_4_position_ranges,
        example_5_voice_parsing,
        example_6_nlp_queries,
        example_7_complete_scenario
    ]
    
    for i, example_func in enumerate(examples, 1):
        example_func()
        if i < len(examples):
            input("Press Enter to continue to next example...")
            print()
    
    print("=" * 60)
    print("All examples completed!")
    print("=" * 60)
    print()
    print("💡 Tip: You can import these modules in your own code:")
    print("   from poker_solver import GTOSolver, parse_cards")
    print("   from nlp_interface import NLPInterface")
    print()
    print("🌐 Or use the web interface at http://localhost:8000")
    print()


if __name__ == "__main__":
    main()
