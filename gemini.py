import google.generativeai as genai
import os

class AnalistaLogistico:
    def __init__(self, api_key):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

    def generar_conclusion(self, detalles_vogel, detalles_hungaro, costo_vogel, costo_hungaro):
        """
        Recibe los diccionarios o datos crudos de tus algoritmos 
        y genera el prompt para la IA.
        """
        
        prompt = f"""
        ACTÚA COMO: Consultor Senior en Investigación de Operaciones y Logística.
        CONTEXTO: Se han ejecutado dos modelos de optimización (Transporte y Asignación) para resolver problemas de distribución y eficiencia operativa.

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