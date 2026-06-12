# AsiAIn - Ecosistema Nativo de Control Gestual por Visión Computacional

**Desarrollado por:** Karla Delia  
**Módulo:** Ingeniería de Interacción Humano-Computadora / Visión Artificial  
**Versión:** 1.0 (Proyecto 1)



## Descripción del Proyecto
**AsiAIn** es un sistema de control gestual híbrido desarrollado en Python que permite interactuar de forma nativa con el sistema operativo de la computadora utilizando una cámara web convencional, eliminando la necesidad de hardware periférico especializado. 

El núcleo lógico integra técnicas de visión de computadora para el procesamiento matricial de fotogramas, reconocimiento tridimensional de puntos clave en la mano y traducción de coordenadas de píxeles al espacio físico del monitor. Su principal innovación radica en un **algoritmo de scroll bidireccional proporcional continuo**, el cual modela la física de desplazamiento de pantallas táctiles basado en la aceleración y distancia recorrida por la mano en el aire.



## Arquitectura y Diagramas de Flujo

### 1. Diagrama de Flujo del Algoritmo Lógico
Este gráfico detalla cómo opera secuencialmente el bucle de visión, desde la captura del fotograma en bruto hasta la toma de decisiones basada en condicionales geométricas binarias o vectoriales para el scroll.

```mermaid
graph TD
    A([Inicio: Frame de Cámara Web]) --> B[Invertir Espejo / cv2.flip]
    B --> C[Detectar Mano y Puntos Clave / cvzone]
    C --> D{¿Se detectó mano?}
    
    %% Rama No detectó mano
    D -- No --> E[Refrescar Interfaz con Frame Limpio]
    E --> A
    
    %% Rama Sí detectó mano
    D -- Sí --> F[Dibujar Recuadro de Interacción y Marca de Agua by Karla Delia]
    F --> G[Extraer Landmarks e Identificar Dedos Levantados]
    
    %% Evaluaciones Lógicas
    G --> H{¿Dedos == 1,1,1,1,1?}
    
    %% Lógica de Scroll Continuo
    H -- Sí: Mano Abierta --> I{¿haciendo_scroll == True?}
    I -- No --> J[Establecer Anclaje: y_inicial_scroll = y_centro_mano]
    J --> K[haciendo_scroll = True]
    I -- Sí --> L[Calcular: desplazamiento_y = y_inicial_scroll - y_centro_mano]
    K --> L
    L --> M{¿abs desplazamiento_y > 15?}
    M -- Sí --> N[Calcular Fuerza de Scroll e Inyectar con PyAutoGUI]
    M -- No --> O[Mantener Scroll en Neutro]
    N --> P[Actualizar Estado en GUI]
    O --> P
    
    %% Lógica de Cursor y Acciones Discretas
    H -- No --> Q[haciendo_scroll = False]
    Q --> R{¿Gesto de Navegación / Pinza?}
    
    R -- Sí: Cursor/Clic --> S[Mapear Coordenadas con np.interp e Inyectar PyAutoGUI]
    R -- No: Gesto Discreto --> T[Consultar Mapeo: procesar_dedos_proyecto1]
    
    T --> U{¿Coincide Gesto e Intervalo > 1.2s?}
    U -- Sí --> V[Ejecutar Comando del Sistema: Ctrl+C, Ctrl+V, Enter, etc.]
    U -- No --> W[Ignorar Comando Temporalmente]
    
    S --> P
    V --> P
    W --> P
    P --> A






    graph COL
    subgraph Capa_Usuario [Interfaz de Usuario - CustomTkinter]
        A[Ventana Principal: AsiAInGUI]
        B[Panel Lateral de Comandos]
        C[Etiqueta de Estado Dinámica]
        D[Pantalla de Video: Label con CTkImage]
    end

    subgraph Capa_Concurrencia [Gestión de Hilos Asíncronos]
        E[Hilo Principal / Main Thread]
        F[Hilo Secundario / threading.Thread]
    end

    subgraph Capa_Procesamiento [Módulo de Visión de Computadora]
        G[Captura de Video: cv2.VideoCapture]
        H[Procesamiento Gráfico: HandDetector]
        I[Inyección de Comandos: PyAutoGUI]
    end

    %% Flujo de Arranque
    A -->|Clic Activar Visión| E
    E -->|Instancia e Inicia daemon=True| F
    
    %% Ciclo de Trabajo del Hilo de Visión
    F -->|Lee Streams de Hardware| G
    G -->|Pasa Matrices BGR| H
    H -->|Modifica Coordenadas Físicas| I
    
    %% Sincronización Segura de Interfaz
    H -->|Convierte Frame a RGB e ImagePIL| F
    F -->|Invocación Asíncrona: .after 10ms| D
    I -->|Actualiza Diagnóstico| C


    ---

## Sustento Matemático y Modelado del Sistema

El núcleo de **AsiAIn** no depende de heurísticas empíricas, sino de la aplicación de modelos matemáticos vectoriales y de geometría analítica en espacio euclidiano bidimensional ($R^2$). A continuación, se detallan las ecuaciones que gobiernan el sistema:

### 1. Interpolación Lineal y Mapeo de Coordenadas ($R^2 \to R^2$)
La resolución matricial del fotograma capturado por la cámara web ($640 \times 480$ px) es diferente a la resolución nativa del monitor del sistema operativo ($X_{monitor} \times Y_{monitor}$). Para trasladar la posición del dedo índice de forma homogénea e incluir un margen de holgura perimetral, se aplica una función de **interpolación lineal acotada**:

Dado un punto de entrada de la falange $x \in [x_{min}, x_{max}]$, su proyección en la pantalla $X_{screen}$ se calcula mediante la razón geométrica:

$$X_{screen} = f(x) = \left( \frac{x - x_{min}}{x_{max} - x_{min}} \right) \cdot (X_{monitor} - 0) + 0$$

Para evitar el desbordamiento del cursor fuera de los límites de la pantalla (*Out of Bounds*), el resultado se somete a una función de restricción (*clamping*):

$$\text{Posición Final } X = \max(0, \min(X_{monitor} - 1, X_{screen}))$$

Este mismo modelo se replica para el eje de las ordenadas ($Y$).

### 2. Métrica de Distancia Euclidiana para la Detección de Pinzas (Clicks)
Para disparar un evento de Clic Izquierdo o Doble Clic de manera discreta, el sistema evalúa constantemente la proximidad entre los nodos topológicos del pulgar ($L_4$) y el índice ($L_8$). Esta condición se calcula utilizando la **distancia euclidiana** entre dos vectores de posición en el plano:

$$\vec{P}_{pulgar} = (x_4, y_4), \quad \vec{P}_{indice} = (x_8, y_8)$$

$$d(\vec{P}_{pulgar}, \vec{P}_{indice}) = \sqrt{(x_8 - x_4)^2 + (y_8 - y_4)^2}$$

El software procesa esto de forma binaria aplicando un umbral crítico ($\theta$):

$$f(\text{Gesto}) = \begin{cases} 
1 & \text{si } d(\vec{P}_{pulgar}, \vec{P}_{indice}) \le 30 \text{ px} \quad (\text{Pinza Cerrada / Click}) \\ 
0 & \text{si } d(\vec{P}_{pulgar}, \vec{P}_{indice}) > 35 \text{ px} \quad (\text{Pinza Abierta / Navegación}) 
\end{cases}$$

### 3. Modelo de Cálculo Discreto para el Scroll Bidireccional Proporcional
A diferencia de los comandos estáticos, el scroll se comporta como una variable física continua. El sistema toma como punto de referencia el origen de la mano abierta mediante el landmark central del metacarpio ($L_9$), registrando su posición en el tiempo inicial $t_0$:

$$y_{anclaje} = y_9(t_0)$$

Para cualquier fotograma en el tiempo consecutivo $t_i$, se calcula el **vector de desplazamiento instantáneo** ($\Delta y$):

$$\Delta y = y_{anclaje} - y_9(t_i)$$

La fuerza e inercia del scroll inyectada al sistema operativo es directamente proporcional a la magnitud del desplazamiento y escalada por una constante de sensibilidad ($\alpha = 1.2$), sujeta a una zona muerta ($\epsilon = 15\text{ px}$) diseñada para filtrar el ruido y el temblor natural de la mano (*shaking*):

$$\text{Fuerza del Scroll} = \begin{cases} 
\lfloor \Delta y \cdot \alpha \rfloor & \text{si } |\Delta y| > 15 \\ 
0 & \text{si } |\Delta y| \le 15 
\end{cases}$$

* Donde un valor resultante de $\text{Fuerza del Scroll} > 0$ genera un desplazamiento hacia arriba ($\uparrow$) y un valor $< 0$ genera un desplazamiento hacia abajo ($\downarrow$).



---





# AsiAIn - Ecosistema Nativo de Control Gestual por Visión Computacional

**Desarrollado por:** Karla Delia  
**Módulo:** Ingeniería de Interacción Humano-Computadora / Visión Artificial  
**Versión:** 1.0 (Proyecto 1)

---

## 📌 Descripción del Proyecto
**AsiAIn** es un sistema de control gestual híbrido desarrollado en Python que permite interactuar de forma nativa con el sistema operativo de la computadora utilizando una cámara web convencional, eliminando la necesidad de hardware periférico especializado. 

El núcleo lógico integra técnicas de visión de computadora para el procesamiento matricial de fotogramas, reconocimiento tridimensional de puntos clave en la mano y traducción de coordenadas de píxeles al espacio físico del monitor. Su principal innovación radica en un **algoritmo de scroll bidireccional proporcional continuo**, el cual modela la física de desplazamiento de pantallas táctiles basado en la aceleración y distancia recorrida por la mano en el aire.

---

## 📊 Arquitectura y Diagramas de Flujo

### 1. Diagrama de Flujo del Algoritmo Lógico
Este gráfico detalla cómo opera secuencialmente el bucle de visión, desde la captura del fotograma en bruto hasta la toma de decisiones basada en condicionales geométricas binarias o vectoriales para el scroll.
```mermaid
graph TD
    A([Inicio: Frame de Cámara Web]) --> B[Invertir Espejo / cv2.flip]
    B --> C[Detectar Mano y Puntos Clave / cvzone]
    C --> D{¿Se detectó mano?}
    
    %% Rama No detectó mano
    D -- No --> E[Refrescar Interfaz con Frame Limpio]
    E --> A
    
    %% Rama Sí detectó mano
    D -- Sí --> F[Dibujar Recuadro de Interacción y Marca de Agua by Karla Delia]
    F --> G[Extraer Landmarks e Identificar Dedos Levantados]
    
    %% Evaluaciones Lógicas
    G --> H{¿Dedos == 1,1,1,1,1?}
    
    %% Lógica de Scroll Continuo
    H -- Sí: Mano Abierta --> I{¿haciendo_scroll == True?}
    I -- No --> J[Establecer Anclaje: y_inicial_scroll = y_centro_mano]
    J --> K[haciendo_scroll = True]
    I -- Sí --> L[Calcular: desplazamiento_y = y_inicial_scroll - y_centro_mano]
    K --> L
    L --> M{¿abs desplazamiento_y > 15?}
    M -- Sí --> N[Calcular Fuerza de Scroll e Inyectar con PyAutoGUI]
    M -- No --> O[Mantener Scroll en Neutro]
    N --> P[Actualizar Estado en GUI]
    O --> P
    
    %% Lógica de Cursor y Acciones Discretas
    H -- No --> Q[haciendo_scroll = False]
    Q --> R{¿Gesto de Navegación / Pinza?}
    
    R -- Sí: Cursor/Clic --> S[Mapear Coordenadas con np.interp e Inyectar PyAutoGUI]
    R -- No: Gesto Discreto --> T[Consultar Mapeo: procesar_dedos_proyecto1]
    
    T --> U{¿Coincide Gesto e Intervalo > 1.2s?}
    U -- Sí --> V[Ejecutar Comando del Sistema: Ctrl+C, Ctrl+V, Enter, etc.]
    U -- No --> W[Ignorar Comando Temporalmente]
    
    S --> P
    V --> P
    W --> P
    P --> A
```

### 2. Diagrama de Arquitectura Multihilo (Gestión Concurrente)
Para evitar que la Interfaz Gráfica de Usuario (GUI) sufra congelamientos (*Not Responding*) debido al procesamiento intensivo de video en tiempo real, el sistema implementa un modelo concurrente asíncrono. El procesamiento de imágenes se delega a un hilo demonio (*Worker Thread*), sincronizando la salida con la interfaz mediante temporizaciones internas de bajo impacto.

```mermaid
graph COL
    subgraph Capa_Usuario [Interfaz de Usuario - CustomTkinter]
        A[Ventana Principal: AsiAInGUI]
        B[Panel Lateral de Comandos]
        C[Etiqueta de Estado Dinámica]
        D[Pantalla de Video: Label con CTkImage]
    end

    subgraph Capa_Concurrencia [Gestión de Hilos Asíncronos]
        E[Hilo Principal / Main Thread]
        F[Hilo Secundario / threading.Thread]
    end

    subgraph Capa_Procesamiento [Módulo de Visión de Computadora]
        G[Captura de Video: cv2.VideoCapture]
        H[Procesamiento Gráfico: HandDetector]
        I[Inyección de Comandos: PyAutoGUI]
    end

    %% Flujo de Arranque
    A -->|Clic Activar Visión| E
    E -->|Instancia e Inicia daemon=True| F
    
    %% Ciclo de Trabajo del Hilo de Visión
    F -->|Lee Streams de Hardware| G
    G -->|Pasa Matrices BGR| H
    H -->|Modifica Coordenadas Físicas| I
    
    %% Sincronización Segura de Interfaz
    H -->|Convierte Frame a RGB e ImagePIL| F
    F -->|Invocación Asíncrona: .after 10ms| D
    I -->|Actualiza Diagnóstico| C
```

---

## 📐 Sustento Matemático y Modelado del Sistema

El núcleo de **AsiAIn** no depende de heurísticas empíricas, sino de la aplicación de modelos matemáticos vectoriales y de geometría analítica en espacio euclidiano bidimensional ($R^2$). A continuación, se detallan las ecuaciones que gobiernan el sistema:

### 1. Interpolación Lineal y Mapeo de Coordenadas ($R^2 \to R^2$)
La resolución matricial del fotograma capturado por la cámara web ($640 \times 480$ px) es diferente a la resolución nativa del monitor del sistema operativo ($X_{monitor} \times Y_{monitor}$). Para trasladar la posición del dedo índice de forma homogénea e incluir un margen de holgura perimetral, se aplica una función de **interpolación lineal acotada**:

Dado un punto de entrada de la falange $x \in [x_{min}, x_{max}]$, su proyección en la pantalla $X_{screen}$ se calcula mediante la razón geométrica:

$$X_{screen} = f(x) = \left( \frac{x - x_{min}}{x_{max} - x_{min}} \right) \cdot (X_{monitor} - 0) + 0$$

Para evitar el desbordamiento del cursor fuera de los límites de la pantalla (*Out of Bounds*), el resultado se somete a una función de restricción (*clamping*):

$$\text{Posición Final } X = \max(0, \min(X_{monitor} - 1, X_{screen}))$$

Este mismo modelo se replica para el eje de las ordenadas ($Y$).

### 2. Métrica de Distancia Euclidiana para la Detección de Pinzas (Clicks)
Para disparar un evento de Clic Izquierdo o Doble Clic de manera discreta, el sistema de visión evalúa constantemente la proximidad entre los nodos topológicos del pulgar ($L_4$) y el índice ($L_8$). Esta condición se calcula utilizando la **distancia euclidiana** entre dos vectores de posición en el plano:

$$\vec{P}_{pulgar} = (x_4, y_4), \quad \vec{P}_{indice} = (x_8, y_8)$$

$$d(\vec{P}_{pulgar}, \vec{P}_{indice}) = \sqrt{(x_8 - x_4)^2 + (y_8 - y_4)^2}$$

El software procesa esto de forma binaria aplicando un umbral crítico ($\theta$):

$$f(\text{Gesto}) = \begin{cases} 
1 & \text{si } d(\vec{P}_{pulgar}, \vec{P}_{indice}) \le 30 \text{ px} \quad (\text{Pinza Cerrada / Click}) \\ 
0 & \text{si } d(\vec{P}_{pulgar}, \vec{P}_{indice}) > 35 \text{ px} \quad (\text{Pinza Abierta / Navegación}) 
\end{cases}$$

### 3. Modelo de Cálculo Discreto para el Scroll Bidireccional Proporcional
A diferencia de los comandos estáticos, el scroll se comporta como una variable física continua. El sistema toma como punto de referencia el origen de la mano abierta mediante el landmark central del metacarpio ($L_9$), registrando su posición en el tiempo inicial $t_0$:

$$y_{anclaje} = y_9(t_0)$$

Para cualquier fotograma en el tiempo consecutivo $t_i$, se calcula el **vector de desplazamiento instantáneo** ($\Delta y$):

$$\Delta y = y_{anclaje} - y_9(t_i)$$

La fuerza e inercia del scroll inyectada al sistema operativo es directamente proporcional a la magnitud del desplazamiento y escalada por una constante de sensibilidad ($\alpha = 1.2$), sujeta a una zona muerta ($\epsilon = 15\text{ px}$) diseñada para filtrar el ruido y el temblor natural de la mano (*shaking*):

$$\text{Fuerza del Scroll} = \begin{cases} 
\lfloor \Delta y \cdot \alpha \rfloor & \text{si } |\Delta y| > 15 \\ 
0 & \text{si } |\Delta y| \le 15 
\end{cases}$$

* Donde un valor resultante de $\text{Fuerza del Scroll} > 0$ genera un desplazamiento hacia arriba ($\uparrow$) y un valor $< 0$ genera un desplazamiento hacia abajo ($\downarrow$).

---

## 🛠️ Tecnologías Utilizadas
El ecosistema tecnológico se compone exclusivamente de librerías nativas y de código abierto orientadas a ingeniería de software de alta eficiencia:
* **Python 3.13+**: Lenguaje de programación base.
* **OpenCV (opencv-python)**: Captura de flujos multimedia en bruto, manipulación de matrices BGR y renderizado de la firma digital.
* **MediaPipe & CVZone**: Algoritmos matemáticos predictivos para la segmentación topológica de la mano y estados de flexión de las falanges.
* **PyAutoGUI**: Inyección de bajo nivel a las APIs de eventos de hardware del kernel de Windows (ratón y teclado).
* **CustomTkinter & Pillow**: Renderizado de la UI/UX oscura con diseño industrial moderno y manejo de texturas de video dinámicas.

---





##  Manual Técnico de Despliegue y Gestión de Dependencias

Para que el núcleo de **AsiAIn** pueda interactuar con el hardware de video y los controladores del sistema operativo de forma nativa, requiere de un stack de dependencias externas. A continuación, se detalla el procedimiento de preparación del entorno paso a paso.

### 1. Inicialización de la Terminal en la Ruta Correcta
Antes de ejecutar cualquier comando de instalación, es indispensable garantizar que la terminal (PowerShell o Command Prompt) se encuentre apuntando al directorio raíz donde reside el archivo `completo.py`.

```bash
cd "C:\Users\HP\Desktop\AsiAIn 10señasprogramadas"
```

### 2. Desglose e Instalación del Stack Tecnológico
El comando de instalación automatizado utiliza el gestor de paquetes de Python (`pip`). Ejecuta la siguiente línea en la consola para descargar e indexar las librerías necesarias:

```bash
pip install customtkinter cvzone opencv-python pillow pyautogui numpy
```

#### Justificación Técnico-Científica de las Librerías Instaladas:
* **`opencv-python`**: Biblioteca de visión artificial encargada de abrir el stream de la cámara web, decodificar los fotogramas de video en tiempo real como matrices numéricas (BGR) e inyectar la firma digital con tu marca de agua.
* **`cvzone`**: Envoltura (*wrapper*) de alta eficiencia basada en **MediaPipe** de Google. Se encarga del procesamiento matemático avanzado para localizar los 21 puntos clave tridimensionales (landmarks) de la mano en milisegundos.
* **`customtkinter`**: Evolución moderna del entorno gráfico nativo de Python (`tkinter`). Proporciona los widgets oscuros estilizados, esquinas redondeadas y el soporte de escalado visual para la interfaz de AsiAIn.
* **`pyautogui`**: Módulo de automatización gráfica que interactúa directamente con las APIs del sistema operativo Windows, permitiendo simular físicamente eventos del teclado y del ratón (movimiento del cursor, clics y scroll).
* **`pillow` (PIL)**: Motor de procesamiento de imágenes que actúa como puente crítico, transformando las matrices de video puras de OpenCV a texturas gráficas compatibles con la pantalla de CustomTkinter.
* **`numpy`**: Biblioteca de cómputo científico utilizada por OpenCV y PyAutoGUI para realizar las operaciones algebraicas de interpolación de coordenadas de forma veloz.

---

### Resolución de Problemas Frecuentes (Troubleshooting)

Al desplegar software de visión artificial en Windows, suelen ocurrir ciertos conflictos de entorno. Aquí se detalla cómo solucionarlos:

#### Caso A: El comando `pip` o `python` no se reconoce en la terminal
* **Síntoma:** Al escribir el comando sale el error: *'pip' is not recognized as an internal or external command*.
* **Solución:** Vuelve a ejecutar el instalador descargado de Python, selecciona la opción **"Modify"** (Modificar) y asegúrate de marcar con una palomita la casilla que dice **"Add Python to PATH"**.

#### Caso B: Conflicto de Permisos en Windows
* **Síntoma:** La terminal arroja un error largo en letras rojas que dice *WARNING: The scripts are installed in a folder which is not on PATH* o fallas de denegación de acceso.
* **Solución:** Fuerza la instalación local restringida al espacio de usuario agregando el parámetro `--user`:
  ```bash
  pip install --user customtkinter cvzone opencv-python pillow pyautogui numpy
  ```

#### Caso C: El script se cierra inmediatamente al ejecutarlo
* **Síntoma:** Escribes `python completo.py` y la ventana nunca aparece ni muestra errores en pantalla.
* **Solución:** Instala el módulo complementario de detección de apariencia escribiendo:
  ```bash
  pip install darkdetect
  ```

---

## 🎮 Mapa de Comandos Gestuales (Mapeo de Control)

El sistema decodifica las combinaciones binarias de los dedos mapeando 10 funciones discretas y continuas esenciales:

1. **Navegación del Cursor:** Dedo índice completamente levantado (dentro de la zona de interacción verde).
2. **Clic Izquierdo:** Cierre de pinza milimétrico entre el dedo pulgar y el índice (distancia $\le 30$ píxeles).
3. **Clic Derecho:** Dedo pulgar extendido de forma aislada.
4. **Doble Clic:** Gesto geométrico en forma de "L" (Pulgar e Índice desplegados al mismo tiempo).
5. **Scroll Dinámico Total:** Mano completamente abierta. Mover la mano arriba o abajo desplaza proporcionalmente el scroll al ritmo y velocidad física real.
6. **Freno de Scroll (Neutro):** Puño cerrado. Actúa como embrague mecánico deteniendo cualquier inercia de scroll.
7. **Presionar Enter:** Gesto de victoria (Índice y medio levantados).
8. **Retroceder / Backspace:** Dedo meñique desplegado de forma individual.
9. **Copiar (Ctrl + C):** Tres dedos levantados de forma simultánea.
10. **Pegar (Ctrl + V):** Cuatro dedos levantados de forma simultánea.