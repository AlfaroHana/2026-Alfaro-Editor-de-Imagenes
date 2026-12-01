# Editor de imágenes

Aplicación de escritorio para **Windows** desarrollada en **Python** con **Tkinter (ttk)** y **Pillow (PIL)** que permite abrir imágenes, aplicar transformaciones, filtros, binarización y ajustes de color, previsualizar cambios antes de confirmarlos, gestionar un historial de edición y enviar la imagen resultante por correo electrónico.

---

## Características principales

- Apertura de imágenes **JPEG**, **PNG** y **BMP**.
- Vista previa centrada y ajustable.
- Ajustes de **brillo**, **contraste** y **saturación**.
- Transformaciones: **rotación**, **volteo** y **recorte**.
- Filtros: **desenfoque**, **nitidez**, **detección de bordes** y **negativo**.
- Conversión a **escala de grises** y **binarización**.
- Historial con funciones de **deshacer** y **rehacer**.
- Guardado en **JPEG**, **PNG** o **BMP**.
- Envío de la imagen procesada mediante **Gmail SMTP**.
- **Compresión automática** antes de adjuntar archivos mayores de **25 MB**.
- **Sonido de confirmación** para algunas operaciones exitosas.

---

## Interfaz gráfica

La interfaz utiliza **Tkinter** y tiene una ventana principal de **1180 × 780 píxeles**.

Incluye:

- **Barra superior** con los botones **Deshacer**, **Rehacer**, **Recortar con mouse** y **Enviar por correo**.
- Un **área central de vista previa**.
- Un **panel lateral** para ajustar el **brillo**, el **contraste** y la **saturación**.
- **Menús** para:
  - Abrir, guardar y enviar imágenes.
  - Recortar, rotar y voltear.
  - Aplicar escala de grises y binarización.
  - Aplicar filtros.
- Una **paleta de colores claros** con tonos verdes, blanco y menta.
- Una **ventana independiente** para configurar y enviar el correo.
- Indicadores y mensajes mediante **cuadros de diálogo**.
- **Vista previa antes y después** para confirmación de la mayoría de las modificaciones.

El código es compatible principalmente con **Windows** porque utiliza **`winsound`** para reproducir el archivo **`ring.wav`**.

---

## Instalación y ejecución

### Requisitos para ejecutar el código fuente

Se recomienda **Python 3.10** o una versión posterior.

Las dependencias principales son:

```text
Pillow
```

No es necesario instalar **Tkinter** por separado en distribuciones normales de **Python** para **Windows**, ya que se incluye con la instalación oficial.

### 1. Clonar el repositorio

```bash
git clone [https://github.com/AlfaroHana/2026-Alfaro-Editor-de-Imagenes.git](https://github.com/AlfaroHana/2026-Alfaro-Editor-de-Imagenes.git)
cd 2026-Alfaro-Editor-de-Imagenes
```

### 2. Crear un entorno virtual

```bash
python -m venv .venv
```

Activarlo en **Windows**:

```bash
.venv\Scripts\activate
```

### 3. Instalar líberia "Pillow"

```bash
python -m pip install --upgrade pip
python -m pip install Pillow
```

### 4. Ejecutar la aplicación

```bash
python "Editor de Imagenes.py"
```

La aplicación busca **`ring.wav`** en el directorio del programa o dentro del directorio temporal generado por **PyInstaller**. Si el sonido no se encuentra, la edición continuará funcionando.

### Ejecutar el archivo .exe

- Descarga **`Editor de Imagenes.exe`** desde el repositorio.
- Coloca el archivo en una carpeta accesible.
- Ejecuta doble clic sobre **`Editor de Imagenes.exe`**.
- Si **Windows** muestra una advertencia de seguridad, selecciona **Más información** y después **Ejecutar de todas formas** solo si confías en el origen del archivo.

El ejecutable ya incluye las bibliotecas necesarias dentro de su paquete. Sin embargo, algunas funciones pueden requerir acceso a la red y permisos normales para leer, guardar o adjuntar archivos.

---

## Configuración del correo

La aplicación utiliza **Gmail** a través de **SMTP SSL** en:

```text
Servidor: smtp.gmail.com
Puerto: 465
```

### Contraseña de aplicación

Se requiere una **contraseña de aplicación de Google**, no la contraseña habitual de la cuenta.

Para obtenerla:

- Accede a tu cuenta de **Google**.
- Activa la **verificación en dos pasos**.
- Abre el apartado **Contraseña de aplicaciones**.
- Crea una contraseña para una aplicación llamada, por ejemplo, **Editor de Imágenes**.
- Copia la contraseña generada.

### Variables de entorno

La aplicación reconoce estas variables:

```text
VERDANT_EMAIL
VERDANT_EMAIL_APP_PASSWORD
```

- **`VERDANT_EMAIL`**: cuenta **Gmail** que enviará el correo.
- **`VERDANT_EMAIL_APP_PASSWORD`**: contraseña de aplicación.

### Configuración temporal en PowerShell

```powershell
$env:VERDANT_EMAIL="tu-correo@gmail.com"
$env:VERDANT_EMAIL_APP_PASSWORD="tu-contraseña-de-aplicación"
python "Editor de Imagenes.py"
```

### Configuración permanente en Windows

Ejecuta en **PowerShell**:

```powershell
[Environment]::SetEnvironmentVariable(
    "VERDANT_EMAIL",
    "tu-correo@gmail.com",
    "User"
)

[Environment]::SetEnvironmentVariable(
    "VERDANT_EMAIL_APP_PASSWORD",
    "tu-contraseña-de-aplicación",
    "User"
)
```

Cierra y vuelve a abrir la aplicación después de configurarlas.

En la ventana de correo, activa **Usar correo predeterminado del sistema** para utilizar estas variables.

### Uso manual

También es posible desactivar **Usar correo predeterminado del sistema** y escribir directamente:

- Tu correo de **Gmail**.
- La **contraseña de aplicación**.
- El correo del **destinatario**.
- El **asunto**.
- El **mensaje**.

---

## Guía de uso

### 1. Abrir una imagen

- Selecciona **Archivo → Abrir imagen...**.
- Busca un archivo.
- Selecciona una imagen **JPEG**, **PNG** o **BMP**.
- Confirma con **Abrir**.

La imagen original se guarda internamente y la versión actual se muestra en la vista previa.

### 2. Ajustar brillo, contraste y saturación

- Mueve los deslizadores de:
  - **Brillo**.
  - **Contraste**.
  - **Saturación**.
- Observa el resultado en tiempo real.
- Selecciona **Aplicar ajustes** para incorporarlos al historial.
- Selecciona **Restablecer** para cancelar los cambios.

Los ajustes se toman a partir de la imagen correspondiente al estado actual del historial.

### 3. Recortar con el mouse

- Abre una imagen.
- Selecciona **Recortar con mouse**.
- Pulsa y arrastra sobre la vista previa.
- Suelta el botón del mouse.
- Confirma o cancela la vista previa.

El área seleccionada debe tener más de **10 píxeles** de ancho y alto.

### 4. Recortar por coordenadas

- Abre el menú **Editar**.
- Selecciona **Recortar por Coordenadas...**.
- Introduce los valores como:

```text
x1,y1,x2,y2
```

Ejemplo:

```text
100,50,800,600
```

Las coordenadas deben encontrarse dentro de las dimensiones reales de la imagen.

### 5. Rotar o voltear una imagen

En el menú **Editar**, selecciona:

- **Rotar 90° izquierda**.
- **Rotar 90° derecha**.
- **Rotar 180°**.
- **Voltear horizontal**.
- **Voltear vertical**.

Se muestra una vista previa antes de aplicar el cambio.

### 6. Aplicar filtros

En el menú **Filtros**, selecciona:

- **Desenfoque**.
- **Nitidez**.
- **Detección de bordes**.
- **Negativo**.

Después de visualizar el antes y después:

- Selecciona **Confirmar** para guardar el cambio.
- Selecciona **Cancelar** para mantener la imagen sin modificar.

### 7. Convertir a escala de grises

- Selecciona **Imagen → Convertir a Escala de Grises**.
- Revisa la vista previa.
- Confirma el cambio.

### 8. Binarizar una imagen

- Selecciona **Imagen → Binarizar (Blanco y Negro)...**.
- Introduce un valor entre **0 y 255**.
- Los píxeles superiores al umbral se vuelven **blancos**.
- Los píxeles iguales o inferiores al umbral se vuelven **negros**.
- Confirma la vista previa.

### 9. Deshacer y rehacer

- Selecciona **↶ Deshacer** o **Editar → Deshacer** para volver al estado anterior.
- Selecciona **↷ Rehacer** o **Editar → Rehacer** para recuperar una modificación.

Al crear una nueva modificación después de deshacer, se elimina el historial de estados posteriores.

### 10. Guardar una imagen

- Selecciona **Archivo → Guardar como...**.
- Elige una carpeta.
- Introduce un nombre.
- Selecciona **PNG**, **JPEG** o **BMP**.
- Confirma.

Las imágenes con canal de transparencia se convierten a **fondo blanco** cuando se guardan en **JPEG**.

### 11. Enviar una imagen por correo

- Abre una imagen.
- Selecciona **Archivo → Enviar por Correo...** o **Enviar por correo**.
- Elige si usarás las variables de entorno o introducirás las credenciales manualmente.
- Selecciona un contacto o escribe un destinatario.
- Introduce el asunto.
- Modifica el mensaje si es necesario.
- Selecciona **ENVIAR**.

---

## Descripción de las funciones principales

| Función | Descripción |
| :--- | :--- |
| `resource_path()` | Obtiene rutas compatibles con ejecución normal y con el ejecutable generado por **PyInstaller**. |
| `reproducir_sonido_exito()` | Reproduce **`ring.wav`** de forma asincrónica después de ciertas operaciones. |
| `_hay_imagen()` | Comprueba si existe una imagen cargada y muestra una advertencia si no la hay. |
| `_crear_menu()` | Crea los menús **Archivo**, **Editar**, **Imagen**, **Filtros** y **Ayuda**. |
| `_crear_interfaz()` | Construye los paneles, botones, vista previa y controles de ajuste. |
| `_configurar_estilos()` | Configura colores, tipografías y estilos visuales de **Tkinter**. |
| `abrir_imagen()` | Abre y valida la imagen seleccionada. Solo acepta **JPEG**, **PNG** y **BMP**. |
| `guardar_como()` | Guarda la imagen actual en **PNG**, **JPEG** o **BMP**. Convierte transparencias según sea necesario. |
| `actualizar_vista()` | Redimensiona la imagen para mostrarla en el canvas sin modificar sus dimensiones originales. |
| `registrar_cambio()` | Añade una imagen modificada al historial y actualiza los botones disponibles. |
| `actualizar_estado_botones()` | Habilita o deshabilita acciones según la imagen cargada y el historial. |
| `deshacer()` | Retrocede al estado anterior del historial. |
| `rehacer()` | Avanza al siguiente estado del historial. |
| `previsualizar_accion()` | Abre una ventana con la imagen original y la imagen modificada. |
| `confirmar_ajustes()` | Confirma los ajustes temporales de **brillo**, **contraste** y **saturación**. |
| `cancelar_ajustes()` | Descarta los ajustes temporales. |
| `en_cambio_slider()` | Actualiza temporalmente la vista previa mientras se mueve un deslizador. |
| `alternar_modo_recorte()` | Activa o desactiva el modo de selección con el mouse. |
| `on_mouse_press()` | Registra el punto inicial del recorte. |
| `on_mouse_drag()` | Actualiza el rectángulo de selección sobre el canvas. |
| `on_mouse_release()` | Convierte la selección visual a coordenadas reales y abre la vista previa. |
| `recortar_por_coordenadas()` | Solicita coordenadas y recorta según el tamaño real de la imagen. |
| `rotar_izquierda()` | Rota la imagen **90 grados** en sentido izquierdo. |
| `rotar_derecha()` | Rota la imagen **90 grados** en sentido derecho. |
| `rotar_180()` | Rota la imagen **180 grados**. |
| `voltear_horizontal()` | Invierte la imagen horizontalmente. |
| `voltear_vertical()` | Invierte la imagen verticalmente. |
| `convertir_escala_grises()` | Convierte la imagen a escala de grises. |
| `binarizar_imagen()` | Convierte la imagen a blanco y negro según un umbral. |
| `aplicar_desenfoque()` | Aplica el filtro básico de desenfoque de **Pillow**. |
| `aplicar_nitidez()` | Mejora la nitidez multiplicando su intensidad por **2**. |
| `aplicar_deteccion_bordes()` | Aplica el filtro **`FIND_EDGES`**. |
| `aplicar_negativo_con_preview()` | Invierte los canales de color y preserva la transparencia cuando existe. |
| `abrir_ventana_correo()` | Abre la interfaz de envío por correo. |
| `validar_email()` | Comprueba que el remitente y destinatario tengan formato de correo válido. |
| `enviar_email()` | Comprime, adjunta y envía la imagen mediante **Gmail SMTP**. |

---

## Prueba de envío por correo y límite de 25 MB

El envío utiliza **`smtplib.SMTP_SSL`** con **Gmail**. La aplicación:

- Convierte la imagen procesada a **JPEG**.
- Combina transparencias sobre **fondo blanco**.
- Guarda temporalmente la imagen como **`temp_envio_imagen.jpg`**.
- Añade el archivo como adjunto **JPEG**.
- Envía el correo mediante autenticación **SMTP**.
- Elimina el archivo temporal al finalizar.

### Resolución del límite de 25 MB

El servidor de correo **Gmail** presenta un límite de aproximadamente **25 MB** para el mensaje completo. Para evitarlo, el programa aplica una estimación conservadora:

```python
while os.path.getsize(temp_filename) * 1.35 > 25 * 1024 * 1024:
```

La compresión funciona en dos pasos:

- Reduce la calidad **JPEG** en intervalos de **10**, desde **95** hasta **10**.
- Si todavía supera el límite, reduce progresivamente las dimensiones de la imagen al **80 %**.
- Guarda nuevamente el archivo después de cada reducción.
- Si la imagen fue modificada, muestra un aviso al usuario.

El factor **`1.35`** permite reservar espacio para el encabezado, el mensaje y la codificación **MIME** del adjunto.

---

## Limitaciones y errores conocidos

- El archivo **`logo_uwu.jpg`** aparece referenciado en el código, pero si falta, la ventana de correo muestra temporalmente el texto **`୨ৎ`**.
- **`winsound`** solo está disponible en **Windows**.
- Las variables de entorno contienen credenciales y no deben compartirse ni agregarse al repositorio.
- **Gmail** puede rechazar el inicio de sesión si no se utiliza una **contraseña de aplicación** válida.
- El historial conserva copias completas de las imágenes y puede consumir mucha memoria al editar archivos grandes.
- El archivo temporal **`temp_envio_imagen.jpg`** se elimina después del envío, incluso si ocurre un error.
- La aplicación permite solo **JPEG**, **PNG** y **BMP** al abrir imágenes.
- Las imágenes **GIF**, **TIFF** y **WebP** no están habilitadas aunque **Pillow** pueda abrirlas.
- El recorte con mouse depende del tamaño mostrado en el canvas y puede producir diferencias mínimas debido al redimensionamiento.
- La comprobación del límite de **25 MB** usa una estimación multiplicada por **`1.35`**; no garantiza que cada proveedor **SMTP** externo tenga exactamente el mismo límite.
- Los contactos mostrados en la lista son correos electrónicos codificados directamente en el programa.
- No existe modo sin conexión ni almacenamiento local de enviados.
- Si falta **`ring.wav`**, no se reproduce el sonido, pero la aplicación continúa funcionando.

---

## Librería estándar de Python

- **`email.message` (`EmailMessage`)**: para construir y estructurar correos electrónicos con archivos adjuntos.
- **`os`**: para manejar rutas de archivos, variables de entorno y operaciones del sistema operativo.
- **`re`**: para validar el formato de direcciones de correo electrónico mediante expresiones regulares.
- **`smtplib`**: para conectarse y enviar correos a través del protocolo **SMTP**.
- **`socket`**: para capturar errores de red o conexión al enviar correos.
- **`sys`**: para acceder a atributos del intérprete, como **`_MEIPASS`** en ejecutables empaquetados.
- **`tkinter` (`tk`, `filedialog`, `messagebox`, `simpledialog`, `ttk`)**: para crear la interfaz gráfica de usuario (ventanas, menús, diálogos, botones, lienzo y controles).
- **`winsound`**: para reproducir archivos de sonido **`.wav`** (en **Windows**).

---

## Librerías de terceros

- **`PIL` / `Pillow` (`Image`, `ImageEnhance`, `ImageFilter`, `ImageOps`, `ImageTk`)**: para abrir, procesar, transformar, aplicar filtros/ajustes y mostrar imágenes en **Tkinter**.
---

**Autor**

Desarrollado por:

Hana Alfaro

Usuario de GitHub: AlfaroHana

Correo: hanaalfaro3@gmail.com

---
<img width="1183" height="838" alt="image" src="https://github.com/user-attachments/assets/d5f51abf-7f34-4aa3-9d85-be35bfd50e23" />

<img width="1203" height="845" alt="image" src="https://github.com/user-attachments/assets/d2bdc792-1f12-4a07-abc9-260946404a7c" />

<img width="614" height="428" alt="image" src="https://github.com/user-attachments/assets/c5532d32-c17a-475d-ba50-b84ecbd5ffd2" />
---















































