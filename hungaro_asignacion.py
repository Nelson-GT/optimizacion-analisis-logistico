from munkres import Munkres

class Hungaro_Asignacion:
    def __init__(self, matriz):
        self.matriz = matriz
        self.asignacion_optima = []
        self.costo_total = 0

    def verificar_tamaño_matriz(self):
        filas = len(self.matriz)
        columnas = len(self.matriz[0]) if filas > 0 else 0
        diferencia = filas - columnas
        if diferencia > 0:
            # Añadir columnas vacías para hacer la matriz cuadrada
            for i in range(diferencia):
                for fila in self.matriz:
                    fila.append(0)
        elif diferencia < 0:
            # Añadir filas vacías para hacer la matriz cuadrada
            for i in range(-diferencia):
                self.matriz.append([0] * columnas)

    def aplicar_metodo_hungaro(self):
        # Asegurarse de que la matriz es cuadrada (N x N)
        self.verificar_tamaño_matriz()
        # Crear instancia del algoritmo de asignación óptima de Munkres
        m = Munkres()
        # Aplicar el algoritmo de asignación óptima en la matriz de costos
        asignacion = m.compute(self.matriz)
        # Obtener las asignaciones óptimas y los costos totales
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