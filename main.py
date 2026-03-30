import os
import threading
import customtkinter as ctk
from tkinter import filedialog
from processador import processar_imagem

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Conversor de Imagens Multiformato")
        self.geometry("600x650")

        self.pasta_origem = ""
        self.pasta_destino = ""

        # Layout
        self.grid_columnconfigure(1, weight=1)

        # Seleção de Origem
        self.btn_origem = ctk.CTkButton(self, text="Pasta Origem", command=self.selecionar_origem)
        self.btn_origem.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        self.lbl_origem = ctk.CTkEntry(self, state="disabled")
        self.lbl_origem.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="ew")

        # Seleção de Destino
        self.btn_destino = ctk.CTkButton(self, text="Pasta Destino", command=self.selecionar_destino)
        self.btn_destino.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

        self.lbl_destino = ctk.CTkEntry(self, state="disabled")
        self.lbl_destino.grid(row=1, column=1, padx=(0, 20), pady=(0, 20), sticky="ew")

        # Rotação
        self.lbl_rotacao = ctk.CTkLabel(self, text="Rotacionar (Graus Horário):")
        self.lbl_rotacao.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="w")
        
        self.opt_rotacao = ctk.CTkOptionMenu(self, values=["0", "90", "180", "270"])
        self.opt_rotacao.grid(row=2, column=1, padx=(0, 20), pady=(0, 20), sticky="w")
        
        # Formato da Imagem
        self.lbl_formato = ctk.CTkLabel(self, text="Formato (Proporção):")
        self.lbl_formato.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="w")
        
        self.opt_formato = ctk.CTkOptionMenu(self, values=["4:5 (Post Retrato)", "1:1 (Quadrado)", "9:16 (Stories)"])
        self.opt_formato.grid(row=3, column=1, padx=(0, 20), pady=(0, 20), sticky="w")
        
        # Altura Máxima
        self.lbl_altura = ctk.CTkLabel(self, text="Altura Máx (px):")
        self.lbl_altura.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="w")

        self.ent_altura = ctk.CTkEntry(self)
        self.ent_altura.grid(row=4, column=1, padx=(0, 20), pady=(0, 20), sticky="w")
        self.ent_altura.insert(0, "1600")
        
        # Iniciar Conversão
        self.btn_iniciar = ctk.CTkButton(
            self, text="Iniciar Conversão em Lote", 
            command=self.iniciar_conversao, 
            fg_color="green", hover_color="darkgreen"
        )
        self.btn_iniciar.grid(row=5, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="ew")

        # Progress bar
        self.progressbar = ctk.CTkProgressBar(self)
        self.progressbar.grid(row=6, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="ew")
        self.progressbar.set(0)

        # Log de Eventos
        self.textbox = ctk.CTkTextbox(self, state="disabled", font=("Courier", 12))
        self.textbox.grid(row=7, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="nsew")
        self.grid_rowconfigure(7, weight=1)

    def log(self, mensagem):
        # Acessar a GUI do tkinter deve ser thread-safe
        def _inserir():
            self.textbox.configure(state="normal")
            self.textbox.insert(ctk.END, mensagem + "\n")
            self.textbox.see(ctk.END)
            self.textbox.configure(state="disabled")
        self.after(0, _inserir)

    def selecionar_origem(self):
        pasta = filedialog.askdirectory(title="Selecione a Pasta de Origem")
        if pasta:
            self.pasta_origem = pasta
            self.lbl_origem.configure(state="normal")
            self.lbl_origem.delete(0, 'end')
            self.lbl_origem.insert(0, self.pasta_origem)
            self.lbl_origem.configure(state="disabled")
            self.log(f"Origem selecionada: {self.pasta_origem}")

    def selecionar_destino(self):
        pasta = filedialog.askdirectory(title="Selecione a Pasta de Destino")
        if pasta:
            self.pasta_destino = pasta
            self.lbl_destino.configure(state="normal")
            self.lbl_destino.delete(0, 'end')
            self.lbl_destino.insert(0, self.pasta_destino)
            self.lbl_destino.configure(state="disabled")
            self.log(f"Destino selecionado: {self.pasta_destino}")

    def processar_em_background(self):
        valid_extensions = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
        arquivos = [f for f in os.listdir(self.pasta_origem) if os.path.splitext(f.lower())[1] in valid_extensions]
        
        if not arquivos:
            self.log("Nenhuma imagem válida encontrada na pasta de origem.")
            self.after(0, lambda: self.btn_iniciar.configure(state="normal"))
            return

        total = len(arquivos)
        self.log(f"Iniciando conversão de {total} imagens...")

        # Resgatar valor de rotação
        try:
            angulo_rotacao = int(self.opt_rotacao.get())
        except ValueError:
            angulo_rotacao = 0
            
        # Resgatar formato
        formato = self.opt_formato.get()
        if "1:1" in formato:
            prop_w, prop_h = 1, 1
        elif "9:16" in formato:
            prop_w, prop_h = 9, 16
        else: # 4:5
            prop_w, prop_h = 4, 5
            
        # Resgatar altura máxima
        try:
            max_px = int(self.ent_altura.get())
        except ValueError:
            max_px = 1600
            
        for i, arquivo in enumerate(arquivos):
            caminho_entrada = os.path.join(self.pasta_origem, arquivo)
            self.log(f"[{i+1}/{total}] Processando {arquivo}...")
            sucesso, msg = processar_imagem(
                caminho_entrada, 
                self.pasta_destino, 
                angulo=angulo_rotacao,
                prop_w=prop_w,
                prop_h=prop_h,
                max_px=max_px
            )
            
            if sucesso:
                self.log(f"     -> OK: {os.path.basename(msg)}")
            else:
                self.log(f"     -> ERRO: {msg}")

            # Atualizar progresso
            progresso = (i + 1) / total
            self.after(0, self.progressbar.set, progresso)

        self.log("Conversão em lote finalizada!")
        self.after(0, lambda: self.btn_iniciar.configure(state="normal"))
        self.after(0, lambda: self.progressbar.set(1))

    def iniciar_conversao(self):
        if not self.pasta_origem or not self.pasta_destino:
            self.log("ERRO: Selecione antes as pastas de Origem e Destino!")
            return
        
        self.btn_iniciar.configure(state="disabled")
        self.progressbar.set(0)
        
        # Iniciar thread
        t = threading.Thread(target=self.processar_em_background)
        t.daemon = True
        t.start()

if __name__ == "__main__":
    app = App()
    app.mainloop()
