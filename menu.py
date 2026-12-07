#================================
#  Álvarez Servín Ángel Rodrigo
#   Santoyo Gomez Danna Lizeth
#================================
#     Matemática Algorítmica
#      FUNDAMENTOS DE IA
#   ESFM IPN    DICIEMBRE 2026
#================================
#        PROYECTO FINAL:
#           INTERFAZ
#================================


import json
import re
import unicodedata
import tkinter as tk
from tkinter import ttk, messagebox

import pandas as pd
from kmeans import AgrupadorSintomas

BASE = __import__("pathlib").Path(__file__).resolve().parents[1]
DB = BASE / "database"
DISCLAIMER = (
    "Esta aplicación tiene fines exclusivamente informativos y académicos."
    "\n\nNo constituye un diagnóstico médico ni sustituye la valoración de un profesional de la salud. "
    "\n\nLos registros son remedios tradicionales no verificados; su eficacia y seguridad no están garantizadas. "
    "\n\nNo utilices estas recetas para tratar urgencias, infecciones, quemaduras, ETS ni enfermedades crónicas. "
    "\n\nAnte síntomas intensos, persistentes o preocupantes, solicita atención médica."
)

def normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto).lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^a-z0-9]+", "_", texto)
    return texto.strip("_")

def nombre_legible(texto):
    return str(texto).replace("_", " ").replace("-", " ").capitalize()

class RemediosApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Remedios")
        self.geometry("1080x520")
        self.minsize(800, 400)
        self.configure(bg="#f3f6f4")
        self._configurar_estilo()

        self.sintomas_df = pd.read_csv(DB / "sintomas.csv")
        self.remedios_df = pd.read_csv(DB / "remedios.csv")
        with open(DB / "preparaciones.json", encoding="utf-8") as f:
            self.preparaciones = json.load(f)
        self.modelo = AgrupadorSintomas(self.sintomas_df, self.remedios_df)
        self.seleccionados = []

        self._construir_inicio()
        self.after(350, lambda: messagebox.showwarning("IMPORTANTE:", DISCLAIMER))

    def _configurar_estilo(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#f3f6f4")
        style.configure("TLabel", background="#f3f6f4", foreground="#23352e", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 23, "bold"), foreground="#234b3d")
        style.configure("Sub.TLabel", font=("Segoe UI", 11), foreground="#5b6c63")
        style.configure("Card.TButton", font=("Segoe UI", 11, "bold"), padding=12)
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=9)
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    def _construir_inicio(self):
        root = ttk.Frame(self, padding=26)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text="REMEDIOS TRADICIONALES", style="Title.TLabel").pack(anchor="w")


        ttk.Label(root, text="A qué categoría pertenecen tus síntomas?", font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(0, 10))
        grid = ttk.Frame(root)
        grid.pack(fill="x")
        categorias = sorted(self.sintomas_df["categoria"].dropna().unique())
        for i, categoria in enumerate(categorias):
            btn = ttk.Button(grid, text=categoria, style="Card.TButton",
                             command=lambda c=categoria: self.abrir_categoria(c))
            btn.grid(row=i // 3, column=i % 3, sticky="ew", padx=5, pady=5)
        for c in range(3):
            grid.columnconfigure(c, weight=1)

        acciones = ttk.Frame(root)
        acciones.pack(fill="x", pady=(18, 0))
        ttk.Button(acciones, text="Buscar Síntoma", style="Accent.TButton",
                   command=self.abrir_busqueda).pack(side="left", padx=(0, 8))
        ttk.Button(acciones, text="Analizar", style="Accent.TButton",
                   command=self.mostrar_seleccion).pack(side="left")
        ttk.Button(acciones, text="Referencias", command=self.abrir_referencias).pack(side="right")

        self.seleccion_label = ttk.Label(root, text="Síntomas seleccionados: ninguno", style="Sub.TLabel")
        self.seleccion_label.pack(anchor="w", pady=(18, 0))

    def _actualizar_seleccion(self):
        texto = ", ".join(nombre_legible(s) for s in self.seleccionados) or "ninguno"
        self.seleccion_label.configure(text=f"Síntomas seleccionados: {texto}")

    def agregar_sintomas(self, items):
        for item in items:
            if item not in self.seleccionados:
                self.seleccionados.append(item)
        self._actualizar_seleccion()

    def abrir_categoria(self, categoria):
        win = tk.Toplevel(self)
        win.title(f"Síntomas · {categoria}")
        win.geometry("570x570")
        frame = ttk.Frame(win, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text=categoria, style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Selecciona uno o varios síntomas (Ctrl o Shift para selección múltiple).",
                  style="Sub.TLabel").pack(anchor="w", pady=(4, 12))
        lista_frame = ttk.Frame(frame)
        lista_frame.pack(fill="both", expand=True)
        scroll = ttk.Scrollbar(lista_frame)
        scroll.pack(side="right", fill="y")
        lista = tk.Listbox(lista_frame, selectmode="extended", yscrollcommand=scroll.set,
                           font=("Segoe UI", 11), activestyle="none", selectbackground="#39765b")
        lista.pack(side="left", fill="both", expand=True)
        scroll.config(command=lista.yview)
        datos = self.sintomas_df[self.sintomas_df["categoria"] == categoria]
        mapa = []
        for _, row in datos.iterrows():
            sintoma = str(row["sintoma"])
            tiene = bool(row["tiene_registro"])
            etiqueta = nombre_legible(sintoma) + ("" if tiene else "  · Una disculpa, no hay remedios para ese síntoma")
            lista.insert("end", etiqueta)
            mapa.append(sintoma)
        def agregar():
            indices = lista.curselection()
            if not indices:
                messagebox.showinfo("Selecciona síntomas", "Elige al menos un síntoma.")
                return
            self.agregar_sintomas([mapa[i] for i in indices])
            win.destroy()
        ttk.Button(frame, text="Añadir síntomas seleccionados", style="Accent.TButton", command=agregar).pack(anchor="e", pady=(12, 0))

    def abrir_busqueda(self):
        win = tk.Toplevel(self)
        win.title("Buscar otro síntoma")
        win.geometry("620x500")
        frame = ttk.Frame(win, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Buscar síntoma", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Escribe una parte del síntoma.",
                  style="Sub.TLabel").pack(anchor="w", pady=(4, 10))
        valor = tk.StringVar()
        entrada = ttk.Entry(frame, textvariable=valor, font=("Segoe UI", 12))
        entrada.pack(fill="x")
        lista = tk.Listbox(frame, selectmode="extended", font=("Segoe UI", 10), selectbackground="#39765b")
        lista.pack(fill="both", expand=True, pady=12)
        estado = ttk.Label(frame, text="Escribe caracteres clave de tu(s) síntoma(s)")
        estado.pack(anchor="w")
        mapa = []
        def buscar(*_):
            nonlocal mapa
            consulta = normalizar(valor.get())
            lista.delete(0, "end")
            mapa = []
            if not consulta:
                estado.configure(text="Escribe para buscar.")
                return
            for _, row in self.sintomas_df.iterrows():
                sintoma = str(row["sintoma"])
                if consulta in normalizar(sintoma):
                    mapa.append(sintoma)
                    lista.insert("end", f"{nombre_legible(sintoma)}  ·  {row['categoria']}")
            estado.configure(text=f"{len(mapa)} coincidencia(s)." if mapa else
                             "Este síntoma no está registrado en la base.")
        valor.trace_add("write", buscar)
        def agregar():
            indices = lista.curselection()
            if not indices:
                messagebox.showinfo("Selecciona un resultado", "Selecciona un síntoma encontrado.")
                return
            self.agregar_sintomas([mapa[i] for i in indices])
            win.destroy()
        ttk.Button(frame, text="Añadir a mi selección", style="Accent.TButton", command=agregar).pack(anchor="e")
        entrada.focus_set()

    def mostrar_seleccion(self):
        if not self.seleccionados:
            messagebox.showinfo("Sin selección", "Primero selecciona uno o más síntomas.")
            return
        self.abrir_resultados()

    def abrir_resultados(self):
        seleccion = list(self.seleccionados)
        similares = self.modelo.sintomas_similares(seleccion)
        relacionados = [s for s, _ in similares]
        remedios = self.modelo.remedios_relacionados(seleccion, relacionados)
        win = tk.Toplevel(self)
        win.title("Resultados:")
        win.geometry("850x720")
        frame = ttk.Frame(win, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Agrupamiento", style="Title.TLabel").pack(anchor="w")

        elegidos = ", ".join(nombre_legible(s) for s in seleccion)
        tk.Label(frame, text=f"Tus síntomas: {elegidos}", bg="#e6f0e9", fg="#244d3c",
                 font=("Segoe UI", 10, "bold"), padx=10, pady=9, wraplength=780, justify="left").pack(fill="x")

        modelo_txt = f"K-means agrupó {len(self.modelo.etiquetas)} síntomas con registros en {self.modelo.k} grupos."
        if self.modelo.silhouette is not None:
            modelo_txt += f" Silhouette (coseno): {self.modelo.silhouette:.3f}."
        ttk.Label(frame, text=modelo_txt, style="Sub.TLabel").pack(anchor="w", pady=9)

        ttk.Label(frame, text="Síntomas similares encontrados:", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        if similares:
            similar_txt = "\n".join(f"• {nombre_legible(s)}  (similitud {score:.2f})" for s, score in similares)
        else:
            similar_txt = "No fue posible encontrar síntomas similares con datos suficientes."
        ttk.Label(frame, text=similar_txt, justify="left", wraplength=790).pack(anchor="w", pady=(4, 12))

        ttk.Label(frame, text="Registros de remedios asociados:", font=("Segoe UI", 12, "bold")).pack(anchor="w")
        ttk.Label(frame, text="Se priorizan asociaciones directas. Las asociaciones por síntomas similares se muestran por separado.",
                  style="Sub.TLabel", wraplength=790).pack(anchor="w", pady=(2, 6))
        tabla_frame = ttk.Frame(frame)
        tabla_frame.pack(fill="both", expand=True)
        columnas = ("id", "directos", "similares", "descripcion")
        tabla = ttk.Treeview(tabla_frame, columns=columnas, show="headings", height=9)
        tabla.heading("id", text="ID")
        tabla.heading("directos", text="Directos")
        tabla.heading("similares", text="Similares")
        tabla.heading("descripcion", text="Remedios Asociados:")
        tabla.column("id", width=75, anchor="center")
        tabla.column("directos", width=75, anchor="center")
        tabla.column("similares", width=85, anchor="center")
        tabla.column("descripcion", width=490)
        sb = ttk.Scrollbar(tabla_frame, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=sb.set)
        tabla.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        por_id = {}
        for r in remedios:
            tabla.insert("", "end", iid=r["remedio_id"],
                         values=(r["remedio_id"], r["directos"], r["relacionados"], r["descripcion"][:115]))
            por_id[r["remedio_id"]] = r





    def abrir_referencias(self):
        archivo = BASE / "REFERENCIAS.txt"
        texto = archivo.read_text(encoding="utf-8") if archivo.exists() else "Añade aquí las referencias bibliográficas utilizadas."
        win = tk.Toplevel(self)
        win.title("Referencias")
        win.geometry("650x450")
        frame = ttk.Frame(win, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Los remedios se capturaron de:", style="Title.TLabel").pack(anchor="w")
        caja = tk.Text(frame, wrap="word", font=("Consolas", 10))
        caja.pack(fill="both", expand=True, pady=10)
        caja.insert("1.0", texto)
        caja.configure(state="disabled")
