import math
import string
from app.config.settings import Config


class EntropyCalculator:
    
    @staticmethod
    def calculate_L(password):
        if not isinstance(password, str):
            raise TypeError("La contraseña debe ser una cadena de texto")
            
        return len(password)
    
    @staticmethod
    def calculate_N(password):
        if not password:
            return 0
            
        keyspace = 0
        
        has_lowercase = any(c in Config.LOWERCASE_LETTERS for c in password)
        has_uppercase = any(c in Config.UPPERCASE_LETTERS for c in password)
        has_digits = any(c in Config.DIGITS for c in password)
        has_special = any(c in Config.SPECIAL_CHARS for c in password)
        
        if has_lowercase:
            keyspace += 26
        if has_uppercase:
            keyspace += 26
        if has_digits:
            keyspace += 10
        if has_special:
            keyspace += 32
            
        known_chars = set(Config.LOWERCASE_LETTERS + Config.UPPERCASE_LETTERS + 
                         Config.DIGITS + Config.SPECIAL_CHARS)
        unique_unknown_chars = set(c for c in password if c not in known_chars)
        keyspace += len(unique_unknown_chars)
        
        return keyspace
    
    @staticmethod
    def calculate_entropy(password):

        L = EntropyCalculator.calculate_L(password)
        N = EntropyCalculator.calculate_N(password)
        
        if L == 0 or N == 0:
            return 0.0
            
        entropy = L * math.log2(N)
        
        return round(entropy, 2)
    
    @staticmethod
    def get_character_distribution(password):
        distribution = {
            'lowercase': 0,
            'uppercase': 0,
            'digits': 0,
            'special': 0,
            'other': 0
        }
        
        for char in password:
            if char in Config.LOWERCASE_LETTERS:
                distribution['lowercase'] += 1
            elif char in Config.UPPERCASE_LETTERS:
                distribution['uppercase'] += 1
            elif char in Config.DIGITS:
                distribution['digits'] += 1
            elif char in Config.SPECIAL_CHARS:
                distribution['special'] += 1
            else:
                distribution['other'] += 1
                
        return distribution


def calculate_L(password):
    return EntropyCalculator.calculate_L(password)


def calculate_N(password):
    return EntropyCalculator.calculate_N(password)


def calculate_entropy(password):
    return EntropyCalculator.calculate_entropy(password)