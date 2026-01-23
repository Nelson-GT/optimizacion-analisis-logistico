import copy
import os
import json
from datetime import datetime
from dotenv import load_dotenv
from apoyo import Matriz
from voguel_transporte import Vogel_Transporte as vog
from hungaro_asignacion import Hungaro_Asignacion as hung
from gemini import AnalistaLogistico

class Main:
    def __init__(self):
        self.datos_json = None
        self.timestamp_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.historial_resultados = []

    def cargar_configuracion_json(self, ruta_archivo="data_demo.json"):
        if not os.path.exists(ruta_archivo):
            print(f"Error: No se encuentra el archivo {ruta_archivo}")
            return False
        with open(ruta_archivo, 'r', encoding='utf-8') as f:
            self.datos_json = json.load(f)
        return True

    def ejecutar_flujo(self):
        print("=== SISTEMA DE OPTIMIZACIÓN LOGÍSTICA ===")
        print(f"Fecha de Ejecución: {self.timestamp_actual}")
        print("Seleccione el modo de entrada de datos:")
        print("1. Consola (Manual)")
        print("2. Archivo JSON (Automático)")
        
        opcion = input("Opción: ")

        if opcion == "2":
            if self.cargar_configuracion_json():
                self.historial_resultados = []
                print(f"\nProyecto detectado: {self.datos_json.get('proyecto', 'Sin Nombre')}")
                escenarios = self.datos_json.get("escenarios", [])
                
                for i, escenario in enumerate(escenarios):
                    nombre_escenario = escenario.get("periodo", f"Escenario {i+1}")
                    print(f"\n>>> Procesando: {nombre_escenario} ....")
                    
                    # Instanciar nueva matriz para cada escenario
                    matriz_obj = Matriz()
                    matriz_obj.cargar_desde_json(escenario["datos"])
                    
                    # Ejecutar análisis
                    self.procesar_escenario(matriz_obj, nombre_escenario, self.datos_json.get('proyecto'))
                
                if len(self.historial_resultados) > 1:
                    print("\n" + "="*50)
                    print(" Se han generado los reportes individuales.")
                    print(" ¿Desea generar un REPORTE COMPARATIVO de tendencias entre meses?")
                    resp = input(" (S/N): ").strip().lower()
                    
                    if resp == 's':
                        self.generar_reporte_comparativo(self.datos_json.get('proyecto'))
                    else:
                        print("Fin del proceso.")
        else:
            # Modo Consola
            matriz_obj = Matriz()
            matriz_obj.cargar_desde_consola()
            self.procesar_escenario(matriz_obj, "Caso Manual", "Proyecto Consola")

    def procesar_escenario(self, matriz_obj, nombre_escenario, nombre_proyecto):
        """Ejecuta los algoritmos y genera el reporte para un set de datos"""
        
        matriz_obj.mostrar_matriz()

        # Copias profundas para no afectar la matriz original entre algoritmos
        matriz_vogel = copy.deepcopy(matriz_obj.matriz)
        matriz_hungaro = copy.deepcopy(matriz_obj.matriz)

        # 1. Ejecutar Vogel
        # Nota: voguel_transporte espera oferta/demanda como listas
        vogel_algo = vog(matriz_vogel, list(matriz_obj.oferta), list(matriz_obj.demanda))
        vogel_algo.resolver_vogel()

        # 2. Ejecutar Húngaro
        hungaro_algo = hung(matriz_hungaro)
        hungaro_algo.aplicar_metodo_hungaro()

        # 3. Preparar textos para el reporte
        detalles_vogel = ""
        for ruta in vogel_algo.asig_vog:
            # ruta es ((fila_idx_1based, col_idx_1based), cantidad)
            f_idx = ruta[0][0] - 1
            c_idx = ruta[0][1] - 1
            cantidad = ruta[1]
            
            # Usar nombres reales si existen
            nombre_origen = matriz_obj.nombres_origen[f_idx]
            nombre_destino = matriz_obj.nombres_destino[c_idx]
            
            detalles_vogel += f"- De **{nombre_origen}** a **{nombre_destino}**: {cantidad} unidades.\n"

        detalles_hungaro = ""
        for pareja in hungaro_algo.asignacion_optima:
            f_idx = pareja[0] - 1
            c_idx = pareja[1] - 1
            
            # Control de indices fuera de rango (por si Hungaro agregó filas dummy internamente no mapeadas en matriz original)
            nombre_recurso = matriz_obj.nombres_origen[f_idx] if f_idx < len(matriz_obj.nombres_origen) else f"Ficticio_{f_idx}"
            nombre_tarea = matriz_obj.nombres_destino[c_idx] if c_idx < len(matriz_obj.nombres_destino) else f"Ficticio_{c_idx}"
            
            detalles_hungaro += f"- **{nombre_recurso}** asignado a **{nombre_tarea}**.\n"
        
        self.historial_resultados.append({
            "periodo": nombre_escenario,
            "costo_vogel": vogel_algo.costo_vog,
            "costo_hungaro": hungaro_algo.costo_total,
            "detalles_vogel": detalles_vogel
        })

        # 4. Análisis IA
        analisis_ia = self.consultar_ia(detalles_vogel, detalles_hungaro, vogel_algo.costo_vog, hungaro_algo.costo_total, nombre_escenario)

        # 5. Guardar Reporte
        self.guardar_reporte_md(
            matriz_obj, 
            vogel_algo, 
            hungaro_algo, 
            analisis_ia, 
            nombre_proyecto, 
            nombre_escenario
        )

    def consultar_ia(self, det_vog, det_hung, cost_vog, cost_hung, escenario):
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return "AVISO: No se detectó API KEY. Análisis IA omitido."
        
        analista = AnalistaLogistico(api_key)
        # Modificamos ligeramente el método generar_conclusion en gemini.py o pasamos contexto extra aquí
        # Por simplicidad, usamos el metodo existente pero inyectando el nombre del escenario en el texto
        return analista.generar_conclusion(
            f"Escenario: {escenario}\n{det_vog}", 
            det_hung, 
            cost_vog, 
            cost_hung
        )

    def guardar_reporte_md(self, matriz, vogel, hungaro, conclusion_ia, proyecto, escenario):
        nombre_carpeta = "Reportes"
        os.makedirs(nombre_carpeta, exist_ok=True)
        
        # Limpiar nombre de archivo
        safe_escenario = "".join([c for c in escenario if c.isalnum() or c in (' ', '-', '_')]).strip().replace(' ', '_')
        fecha_safe = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"{proyecto}_{safe_escenario}_{fecha_safe}.md"
        ruta_completa = os.path.join(nombre_carpeta, nombre_archivo)

        with open(ruta_completa, "w", encoding="utf-8") as f:
            f.write(f"# Reporte de Optimización: {proyecto}\n")
            f.write(f"**Escenario/Periodo:** {escenario}\n")
            f.write(f"**Fecha de Análisis:** {self.timestamp_actual}\n\n")
            
            f.write("## 1. Configuración de la Red (Matriz de Costos)\n\n")
            
            # Tabla dinámica con nombres reales
            headers = "| Origen \\ Destino | " + " | ".join([f"**{d}**" for d in matriz.nombres_destino]) + " | **Oferta** |"
            f.write(headers + "\n")
            separadores = "| :--- |" + " :---: |" * len(matriz.nombres_destino) + " :---: |"
            f.write(separadores + "\n")
            
            for i, fila in enumerate(matriz.matriz):
                row_str = f"| **{matriz.nombres_origen[i]}** |"
                for val in fila:
                    row_str += f" {val:.2f} |"
                row_str += f" *{matriz.oferta[i]}* |"
                f.write(row_str + "\n")
            
            demanda_row = "| **Demanda** |" + "".join([f" *{d}* |" for d in matriz.demanda]) + " - |"
            f.write(demanda_row + "\n\n")

            f.write("## 2. Resultados: Distribución (Vogel)\n")
            f.write(f"**Costo Operativo Total:** `{vogel.costo_vog}`\n\n")
            f.write("| Desde (Origen) | Hacia (Destino) | Cantidad Enviada |\n")
            f.write("| :--- | :--- | :---: |\n")
            
            for asig in vogel.asig_vog:
                # Mapeo de índices a nombres
                f_idx = asig[0][0] - 1
                c_idx = asig[0][1] - 1
                nom_o = matriz.nombres_origen[f_idx]
                nom_d = matriz.nombres_destino[c_idx]
                f.write(f"| {nom_o} | {nom_d} | {asig[1]} |\n")
            f.write("\n")

            f.write("## 3. Resultados: Asignación (Húngaro)\n")
            f.write(f"**Costo/Eficiencia Total:** `{hungaro.costo_total}`\n\n")
            f.write("| Recurso | Tarea Asignada |\n")
            f.write("| :--- | :--- |\n")
            
            for asig in hungaro.asignacion_optima:
                f_idx = asig[0] - 1
                c_idx = asig[1] - 1
                # Validación de rango segura
                nom_o = matriz.nombres_origen[f_idx] if f_idx < len(matriz.nombres_origen) else "Auxiliar"
                nom_d = matriz.nombres_destino[c_idx] if c_idx < len(matriz.nombres_destino) else "Auxiliar"
                f.write(f"| {nom_o} | {nom_d} |\n")
            f.write("\n")

            f.write("## 4. Estrategia Logística (IA)\n\n")
            f.write(conclusion_ia)

        print(f"Reporte generado: {ruta_completa}")

    def generar_reporte_comparativo(self, nombre_proyecto):
        print("\nGenerando Análisis Comparativo con IA... Espere un momento.")
        
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Error: No se encontró API Key para el análisis comparativo.")
            return

        analista = AnalistaLogistico(api_key)
        analisis_comparativo = analista.generar_analisis_temporal(self.historial_resultados)

        # Guardar en archivo
        nombre_carpeta = "Reportes"
        fecha_safe = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"{nombre_proyecto}_ANALISIS_GLOBAL_{fecha_safe}.md"
        ruta_completa = os.path.join(nombre_carpeta, nombre_archivo)

        try:
            with open(ruta_completa, "w", encoding="utf-8") as f:
                f.write(f"# Análisis de Evolución Logística: {nombre_proyecto}\n")
                f.write(f"**Fecha de Corte:** {self.timestamp_actual}\n\n")
                
                f.write("## 1. Resumen de Costos por Periodo\n\n")
                f.write("| Periodo | Costo Transporte (Vogel) | Costo Asignación (Húngaro) |\n")
                f.write("| :--- | :---: | :---: |\n")
                
                for dato in self.historial_resultados:
                    f.write(f"| {dato['periodo']} | {dato['costo_vogel']} | {dato['costo_hungaro']} |\n")
                
                f.write("\n## 2. Análisis de Inteligencia Artificial\n\n")
                f.write(analisis_comparativo)
            
            print(f"Reporte Comparativo generado exitosamente: {nombre_archivo}")
            
        except Exception as e:
            print(f"Error al guardar reporte comparativo: {e}")

if __name__ == "__main__":
    app = Main()
    app.ejecutar_flujo()