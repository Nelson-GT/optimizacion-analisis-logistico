class Transporte:
    def __init__(self):
        self.matriz = [[]]
        self.origen = []
        self.destino = []
        self.costo_vog = 0
        self.asig_vog = []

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
            print("La matriz está desbalanceada (origen < destino)")
            fila_aux = [0.0 for k in range(len(self.matriz[0]))]
            self.matriz.append(fila_aux)
            dif = abs(sum(self.origen) - sum(self.destino))
            self.origen.append(dif)
        elif sum(self.origen) - sum(self.destino) > 0:
            print("La matriz está desbalanceada (origen > destino)")
            for fila in self.matriz:
                fila.append(0.0)
            dif = abs(sum(self.origen) - sum(self.destino))
            self.destino.append(dif)
        else:
            print("La matriz está balanceada")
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
    
    def resolver_vogel(self):
        oferta = list(self.origen)
        demanda = list(self.destino)
        filas_activas = [True] * len(oferta)
        cols_activas = [True] * len(demanda)
        
        asignaciones = []
        costo_total = 0
        while sum(oferta) > 0 and sum(demanda) > 0:
            # Calcular penalizaciones
            max_penalizacion = -1
            target_f, target_c = -1, -1
            es_fila = True
            for i in range(len(oferta)):
                if not filas_activas[i]: continue
                
                costos_validos = []
                for j in range(len(demanda)):
                    if cols_activas[j]:
                        costos_validos.append(self.matriz[i][j])
                
                if len(costos_validos) >= 2:
                    costos_validos.sort()
                    pen = costos_validos[1] - costos_validos[0]
                elif len(costos_validos) == 1:
                    pen = costos_validos[0]
                else:
                    continue
                    
                if pen > max_penalizacion:
                    max_penalizacion = pen
                    target_f = i
                    es_fila = True
            
            for j in range(len(demanda)):
                if not cols_activas[j]: continue
                
                costos_validos = []
                for i in range(len(oferta)):
                    if filas_activas[i]:
                        costos_validos.append(self.matriz[i][j])
                        
                if len(costos_validos) >= 2:
                    costos_validos.sort()
                    pen = costos_validos[1] - costos_validos[0]
                elif len(costos_validos) == 1:
                    pen = costos_validos[0]
                else:
                    continue
                    
                if pen > max_penalizacion:
                    max_penalizacion = pen
                    target_c = j
                    es_fila = False
            
            if target_f == -1 and target_c == -1:
                min_c = float('inf')
                for i in range(len(oferta)):
                    for j in range(len(demanda)):
                        if filas_activas[i] and cols_activas[j] and self.matriz[i][j] < min_c:
                            min_c = self.matriz[i][j]
                            target_f, target_c = i, j
                es_fila = True

            fila_elegida, col_elegida = -1, -1
            
            if target_f != -1 and es_fila:
                min_c = float('inf')
                fila_elegida = target_f
                for j in range(len(demanda)):
                    if cols_activas[j] and self.matriz[target_f][j] < min_c:
                        min_c = self.matriz[target_f][j]
                        col_elegida = j
            else:
                min_c = float('inf')
                col_elegida = target_c
                for i in range(len(oferta)):
                    if filas_activas[i] and self.matriz[i][target_c] < min_c:
                        min_c = self.matriz[i][target_c]
                        fila_elegida = i
                        
            cantidad = min(oferta[fila_elegida], demanda[col_elegida])
            asignaciones.append(((fila_elegida, col_elegida), cantidad))
            costo_total += cantidad * self.matriz[fila_elegida][col_elegida]
            
            oferta[fila_elegida] -= cantidad
            demanda[col_elegida] -= cantidad
            
            if oferta[fila_elegida] == 0:
                filas_activas[fila_elegida] = False
            if demanda[col_elegida] == 0:
                cols_activas[col_elegida] = False
        
        self.costo_vog = costo_total
        self.asig_vog = asignaciones
    
    def mostrar_resultado(self):
        self.resolver_vogel()
        print(f"\n--- Resultado: Vogel ---")
        print(f"Costo Total: {self.costo_vog}")
        for asig in self.asig_vog:
            coords, cant = asig
            print(f"  {coords[0]+1} -> {coords[1]+1} : {cant}")
    
    def main(self):
        self.crear_restricciones()
        self.crear_matriz_costos()
        self.mostrar_matriz()
        self.mostrar_resultado()

m = Transporte()
m.main()