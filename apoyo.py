class Matriz:
    def __init__(self):
        self.matriz = [[]]
        self.origen = []
        self.destino = []
    
    def crear_restricciones(self):
        origen_local = []
        destino_local = []
        
        print("Ingrese los valores de origen | FILAS (deje vacío para terminar)\n")
        while True:
            dato = input("Valor del origen {}: ".format(len(origen_local)+1))
            if dato == "": break
            origen_local.append(float(dato))

        print("Ingrese los valores de destino | COLUMNAS (deje vacío para terminar)\n")
        while True:
            dato = input("Valor del destino {}: ".format(len(destino_local)+1))
            if dato == "": break
            destino_local.append(float(dato))
        
        # Inicializar matriz con ceros
        self.matriz = [[0.0 for k in range(len(destino_local))] for j in range(len(origen_local))]
        self.origen = origen_local
        self.destino = destino_local
    
    def crear_matriz_costos(self):
        print("\nIngrese los costos de transporte entre orígenes y destinos\n")
        for i in range(len(self.origen)):
            for j in range(len(self.destino)):
                costo = float(input("Costo de transporte del origen {} al destino {}: ".format(i+1, j+1)))
                self.matriz[i][j] = costo
        print("\n----------------------------------------------------")
        if sum(self.origen) - sum(self.destino) < 0:
            print("Vogel: La matriz está desbalanceada (origen < destino)")
            fila_aux = [0.0 for k in range(len(self.matriz[0]))]
            self.matriz.append(fila_aux)
            dif = abs(sum(self.origen) - sum(self.destino))
            self.origen.append(dif)
        elif sum(self.origen) - sum(self.destino) > 0:
            print("Vogel: La matriz está desbalanceada (origen > destino)")
            for fila in self.matriz:
                fila.append(0.0)
            dif = abs(sum(self.origen) - sum(self.destino))
            self.destino.append(dif)
        else:
            print("Vogel: La matriz está balanceada")
        print("----------------------------------------------------")
        filas = len(self.matriz)
        columnas = len(self.matriz[0]) if filas > 0 else 0
        diferencia = filas - columnas
        if diferencia > 0:
            print("Hungaro: La matriz está desbalanceada (filas > columnas)")
        elif diferencia < 0:
            print("Hungaro: La matriz está desbalanceada (filas < columnas)")
        else:
            print("Hungaro: La matriz está balanceada")
        print("----------------------------------------------------\n")
    
    def mostrar_matriz(self):
        print("\nMatriz de costos de transporte:\n")
        print("{:8}".format(""), end=" ")
        for i in range(len(self.destino)):
            print("{:8}".format(i+1), end=" ")
        print()
        for m in range(len(self.matriz)):
            print("{:8}".format(m+1), end=" ")
            for j in range (len(self.matriz[m])):
                print("{:8.2f}".format(self.matriz[m][j]), end=" ")
            print("{:8.2f}\n".format(self.origen[m]))
        print("{:8}".format(""), end=" ")
        for k in range(len(self.destino)):
            print("{:8.2f}".format(self.destino[k]), end=" ")
        print("\n\n")