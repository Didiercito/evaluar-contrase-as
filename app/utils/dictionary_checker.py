import os
import pandas as pd
from app.config.settings import Config


class DictionaryChecker:
    _common_passwords = None
    
    @classmethod
    def prepare_dictionary(cls):

        try:
            if cls._common_passwords is not None:
                return True
                
            if os.path.exists(Config.CLEANED_PASSWORDS):
                print(f"📖 Cargando diccionario desde {Config.CLEANED_PASSWORDS}...")
                cls._load_from_cleaned_file()
                return True
                
            if os.path.exists(Config.PASSWORDS_CSV):
                print(f"🔄 Procesando {Config.PASSWORDS_CSV}...")
                cls._process_csv()
                return True
            else:
                print(f"⚠️  No se encontró {Config.PASSWORDS_CSV}")
                print("   El diccionario no estará disponible")
                cls._common_passwords = set()
                return False
                
        except Exception as e:
            print(f"❌ Error al preparar el diccionario: {e}")
            cls._common_passwords = set()
            return False
    
    @classmethod
    def _process_csv(cls):
        try:
            df = pd.read_csv(Config.PASSWORDS_CSV, header=None, encoding='utf-8', on_bad_lines='skip')
            if df.shape[1] < 2:
                print("⚠️  El CSV no tiene columna 2, usando columna 1")
                passwords = df.iloc[:, 0]
            else:
                passwords = df.iloc[:, 1]
            
            passwords = passwords.astype(str).str.strip()
            passwords = passwords[passwords != 'nan']
            passwords = passwords[passwords.str.len() > 0]
            
            unique_passwords = passwords.drop_duplicates()
            
            print(f"✅ Procesadas {len(unique_passwords):,} contraseñas únicas")
            
            os.makedirs(os.path.dirname(Config.CLEANED_PASSWORDS), exist_ok=True)
            with open(Config.CLEANED_PASSWORDS, 'w', encoding='utf-8') as f:
                for pwd in unique_passwords:
                    f.write(f"{pwd}\n")
            
            print(f"💾 Guardado en {Config.CLEANED_PASSWORDS}")
            
            cls._common_passwords = set(unique_passwords)
            
        except Exception as e:
            print(f"❌ Error procesando CSV: {e}")
            cls._common_passwords = set()
    
    @classmethod
    def _load_from_cleaned_file(cls):
        try:
            with open(Config.CLEANED_PASSWORDS, 'r', encoding='utf-8') as f:
                cls._common_passwords = set(line.strip() for line in f if line.strip())
            print(f"✅ Cargadas {len(cls._common_passwords):,} contraseñas")
        except Exception as e:
            print(f"❌ Error cargando archivo limpio: {e}")
            cls._common_passwords = set()
    
    @classmethod
    def is_common_password(cls, password):
        if cls._common_passwords is None:
            cls.prepare_dictionary()
        
        return password in cls._common_passwords
    
    @classmethod
    def get_dictionary_size(cls):
        if cls._common_passwords is None:
            return 0
        return len(cls._common_passwords)