from munkres import Munkres

class Hungaro_Asignacion:
    def __init__(self, matriz):
        self.matriz = matriz
        self.asignacion_optima = []
        self.costo_total = 0

    def aplicar_metodo_hungaro(self):
        # Crear instancia del algoritmo de asignación óptima de Munkres
        m = Munkres()
        # Aplicar el algoritmo de asignación óptima en la matriz de costos
        asignacion = m.compute(self.matriz)
        # Obtener las asignaciones óptimas yQ los costos totales
        asignacion_optima = []
        costo_total = 0
        for row, col in asignacion:
            costo = self.matriz[row][col]
            asignacion_optima.append((row+1, col+1))
            costo_total += costo
        self.asignacion_optima = asignacion_optima
        self.costo_total = costo_total
    
    def mostrar_resultado(self):
        self.aplicar_metodo_hungaro()
        print(f"\n--- Resultado: Húngaro ---")
        print("Asignación óptima:", self.asignacion_optima)
        print("Costo total:", self.costo_total)