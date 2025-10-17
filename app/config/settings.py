import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, '../..'))
    DATA_DIR = os.path.join(ROOT_DIR, 'data')
    
    PASSWORDS_CSV = os.path.join(DATA_DIR, '1millionPasswords.csv')
    CLEANED_PASSWORDS = os.path.join(DATA_DIR, 'cleaned_passwords.txt')
    
    MAX_PASSWORD_LENGTH = 128
    MIN_PASSWORD_LENGTH = 1
    
    ATTACK_RATE = 10**11
    
    STRENGTH_CATEGORIES = {
        'weak': (0, 30),
        'acceptable': (30, 60),
        'strong': (60, 80),
        'very_strong': (80, float('inf'))
    }
    
    LOWERCASE_LETTERS = 'abcdefghijklmnopqrstuvwxyz'
    UPPERCASE_LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    DIGITS = '0123456789'
    SPECIAL_CHARS = '!@#$%^&*()_+-=[]{}|;:,.<>?/~`"\'\\'