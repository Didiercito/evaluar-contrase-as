import pandas as pd
import os

def process_password_csv():
    
    csv_path = "data/1millionPasswords.csv"
    output_path = "data/cleaned_passwords.txt"
    
    if not os.path.exists(csv_path):
        print(f"❌ No se encontró {csv_path}")
        print("Por favor, coloca el archivo CSV en la carpeta data/")
        return
    
    print(f"📖 Leyendo {csv_path}...")
    
    try:
        # Leer CSV sin headers
        df = pd.read_csv(csv_path, header=None, encoding='utf-8', on_bad_lines='skip')
        
        print(f"📊 Forma del DataFrame: {df.shape}")
        print(f"📋 Primeras 5 filas:")
        print(df.head())
        
        # Verificar número de columnas
        if df.shape[1] < 2:
            print("⚠️  El CSV solo tiene una columna, usándola...")
            passwords = df.iloc[:, 0]
        else:
            print("✅ Usando columna 2 (índice 1)")
            passwords = df.iloc[:, 1]
        
        # Limpiar datos
        print("\n🧹 Limpiando datos...")
        passwords = passwords.astype(str).str.strip()
        passwords = passwords[passwords != 'nan']
        passwords = passwords[passwords.str.len() > 0]
        
        # Estadísticas antes de limpiar
        print(f"📊 Total de entradas: {len(passwords):,}")
        
        # Eliminar duplicados
        unique_passwords = passwords.drop_duplicates()
        print(f"📊 Contraseñas únicas: {len(unique_passwords):,}")
        print(f"📊 Duplicados eliminados: {len(passwords) - len(unique_passwords):,}")
        
        # Guardar
        print(f"\n💾 Guardando en {output_path}...")
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            for pwd in unique_passwords:
                f.write(f"{pwd}\n")
        
        print(f"✅ ¡Listo! Archivo guardado en {output_path}")
        
        # Mostrar algunas estadísticas
        print("\n📈 Estadísticas de las contraseñas:")
        lengths = unique_passwords.str.len()
        print(f"  - Longitud mínima: {lengths.min()}")
        print(f"  - Longitud máxima: {lengths.max()}")
        print(f"  - Longitud promedio: {lengths.mean():.1f}")
        
        # Top 10 contraseñas más comunes (si hay duplicados en el original)
        if len(passwords) != len(unique_passwords):
            print("\n🔝 Top 10 contraseñas más repetidas:")
            top_passwords = passwords.value_counts().head(10)
            for pwd, count in top_passwords.items():
                print(f"  - {pwd}: {count:,} veces")
        
    except Exception as e:
        print(f"❌ Error procesando CSV: {e}")
        print("\nPosibles causas:")
        print("1. El archivo CSV tiene un formato inesperado")
        print("2. Problemas de codificación")
        print("3. El archivo está corrupto")
        print("\nIntenta abrir el CSV en Excel/LibreOffice para verificar su estructura")


if __name__ == "__main__":
    process_password_csv()