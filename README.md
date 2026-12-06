# Rotación de personal e ingresos en IBM HR Analytics

Este dashboard permite explorar los ingresos y la rotación de 1.470 empleados del conjunto de datos IBM HR Analytics Employee Attrition & Performance. Elegí estos datos porque permiten comparar los ingresos de quienes salieron de la empresa con los de quienes permanecieron.

La aplicación está dirigida a profesionales de recursos humanos. Al seleccionar un departamento y un rango de edad, se actualizan los indicadores, la tabla y los tres gráficos. La sección de validación conserva la comparación estadística del conjunto completo.

[Abrir el dashboard en Streamlit](https://tarea4-dashboard-rrhh-xaqwfldkawekdhjecjakcb.streamlit.app/)

## Vista del dashboard

![Dashboard publicado con los indicadores y la tabla de empleados](dashboard_rrhh.jpg)

## Hallazgos principales

- De los 1.470 empleados, 237 salieron de la empresa y 1.233 permanecieron. Las salidas representan el 16,1 % del total.
- Investigación y Desarrollo reúne a 961 empleados, aproximadamente el 65,4 % de la plantilla analizada.
- Quienes salieron tenían un ingreso mensual medio inferior al de quienes permanecieron. La prueba t global respalda esa diferencia. Para conocer los motivos de salida haría falta información adicional.

## Cómo ejecutarlo en Windows

1. Instala Python 3.12. Descarga el repositorio desde **Code → Download ZIP** y extrae la carpeta.
2. Abre PowerShell en la carpeta que contiene `app.py` y ejecuta estos comandos:

   ```powershell
   py -3.12 -m pip install -r requirements.txt
   py -3.12 -m streamlit run app.py
   ```

3. Abre la dirección local que muestra PowerShell. La aplicación intenta descargar los datos automáticamente. Si solicita el CSV, descarga y extrae el conjunto de datos y selecciona `WA_Fn-UseC_-HR-Employee-Attrition.csv`.

[Descargar el conjunto de datos en Kaggle](https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset)

## Datos académicos

Diego Fernando Perez Garcia · Grupo 13  
Programación para el análisis de datos · Universidad Nacional Abierta y a Distancia (UNAD)  
6 de diciembre de 2026
