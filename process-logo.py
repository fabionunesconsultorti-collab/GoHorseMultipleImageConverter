import sys
from PIL import Image
import os

def process_logo(input_path):
    print(f"Processando imagem: {input_path}")
    try:
        img = Image.open(input_path)
        
        # Cria ou assegura que a pasta assets existe
        if not os.path.exists("assets"):
            os.makedirs("assets")
            
        # Converte para RGBA se necessário e salva o .png para Linux (resolução 256x256 é padrão bom)
        img_resized = img.resize((256, 256), Image.Resampling.LANCZOS)
        img_resized.save("assets/logo.png", format="PNG")
        print("Salvo: assets/logo.png")
        
        # Salva o .ico para Windows (com varias resoluções embedadas)
        icon_sizes = [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)]
        img.save("assets/logo.ico", format="ICO", sizes=icon_sizes)
        print("Salvo: assets/logo.ico")
        
        print("\nPronto! Agora você já pode gerar seus instaladores com o ícone oficial.")
        
    except Exception as e:
        print(f"Erro ao processar imagem: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python process-logo.py /caminho/para/imagem_baixada.jpg")
    else:
        process_logo(sys.argv[1])
