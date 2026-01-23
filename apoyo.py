import sys

class Matriz:
    def __init__(self):
        self.matriz = []
        self.oferta = []   # Antes self.origen (valores numéricos)
        self.demanda = []  # Antes self.destino (valores numéricos)
        # Nuevas propiedades para etiquetas
        self.nombres_origen = [] 
        self.nombres_destino = []
    
    def cargar_desde_json(self, datos_escenario):
        """Carga los datos directamente desde el diccionario del JSON"""
        try:
            self.nombres_origen = datos_escenario['origenes']
            self.nombres_destino = datos_escenario['destinos']
            self.matriz = datos_escenario['matriz_costos']
            self.oferta = datos_escenario['oferta']
            self.demanda = datos_escenario['demanda']
            
            # Validación básica
            if len(self.matriz) != len(self.oferta) or len(self.matriz[0]) != len(self.demanda):
                raise ValueError("Dimensiones de matriz no coinciden con oferta/demanda en el JSON.")
            
            self._balancear_matriz("Vogel (JSON)")
            self._verificar_balance_hungaro()
            
        except KeyError as e:
            print(f"Error en formato JSON: Falta la clave {e}")
            sys.exit(1)

    def cargar_desde_consola(self):
        """Método interactivo original (refactorizado ligeramente)"""
        print("--- Configuración de Orígenes (Oferta) ---")
        self.oferta = []
        self.nombres_origen = []
        cont = 1
        print("Ingrese valores de oferta. Deje vacío para terminar.")
        while True:
            val = input(f"Oferta Origen {cont}: ")
            if val == "": break
            self.oferta.append(float(val))
            self.nombres_origen.append(f"Origen {cont}")
            cont += 1

        print("\n--- Configuración de Destinos (Demanda) ---")
        self.demanda = []
        self.nombres_destino = []
        cont = 1
        print("Ingrese valores de demanda. Deje vacío para terminar.")
        while True:
            val = input(f"Demanda Destino {cont}: ")
            if val == "": break
            self.demanda.append(float(val))
            self.nombres_destino.append(f"Destino {cont}")
            cont += 1
        
        # Inicializar matriz vacía
        self.matriz = [[0.0 for _ in range(len(self.demanda))] for _ in range(len(self.oferta))]
        
        print("\n--- Costos de Transporte ---")
        for i in range(len(self.oferta)):
            for j in range(len(self.demanda)):
                costo = float(input(f"Costo de {self.nombres_origen[i]} a {self.nombres_destino[j]}: "))
                self.matriz[i][j] = costo
        
        self._balancear_matriz("Vogel (Consola)")
        self._verificar_balance_hungaro()

    def _balancear_matriz(self, contexto):
        """Lógica de balanceo extraída para reusar"""
        sum_oferta = sum(self.oferta)
        sum_demanda = sum(self.demanda)
        
        print(f"\n--- Balanceo ({contexto}) ---")
        if sum_oferta > sum_demanda:
            print(f"Desbalance: Oferta ({sum_oferta}) > Demanda ({sum_demanda}). Agregando Destino Ficticio.")
            diff = sum_oferta - sum_demanda
            for fila in self.matriz:
                fila.append(0.0) # Costo 0 al ficticio
            self.demanda.append(diff)
            self.nombres_destino.append("Ficticio")
            
        elif sum_demanda > sum_oferta:
            print(f"Desbalance: Demanda ({sum_demanda}) > Oferta ({sum_oferta}). Agregando Origen Ficticio.")
            diff = sum_demanda - sum_oferta
            fila_ficticia = [0.0] * len(self.demanda)
            self.matriz.append(fila_ficticia)
            self.oferta.append(diff)
            self.nombres_origen.append("Ficticio")
        else:
            print("El sistema está perfectamente balanceado.")

    def _verificar_balance_hungaro(self):
        # Solo informativo, ya que hungaro_asignacion.py maneja su propio ajuste cuadrado
        filas = len(self.matriz)
        cols = len(self.matriz[0]) if filas > 0 else 0
        if filas != cols:
            print(f"Nota para Húngaro: Matriz rectangular ({filas}x{cols}). Se ajustará automáticamente.")

    def mostrar_matriz(self):
        # Muestra la matriz con las nuevas etiquetas
        print("\nMatriz de Costos:")
        # Encabezados
        print(f"{'':15}", end="")
        for nom in self.nombres_destino:
            print(f"{nom:10}", end="")
        print(f"{'OFERTA':10}")
        
        for i, fila in enumerate(self.matriz):
            print(f"{self.nombres_origen[i]:15}", end="")
            for val in fila:
                print(f"{val:10.2f}", end="")
            print(f"{self.oferta[i]:10.2f}")
        
        print(f"{'DEMANDA':15}", end="")
        for d in self.demanda:
            print(f"{d:10.2f}", end="")
        print("\n")