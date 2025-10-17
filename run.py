from app.main import create_app
from app.utils.dictionary_checker import DictionaryChecker

if __name__ == "__main__":
    print("🚀 Iniciando Password Strength Evaluator API...")
    print("📚 Preparando diccionario de contraseñas comunes...")
    DictionaryChecker.prepare_dictionary()
    
    app = create_app()
    print("\n✅ Aplicación lista!")
    print("📍 URL: http://localhost:5000")
    print("📚 Documentación: http://localhost:5000/swagger")
    print("🔍 Test endpoint: http://localhost:5000/api/v1/password/evaluate")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )