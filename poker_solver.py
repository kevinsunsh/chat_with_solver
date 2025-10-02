"""
GTO Poker Solver Engine
Implements basic Game Theory Optimal strategy calculations for Texas Hold'em
"""
import numpy as np
from typing import List, Dict, Tuple, Optional
from itertools import combinations
from collections import Counter


class Card:
    """Represents a playing card"""
    RANKS = '23456789TJQKA'
    SUITS = 'cdhs'  # clubs, diamonds, hearts, spades
    
    def __init__(self, rank: str, suit: str):
        self.rank = rank.upper()
        self.suit = suit.lower()
        if self.rank not in self.RANKS or self.suit not in self.SUITS:
            raise ValueError(f"Invalid card: {rank}{suit}")
    
    def __str__(self):
        return f"{self.rank}{self.suit}"
    
    def __repr__(self):
        return self.__str__()
    
    def __eq__(self, other):
        return self.rank == other.rank and self.suit == other.suit
    
    def __hash__(self):
        return hash((self.rank, self.suit))
    
    @property
    def rank_value(self):
        return self.RANKS.index(self.rank)


class HandEvaluator:
    """Evaluates poker hand strength"""
    
    # Hand rankings (higher is better)
    HIGH_CARD = 0
    PAIR = 1
    TWO_PAIR = 2
    THREE_OF_KIND = 3
    STRAIGHT = 4
    FLUSH = 5
    FULL_HOUSE = 6
    FOUR_OF_KIND = 7
    STRAIGHT_FLUSH = 8
    ROYAL_FLUSH = 9
    
    @staticmethod
    def evaluate_hand(cards: List[Card]) -> Tuple[int, List[int]]:
        """
        Evaluate a 5-7 card poker hand
        Returns (hand_rank, tiebreaker_values)
        """
        if len(cards) < 5:
            raise ValueError("Need at least 5 cards to evaluate")
        
        # Find best 5-card combination
        best_rank = -1
        best_tiebreakers = []
        
        for combo in combinations(cards, 5):
            rank, tiebreakers = HandEvaluator._evaluate_5_cards(list(combo))
            if rank > best_rank or (rank == best_rank and tiebreakers > best_tiebreakers):
                best_rank = rank
                best_tiebreakers = tiebreakers
        
        return best_rank, best_tiebreakers
    
    @staticmethod
    def _evaluate_5_cards(cards: List[Card]) -> Tuple[int, List[int]]:
        """Evaluate exactly 5 cards"""
        ranks = [c.rank_value for c in cards]
        suits = [c.suit for c in cards]
        rank_counts = Counter(ranks)
        
        is_flush = len(set(suits)) == 1
        is_straight = HandEvaluator._is_straight(ranks)
        
        # Count rank frequencies
        counts = sorted(rank_counts.values(), reverse=True)
        unique_ranks = sorted([r for r, c in rank_counts.items()], 
                            key=lambda r: (rank_counts[r], r), reverse=True)
        
        # Royal Flush
        if is_flush and is_straight and max(ranks) == 12:  # Ace high
            return HandEvaluator.ROYAL_FLUSH, [12]
        
        # Straight Flush
        if is_flush and is_straight:
            return HandEvaluator.STRAIGHT_FLUSH, [max(ranks)]
        
        # Four of a Kind
        if counts == [4, 1]:
            return HandEvaluator.FOUR_OF_KIND, unique_ranks
        
        # Full House
        if counts == [3, 2]:
            return HandEvaluator.FULL_HOUSE, unique_ranks
        
        # Flush
        if is_flush:
            return HandEvaluator.FLUSH, sorted(ranks, reverse=True)
        
        # Straight
        if is_straight:
            return HandEvaluator.STRAIGHT, [max(ranks)]
        
        # Three of a Kind
        if counts == [3, 1, 1]:
            return HandEvaluator.THREE_OF_KIND, unique_ranks
        
        # Two Pair
        if counts == [2, 2, 1]:
            return HandEvaluator.TWO_PAIR, unique_ranks
        
        # One Pair
        if counts == [2, 1, 1, 1]:
            return HandEvaluator.PAIR, unique_ranks
        
        # High Card
        return HandEvaluator.HIGH_CARD, sorted(ranks, reverse=True)
    
    @staticmethod
    def _is_straight(ranks: List[int]) -> bool:
        """Check if ranks form a straight"""
        sorted_ranks = sorted(set(ranks))
        if len(sorted_ranks) != 5:
            return False
        
        # Regular straight
        if sorted_ranks[-1] - sorted_ranks[0] == 4:
            return True
        
        # Ace-low straight (A-2-3-4-5)
        if sorted_ranks == [0, 1, 2, 3, 12]:
            return True
        
        return False
    
    @staticmethod
    def hand_strength_name(rank: int) -> str:
        """Get human-readable hand strength name"""
        names = {
            0: "High Card",
            1: "Pair",
            2: "Two Pair",
            3: "Three of a Kind",
            4: "Straight",
            5: "Flush",
            6: "Full House",
            7: "Four of a Kind",
            8: "Straight Flush",
            9: "Royal Flush"
        }
        return names.get(rank, "Unknown")


class GTOSolver:
    """Game Theory Optimal strategy solver"""
    
    def __init__(self):
        self.evaluator = HandEvaluator()
    
    def calculate_equity(self, hole_cards: List[Card], 
                        board_cards: List[Card],
                        num_opponents: int = 1,
                        num_simulations: int = 1000) -> Dict:
        """
        Calculate hand equity using Monte Carlo simulation
        """
        wins = 0
        ties = 0
        
        # Create deck without known cards
        all_cards = [Card(r, s) for r in Card.RANKS for s in Card.SUITS]
        known_cards = set(hole_cards + board_cards)
        deck = [c for c in all_cards if c not in known_cards]
        
        cards_needed = 5 - len(board_cards)
        
        for _ in range(num_simulations):
            # Simulate board completion
            np.random.shuffle(deck)
            simulated_board = board_cards + deck[:cards_needed]
            
            # Evaluate hero hand
            hero_rank, hero_tie = self.evaluator.evaluate_hand(hole_cards + simulated_board)
            
            # Simulate opponent hands
            opponent_wins = 0
            opponent_ties = 0
            remaining_deck = deck[cards_needed:]
            
            for _ in range(num_opponents):
                if len(remaining_deck) < 2:
                    break
                opp_hole = remaining_deck[:2]
                remaining_deck = remaining_deck[2:]
                
                opp_rank, opp_tie = self.evaluator.evaluate_hand(opp_hole + simulated_board)
                
                if opp_rank > hero_rank or (opp_rank == hero_rank and opp_tie > hero_tie):
                    opponent_wins += 1
                elif opp_rank == hero_rank and opp_tie == hero_tie:
                    opponent_ties += 1
            
            if opponent_wins == 0:
                if opponent_ties > 0:
                    ties += 1
                else:
                    wins += 1
        
        equity = (wins + ties * 0.5) / num_simulations
        return {
            "equity": equity,
            "wins": wins,
            "ties": ties,
            "simulations": num_simulations
        }
    
    def recommend_action(self, hole_cards: List[Card],
                        board_cards: List[Card],
                        pot_size: float,
                        bet_to_call: float,
                        stack_size: float,
                        num_opponents: int = 1) -> Dict:
        """
        Recommend GTO-based action
        """
        # Calculate equity
        equity_result = self.calculate_equity(hole_cards, board_cards, 
                                             num_opponents, num_simulations=2000)
        equity = equity_result["equity"]
        
        # Calculate pot odds
        pot_odds = bet_to_call / (pot_size + bet_to_call) if bet_to_call > 0 else 0
        
        # Evaluate current hand
        if len(board_cards) >= 3:
            current_hand = hole_cards + board_cards
            hand_rank, _ = self.evaluator.evaluate_hand(current_hand)
            hand_strength = self.evaluator.hand_strength_name(hand_rank)
        else:
            hand_strength = "Pre-flop"
            hand_rank = 0
        
        # GTO decision logic
        recommendation = {}
        
        if equity > 0.7:
            action = "Raise/Bet"
            bet_size = pot_size * 0.75  # 75% pot bet
            reasoning = "Strong hand with high equity - build the pot"
        elif equity > pot_odds + 0.1:  # 10% cushion
            if bet_to_call == 0:
                action = "Bet"
                bet_size = pot_size * 0.5
                reasoning = "Favorable equity - value bet"
            else:
                action = "Call"
                bet_size = bet_to_call
                reasoning = "Equity exceeds pot odds - profitable call"
        elif equity > pot_odds - 0.05 and bet_to_call < stack_size * 0.2:
            action = "Call"
            bet_size = bet_to_call
            reasoning = "Marginal equity but good pot odds - speculative call"
        else:
            action = "Fold"
            bet_size = 0
            reasoning = "Equity too low - not profitable"
        
        # Adjust for hand strength
        if hand_rank >= HandEvaluator.STRAIGHT and action == "Call":
            action = "Raise"
            bet_size = pot_size * 0.75
            reasoning = "Strong made hand - raise for value"
        
        return {
            "action": action,
            "bet_size": round(bet_size, 2),
            "reasoning": reasoning,
            "equity": round(equity * 100, 2),
            "pot_odds": round(pot_odds * 100, 2),
            "hand_strength": hand_strength,
            "equity_details": equity_result
        }
    
    def analyze_range(self, position: str, action: str = "open") -> List[str]:
        """
        Return GTO opening ranges by position
        """
        ranges = {
            "UTG": ["AA", "KK", "QQ", "JJ", "TT", "99", "AKs", "AQs", "AJs", "AKo", "KQs"],
            "MP": ["AA", "KK", "QQ", "JJ", "TT", "99", "88", "AKs", "AQs", "AJs", "ATs", 
                   "AKo", "AQo", "KQs", "KJs"],
            "CO": ["AA", "KK", "QQ", "JJ", "TT", "99", "88", "77", "66", "AKs", "AQs", 
                   "AJs", "ATs", "A9s", "AKo", "AQo", "AJo", "KQs", "KJs", "KTs", "QJs"],
            "BTN": ["AA", "KK", "QQ", "JJ", "TT", "99", "88", "77", "66", "55", "44",
                    "AKs", "AQs", "AJs", "ATs", "A9s", "A8s", "A7s", "A6s", "A5s",
                    "AKo", "AQo", "AJo", "ATo", "KQs", "KJs", "KTs", "K9s", 
                    "QJs", "QTs", "JTs", "T9s"],
            "SB": ["AA", "KK", "QQ", "JJ", "TT", "99", "88", "77", "66", "55",
                   "AKs", "AQs", "AJs", "ATs", "A9s", "A8s", "A7s", "A6s", "A5s", "A4s",
                   "AKo", "AQo", "AJo", "ATo", "KQs", "KJs", "KTs", "QJs", "QTs", "JTs"],
            "BB": ["AA", "KK", "QQ", "JJ", "TT", "99", "88", "77", "66", "55", "44", "33", "22",
                   "AKs", "AQs", "AJs", "ATs", "A9s", "A8s", "A7s", "A6s", "A5s", "A4s", "A3s", "A2s",
                   "AKo", "AQo", "AJo", "ATo", "A9o", "KQs", "KJs", "KTs", "K9s",
                   "QJs", "QTs", "Q9s", "JTs", "J9s", "T9s", "T8s", "98s"]
        }
        
        return ranges.get(position.upper(), ranges["MP"])


def parse_cards(card_str: str) -> List[Card]:
    """Parse card string like 'AsKh' or 'As Kh' into Card objects"""
    card_str = card_str.replace(" ", "").replace(",", "")
    cards = []
    
    i = 0
    while i < len(card_str):
        if i + 1 < len(card_str):
            rank = card_str[i]
            suit = card_str[i + 1]
            try:
                cards.append(Card(rank, suit))
                i += 2
            except ValueError as e:
                raise ValueError(f"Invalid card format: {e}")
        else:
            raise ValueError(f"Invalid card string: {card_str}")
    
    return cards
