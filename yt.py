import customtkinter as ctk

from app import Baixador


if __name__ == "__main__":
    janela = ctk.CTk()
    app = Baixador(janela)
    janela.mainloop()
