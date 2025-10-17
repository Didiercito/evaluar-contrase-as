import hashlib
import re
from functools import wraps
from flask import request, jsonify
import time


class SecurityUtils:
    """Utilidades de seguridad para validación y rate limiting"""
    
    # Rate limiting simple en memoria (en producción usar Redis)
    _request_counts = {}
    _request_timestamps = {}
    
    @staticmethod
    def sanitize_password(password):
        """
        Sanitiza la contraseña para evitar inyecciones
        
        Args:
            password (str): Contraseña a sanitizar
            
        Returns:
            str: Contraseña sanitizada
        """
        if not isinstance(password, str):
            raise ValueError("La contraseña debe ser una cadena de texto")
        
        # Eliminar caracteres de control
        password = ''.join(char for char in password if ord(char) >= 32)
        
        # Limitar longitud
        password = password[:128]
        
        return password
    
    @staticmethod
    def validate_password_input(password):
        """
        Valida que la entrada de contraseña sea segura
        
        Args:
            password: Entrada a validar
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not password:
            return False, "Se requiere el campo 'password'"
        
        if not isinstance(password, str):
            return False, "La contraseña debe ser una cadena de texto"
        
        if len(password) == 0:
            return False, "La contraseña no puede estar vacía"
        
        if len(password) > 128:
            return False, "La contraseña excede la longitud máxima de 128 caracteres"
        
        # Verificar que no contenga null bytes
        if '\x00' in password:
            return False, "La contraseña contiene caracteres inválidos"
        
        return True, None
    
    @staticmethod
    def hash_password_for_logging(password):
        """
        Genera un hash de la contraseña para logging seguro
        NUNCA guardamos contraseñas en texto plano
        
        Args:
            password (str): Contraseña a hashear
            
        Returns:
            str: Hash truncado para identificación
        """
        # Usar SHA-256 y tomar solo los primeros 8 caracteres
        hash_obj = hashlib.sha256(password.encode('utf-8'))
        return hash_obj.hexdigest()[:8]
    
    @staticmethod
    def rate_limit(max_requests=60, window=60):
        """
        Decorador para implementar rate limiting simple
        
        Args:
            max_requests (int): Máximo número de requests
            window (int): Ventana de tiempo en segundos
        """
        def decorator(f):
            @wraps(f)
            def wrapped(*args, **kwargs):
                # Obtener IP del cliente
                client_ip = request.remote_addr
                current_time = time.time()
                
                # Limpiar timestamps antiguos
                if client_ip in SecurityUtils._request_timestamps:
                    SecurityUtils._request_timestamps[client_ip] = [
                        ts for ts in SecurityUtils._request_timestamps[client_ip]
                        if current_time - ts < window
                    ]
                else:
                    SecurityUtils._request_timestamps[client_ip] = []
                
                # Verificar límite
                timestamps = SecurityUtils._request_timestamps[client_ip]
                if len(timestamps) >= max_requests:
                    return jsonify({
                        'error': 'Límite de requests excedido',
                        'retry_after': int(window - (current_time - timestamps[0]))
                    }), 429
                
                # Agregar timestamp actual
                timestamps.append(current_time)
                
                return f(*args, **kwargs)
            
            return wrapped
        return decorator
    
    @staticmethod
    def validate_json_request():
        """
        Decorador para validar que el request sea JSON válido
        """
        def decorator(f):
            @wraps(f)
            def wrapped(*args, **kwargs):
                if not request.is_json:
                    return jsonify({
                        'error': 'Content-Type debe ser application/json'
                    }), 400
                
                try:
                    data = request.get_json()
                    if data is None:
                        return jsonify({
                            'error': 'JSON inválido en el cuerpo de la solicitud'
                        }), 400
                except Exception:
                    return jsonify({
                        'error': 'Error al parsear JSON'
                    }), 400
                
                return f(*args, **kwargs)
            
            return wrapped
        return decorator
    
    @staticmethod
    def log_evaluation(password_hash, evaluation_result):
        """
        Registra una evaluación de forma segura (sin guardar la contraseña)
        
        Args:
            password_hash (str): Hash de la contraseña
            evaluation_result (dict): Resultado de la evaluación
        """
        # En producción, esto iría a un sistema de logging apropiado
        print(f"[EVAL] Hash: {password_hash}, "
              f"Strength: {evaluation_result.get('strength')}, "
              f"Entropy: {evaluation_result.get('entropy')}, "
              f"Is_Common: {evaluation_result.get('is_common')}")


# Middleware para headers de seguridad
def add_security_headers(response):
    """Agrega headers de seguridad a todas las respuestas"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    
    # Política de seguridad de contenido
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "img-src 'self' data: https:; "
        "font-src 'self' https://cdn.jsdelivr.net;"
    )
    
    return response