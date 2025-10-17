import math
from app.config.settings import Config
from app.utils.entropy_calculator import (
    calculate_entropy, 
    calculate_L, 
    calculate_N,
    EntropyCalculator
)
from app.utils.dictionary_checker import DictionaryChecker


class PasswordEvaluator:
    @staticmethod
    def check_password_strength(password, entropy):
        is_common = DictionaryChecker.is_common_password(password)
        
        if is_common:
            if entropy >= 60:
                return "Aceptable"  
            else:
                return "Débil"  
            
        for category, (min_entropy, max_entropy) in Config.STRENGTH_CATEGORIES.items():
            if min_entropy <= entropy < max_entropy:
                # Mapear categorías a español
                category_map = {
                    'weak': 'Débil',
                    'acceptable': 'Aceptable',
                    'strong': 'Fuerte',
                    'very_strong': 'Muy Fuerte'
                }
                return category_map.get(category, category)
        
        return 'Muy Fuerte'  
    
    @staticmethod
    def calculate_crack_time(entropy):
        combinations = 2 ** entropy
        
        seconds = combinations / 2 / Config.ATTACK_RATE
        
        minutes = seconds / 60
        hours = minutes / 60
        days = hours / 24
        years = days / 365.25
        
        if seconds < 1:
            readable = "Menos de 1 segundo"
        elif seconds < 60:
            readable = f"{seconds:.1f} segundos"
        elif minutes < 60:
            readable = f"{minutes:.1f} minutos"
        elif hours < 24:
            readable = f"{hours:.1f} horas"
        elif days < 365:
            readable = f"{days:.1f} días"
        elif years < 1000:
            readable = f"{years:.1f} años"
        elif years < 1e6:
            readable = f"{years:.2e} años"
        else:
            readable = f"{years:.2e} años"
        
        return {
            'seconds': seconds,
            'minutes': minutes,
            'hours': hours,
            'days': days,
            'years': years,
            'readable': readable
        }
    
    @staticmethod
    def generate_recommendations(password, entropy, is_common):
        recommendations = []
        
        if is_common:
            recommendations.append("⚠️ Esta contraseña aparece en listas de contraseñas filtradas. Cámbiala inmediatamente.")
        
        L = calculate_L(password)
        N = calculate_N(password)
        distribution = EntropyCalculator.get_character_distribution(password)
        
        if L < 8:
            recommendations.append("📏 Usa al menos 8 caracteres")
        elif L < 12:
            recommendations.append("📏 Considera usar 12 o más caracteres para mayor seguridad")
        
        if distribution['lowercase'] == 0:
            recommendations.append("🔡 Agrega letras minúsculas")
        if distribution['uppercase'] == 0:
            recommendations.append("🔠 Agrega letras mayúsculas")
        if distribution['digits'] == 0:
            recommendations.append("🔢 Agrega números")
        if distribution['special'] == 0:
            recommendations.append("🔣 Agrega caracteres especiales (!@#$%^&*)")
        
        if entropy < 30:
            recommendations.append("🔐 Esta contraseña es muy débil. Considera usar un generador de contraseñas")
        elif entropy < 60:
            recommendations.append("💪 Aumenta la complejidad combinando más tipos de caracteres")
        
        if password.lower() in password:
            if any(word in password.lower() for word in ['password', 'admin', 'user', 'login']):
                recommendations.append("🚫 Evita usar palabras comunes como 'password' o 'admin'")
        
        if any(seq in password for seq in ['123', 'abc', 'qwerty']):
            recommendations.append("🚫 Evita secuencias predecibles como '123' o 'abc'")
        
        if not recommendations and entropy >= 80:
            recommendations.append("✅ ¡Excelente! Esta es una contraseña muy fuerte")
        
        return recommendations
    
    @staticmethod
    def evaluate_password(password):
    
        L = calculate_L(password)
        N = calculate_N(password)
        entropy = calculate_entropy(password)
        
        is_common = DictionaryChecker.is_common_password(password)
        
        strength = PasswordEvaluator.check_password_strength(password, entropy)
        
        crack_time = PasswordEvaluator.calculate_crack_time(entropy)
        
        recommendations = PasswordEvaluator.generate_recommendations(
            password, entropy, is_common
        )
        
        distribution = EntropyCalculator.get_character_distribution(password)
        
        return {
            'password_length': L,
            'character_space': N,
            'entropy': entropy,
            'strength': strength,
            'is_common': is_common,
            'estimated_crack_time': crack_time['readable'],
            'crack_time_details': {
                'seconds': crack_time['seconds'],
                'years': crack_time['years']
            },
            'character_distribution': distribution,
            'recommendations': recommendations,
            'dictionary_size': DictionaryChecker.get_dictionary_size()
        }