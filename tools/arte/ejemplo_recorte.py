"""Ejemplo de recorte de una hoja de sprites de Nano Banana.
Ejecutar desde la raíz del proyecto:
    ARTE_ENTRADA=entrada/ ARTE_SALIDA=img/ python3 tools/arte/ejemplo_recorte.py
Requiere: pip install pillow numpy scipy
"""
import sys,os;sys.path.insert(0,os.path.dirname(__file__))
from arte_lib import *
# sprites(archivo, nombres en orden de lectura (filas de arriba abajo, izquierda a derecha),
#         dilatación para unir piezas sueltas, área mínima, tolerancia de fila, maxh=altura máxima en px)
# El número de nombres debe coincidir con las piezas detectadas; si no, sube o baja la dilatación.
sprites('hoja.jpg',['sprite_a','sprite_b','sprite_c'],10,5000,400,maxh=256)
# Para separar por columnas fijas cuando las piezas se tocan:
# regions('hoja.jpg',[('nombre',x0,x1),...],maxh)
print(info)
