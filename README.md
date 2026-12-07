# PROYECTO FINAL
----------------------------
Álvarez Servín Ángel Rodrigo
----------------------------
Santoyo Gomez Danna Lizeth
----------------------------
     FUNDAMENTOS DE IA
----------------------------
*7 de diciembre de 2026*

# Remedios tradicionales.

Dada la base de datos de remedios que atacan síntomas comunes, se busca una relación entre ellos por sus similitudes para determinar distintos remedios que sirvan para un sólo padecimiento, además de que los ingredientes necesarios para elaborar estos remedios suelen ser de fácil acceso al público en general.

Cabe recalcar que estos remedios, aunque obtenidos de fuentes fidedignas, no están avalados debidamente para asegurar su funcionamiento.

# Funcionamiento:
1. El usuario selecciona síntomas por categoría o los busca mediante coincidencia parcial.
2. Una vez seleccionados los síntomas presentados, se da click en "Analizar".
3. K-means agrupa síntomas con patrones similares de asociación a remedios.
3. Se arroja una ventana que imprime los síntomas, los remedios que atacan directamente la selección, y otros que son similares y podrían servir para aliviar los síntomas. 

# Datos
- database/sintomas.csv: catálogo y categorías.
- database/remedios.csv: remedios únicos y asociaciones.
- database/preparaciones.json: ingredientes y preparación separados.
