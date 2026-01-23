import google.generativeai as genai
import os

class AnalistaLogistico:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def generar_conclusion(self, detalles_vogel, detalles_hungaro, costo_vogel, costo_hungaro):
        prompt = f"""
        ACTÚA COMO: Consultor Senior en Investigación de Operaciones y Logística.
        CONTEXTO: Se han ejecutado dos modelos de optimización (Transporte y Asignación) para resolver problemas de distribución y eficiencia operativa.
        No añadas a los informes datos en la cabezera, como de, para, fecha, asunto. Empieza directamente con la introducción y luego el contenido.

        --- ESCENARIO 1: MODELO DE TRANSPORTE (MÉTODO VOGEL) ---
        OBJETIVO: Minimizar costos de distribución con múltiples ofertas y demandas.
        RESULTADOS:
        * Costo Operativo Total: ${costo_vogel}
        * Flujo de Distribución (Rutas Activas):
        {detalles_vogel}

        --- ESCENARIO 2: MODELO DE ASIGNACIÓN (ALGORITMO HÚNGARO) ---
        OBJETIVO: Asignación 1 a 1 óptima (eficiencia máxima por recurso).
        RESULTADOS:
        * Costo/Tiempo de Asignación: {costo_hungaro}
        * Asignaciones Óptimas:
        {detalles_hungaro}

        --- SOLICITUD DE ANÁLISIS ESTRATÉGICO ---
        Por favor, genera un reporte ejecutivo breve que responda a lo siguiente:

        1. ANÁLISIS DE FLUJO (VOGEL): Observando las rutas activas, ¿existe algún "Origen" que esté actuando como un hub central (que envíe a muchos destinos) o algún "Destino" que dependa de múltiples fuentes? (Indica saturación).
        2. EFICIENCIA DE ASIGNACIÓN (HÚNGARO): Compara las asignaciones. ¿El modelo sugiere que los recursos están siendo utilizados en sus tareas naturales o hubo que hacer sacrificios para lograr el óptimo global?
        3. COMPARATIVA Y CONCLUSIÓN: El costo de asignación ({costo_hungaro}) es menor que el de transporte ({costo_vogel}). Explica brevemente por qué la especialización (Húngaro) suele ser más barata pero menos flexible que el transporte masivo (Vogel) en este contexto.
        NOTA: Usa un tono profesional, directo y orientado a la toma de decisiones.
        """

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error al conectar con la IA: {e}"

    def generar_analisis_temporal(self, historial_datos):
        contexto_temporal = ""
        for dato in historial_datos:
            contexto_temporal += f"""
            --- PERIODO: {dato['periodo']} ---
            > Costo Transporte (Vogel): {dato['costo_vogel']}
            > Costo Asignación (Húngaro): {dato['costo_hungaro']}
            > Rutas Clave:
            {dato['detalles_vogel']}
            """

        prompt = f"""
        ACTÚA COMO: Director de Planificación Estratégica y Finanzas.
        OBJETIVO: Realizar un análisis longitudinal (temporal) de la evolución operativa del proyecto.
        No añadas a los informes datos en la cabezera, como de, para, fecha, asunto. Empieza directamente con la introducción y luego el contenido

        HISTORIAL DE PERIODOS:
        {contexto_temporal}

        SOLICITUD:
        Genera un "Reporte de Evolución y Tendencias" (formato Markdown) que responda:

        1. ANÁLISIS DE TENDENCIA DE COSTOS:
            - ¿Cuál es la tendencia global de los costos logísticos (Vogel)? (Creciente, decreciente, estable).
            - Compara la variación porcentual aproximada entre el primer y el último periodo.

        2. PATRONES DE FLUJO Y CAMBIOS:
            - ¿Se observan cambios drásticos en las rutas de distribución mes a mes?
            - ¿Algún origen o destino se ha vuelto crítico de repente en los últimos periodos?

        3. CONCLUSIÓN EJECUTIVA:
            - ¿La operación se está volviendo más eficiente o más costosa con el tiempo?
            - Recomendación estratégica basada en la tendencia observada.
        """

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error al generar análisis temporal: {e}"