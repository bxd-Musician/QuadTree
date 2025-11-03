"""
Frontend extendido para demostrar las funcionalidades de búsqueda espacial
del QuadTree: consultas de rango, vecino más cercano, contar/filtrar por atributo
"""
import sys
import os
import ctypes
import math
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QTextEdit, QHBoxLayout, QPushButton, QLabel, QSpinBox,
                             QDoubleSpinBox, QGroupBox, QGridLayout, QMessageBox)
from PyQt5.QtGui import QPainter, QColor, QBrush, QPen
from PyQt5.QtCore import Qt, pyqtSignal

# --- Configuración del Backend C++ con ctypes ---

N_SIZE = 8
CELL_SIZE = 50
SPATIAL_SIZE = 500  # Tamaño del área espacial en píxeles

# Cargar DLL
dll_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quadtree_backend.dll')
try:
    backend = ctypes.CDLL(dll_path)
except OSError:
    try:
        backend = ctypes.WinDLL(dll_path)
    except OSError as e:
        print(f"Error: No se pudo cargar 'quadtree_backend.dll': {e}")
        sys.exit(1)

# === Funciones tradicionales (matriz binaria) ===
backend.init_grid.argtypes = [ctypes.c_int]
backend.toggle_cell.argtypes = [ctypes.c_int, ctypes.c_int]
backend.get_cell_value.argtypes = [ctypes.c_int, ctypes.c_int]
backend.get_cell_value.restype = ctypes.c_int
backend.build_tree.argtypes = []
backend.get_tree_string.argtypes = []
backend.get_tree_string.restype = ctypes.c_char_p

# === Funciones espaciales (puntos/objetos) ===
backend.clear_points.argtypes = []
backend.add_point.argtypes = [ctypes.c_double, ctypes.c_double, ctypes.c_int]
backend.add_point.restype = ctypes.c_int
backend.build_spatial_tree.argtypes = [ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double]
backend.query_range_count.argtypes = [ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double]
backend.query_range_count.restype = ctypes.c_int
backend.query_range_results.restype = ctypes.POINTER(ctypes.c_int)
backend.find_nearest_neighbor.argtypes = [ctypes.c_double, ctypes.c_double]
backend.find_nearest_neighbor.restype = ctypes.c_int
backend.get_point_count.restype = ctypes.c_int
backend.get_point_x.argtypes = [ctypes.c_int]
backend.get_point_x.restype = ctypes.c_double
backend.get_point_y.argtypes = [ctypes.c_int]
backend.get_point_y.restype = ctypes.c_double
backend.get_point_atributo.argtypes = [ctypes.c_int]
backend.get_point_atributo.restype = ctypes.c_int
backend.count_by_attribute.argtypes = [ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double]
backend.count_by_attribute.restype = ctypes.c_int
backend.filter_by_attribute.argtypes = [ctypes.c_int, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double]
backend.filter_by_attribute.restype = ctypes.c_int
backend.filter_results.restype = ctypes.POINTER(ctypes.c_int)

# --- Widget de Visualización Espacial ---

class SpatialWidget(QWidget):
    queryUpdated = pyqtSignal(str)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setFixedSize(SPATIAL_SIZE, SPATIAL_SIZE)
        self.puntos_seleccionados = []
        self.rango_consulta = None
        self.vecino_cercano = -1
        self.consulta_tipo = None  # 'rango', 'nearest', 'filter'
        self.filtro_atributo = -1
        
        # Área espacial: 0 a 100 en ambos ejes
        self.x_min, self.y_min = 0.0, 0.0
        self.x_max, self.y_max = 100.0, 100.0
        
        # Generar algunos puntos aleatorios para demo
        self.generar_puntos_demo()
        
    def generar_puntos_demo(self):
        import random
        backend.clear_points()
        random.seed(42)
        for i in range(30):
            x = random.uniform(10, 90)
            y = random.uniform(10, 90)
            atributo = random.randint(1, 3)  # Atributos: 1, 2, o 3
            backend.add_point(x, y, atributo)
        backend.build_spatial_tree(self.x_min, self.y_min, self.x_max, self.y_max)
    
    def px_to_coord(self, px_x, px_y):
        """Convierte píxeles a coordenadas espaciales"""
        x = self.x_min + (px_x / SPATIAL_SIZE) * (self.x_max - self.x_min)
        y = self.y_min + (px_y / SPATIAL_SIZE) * (self.y_max - self.y_min)
        return x, y
    
    def coord_to_px(self, x, y):
        """Convierte coordenadas espaciales a píxeles"""
        px_x = ((x - self.x_min) / (self.x_max - self.x_min)) * SPATIAL_SIZE
        px_y = ((y - self.y_min) / (self.y_max - self.y_min)) * SPATIAL_SIZE
        return px_x, px_y
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Fondo
        painter.fillRect(self.rect(), QColor(240, 240, 240))
        
        # Dibujar puntos
        num_puntos = backend.get_point_count()
        colores_atributo = {
            1: QColor(255, 0, 0),    # Rojo
            2: QColor(0, 255, 0),    # Verde
            3: QColor(0, 0, 255)     # Azul
        }
        
        for i in range(num_puntos):
            x = backend.get_point_x(i)
            y = backend.get_point_y(i)
            atributo = backend.get_point_atributo(i)
            
            px_x, px_y = self.coord_to_px(x, y)
            color = colores_atributo.get(atributo, QColor(128, 128, 128))
            
            # Resaltar puntos seleccionados
            if i in self.puntos_seleccionados:
                painter.setBrush(QBrush(QColor(255, 255, 0)))
                painter.setPen(QPen(QColor(0, 0, 0), 2))
                painter.drawEllipse(int(px_x - 8), int(px_y - 8), 16, 16)
            elif i == self.vecino_cercano:
                painter.setBrush(QBrush(QColor(255, 255, 0)))
                painter.setPen(QPen(QColor(255, 0, 0), 3))
                painter.drawEllipse(int(px_x - 8), int(px_y - 8), 16, 16)
            else:
                painter.setBrush(QBrush(color))
                painter.setPen(QPen(QColor(0, 0, 0), 1))
                painter.drawEllipse(int(px_x - 5), int(px_y - 5), 10, 10)
        
        # Dibujar rango de consulta
        if self.rango_consulta:
            x1, y1, x2, y2 = self.rango_consulta
            px_x1, px_y1 = self.coord_to_px(x1, y1)
            px_x2, px_y2 = self.coord_to_px(x2, y2)
            
            rect_x = min(px_x1, px_x2)
            rect_y = min(px_y1, px_y2)
            rect_w = abs(px_x2 - px_x1)
            rect_h = abs(px_y2 - px_y1)
            
            painter.setBrush(QBrush(QColor(255, 255, 0, 50)))
            painter.setPen(QPen(QColor(255, 200, 0), 2))
            painter.drawRect(int(rect_x), int(rect_y), int(rect_w), int(rect_h))
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            x, y = self.px_to_coord(event.x(), event.y())
            
            # Buscar vecino más cercano
            idx = backend.find_nearest_neighbor(x, y)
            if idx >= 0:
                self.vecino_cercano = idx
                self.consulta_tipo = 'nearest'
                
                px_x = backend.get_point_x(idx)
                px_y = backend.get_point_y(idx)
                dist = math.sqrt((x - px_x)**2 + (y - px_y)**2)
                
                self.queryUpdated.emit(f"Vecino más cercano:\n"
                                     f"  ID: {idx}\n"
                                     f"  Posición: ({px_x:.2f}, {px_y:.2f})\n"
                                     f"  Atributo: {backend.get_point_atributo(idx)}\n"
                                     f"  Distancia: {dist:.2f}")
                self.update()
    
    def consulta_rango(self, x1, y1, x2, y2):
        """Ejecuta consulta de rango rectangular"""
        self.rango_consulta = (x1, y1, x2, y2)
        count = backend.query_range_count(x1, y1, x2, y2)
        
        self.puntos_seleccionados = []
        if count > 0:
            results_ptr = backend.query_range_results()
            for i in range(count):
                self.puntos_seleccionados.append(results_ptr[i])
        
        self.consulta_tipo = 'rango'
        self.vecino_cercano = -1
        
        info = f"Consulta de Rango:\n  Puntos encontrados: {count}\n"
        if count > 0:
            info += "  Índices: " + ", ".join(map(str, self.puntos_seleccionados[:10]))
            if count > 10:
                info += f"... (+{count-10} más)"
        self.queryUpdated.emit(info)
        self.update()
    
    def contar_por_atributo(self, atributo, x1, y1, x2, y2):
        """Cuenta puntos por atributo en un rango"""
        count = backend.count_by_attribute(atributo, x1, y1, x2, y2)
        total = backend.count_by_attribute(atributo, self.x_min, self.y_min, self.x_max, self.y_max)
        
        info = f"Contar por Atributo {atributo}:\n"
        info += f"  En el rango: {count}\n"
        info += f"  Total en el espacio: {total}"
        
        self.queryUpdated.emit(info)
        self.update()
    
    def filtrar_por_atributo(self, atributo, x1, y1, x2, y2):
        """Filtra puntos por atributo en un rango"""
        count = backend.filter_by_attribute(atributo, x1, y1, x2, y2)
        
        self.puntos_seleccionados = []
        if count > 0:
            results_ptr = backend.filter_results()
            for i in range(count):
                self.puntos_seleccionados.append(results_ptr[i])
        
        self.filtro_atributo = atributo
        self.consulta_tipo = 'filter'
        self.vecino_cercano = -1
        
        info = f"Filtrar por Atributo {atributo}:\n  Puntos encontrados: {count}\n"
        if count > 0:
            info += "  Índices: " + ", ".join(map(str, self.puntos_seleccionados[:10]))
            if count > 10:
                info += f"... (+{count-10} más)"
        self.queryUpdated.emit(info)
        self.update()

# --- Ventana Principal ---

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QuadTree - Búsqueda Espacial Avanzada")
        self.setGeometry(100, 100, 1000, 700)
        
        main_widget = QWidget()
        main_layout = QHBoxLayout()
        
        # Panel izquierdo: Visualización y controles
        left_panel = QVBoxLayout()
        
        # Widget espacial
        self.spatial_widget = SpatialWidget()
        left_panel.addWidget(self.spatial_widget)
        
        # Controles de consulta
        controls_group = QGroupBox("Consultas Espaciales")
        controls_layout = QGridLayout()
        
        # Consulta de rango
        controls_layout.addWidget(QLabel("Rango:"), 0, 0)
        self.range_x1 = QDoubleSpinBox()
        self.range_x1.setRange(0, 100)
        self.range_x1.setValue(20)
        self.range_x2 = QDoubleSpinBox()
        self.range_x2.setRange(0, 100)
        self.range_x2.setValue(60)
        self.range_y1 = QDoubleSpinBox()
        self.range_y1.setRange(0, 100)
        self.range_y1.setValue(20)
        self.range_y2 = QDoubleSpinBox()
        self.range_y2.setRange(0, 100)
        self.range_y2.setValue(60)
        
        controls_layout.addWidget(QLabel("X:"), 0, 1)
        controls_layout.addWidget(self.range_x1, 0, 2)
        controls_layout.addWidget(QLabel("-"), 0, 3)
        controls_layout.addWidget(self.range_x2, 0, 4)
        controls_layout.addWidget(QLabel("Y:"), 1, 1)
        controls_layout.addWidget(self.range_y1, 1, 2)
        controls_layout.addWidget(QLabel("-"), 1, 3)
        controls_layout.addWidget(self.range_y2, 1, 4)
        
        btn_range = QPushButton("Consulta de Rango")
        btn_range.clicked.connect(self.on_range_query)
        controls_layout.addWidget(btn_range, 2, 0, 1, 5)
        
        # Vecino más cercano
        btn_nearest = QPushButton("Vecino Más Cercano\n(Click en el mapa)")
        btn_nearest.clicked.connect(lambda: QMessageBox.information(self, "Info", "Haz click en el mapa para buscar el vecino más cercano"))
        controls_layout.addWidget(btn_nearest, 3, 0, 1, 5)
        
        # Contar por atributo
        controls_layout.addWidget(QLabel("Atributo:"), 4, 0)
        self.attr_spin = QSpinBox()
        self.attr_spin.setRange(1, 3)
        self.attr_spin.setValue(1)
        controls_layout.addWidget(self.attr_spin, 4, 1)
        
        btn_count = QPushButton("Contar por Atributo")
        btn_count.clicked.connect(self.on_count_attribute)
        controls_layout.addWidget(btn_count, 5, 0, 1, 5)
        
        btn_filter = QPushButton("Filtrar por Atributo en Rango")
        btn_filter.clicked.connect(self.on_filter_attribute)
        controls_layout.addWidget(btn_filter, 6, 0, 1, 5)
        
        # Limpiar
        btn_clear = QPushButton("Limpiar Selección")
        btn_clear.clicked.connect(self.on_clear)
        controls_layout.addWidget(btn_clear, 7, 0, 1, 5)
        
        controls_group.setLayout(controls_layout)
        left_panel.addWidget(controls_group)
        
        # Panel derecho: Resultados
        right_panel = QVBoxLayout()
        right_panel.addWidget(QLabel("Resultados de Consultas:"))
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setFontFamily("Consolas")
        right_panel.addWidget(self.result_text)
        
        # Conectar señal
        self.spatial_widget.queryUpdated.connect(self.result_text.setText)
        
        # Layout principal
        main_layout.addLayout(left_panel, 2)
        main_layout.addLayout(right_panel, 1)
        
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)
        
        # Info inicial
        self.result_text.setText(f"QuadTree Espacial cargado.\n"
                                f"Puntos: {backend.get_point_count()}\n"
                                f"Haz click en el mapa o usa los controles para realizar consultas.")
    
    def on_range_query(self):
        x1 = self.range_x1.value()
        x2 = self.range_x2.value()
        y1 = self.range_y1.value()
        y2 = self.range_y2.value()
        self.spatial_widget.consulta_rango(x1, y1, x2, y2)
    
    def on_count_attribute(self):
        attr = self.attr_spin.value()
        self.spatial_widget.contar_por_atributo(attr, 0, 0, 100, 100)
    
    def on_filter_attribute(self):
        attr = self.attr_spin.value()
        x1 = self.range_x1.value()
        x2 = self.range_x2.value()
        y1 = self.range_y1.value()
        y2 = self.range_y2.value()
        self.spatial_widget.filtrar_por_atributo(attr, x1, y1, x2, y2)
    
    def on_clear(self):
        self.spatial_widget.puntos_seleccionados = []
        self.spatial_widget.rango_consulta = None
        self.spatial_widget.vecino_cercano = -1
        self.spatial_widget.consulta_tipo = None
        self.spatial_widget.update()
        self.result_text.setText("Selección limpiada.")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

