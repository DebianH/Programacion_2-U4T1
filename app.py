from flask import Flask, render_template, request
from utils import procesar_datos, crear_graficos, entrenar_modelo, crear_grafico_modelo, DataError

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template('index.html', error="No se seleccionó archivo")
        
        file = request.files['file']
        if file.filename == '':
            return render_template('index.html', error="Nombre de archivo vacío")

        if file and (file.filename.endswith('.xlsx') or file.filename.endswith('.xls')):
            try:
                df = procesar_datos(file)
                res_ml = entrenar_modelo(df)
                graficos_datos = crear_graficos(df)
                graficos_modelo = crear_grafico_modelo(res_ml)
                
                return render_template('index.html', 
                                       graficos=graficos_datos,
                                       graficos_ml=graficos_modelo,
                                       precision=res_ml['precision'],
                                       total_registros=len(df),
                                       show_results=True)
            except DataError as de:
                return render_template('index.html', error=str(de))
            except Exception as e:
                return render_template('index.html', error=f"Error inesperado: {str(e)}")
        else:
            return render_template('index.html', error="Por favor suba un archivo Excel (.xlsx)")

    return render_template('index.html', show_results=False)

if __name__ == '__main__':
    app.run(debug=True)