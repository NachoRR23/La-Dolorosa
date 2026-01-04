# 💸 La Dolorosa - Reparto de Gastos Inteligente

Aplicación web interactiva desarrollada en Python para gestionar gastos compartidos (viajes, cenas, regalos) y calcular **quién debe a quién** de la forma más eficiente posible.

## 🚀 ¿Qué hace este proyecto?
En lugar de que todos paguen a todos, el algoritmo calcula el balance neto de cada persona y **minimiza el número de transacciones** necesarias para saldar las deudas.

### ✨ Características Principales
* **Algoritmo de Optimización:** Reduce drásticamente los pagos cruzados (Greedy Algorithm).
* **Entrada de datos inteligente:**
    * Autocompletado automático de participantes.
    * Inputs limpios y rápidos.
* **A prueba de errores humanos:**
    * Normalización de texto: `María`, `MARIA` y `Maria` cuentan como la misma persona.
    * Filtrado de espacios y signos de puntuación extra.
* **Gestión dinámica:** Permite eliminar gastos individuales incorrectos sin borrar toda la lista.

## 🛠️ Tecnologías
* **Python 3**
* **Streamlit** (Interfaz Web)
* **Pandas** (Manejo de datos)

## 💻 Cómo ejecutarlo en local

1. Clona el repositorio:
   ```bash
   git clone [https://github.com/NachoRR23/La-Dolorosa.git](https://github.com/NachoRR23/La-Dolorosa.git)

2. Instala las dependencias:
    ```bash
    pip install -r requirements.txt

3. Ejecuta la aplicación:
    ```bash
    streamlit run app.py
