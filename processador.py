import os
from PIL import Image, ImageOps

def redimensionar_para_proporcao(img, prop_w=4, prop_h=5):
    """Corta a imagem centralizadamente para atingir a proporção desejada."""
    w, h = img.size
    nova_w = w
    nova_h = int(w * prop_h / prop_w)
    
    if nova_h > h:
        # Altura calculada é maior que a real, então a largura precisa ser cortada
        nova_h = h
        nova_w = int(h * prop_w / prop_h)
        
    return ImageOps.fit(img, (nova_w, nova_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

def processar_imagem(caminho_entrada, pasta_saida, max_kb=190, angulo=0, prop_w=4, prop_h=5, max_px=1600):
    nome_arquivo = os.path.basename(caminho_entrada)
    nome_base, _ = os.path.splitext(nome_arquivo)
    caminho_saida = os.path.join(pasta_saida, f"{nome_base}_site.jpg")
    
    try:
        with Image.open(caminho_entrada) as img:
            # Converter para RGB (remover transparência e canais exóticos)
            if img.mode in ("RGBA", "P", "LA", "TRANSPARENCY"):
                img = img.convert("RGB")
            elif img.mode != "RGB":
                img = img.convert("RGB")
                
            # Aplicar rotação se necessário
            if angulo != 0:
                img = img.rotate(-angulo, expand=True) # Negativo para sentido horário na ótica do usuário
                
            # Aplicar crop com proporções dinâmicas
            img_processada = redimensionar_para_proporcao(img, prop_w, prop_h)
            
            # Limitar a altura a no máximo definido pelo usuário (mantendo a proporção)
            if max_px > 0 and img_processada.height > max_px:
                novo_h = max_px
                novo_w = int(max_px * prop_w / prop_h)
                img_processada = img_processada.resize((novo_w, novo_h), Image.Resampling.LANCZOS)
                
            # Compressão heurística para manter menor que max_kb
            qualidade = 95
            img_temporaria = img_processada.copy()
            
            while True:
                img_temporaria.save(caminho_saida, format="JPEG", quality=qualidade, optimize=True)
                tamanho_kb = os.path.getsize(caminho_saida) / 1024
                
                if tamanho_kb <= max_kb:
                    break
                
                qualidade -= 5
                if qualidade < 10:
                    # Se qualidade minima atingida, reduzir escala (resolução)
                    w, h = img_temporaria.size
                    nova_w, nova_h = int(w * 0.9), int(h * 0.9)
                    if nova_w < 10 or nova_h < 10:
                        break # Prevenir redução infinita
                    img_temporaria = img_temporaria.resize((nova_w, nova_h), Image.Resampling.LANCZOS)
                    qualidade = 80 # Reseta a qualidade após reduzir escala
                    
        return True, caminho_saida
    except Exception as e:
        return False, str(e)
