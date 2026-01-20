from apoyo import Matriz
from voguel_transporte import Vogel_Transporte as vog
from hungaro_asignacion import Hungaro_Asignacion as hung

m = Matriz()
m.crear_restricciones()
m.crear_matriz_costos()

matriz_vogel = [fila[:] for fila in m.matriz]
matriz_hungaro = [fila[:] for fila in m.matriz]

v = vog(matriz_vogel, list(m.origen), list(m.destino))
h = hung(matriz_hungaro)

v.mostrar_resultado()
h.mostrar_resultado()