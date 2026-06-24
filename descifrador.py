import subprocess
import sys

def ejecutar_comando(comando):
    """Ejecuta un comando de terminal y devuelve su salida limpia."""
    resultado = subprocess.run(comando, capture_output=True, text=True, shell=True, encoding='utf-8')
    if resultado.returncode != 0:
        print(f"Error al ejecutar: {comando}", file=sys.stderr)
        sys.exit(1)
    return resultado.stdout.strip()

def descifrar_codigo():
    # 1. Obtener la lista de hashes en orden cronológico (del más antiguo al más reciente)
    log_format = "%H|%P"
    historial_raw = ejecutar_comando(f'git log --reverse --format="{log_format}"')
    
    if not historial_raw:
        print("El historial de Git está vacío.")
        return

    commits = [linea.split('|') for linea in historial_raw.split('\n')]
    llave = ""
    
    for item in commits:
        hash_completo = item[0]
        padres = item[1].split() if len(item) > 1 else []
        es_merge = len(padres) > 1
        
        # Extraer el contenido de nucleo.txt en este commit específico
        contenido = ejecutar_comando(f'git show {hash_completo}:nucleo.txt')
        if not contenido:
            continue
            
        # 2. Evaluación de Estado (primeros 6 caracteres hexadecimales a decimal)
        primeros_6 = hash_completo[:6]
        valor_decimal = int(primeros_6, 16)
        
        # Contar números y letras en el hash completo
        cant_numeros = sum(1 for c in hash_completo if c.isdigit())
        cant_letras = sum(1 for c in hash_completo if c.isalpha() and 'a' <= c <= 'f')
        
        # 3. Máquina de Estados (El Cifrado)
        if valor_decimal % 2 == 0:
            # Caso PAR: Primer carácter + Cifrado César (shift = cant_numeros)
            char_evaluar = contenido[0]
            nuevo_char = chr(ord(char_evaluar) + cant_numeros)
            llave += nuevo_char
        else:
            # Caso IMPAR: Último carácter + cant_letras
            char_evaluar = contenido[-1]
            nuevo_char = chr(ord(char_evaluar) + cant_letras)
            llave += nuevo_char
            
        # 4. Mutación Final: Si es un commit de Merge, la cadena Llave se invierte de inmediato
        if es_merge:
            llave = llave[::-1]

    # Imprimir únicamente la cadena final Llave
    print(llave)

if __name__ == "__main__":
    descifrar_codigo()