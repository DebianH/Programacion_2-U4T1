from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import confusion_matrix, accuracy_score
from sklearn.preprocessing import LabelEncoder
import pandas as pd

def entrenar_modelo(df):
    # Variables de interés
    features = ['provincia', 'sexo', 'edad', 'area_hecho']
    target = 'tipo_muerte'
    
    df_ml = df[features + [target]].copy()

    # 1. Codificación Categórica (.astype())
    le = LabelEncoder()
    clases_target = df_ml[target].unique().astype(str)
    
    for col in features + [target]:
        df_ml[col] = le.fit_transform(df_ml[col].astype(str))

    # 2. Normalización Manual (x = (x-min)/(max-min))
    df_ml['edad'] = (df_ml['edad'] - df_ml['edad'].min()) / (df_ml['edad'].max() - df_ml['edad'].min())

    X = df_ml[features]
    y = df_ml[target]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Entrenamiento
    model = DecisionTreeClassifier(max_depth=5)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    return {
        'precision': round(accuracy_score(y_test, y_pred) * 100, 2),
        'matriz': confusion_matrix(y_test, y_pred).tolist(),
        'clases': clases_target.tolist(),
        'y_real': y_test.tolist(),
        'y_pred': y_pred.tolist()
    }