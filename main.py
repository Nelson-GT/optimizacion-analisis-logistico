import copy
import os
from datetime import datetime
from apoyo import Matriz
from voguel_transporte import Vogel_Transporte as vog
from hungaro_asignacion import Hungaro_Asignacion as hung
from gemini import AnalistaLogistico
from dotenv import load_dotenv

class Main:
    def __init__(self):
        self.matriz = Matriz()
        self.vogel = None
        self.hungaro = None
        self.detalles_vogel = ""
        self.detalles_hungaro = ""
        self.inicializar_valores()
    
    def inicializar_valores(self):
        self.matriz.crear_restricciones()
        self.matriz.crear_matriz_costos()
        matriz_vogel = copy.deepcopy(self.matriz.matriz)
        matriz_hungaro = copy.deepcopy(self.matriz.matriz)
        self.vogel = vog(matriz_vogel, list(self.matriz.origen), list(self.matriz.destino))
        self.hungaro = hung(matriz_hungaro)
    
    def procesar_datos(self):
        for ruta in self.vogel.asig_vog:
            origen_real = ruta[0][0] 
            destino_real = ruta[0][1]
            cantidad = ruta[1]
            self.detalles_vogel += f"- Del Origen {origen_real} al Destino {destino_real}: se envían {cantidad} unidades.\n"
        for pareja in self.hungaro.asignacion_optima:
            recurso = pareja[0]
            tarea = pareja[1]
            self.detalles_hungaro += f"- El Recurso {recurso} se asigna exclusivamente a la Tarea {tarea}.\n"
    
    def ejecutar_analisis_ia(self):
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        analista = AnalistaLogistico(api_key)
        conclusion = analista.generar_conclusion(self.detalles_vogel, self.detalles_hungaro, self.vogel.costo_vog, self.hungaro.costo_total)
        self.guardar_reporte_md(conclusion)

    def mostrar_resultados(self):
        self.matriz.mostrar_matriz()
        self.vogel.mostrar_resultado()
        self.hungaro.mostrar_resultado()
    
    def guardar_reporte_md(self, conclusion):
        nombre_carpeta = "Reportes"
        os.makedirs(nombre_carpeta, exist_ok=True)
        fecha = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        nombre_archivo = f"reporte_transporte_{fecha}.md"
        ruta_completa = os.path.join(nombre_carpeta, nombre_archivo)
        try:
            with open(ruta_completa, "w", encoding="utf-8") as f:
                # --- Encabezado Principal ---
                f.write("# Reporte de Optimización de Transporte\n\n")
                
                # --- 1. Matriz de Costos (Formato Tabla) ---
                f.write("## 1. Matriz de Costos de Transporte\n\n")
                
                # Asumimos que self.matriz es la grilla de costos. 
                # Ajusta n_filas/n_cols según tu estructura de datos real.
                # Aquí creo una tabla dinámica combinando costos + oferta/demanda
                
                f.write("| Origen \\ Destino |")
                # Cabeceras de columnas (Destinos)
                num_columnas = len(self.matriz.matriz[0]) # O len(self.demanda)
                for j in range(num_columnas):
                    f.write(f" **{j + 1}** |")
                f.write(" **Oferta** |\n")
                
                # Separador de tabla Markdown
                f.write("| :--- |" + " :---: |" * num_columnas + " :---: |\n")
                
                # Filas de la matriz (Costos + Oferta)
                for i, fila in enumerate(self.matriz.matriz):
                    f.write(f"| **{i + 1}** |") # Etiqueta de Fila
                    for valor in fila:
                        f.write(f" {valor:.2f} |")
                    # Si tu matriz ya incluye la oferta en la última columna, ajusta aquí.
                    oferta_val = self.matriz.origen[i]
                    f.write(f" *{oferta_val}* |\n")
                
                f.write("| **Demanda** |")
                for d in self.matriz.destino:
                    f.write(f" *{d}* |")
                f.write(" - |\n\n")

                # --- 2. Resultado Vogel ---
                # Aseguramos que los cálculos estén hechos
                if not hasattr(self, 'costo_vog'):
                    self.vogel.resolver_vogel()

                f.write("## 2. Resultado: Método de Vogel\n\n")
                f.write(f"**Costo Total:** `{self.vogel.costo_vog}`\n\n")
                
                f.write("### Asignaciones:\n")
                f.write("| Origen | Destino | Cantidad |\n")
                f.write("| :---: | :---: | :---: |\n")
                
                for asig in self.vogel.asig_vog:
                    coords, cant = asig
                    # Sumamos +1 para que sea legible (1-based index)
                    f.write(f"| {coords[0]} | {coords[1]} | {cant} |\n")
                f.write("\n")

                # --- 3. Resultado Húngaro ---
                # Aseguramos que los cálculos estén hechos
                if not hasattr(self, 'costo_total'): # O la variable que verifique si se corrió
                    self.hungaro.aplicar_metodo_hungaro()

                f.write("## 3. Resultado: Método Húngaro\n\n")
                f.write(f"**Costo Total:** `{self.hungaro.costo_total}`\n\n")
                
                f.write("### Asignación Óptima:\n")
                f.write("| Trabajador/Origen | Tarea/Destino |\n")
                f.write("| :---: | :---: |\n")
                
                for asig in self.hungaro.asignacion_optima:
                    # Asumiendo asig es una tupla (fila, columna)
                    f.write(f"| {asig[0]} | {asig[1]} |\n")
                
                f.write("\n")
                # --- 4. Análisis Generado por IA ---
                f.write("## 4. Análisis Estratégico Generado por IA\n\n")
                f.write(conclusion)
            print(f"Reporte generado exitosamente en: {nombre_archivo}")
            
        except Exception as e:
            print(f"Error al generar el reporte: {e}")

    def main(self):
        self.vogel.resolver_vogel()
        self.hungaro.aplicar_metodo_hungaro()
        self.procesar_datos()
        self.ejecutar_analisis_ia()

m = Main()
m.main()