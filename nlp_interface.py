"""
Natural Language Processing interface for poker analysis queries
Uses OpenAI API for conversational interaction
"""
import os
import json
from typing import Dict, List, Optional
from poker_solver import GTOSolver, parse_cards, Card, HandEvaluator


class NLPInterface:
    """Natural language interface for poker analysis"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.solver = GTOSolver()
        self.evaluator = HandEvaluator()
        self.conversation_history = []
        self.current_hand_context = {}
    
    def set_hand_context(self, hand_data: Dict):
        """Set the current hand context for analysis"""
        self.current_hand_context = hand_data
    
    def process_query(self, query: str) -> str:
        """
        Process natural language query about poker hand
        
        Examples:
        - "What should I do?"
        - "What's my equity?"
        - "Should I call or fold?"
        - "What are the pot odds?"
        """
        query = query.lower().strip()
        
        # Check if we have hand context
        if not self.current_hand_context.get("hole_cards"):
            return "Please provide your hole cards first. You can say something like 'My hole cards are Ace of Spades King of Hearts'."
        
        try:
            # Parse cards from context
            hole_cards = parse_cards(''.join(self.current_hand_context["hole_cards"]))
            board_cards = parse_cards(''.join(self.current_hand_context.get("board_cards", [])))
            pot_size = self.current_hand_context.get("pot_size", 100)
            bet_to_call = self.current_hand_context.get("bet_to_call", 0)
            num_opponents = self.current_hand_context.get("num_opponents", 1)
            position = self.current_hand_context.get("position", "MP")
            
            # Handle different query types
            if any(word in query for word in ["what should", "recommend", "action", "do", "play"]):
                return self._get_recommendation(hole_cards, board_cards, pot_size, 
                                               bet_to_call, num_opponents, 1000)
            
            elif any(word in query for word in ["equity", "win", "chance"]):
                return self._get_equity_analysis(hole_cards, board_cards, num_opponents)
            
            elif any(word in query for word in ["pot odds", "odds"]):
                return self._get_pot_odds(pot_size, bet_to_call)
            
            elif any(word in query for word in ["hand strength", "what hand", "made hand"]):
                return self._get_hand_strength(hole_cards, board_cards)
            
            elif any(word in query for word in ["range", "hands", "open"]):
                return self._get_position_range(position)
            
            elif any(word in query for word in ["outs", "draw"]):
                return self._get_outs_analysis(hole_cards, board_cards)
            
            else:
                # Use LLM for complex queries if API key available
                if self.api_key:
                    return self._use_llm(query, hole_cards, board_cards, pot_size, 
                                        bet_to_call, num_opponents, position)
                else:
                    return self._get_full_analysis(hole_cards, board_cards, pot_size,
                                                   bet_to_call, num_opponents)
        
        except Exception as e:
            return f"Error processing query: {str(e)}"
    
    def _get_recommendation(self, hole_cards: List[Card], board_cards: List[Card],
                           pot_size: float, bet_to_call: float, 
                           num_opponents: int, stack_size: float) -> str:
        """Get action recommendation"""
        result = self.solver.recommend_action(
            hole_cards, board_cards, pot_size, bet_to_call, 
            stack_size, num_opponents
        )
        
        response = f"""
🎯 GTO Recommendation: {result['action']}

💰 Suggested Bet Size: ${result['bet_size']}

📊 Analysis:
- Your Equity: {result['equity']}%
- Hand Strength: {result['hand_strength']}
- Pot Odds: {result['pot_odds']}%

💡 Reasoning: {result['reasoning']}

{self._format_equity_details(result['equity_details'])}
"""
        return response.strip()
    
    def _get_equity_analysis(self, hole_cards: List[Card], 
                            board_cards: List[Card], num_opponents: int) -> str:
        """Get equity analysis"""
        equity_result = self.solver.calculate_equity(
            hole_cards, board_cards, num_opponents, num_simulations=2000
        )
        
        response = f"""
📊 Equity Analysis:

Your win probability: {equity_result['equity'] * 100:.2f}%
- Wins: {equity_result['wins']} / {equity_result['simulations']}
- Ties: {equity_result['ties']} / {equity_result['simulations']}
- Simulations: {equity_result['simulations']}

Against {num_opponents} opponent(s)
"""
        return response.strip()
    
    def _get_pot_odds(self, pot_size: float, bet_to_call: float) -> str:
        """Calculate and explain pot odds"""
        if bet_to_call == 0:
            return "No bet to call - pot odds are not applicable."
        
        pot_odds = bet_to_call / (pot_size + bet_to_call)
        pot_odds_pct = pot_odds * 100
        equity_needed = pot_odds_pct
        
        response = f"""
💵 Pot Odds Analysis:

Pot Size: ${pot_size}
Bet to Call: ${bet_to_call}
Total Pot if Called: ${pot_size + bet_to_call}

Pot Odds: {pot_odds_pct:.2f}%
(You need to win {equity_needed:.2f}% of the time to break even)

Getting {1/pot_odds:.2f}-to-1 on your money
"""
        return response.strip()
    
    def _get_hand_strength(self, hole_cards: List[Card], 
                          board_cards: List[Card]) -> str:
        """Analyze current hand strength"""
        if len(board_cards) < 3:
            return f"Pre-flop hand: {hole_cards[0]}{hole_cards[1]}"
        
        all_cards = hole_cards + board_cards
        hand_rank, tiebreakers = self.evaluator.evaluate_hand(all_cards)
        hand_name = self.evaluator.hand_strength_name(hand_rank)
        
        response = f"""
🃏 Hand Strength:

Current Hand: {hand_name}
Rank: {hand_rank}/9

Your Cards: {' '.join(str(c) for c in hole_cards)}
Board: {' '.join(str(c) for c in board_cards)}
"""
        return response.strip()
    
    def _get_position_range(self, position: str) -> str:
        """Get GTO opening range for position"""
        range_hands = self.solver.analyze_range(position)
        
        response = f"""
📍 GTO Opening Range - {position}:

Recommended hands: {len(range_hands)} combos

Premium: {', '.join(range_hands[:10])}
Also: {', '.join(range_hands[10:20]) if len(range_hands) > 10 else 'N/A'}
{f"And: {', '.join(range_hands[20:])}" if len(range_hands) > 20 else ''}
"""
        return response.strip()
    
    def _get_outs_analysis(self, hole_cards: List[Card], 
                          board_cards: List[Card]) -> str:
        """Analyze drawing hands and outs"""
        if len(board_cards) < 3:
            return "Cannot calculate outs pre-flop"
        
        response = """
🎯 Outs Analysis:

This is a simplified analysis. Consider:
- Flush draws: 9 outs (~35% by river)
- Open-ended straight draws: 8 outs (~32% by river)
- Gutshot straight draws: 4 outs (~16% by river)
- Pair to trips: 2 outs (~8% by river)

Use the 'Rule of 2 and 4':
- Multiply outs by 2 for next card
- Multiply outs by 4 for turn + river
"""
        return response.strip()
    
    def _get_full_analysis(self, hole_cards: List[Card], board_cards: List[Card],
                          pot_size: float, bet_to_call: float, 
                          num_opponents: int) -> str:
        """Get comprehensive hand analysis"""
        recommendation = self.solver.recommend_action(
            hole_cards, board_cards, pot_size, bet_to_call, 1000, num_opponents
        )
        
        response = f"""
🎲 Complete Hand Analysis:

Your Hand: {' '.join(str(c) for c in hole_cards)}
Board: {' '.join(str(c) for c in board_cards) if board_cards else 'Pre-flop'}

🎯 Recommendation: {recommendation['action']}
💰 Bet Size: ${recommendation['bet_size']}

📊 Key Metrics:
- Equity: {recommendation['equity']}%
- Hand Strength: {recommendation['hand_strength']}
- Pot Odds: {recommendation['pot_odds']}%

💡 {recommendation['reasoning']}
"""
        return response.strip()
    
    def _format_equity_details(self, equity_details: Dict) -> str:
        """Format equity calculation details"""
        return f"""
Simulated {equity_details['simulations']} scenarios:
- Won: {equity_details['wins']}
- Tied: {equity_details['ties']}
"""
    
    def _use_llm(self, query: str, hole_cards: List[Card], board_cards: List[Card],
                pot_size: float, bet_to_call: float, num_opponents: int,
                position: str) -> str:
        """Use OpenAI API for complex queries"""
        try:
            import openai
            openai.api_key = self.api_key
            
            # Get basic analysis first
            recommendation = self.solver.recommend_action(
                hole_cards, board_cards, pot_size, bet_to_call, 1000, num_opponents
            )
            
            context = f"""
You are a poker expert analyzing a hand. Here's the situation:

Hole Cards: {' '.join(str(c) for c in hole_cards)}
Board: {' '.join(str(c) for c in board_cards) if board_cards else 'Pre-flop'}
Position: {position}
Pot Size: ${pot_size}
Bet to Call: ${bet_to_call}
Opponents: {num_opponents}

GTO Analysis:
- Recommended Action: {recommendation['action']}
- Equity: {recommendation['equity']}%
- Hand Strength: {recommendation['hand_strength']}
- Reasoning: {recommendation['reasoning']}

User Question: {query}

Please provide a clear, concise answer to the user's question based on this analysis.
"""
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an expert poker coach helping analyze hands using GTO principles."},
                    {"role": "user", "content": context}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            # Fallback to basic analysis if LLM fails
            return self._get_full_analysis(hole_cards, board_cards, pot_size, 
                                          bet_to_call, num_opponents)
