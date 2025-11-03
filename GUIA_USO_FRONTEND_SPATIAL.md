# Guía de Uso - Frontend Espacial del QuadTree

## 🚀 Iniciar el Programa

```bash
python frontend_spatial.py
```

Se abrirá una ventana con:
- **Panel izquierdo**: Visualización espacial (mapa de puntos) y controles
- **Panel derecho**: Resultados de las consultas realizadas

---

## 📍 Funcionalidades Disponibles

### 1. Visualización del Mapa de Puntos

El programa genera automáticamente **30 puntos aleatorios** al iniciar:
- **Atributo 1** (Rojo 🔴): Puntos de tipo 1
- **Atributo 2** (Verde 🟢): Puntos de tipo 2  
- **Atributo 3** (Azul 🔵): Puntos de tipo 3

**Área visible**: Coordenadas de 0 a 100 en ambos ejes (X e Y)

---

## 🔍 Consulta 1: Rango Rectangular

### ¿Qué hace?
Encuentra todos los puntos que están dentro de un rectángulo definido.

### Cómo probarlo:

1. **Definir el rango** en los controles:
   - **X1**: Coordenada X mínima (ej: 20)
   - **X2**: Coordenada X máxima (ej: 60)
   - **Y1**: Coordenada Y mínima (ej: 20)
   - **Y2**: Coordenada Y máxima (ej: 60)

2. **Hacer clic en el botón** "Consulta de Rango"

3. **Resultados**:
   - Se dibuja un rectángulo amarillo en el mapa mostrando el área de búsqueda
   - Los puntos dentro del rango se resaltan con un círculo amarillo más grande
   - El panel de resultados muestra cuántos puntos se encontraron y sus índices

### Ejemplo:
```
X: 20 - 60
Y: 20 - 60
→ Encuentra todos los puntos dentro de este cuadrado
```

---

## 🎯 Consulta 2: Vecino Más Cercano

### ¿Qué hace?
Encuentra el punto más cercano a una ubicación específica.

### Cómo probarlo:

1. **Hacer clic directamente en cualquier parte del mapa** donde NO haya un punto

2. **Resultados**:
   - El punto más cercano se resalta con un círculo amarillo con borde rojo grueso
   - El panel muestra:
     - ID del punto encontrado
     - Coordenadas exactas (x, y)
     - Atributo del punto
     - Distancia calculada

### Ejemplo:
```
Click en coordenada (45, 35)
→ Encuentra el punto más cercano a esa posición
→ Muestra: "Vecino más cercano: ID: 12, Posición: (44.2, 36.1), Atributo: 2, Distancia: 1.56"
```

---

## 🔢 Consulta 3: Contar por Atributo

### ¿Qué hace?
Cuenta cuántos puntos tienen un atributo específico (en todo el espacio o en un rango).

### Cómo probarlo:

1. **Seleccionar el atributo** usando el spinner (1, 2, o 3)

2. **Hacer clic en** "Contar por Atributo"

3. **Resultados**:
   - Muestra cuántos puntos con ese atributo hay en todo el espacio
   - Ejemplo: "Contar por Atributo 1: Total en el espacio: 10"

### Nota:
Esta consulta cuenta en TODO el espacio (0-100). Para contar en un rango específico, usar la siguiente funcionalidad.

---

## 🔍 Consulta 4: Filtrar por Atributo en Rango

### ¿Qué hace?
Encuentra todos los puntos con un atributo específico dentro de un rango rectangular.

### Cómo probarlo:

1. **Definir el rango** (igual que en Consulta de Rango):
   - X1, X2, Y1, Y2

2. **Seleccionar el atributo** usando el spinner (1, 2, o 3)

3. **Hacer clic en** "Filtrar por Atributo en Rango"

4. **Resultados**:
   - Se dibuja el rectángulo de búsqueda
   - Solo los puntos que cumplen AMBAS condiciones se resaltan:
     - Están dentro del rango
     - Tienen el atributo seleccionado
   - El panel muestra cuántos puntos cumplen el criterio

### Ejemplo:
```
Rango: X(20-60), Y(20-60)
Atributo: 2 (Verde)
→ Encuentra solo los puntos VERDES dentro del rectángulo
```

---

## 🧹 Limpiar Selección

### ¿Qué hace?
Limpia todos los resaltados y consultas visuales.

### Cómo probarlo:

1. **Hacer clic en** "Limpiar Selección"

2. **Resultado**: 
   - Se eliminan todos los círculos amarillos de resaltado
   - Se elimina el rectángulo de consulta
   - El mapa vuelve a mostrar solo los puntos originales

---

## 📋 Flujo de Prueba Recomendado

### Prueba Completa Paso a Paso:

#### **Paso 1: Explorar el mapa**
- Observa los 30 puntos con diferentes colores según su atributo
- Identifica la distribución de puntos

#### **Paso 2: Consulta de Rango**
```
Configurar:
- X: 20 - 60
- Y: 20 - 60
Clic en "Consulta de Rango"
→ Ver puntos resaltados en amarillo dentro del rectángulo
```

#### **Paso 3: Vecino Más Cercano**
```
Hacer click en diferentes ubicaciones del mapa
→ Cada click muestra el punto más cercano
→ Compara las distancias mostradas
```

#### **Paso 4: Contar por Atributo**
```
Atributo: 1 → Clic "Contar por Atributo"
Atributo: 2 → Clic "Contar por Atributo"
Atributo: 3 → Clic "Contar por Atributo"
→ Observa cuántos puntos hay de cada tipo
```

#### **Paso 5: Filtrar por Atributo en Rango**
```
Configurar:
- X: 30 - 70
- Y: 30 - 70
- Atributo: 1
Clic en "Filtrar por Atributo en Rango"
→ Solo puntos ROJOS dentro del rango se resaltan
```

#### **Paso 6: Combinar consultas**
```
1. Hacer consulta de rango amplio
2. Luego filtrar por atributo en ese mismo rango
3. Comparar los resultados
```

#### **Paso 7: Limpiar**
```
Clic en "Limpiar Selección"
→ Todo vuelve al estado inicial
```

---

## 🎨 Indicadores Visuales

### Colores de Puntos:
- **Rojo** 🔴: Atributo 1
- **Verde** 🟢: Atributo 2
- **Azul** 🔵: Atributo 3

### Resaltados:
- **Círculo amarillo grande**: Punto seleccionado por consulta de rango o filtro
- **Círculo amarillo con borde rojo grueso**: Vecino más cercano encontrado
- **Rectángulo amarillo semitransparente**: Área de consulta de rango

---

## 💡 Tips y Trucos

1. **Zoom visual**: Los puntos están distribuidos entre coordenadas 10-90 para mejor visualización

2. **Pruebas con diferentes rangos**:
   - Rango pequeño (ej: 40-45): Encuentra pocos puntos
   - Rango grande (ej: 10-90): Encuentra muchos puntos
   - Rango fuera del área (ej: 0-5): No encuentra puntos

3. **Pruebas con vecino más cercano**:
   - Click cerca de un punto: Distancia muy pequeña
   - Click en el centro: Puede encontrar varios candidatos
   - Click en una esquina: Distancia mayor

4. **Comparar resultados**:
   - Consulta de rango general vs. Filtro por atributo
   - Ver cómo el filtro reduce el número de resultados

---

## ⚠️ Casos Especiales

### Si no hay resultados:
- **Consulta de rango**: El rectángulo se dibuja pero no hay puntos resaltados
- **Filtro por atributo**: El mensaje muestra "Puntos encontrados: 0"

### Si hay muchos resultados:
- Solo se muestran los primeros 10 índices en el panel
- El resto se indica con "+N más"

### Si el punto más cercano no se resalta:
- Puede ser que ya esté resaltado de una consulta anterior
- Usar "Limpiar Selección" primero

---

## 🔧 Solución de Problemas

### El programa no inicia:
```bash
# Verificar que el DLL existe
python -c "import os; print(os.path.exists('quadtree_backend.dll'))"

# Recompilar si es necesario
g++ -shared -fPIC -o quadtree_backend.dll quadtree_backend.cpp -std=c++11 -static-libgcc -static-libstdc++ -static
```

### Los puntos no aparecen:
- El programa genera 30 puntos automáticamente
- Si no se ven, verificar que las coordenadas estén en el rango visible (0-100)

### Las consultas no funcionan:
- Asegurarse de que X2 > X1 y Y2 > Y1 en las consultas de rango
- Verificar que el árbol espacial se haya construido (se hace automáticamente)

---

## 📊 Ejemplos de Pruebas

### Prueba 1: Rango Completo
```
Configuración:
X: 0 - 100
Y: 0 - 100
Resultado esperado: ~30 puntos (todos los puntos del mapa)
```

### Prueba 2: Rango Vacío
```
Configuración:
X: 0 - 5
Y: 0 - 5
Resultado esperado: 0 puntos (zona sin puntos)
```

### Prueba 3: Filtro Selectivo
```
Configuración:
X: 40 - 60
Y: 40 - 60
Atributo: 2
Resultado esperado: Solo puntos verdes en esa zona
```

### Prueba 4: Vecino Múltiple
```
Hacer clicks en:
- (20, 20) → Ver punto cercano
- (50, 50) → Ver punto cercano diferente
- (80, 80) → Ver punto cercano diferente
Comparar distancias
```

---

¡Disfruta explorando todas las funcionalidades del QuadTree Espacial! 🎉

