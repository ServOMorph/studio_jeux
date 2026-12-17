import sys
import tkinter as tk

texte = sys.argv[1] if len(sys.argv) > 1 else "Terminé."
duree = int(sys.argv[2]) if len(sys.argv) > 2 else 20
racine = tk.Tk()
racine.overrideredirect(True)
racine.attributes("-topmost", True)
racine.configure(bg="#14213d")
tk.Label(racine, text=texte, bg="#14213d", fg="#fca311", font=("Segoe UI", 20, "bold"),
         padx=40, pady=24, wraplength=900, justify="center").pack()
tk.Label(racine, text="Cliquer pour fermer", bg="#14213d", fg="#e5e5e5", font=("Segoe UI", 10), pady=6).pack()
racine.update_idletasks()
largeur, hauteur = racine.winfo_width(), racine.winfo_height()
racine.geometry(f"+{(racine.winfo_screenwidth() - largeur) // 2}+60")
racine.bind_all("<Button-1>", lambda _: racine.destroy())
racine.after(duree * 1000, racine.destroy)
racine.mainloop()
