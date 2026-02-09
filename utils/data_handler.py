import pandas as pd
import numpy as np
import plotly.express as px
import plotly.figure_factory as ff
import plotly.graph_objects as go
import plotly.utils
import json
from .exceptions import DataLoadError

def procesar_datos(file_storage):
    try:
        # Lectura de Excel (engine openpyxl es necesario para .xlsx)
        df = pd.read_excel(file_storage, engine='openpyxl')

        # Ajuste por si el archivo tiene filas iniciales vacías
        if 'tipo_muerte' not in df.columns:
            file_storage.seek(0)
            df = pd.read_excel(file_storage, skiprows=1, engine='openpyxl')

        # Limpieza de columnas vacías
        df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

        # 1. Manejo de Nulos (Requisito: Imputación con Mediana)
        df['edad'] = pd.to_numeric(df['edad'], errors='coerce')
        df['edad'] = df['edad'].fillna(df['edad'].median())
        df = df.dropna(subset=['provincia', 'tipo_muerte', 'sexo'])
        
        # 2. Manejo de Outliers (Requisito: Método IQR)
        q1, q3 = df['edad'].quantile([0.25, 0.75])
        iqr = q3 - q1
        limite_inf = q1 - 1.5 * iqr
        limite_sup = q3 + 1.5 * iqr
        df = df[(df['edad'] >= limite_inf) & (df['edad'] <= limite_sup)]
        
        return df
    except Exception as e:
        raise DataLoadError(f"Error al procesar el Excel: {str(e)}")

def crear_graficos(df):
    # Gráfico de barras: Casos por Provincia
    fig1 = px.bar(df['provincia'].value_counts().reset_index(), 
                 x='provincia', y='count', 
                 title="Homicidios por Provincia (2025)",
                 color='count', color_continuous_scale='Reds')

    # Gráfico Sunburst: Jerarquía Provincia -> Sexo
    fig2 = px.sunburst(df, path=['provincia', 'sexo'], 
                       title="Distribución por Provincia y Sexo")

    return {
        'barras': json.dumps(fig1, cls=plotly.utils.PlotlyJSONEncoder),
        'jerarquia': json.dumps(fig2, cls=plotly.utils.PlotlyJSONEncoder)
    }

def crear_grafico_modelo(res_ml):
    # Matriz de Confusión Interactiva
    z = res_ml['matriz']
    clases = res_ml['clases']
    z_text = [[str(y) for y in x] for x in z]

    fig_cm = ff.create_annotated_heatmap(z, x=clases, y=clases, 
                                        annotation_text=z_text, colorscale='Viridis')
    fig_cm.update_layout(title_text='Matriz de Confusión del Modelo', title_x=0.5)

    # Gráfico de Dispersión: Real vs Predicho
    fig_scatter = go.Figure()
    fig_scatter.add_trace(go.Scatter(
        x=res_ml['y_real'], y=res_ml['y_pred'],
        mode='markers',
        marker=dict(size=10, color='rgba(255, 100, 100, .7)', line=dict(width=1)),
        name='Predicciones'
    ))
    fig_scatter.update_layout(title='Valores Reales vs Predicciones',
                              xaxis_title='Valor Real (Codificado)',
                              yaxis_title='Predicción (Codificada)')

    return {
        'matriz_json': json.dumps(fig_cm, cls=plotly.utils.PlotlyJSONEncoder),
        'scatter_json': json.dumps(fig_scatter, cls=plotly.utils.PlotlyJSONEncoder)
    }