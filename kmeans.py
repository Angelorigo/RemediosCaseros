#================================
#  Álvarez Servín Ángel Rodrigo
#   Santoyo Gomez Danna Lizeth
#================================
#     Matemática Algorítmica
#      FUNDAMENTOS DE IA
#   ESFM IPN    DICIEMBRE 2026
#================================
#        PROYECTO FINAL:
#            K-MEANS
#================================

from collections import defaultdict
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_similarity


class AgrupadorSintomas:
    def __init__(self, sintomas_df: pd.DataFrame, remedios_df: pd.DataFrame):
        self.sintomas_df = sintomas_df.copy()
        self.remedios_df = remedios_df.copy()
        self.sintomas = self.sintomas_df["sintoma"].astype(str).tolist()
        self.remedio_ids = self.remedios_df["remedio_id"].astype(str).tolist()
        self.X = self._crear_matriz()
        self.modelo = None
        self.etiquetas = {}
        self.k = 0
        self.silhouette = None
        self._entrenar()

    def _crear_matriz(self):
        """Una fila por síntoma y una columna por remedio; valores binarios."""
        matriz = np.zeros((len(self.sintomas), len(self.remedio_ids)), dtype=float)
        indice_sintoma = {s: i for i, s in enumerate(self.sintomas)}
        indice_remedio = {r: j for j, r in enumerate(self.remedio_ids)}
        for _, fila in self.remedios_df.iterrows():
            rid = str(fila["remedio_id"])
            for sintoma in str(fila.get("sintomas_asociados", "")).split("|"):
                sintoma = sintoma.strip()
                if sintoma in indice_sintoma and rid in indice_remedio:
                    matriz[indice_sintoma[sintoma], indice_remedio[rid]] = 1.0
        return matriz

    def _entrenar(self):
        # Síntomas sin asociaciones no aportan información al agrupamiento.
        indices_validos = np.where(self.X.sum(axis=1) > 0)[0]
        if len(indices_validos) < 3:
            return
        Xv = self.X[indices_validos]
        max_k = min(10, len(indices_validos) - 1)
        mejor_score, mejor_k = -1, 2
        # Selección exploratoria de K mediante silhouette; no es una verdad clínica.
        for k in range(2, max_k + 1):
            modelo = KMeans(n_clusters=k, random_state=42, n_init=20)
            etiquetas = modelo.fit_predict(Xv)
            if len(set(etiquetas)) < 2 or len(set(etiquetas)) >= len(Xv):
                continue
            score = silhouette_score(Xv, etiquetas, metric="cosine")
            if score > mejor_score:
                mejor_score, mejor_k = score, k
        self.modelo = KMeans(n_clusters=mejor_k, random_state=42, n_init=20)
        etiquetas = self.modelo.fit_predict(Xv)
        self.k = mejor_k
        self.silhouette = mejor_score if mejor_score >= 0 else None
        for idx, etiqueta in zip(indices_validos, etiquetas):
            self.etiquetas[self.sintomas[idx]] = int(etiqueta)

    def sintomas_similares(self, seleccionados, limite=8):
        """Devuelve síntomas del mismo cluster, ordenados por similitud coseno."""
        if not self.modelo or not seleccionados:
            return []
        clusters = {self.etiquetas[s] for s in seleccionados if s in self.etiquetas}
        if not clusters:
            return []
        seleccion_idx = [self.sintomas.index(s) for s in seleccionados if s in self.sintomas]
        if not seleccion_idx:
            return []
        perfil = self.X[seleccion_idx].max(axis=0, keepdims=True)
        sims = cosine_similarity(self.X, perfil).ravel()
        candidatos = []
        for i, sintoma in enumerate(self.sintomas):
            if sintoma in seleccionados or sintoma not in self.etiquetas:
                continue
            if self.etiquetas[sintoma] in clusters:
                candidatos.append((sintoma, float(sims[i])))
        candidatos.sort(key=lambda x: x[1], reverse=True)
        return candidatos[:limite]

    def remedios_relacionados(self, seleccionados, relacionados=None, limite=20):
        """Ordena remedios por coincidencias directas y, después, relacionadas."""
        relacionados = relacionados or []
        resultados = []
        for _, fila in self.remedios_df.iterrows():
            asociados = set(str(fila["sintomas_asociados"]).split("|"))
            directos = len(asociados.intersection(seleccionados))
            cercanos = len(asociados.intersection(relacionados))
            if directos or cercanos:
                resultados.append({
                    "remedio_id": str(fila["remedio_id"]),
                    "descripcion": str(fila["descripcion"]),
                    "directos": directos,
                    "relacionados": cercanos,
                    "sintomas_asociados": sorted(asociados)
                })
        resultados.sort(key=lambda x: (x["directos"], x["relacionados"]), reverse=True)
        return resultados[:limite]
