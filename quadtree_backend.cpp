#include <vector>
#include <string>
#include <sstream>
#include <iostream>
#include <cstring>
#include <cmath>
#include <algorithm>

// --- Definiciones del QuadTree (Tu código, ligeramente modificado) ---
int N;
int A[100][100]; // Matriz global, para simplificar el ejemplo

// --- Estructura para puntos/objetos espaciales ---
struct Punto {
    double x, y;
    int atributo;  // Atributo del punto (ej: tipo, color, etc.)
    int id;        // ID único del punto
    
    Punto() : x(0), y(0), atributo(0), id(-1) {}
    Punto(double _x, double _y, int _atributo = 0, int _id = -1) 
        : x(_x), y(_y), atributo(_atributo), id(_id) {}
    
    double distancia(const Punto& otro) const {
        double dx = x - otro.x;
        double dy = y - otro.y;
        return std::sqrt(dx * dx + dy * dy);
    }
};

// Almacén global de puntos
std::vector<Punto> puntos;
int next_point_id = 0;

// --- Nodo del QuadTree tradicional (matriz binaria) ---
class Nodo
{
public:
    int Info; // 0 negro, 1 blanco, 2 gris
    Nodo *SI, *SD, *ID, *II;
    Nodo(int I = 0, Nodo *_SI = NULL, Nodo *_SD = NULL, Nodo *_ID = NULL, Nodo *_II = NULL)
    {
        Info = I;
        SI = _SI,
        SD = _SD;
        ID = _ID,
        II = _II;
    }
};

// --- Nodo del QuadTree espacial (para puntos) ---
struct Rectangulo {
    double x_min, y_min, x_max, y_max;
    
    Rectangulo() : x_min(0), y_min(0), x_max(0), y_max(0) {}
    Rectangulo(double x1, double y1, double x2, double y2)
        : x_min(std::min(x1, x2)), y_min(std::min(y1, y2)),
          x_max(std::max(x1, x2)), y_max(std::max(y1, y2)) {}
    
    bool contiene(const Punto& p) const {
        return p.x >= x_min && p.x <= x_max && p.y >= y_min && p.y <= y_max;
    }
    
    bool intersecta(const Rectangulo& otro) const {
        return !(x_max < otro.x_min || otro.x_max < x_min ||
                 y_max < otro.y_min || otro.y_max < y_min);
    }
    
    double distancia_a_punto(const Punto& p) const {
        double dx = 0, dy = 0;
        if (p.x < x_min) dx = x_min - p.x;
        else if (p.x > x_max) dx = p.x - x_max;
        if (p.y < y_min) dy = y_min - p.y;
        else if (p.y > y_max) dy = p.y - y_max;
        return std::sqrt(dx * dx + dy * dy);
    }
};

class NodoEspacial {
public:
    Rectangulo bounds;
    std::vector<int> indices_puntos; // Índices en el vector 'puntos'
    bool es_hoja;
    NodoEspacial *hijos[4]; // SI, SD, ID, II
    
    NodoEspacial(const Rectangulo& b) : bounds(b), es_hoja(true) {
        hijos[0] = hijos[1] = hijos[2] = hijos[3] = NULL;
    }
};

class QuadTree
{
public:
    Nodo *Raiz;
    NodoEspacial *RaizEspacial;
    
    QuadTree()
    {
        Raiz = NULL;
        RaizEspacial = NULL;
    }

    void Construir(int xi, int yi, int xf, int yf)
    {
        if (Raiz) {
            Raiz = NULL;
        }
        Cons(xi, yi, xf, yf, Raiz);
    }
    
    void ConstruirEspacial(double x_min, double y_min, double x_max, double y_max) {
        // Liberar árbol anterior
        if (RaizEspacial) {
            RaizEspacial = NULL;
        }
        
        Rectangulo bounds(x_min, y_min, x_max, y_max);
        RaizEspacial = new NodoEspacial(bounds);
        
        // Insertar todos los puntos
        for (size_t i = 0; i < puntos.size(); i++) {
            InsertarPunto(RaizEspacial, i, bounds, 0);
        }
    }
    
    void InsertarPunto(NodoEspacial* nodo, int idx_punto, const Rectangulo& bounds, int nivel) {
        if (nodo == NULL) return;
        
        // Si es hoja y tiene menos de 4 puntos o nivel muy profundo, añadir punto
        if (nodo->es_hoja && (nodo->indices_puntos.size() < 4 || nivel > 10)) {
            nodo->indices_puntos.push_back(idx_punto);
            return;
        }
        
        // Si no es hoja, dividir y crear hijos
        if (nodo->es_hoja && nodo->indices_puntos.size() >= 4 && nivel <= 10) {
            nodo->es_hoja = false;
            double midX = (bounds.x_min + bounds.x_max) / 2.0;
            double midY = (bounds.y_min + bounds.y_max) / 2.0;
            
            nodo->hijos[0] = new NodoEspacial(Rectangulo(bounds.x_min, bounds.y_min, midX, midY)); // SI
            nodo->hijos[1] = new NodoEspacial(Rectangulo(bounds.x_min, midY, midX, bounds.y_max)); // SD
            nodo->hijos[2] = new NodoEspacial(Rectangulo(midX, midY, bounds.x_max, bounds.y_max)); // ID
            nodo->hijos[3] = new NodoEspacial(Rectangulo(midX, bounds.y_min, bounds.x_max, midY)); // II
            
            // Redistribuir puntos existentes
            std::vector<int> puntos_anteriores = nodo->indices_puntos;
            nodo->indices_puntos.clear();
            
            for (int idx : puntos_anteriores) {
                InsertarPuntoEnHijo(nodo, idx);
            }
        }
        
        // Insertar nuevo punto
        InsertarPuntoEnHijo(nodo, idx_punto);
    }
    
    void InsertarPuntoEnHijo(NodoEspacial* nodo, int idx_punto) {
        const Punto& p = puntos[idx_punto];
        double midX = (nodo->bounds.x_min + nodo->bounds.x_max) / 2.0;
        double midY = (nodo->bounds.y_min + nodo->bounds.y_max) / 2.0;
        
        if (p.x <= midX && p.y <= midY && nodo->hijos[0]) {
            InsertarPunto(nodo->hijos[0], idx_punto, 
                         Rectangulo(nodo->bounds.x_min, nodo->bounds.y_min, midX, midY), 0);
        }
        else if (p.x <= midX && p.y > midY && nodo->hijos[1]) {
            InsertarPunto(nodo->hijos[1], idx_punto,
                         Rectangulo(nodo->bounds.x_min, midY, midX, nodo->bounds.y_max), 0);
        }
        else if (p.x > midX && p.y > midY && nodo->hijos[2]) {
            InsertarPunto(nodo->hijos[2], idx_punto,
                         Rectangulo(midX, midY, nodo->bounds.x_max, nodo->bounds.y_max), 0);
        }
        else if (p.x > midX && p.y <= midY && nodo->hijos[3]) {
            InsertarPunto(nodo->hijos[3], idx_punto,
                         Rectangulo(midX, nodo->bounds.y_min, nodo->bounds.x_max, midY), 0);
        }
    }

    int Cons(int xi, int yi, int xf, int yf, Nodo *&R)
    {
        int i, j;
        int Color = 0;
        for (i = xi; i <= xf; i++)
            for (j = yi; j <= yf; j++)
                Color += A[i][j];

        if (Color == 0)
            R = new Nodo(0);
        else if (Color == (xf - xi + 1) * (yf - yi + 1))
            R = new Nodo(1);
        else
        {
            R = new Nodo(2);
            int midX = (xi + xf) / 2;
            int midY = (yi + yf) / 2;
            Cons(xi, yi, midX, midY, R->SI);
            Cons(xi, midY + 1, midX, yf, R->SD);
            Cons(midX + 1, midY + 1, xf, yf, R->ID);
            Cons(midX + 1, yi, xf, midY, R->II);
        }
        return 0;
    }
    
public:
    // Consulta de rango rectangular
    void ConsultaRango(NodoEspacial* nodo, const Rectangulo& rango, std::vector<int>& resultados) {
        if (nodo == NULL) return;
        
        if (!nodo->bounds.intersecta(rango)) return;
        
        if (nodo->es_hoja) {
            for (int idx : nodo->indices_puntos) {
                if (idx >= 0 && idx < (int)puntos.size() && rango.contiene(puntos[idx])) {
                    resultados.push_back(idx);
                }
            }
        } else {
            for (int i = 0; i < 4; i++) {
                if (nodo->hijos[i]) {
                    ConsultaRango(nodo->hijos[i], rango, resultados);
                }
            }
        }
    }
    
    // Vecino más cercano
    void VecinoMasCercano(NodoEspacial* nodo, const Punto& objetivo, int& mejor_idx, double& mejor_dist) {
        if (nodo == NULL) return;
        
        // Pruning: si la distancia mínima al rectángulo es mayor que la mejor actual, saltar
        double dist_min_bounds = nodo->bounds.distancia_a_punto(objetivo);
        if (dist_min_bounds >= mejor_dist) return;
        
        if (nodo->es_hoja) {
            for (int idx : nodo->indices_puntos) {
                if (idx >= 0 && idx < (int)puntos.size()) {
                    double dist = objetivo.distancia(puntos[idx]);
                    if (dist < mejor_dist) {
                        mejor_dist = dist;
                        mejor_idx = idx;
                    }
                }
            }
        } else {
            // Ordenar hijos por distancia (heurística)
            std::vector<std::pair<double, int>> distancias_hijos;
            for (int i = 0; i < 4; i++) {
                if (nodo->hijos[i]) {
                    double dist = nodo->hijos[i]->bounds.distancia_a_punto(objetivo);
                    distancias_hijos.push_back({dist, i});
                }
            }
            std::sort(distancias_hijos.begin(), distancias_hijos.end());
            
            for (auto& p : distancias_hijos) {
                VecinoMasCercano(nodo->hijos[p.second], objetivo, mejor_idx, mejor_dist);
            }
        }
    }
    
    // Contar por atributo
    int ContarPorAtributo(NodoEspacial* nodo, int atributo_buscado, const Rectangulo* rango = NULL) {
        if (nodo == NULL) return 0;
        
        if (rango && !nodo->bounds.intersecta(*rango)) return 0;
        
        int count = 0;
        if (nodo->es_hoja) {
            for (int idx : nodo->indices_puntos) {
                if (idx >= 0 && idx < (int)puntos.size()) {
                    const Punto& p = puntos[idx];
                    if (p.atributo == atributo_buscado) {
                        if (!rango || rango->contiene(p)) {
                            count++;
                        }
                    }
                }
            }
        } else {
            for (int i = 0; i < 4; i++) {
                if (nodo->hijos[i]) {
                    count += ContarPorAtributo(nodo->hijos[i], atributo_buscado, rango);
                }
            }
        }
        return count;
    }

    std::string ArbolToString(Nodo *R)
    {
        if (R == NULL)
            return "";
        if (R->Info != 2)
            return std::to_string(R->Info);
        
        std::stringstream ss;
        ss << "2( "
           << ArbolToString(R->SI) << " "
           << ArbolToString(R->SD) << " "
           << ArbolToString(R->ID) << " "
           << ArbolToString(R->II) << " )";
        return ss.str();
    }
};

// --- Interfaz de la Biblioteca (API) para Python ---

QuadTree Q;
static char string_buffer[8192];
static std::vector<int> resultados_rango;
static std::vector<int> resultados_filtro;

extern "C"
{
    // === Funciones del QuadTree tradicional (matriz binaria) ===
    
    __declspec(dllexport) void init_grid(int n_size)
    {
        N = n_size;
        for (int i = 0; i < N; i++)
            for (int j = 0; j < N; j++)
                A[i][j] = 1;
    }

    __declspec(dllexport) void toggle_cell(int r, int c)
    {
        if (r >= 0 && r < N && c >= 0 && c < N)
            A[r][c] = 1 - A[r][c];
    }

    __declspec(dllexport) int get_cell_value(int r, int c)
    {
        if (r >= 0 && r < N && c >= 0 && c < N)
            return A[r][c];
        return -1;
    }

    __declspec(dllexport) void build_tree()
    {
        Q.Construir(0, 0, N - 1, N - 1);
    }

    __declspec(dllexport) const char* get_tree_string()
    {
        std::string tree_str = Q.ArbolToString(Q.Raiz);
        strncpy(string_buffer, tree_str.c_str(), sizeof(string_buffer) - 1);
        string_buffer[sizeof(string_buffer) - 1] = '\0';
        return string_buffer;
    }
    
    // === Funciones del QuadTree espacial (puntos/objetos) ===
    
    __declspec(dllexport) void clear_points()
    {
        puntos.clear();
        next_point_id = 0;
    }
    
    __declspec(dllexport) int add_point(double x, double y, int atributo)
    {
        int id = next_point_id++;
        puntos.push_back(Punto(x, y, atributo, id));
        return id;
    }
    
    __declspec(dllexport) void build_spatial_tree(double x_min, double y_min, double x_max, double y_max)
    {
        Q.ConstruirEspacial(x_min, y_min, x_max, y_max);
    }
    
    __declspec(dllexport) int query_range_count(double x_min, double y_min, double x_max, double y_max)
    {
        resultados_rango.clear();
        Rectangulo rango(x_min, y_min, x_max, y_max);
        Q.ConsultaRango(Q.RaizEspacial, rango, resultados_rango);
        return resultados_rango.size();
    }
    
    __declspec(dllexport) int* query_range_results()
    {
        if (resultados_rango.empty()) return NULL;
        return resultados_rango.data();
    }
    
    __declspec(dllexport) int find_nearest_neighbor(double x, double y)
    {
        Punto objetivo(x, y);
        int mejor_idx = -1;
        double mejor_dist = 1e10;
        
        Q.VecinoMasCercano(Q.RaizEspacial, objetivo, mejor_idx, mejor_dist);
        return mejor_idx;
    }
    
    __declspec(dllexport) int get_point_count()
    {
        return puntos.size();
    }
    
    __declspec(dllexport) double get_point_x(int idx)
    {
        if (idx >= 0 && idx < (int)puntos.size())
            return puntos[idx].x;
        return 0;
    }
    
    __declspec(dllexport) double get_point_y(int idx)
    {
        if (idx >= 0 && idx < (int)puntos.size())
            return puntos[idx].y;
        return 0;
    }
    
    __declspec(dllexport) int get_point_atributo(int idx)
    {
        if (idx >= 0 && idx < (int)puntos.size())
            return puntos[idx].atributo;
        return -1;
    }
    
    __declspec(dllexport) int count_by_attribute(int atributo, 
                                                  double x_min, double y_min, 
                                                  double x_max, double y_max)
    {
        Rectangulo rango(x_min, y_min, x_max, y_max);
        return Q.ContarPorAtributo(Q.RaizEspacial, atributo, &rango);
    }
    
    __declspec(dllexport) int filter_by_attribute(int atributo,
                                                   double x_min, double y_min,
                                                   double x_max, double y_max)
    {
        resultados_filtro.clear();
        Rectangulo rango(x_min, y_min, x_max, y_max);
        
        // Primero hacer consulta de rango
        resultados_rango.clear();
        Q.ConsultaRango(Q.RaizEspacial, rango, resultados_rango);
        
        // Filtrar por atributo
        for (int idx : resultados_rango) {
            if (idx >= 0 && idx < (int)puntos.size() && puntos[idx].atributo == atributo) {
                resultados_filtro.push_back(idx);
            }
        }
        return resultados_filtro.size();
    }
    
    __declspec(dllexport) int* filter_results()
    {
        if (resultados_filtro.empty()) return NULL;
        return resultados_filtro.data();
    }
}
