"""
Voice input processor for poker hands
Converts speech to text and extracts poker hand information
"""
import speech_recognition as sr
import re
from typing import Dict, List, Optional
from poker_solver import Card, parse_cards


class VoiceProcessor:
    """Process voice input for poker hand recording"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        # Card name mappings for voice recognition
        self.card_mappings = {
            'ace': 'A', 'king': 'K', 'queen': 'Q', 'jack': 'J', 'ten': 'T',
            'nine': '9', 'eight': '8', 'seven': '7', 'six': '6', 
            'five': '5', 'four': '4', 'three': '3', 'two': '2', 'deuce': '2',
            'clubs': 'c', 'club': 'c',
            'diamonds': 'd', 'diamond': 'd',
            'hearts': 'h', 'heart': 'h',
            'spades': 's', 'spade': 's'
        }
    
    def transcribe_audio_file(self, audio_file_path: str) -> str:
        """Transcribe audio file to text"""
        with sr.AudioFile(audio_file_path) as source:
            audio_data = self.recognizer.record(source)
            try:
                text = self.recognizer.recognize_google(audio_data)
                return text.lower()
            except sr.UnknownValueError:
                raise ValueError("Could not understand audio")
            except sr.RequestError as e:
                raise ValueError(f"Could not request results: {e}")
    
    def transcribe_audio_data(self, audio_data) -> str:
        """Transcribe audio data to text"""
        try:
            text = self.recognizer.recognize_google(audio_data)
            return text.lower()
        except sr.UnknownValueError:
            raise ValueError("Could not understand audio")
        except sr.RequestError as e:
            raise ValueError(f"Could not request results: {e}")
    
    def parse_poker_hand(self, text: str) -> Dict:
        """
        Parse transcribed text to extract poker hand information
        
        Examples:
        - "My hole cards are ace of spades king of hearts"
        - "Board is ace king queen of diamonds"
        - "Pot is 100, bet to call is 50"
        """
        text = text.lower()
        result = {
            "hole_cards": [],
            "board_cards": [],
            "pot_size": None,
            "bet_to_call": None,
            "position": None,
            "num_opponents": 1
        }
        
        # Extract hole cards
        hole_patterns = [
            r"(?:hole cards?|my cards?|pocket cards?|hand)(?: is| are)?\s*(.+?)(?:board|flop|pot|position|$)",
            r"(?:holding|dealt)\s+(.+?)(?:board|flop|pot|position|$)"
        ]
        
        for pattern in hole_patterns:
            match = re.search(pattern, text)
            if match:
                cards_text = match.group(1)
                result["hole_cards"] = self._extract_cards(cards_text)
                if result["hole_cards"]:
                    break
        
        # Extract board cards
        board_patterns = [
            r"(?:board|flop|turn|river)(?: is| are)?\s*(.+?)(?:pot|position|opponent|stack|$)",
            r"(?:community cards?)(?: is| are)?\s*(.+?)(?:pot|position|opponent|stack|$)"
        ]
        
        for pattern in board_patterns:
            match = re.search(pattern, text)
            if match:
                cards_text = match.group(1)
                result["board_cards"] = self._extract_cards(cards_text)
                if result["board_cards"]:
                    break
        
        # Extract pot size
        pot_match = re.search(r"pot\s+(?:is\s+|size\s+)?(\d+(?:\.\d+)?)", text)
        if pot_match:
            result["pot_size"] = float(pot_match.group(1))
        
        # Extract bet to call
        bet_patterns = [
            r"bet\s+(?:to\s+call\s+)?(?:is\s+)?(\d+(?:\.\d+)?)",
            r"call\s+(\d+(?:\.\d+)?)",
            r"facing\s+(?:a\s+)?(\d+(?:\.\d+)?)"
        ]
        
        for pattern in bet_patterns:
            match = re.search(pattern, text)
            if match:
                result["bet_to_call"] = float(match.group(1))
                break
        
        # Extract position
        positions = ['utg', 'mp', 'co', 'btn', 'button', 'sb', 'bb', 'small blind', 'big blind']
        for pos in positions:
            if pos in text:
                if pos == 'button':
                    result["position"] = 'BTN'
                elif pos == 'small blind':
                    result["position"] = 'SB'
                elif pos == 'big blind':
                    result["position"] = 'BB'
                else:
                    result["position"] = pos.upper()
                break
        
        # Extract number of opponents
        opp_match = re.search(r"(\d+)\s+opponent", text)
        if opp_match:
            result["num_opponents"] = int(opp_match.group(1))
        
        return result
    
    def _extract_cards(self, text: str) -> List[str]:
        """Extract card notation from text"""
        cards = []
        text = text.lower().strip()
        
        # Remove common words
        text = re.sub(r'\b(and|of|the)\b', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Try to find card notation like "As" or "Kh"
        card_notation = re.findall(r'\b([akqjt2-9])([cdhs])\b', text, re.IGNORECASE)
        if card_notation:
            return [''.join(c).upper() for c in card_notation]
        
        # Parse spoken cards like "ace spades king hearts"
        words = text.split()
        i = 0
        while i < len(words):
            # Look for rank
            if words[i] in self.card_mappings:
                rank = self.card_mappings[words[i]]
                
                # Look for suit in next word
                if i + 1 < len(words) and words[i + 1] in self.card_mappings:
                    suit = self.card_mappings[words[i + 1]]
                    cards.append(f"{rank}{suit}")
                    i += 2
                else:
                    i += 1
            else:
                i += 1
        
        return cards
    
    def format_hand_description(self, hand_data: Dict) -> str:
        """Format parsed hand data into readable description"""
        lines = []
        
        if hand_data.get("hole_cards"):
            lines.append(f"Hole Cards: {' '.join(hand_data['hole_cards'])}")
        
        if hand_data.get("board_cards"):
            lines.append(f"Board: {' '.join(hand_data['board_cards'])}")
        
        if hand_data.get("position"):
            lines.append(f"Position: {hand_data['position']}")
        
        if hand_data.get("pot_size") is not None:
            lines.append(f"Pot Size: ${hand_data['pot_size']}")
        
        if hand_data.get("bet_to_call") is not None:
            lines.append(f"Bet to Call: ${hand_data['bet_to_call']}")
        
        if hand_data.get("num_opponents"):
            lines.append(f"Opponents: {hand_data['num_opponents']}")
        
        return "\n".join(lines) if lines else "No hand data extracted"
