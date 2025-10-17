from flask import Blueprint, request, jsonify
from app.service.password_evaluator import PasswordEvaluator
from app.config.settings import Config

password_bp = Blueprint('password', __name__)


@password_bp.route('/password/evaluate', methods=['POST'])
def evaluate_password():
    try:
        if not request.is_json:
            return jsonify({
                'error': 'Content-Type debe ser application/json'
            }), 400
            
        data = request.get_json()
        password = data.get('password', '')
        
        if not password:
            return jsonify({
                'error': 'Se requiere el campo "password"'
            }), 400
            
        if len(password) > Config.MAX_PASSWORD_LENGTH:
            return jsonify({
                'error': f'La contraseña excede la longitud máxima de {Config.MAX_PASSWORD_LENGTH} caracteres'
            }), 400
            
        evaluation = PasswordEvaluator.evaluate_password(password)
        
        response = {
            'password_length': evaluation['password_length'],
            'character_space': evaluation['character_space'],
            'entropy': evaluation['entropy'],
            'strength': evaluation['strength'],
            'is_common': evaluation['is_common'],
            'estimated_crack_time': evaluation['estimated_crack_time'],
            'recommendations': evaluation['recommendations']
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({
            'error': 'Error interno al procesar la solicitud',
            'details': str(e) if Config.SECRET_KEY == 'dev-secret-key-change-in-production' else None
        }), 500


@password_bp.route('/password/info', methods=['GET'])
def password_info():
    return jsonify({
        'description': 'API para evaluar la fortaleza de contraseñas mediante entropía',
        'formula': 'E = L × log₂(N)',
        'variables': {
            'E': 'Entropía en bits',
            'L': 'Longitud de la contraseña',
            'N': 'Tamaño del alfabeto (keyspace)'
        },
        'strength_categories': {
            'weak': '0-30 bits',
            'acceptable': '30-60 bits',
            'strong': '60-80 bits',
            'very_strong': '80+ bits'
        },
        'character_sets': {
            'lowercase': 26,
            'uppercase': 26,
            'digits': 10,
            'special': 32
        }
    }), 200