from email.message import EmailMessage
import os
import re
import smtplib
import socket
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
import winsound
from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageTk


def resource_path(relative_path):
  """Obtiene la ruta absoluta al recurso, compatible con PyInstaller (--onefile)."""
  base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
  return os.path.join(base_path, relative_path)


# Constante para la ruta del archivo de sonido
SONIDO_PATH = resource_path("ring.wav")
LOGO_PATH = resource_path("logo_uwu.jpg")
FORMATOS_PERMITIDOS = ("JPEG", "PNG", "BMP")


class VisorEditorApp:

  def __init__(self, root):
    self.root = root
    self.root.title("Editor de imágenes")
    self.root.geometry("1180x780")
    self.root.minsize(940, 650)
    self.root.configure(bg="#F2F7F0")

    self.colores = {
        "fondo": "#F2F7F0", "superficie": "#FFFFFF", "panel": "#E7F0E5",
        "verde": "#527A60", "verde_oscuro": "#315B43", "menta": "#CFE3D0",
        "menta_clara": "#EAF3E8", "texto": "#30483A", "suave": "#718477",
        "borde": "#D5E3D5", "canvas": "#E4ECE2", "acento": "#A8C9A8"
    }
    self._configurar_estilos()

    self.imagen_original = None
    self.imagen_procesada = None
    self.ruta_actual = None

    # Dimensiones y posición actuales de la imagen en el canvas
    self.pos_x = 0
    self.pos_y = 0
    self.img_width = 1
    self.img_height = 1

    # Historial (Deshacer / Rehacer)
    self.historial = []
    self.indice_historial = -1

    # Variables para recorte con mouse
    self.recortando = False
    self.inicio_x = 0
    self.inicio_y = 0
    self.rect_id = None

    self._crear_menu()
    self._crear_interfaz()
    self.actualizar_vista()

  def reproducir_sonido_exito(self):
    """Reproduce el sonido .wav de forma automática y asíncrona."""
    try:
      if os.path.exists(SONIDO_PATH):
        winsound.PlaySound(
            SONIDO_PATH, winsound.SND_FILENAME | winsound.SND_ASYNC
        )
    except Exception as e:
      print(f"Advertencia: No se pudo reproducir el sonido. Detalle: {e}")

  def _hay_imagen(self):
    if self.imagen_procesada is None:
      messagebox.showwarning(
          "Advertencia",
          "No hay ninguna imagen cargada. Abra una imagen primero.",
      )
      return False
    return True

  def _crear_menu(self):
    menubar = tk.Menu(self.root)
    self.root.config(menu=menubar)

    # 1. Menú Archivo
    menu_archivo = tk.Menu(menubar, tearoff=0)
    menu_archivo.add_command(
        label="Abrir imagen...", command=self.abrir_imagen
    )
    menu_archivo.add_command(
        label="Guardar como...", command=self.guardar_como
    )
    menu_archivo.add_separator()
    menu_archivo.add_command(
        label="Enviar por Correo...", command=self.abrir_ventana_correo
    )
    menu_archivo.add_separator()
    menu_archivo.add_command(label="Salir", command=self.root.quit)
    menubar.add_cascade(label="Archivo", menu=menu_archivo)

    # 2. Menú Editar (Transformaciones, Recorte y Deshacer/Rehacer)
    self.menu_editar = tk.Menu(menubar, tearoff=0)
    self.menu_editar.add_command(
        label="Deshacer", command=self.deshacer, state=tk.DISABLED
    )
    self.menu_editar.add_command(
        label="Rehacer", command=self.rehacer, state=tk.DISABLED
    )
    self.menu_editar.add_separator()
    self.menu_editar.add_command(
        label="Recortar por Coordenadas...", command=self.recortar_por_coordenadas
    )
    self.menu_editar.add_command(
        label="Voltear Horizontal", command=self.voltear_horizontal
    )
    self.menu_editar.add_command(
        label="Voltear Vertical", command=self.voltear_vertical
    )
    self.menu_editar.add_separator()
    self.menu_editar.add_command(
        label="Rotar 90° Izquierda", command=self.rotar_izquierda
    )
    self.menu_editar.add_command(
        label="Rotar 90° Derecha", command=self.rotar_derecha
    )
    self.menu_editar.add_command(label="Rotar 180°", command=self.rotar_180)
    menubar.add_cascade(label="Editar", menu=self.menu_editar)

    # 3. Menú Imagen
    menu_imagen = tk.Menu(menubar, tearoff=0)
    menu_imagen.add_command(
        label="Convertir a Escala de Grises", command=self.convertir_escala_grises
    )
    menu_imagen.add_command(
        label="Binarizar (Blanco y Negro)...", command=self.binarizar_imagen
    )
    menubar.add_cascade(label="Imagen", menu=menu_imagen)

    # 4. Menú Filtros
    menu_filtros = tk.Menu(menubar, tearoff=0)
    menu_filtros.add_command(
        label="Desenfoque", command=self.aplicar_desenfoque
    )
    menu_filtros.add_command(label="Nitidez", command=self.aplicar_nitidez)
    menu_filtros.add_command(
        label="Detección de Bordes", command=self.aplicar_deteccion_bordes
    )
    menu_filtros.add_command(
        label="Negativo", command=self.aplicar_negativo_con_preview
    )
    menubar.add_cascade(label="Filtros", menu=menu_filtros)

    # 5. Menú Ayuda
    menu_ayuda = tk.Menu(menubar, tearoff=0)
    menu_ayuda.add_command(
        label="Acerca de...",
        command=lambda: messagebox.showinfo(
            "Ayuda", "Aplicación de Procesamiento de Imágenes en Python y Tkinter"
        ),
    )
    menubar.add_cascade(label="Ayuda", menu=menu_ayuda)

  # --- Acciones seguras del menú ---
  def voltear_horizontal(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Voltear Horizontal",
        self.imagen_procesada.transpose(Image.FLIP_LEFT_RIGHT),
    )

  def voltear_vertical(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Voltear Vertical",
        self.imagen_procesada.transpose(Image.FLIP_TOP_BOTTOM),
    )

  def rotar_izquierda(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Rotar 90° Izquierda", self.imagen_procesada.rotate(90, expand=True)
    )

  def rotar_derecha(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Rotar 90° Derecha", self.imagen_procesada.rotate(-90, expand=True)
    )

  def rotar_180(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Rotar 180°", self.imagen_procesada.rotate(180, expand=True)
    )

  def convertir_escala_grises(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Escala de Grises", self.imagen_procesada.convert("L")
    )

  def binarizar_imagen(self):
    if not self._hay_imagen():
      return

    umbral = simpledialog.askinteger(
        "Binarizar imagen",
        "Ingrese el umbral de binarización (0 a 255):\n"
        "Los píxeles mayores al umbral serán blancos (255) y el resto negros (0).",
        initialvalue=128,
        minvalue=0,
        maxvalue=255,
        parent=self.root,
    )
    if umbral is None:
      return

    gris = self.imagen_procesada.convert("L")
    img_binaria = gris.point(lambda p: 255 if p > umbral else 0, mode="1")
    self.previsualizar_accion(f"Binarizar (umbral={umbral})", img_binaria)

  def aplicar_desenfoque(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Desenfoque", self.imagen_procesada.filter(ImageFilter.BLUR)
    )

  def aplicar_nitidez(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Nitidez", ImageEnhance.Sharpness(self.imagen_procesada).enhance(2.0)
    )

  def aplicar_deteccion_bordes(self):
    if not self._hay_imagen():
      return
    self.previsualizar_accion(
        "Detección de Bordes",
        self.imagen_procesada.filter(ImageFilter.FIND_EDGES),
    )

  def _configurar_estilos(self):
    style = ttk.Style()
    style.theme_use("clam")
    c = self.colores
    style.configure("App.TFrame", background=c["fondo"])
    style.configure("Card.TFrame", background=c["superficie"])
    style.configure("Panel.TFrame", background=c["panel"])
    style.configure("Title.TLabel", background=c["fondo"], foreground=c["verde_oscuro"], font=("Segoe UI", 21, "bold"))
    style.configure("Subtitle.TLabel", background=c["fondo"], foreground=c["suave"], font=("Segoe UI", 9))
    style.configure("Section.TLabel", background=c["superficie"], foreground=c["verde_oscuro"], font=("Segoe UI", 11, "bold"))
    style.configure("Body.TLabel", background=c["superficie"], foreground=c["texto"], font=("Segoe UI", 9))
    style.configure("Hint.TLabel", background=c["superficie"], foreground=c["suave"], font=("Segoe UI", 8))
    style.configure("TButton", font=("Segoe UI", 9, "bold"), padding=(12, 8), background=c["menta"], foreground=c["verde_oscuro"], borderwidth=0)
    style.map("TButton", background=[("active", c["acento"]), ("disabled", "#E9EEE8")], foreground=[("disabled", "#AAB5AA")])
    style.configure("Accent.TButton", background=c["verde"], foreground="#FFFFFF")
    style.map("Accent.TButton", background=[("active", c["verde_oscuro"]), ("disabled", "#B8C8B8")])
    style.configure("TScale", background=c["superficie"], troughcolor=c["menta"], sliderthickness=16)
    style.configure("TLabelFrame", background=c["superficie"], foreground=c["verde_oscuro"], bordercolor=c["borde"])
    style.configure("TLabelFrame.Label", background=c["superficie"], foreground=c["verde_oscuro"], font=("Segoe UI", 10, "bold"))

  def _crear_interfaz(self):
    c = self.colores
    principal = ttk.Frame(self.root, style="App.TFrame", padding=(22, 18, 22, 18))
    principal.pack(fill=tk.BOTH, expand=True)

    encabezado = ttk.Frame(principal, style="App.TFrame")
    encabezado.pack(fill=tk.X, pady=(0, 16))
    ttk.Label(encabezado, text="Editor de imágenes", style="Title.TLabel").pack(anchor="w")

    barra = ttk.Frame(principal, style="Card.TFrame", padding=(12, 10))
    barra.pack(fill=tk.X, pady=(0, 14))
    self.btn_deshacer = ttk.Button(barra, text="↶  Deshacer", command=self.deshacer, state=tk.DISABLED)
    self.btn_deshacer.pack(side=tk.LEFT, padx=(0, 7))
    self.btn_rehacer = ttk.Button(barra, text="↷  Rehacer", command=self.rehacer, state=tk.DISABLED)
    self.btn_rehacer.pack(side=tk.LEFT, padx=7)
    self.btn_modo_recorte = ttk.Button(barra, text="Recortar con mouse", command=self.alternar_modo_recorte, state=tk.DISABLED)
    self.btn_modo_recorte.pack(side=tk.LEFT, padx=(18, 7))
    self.lbl_modo = ttk.Label(barra, text="", foreground=c["verde"], background=c["superficie"], font=("Segoe UI", 9, "bold"))
    self.lbl_modo.pack(side=tk.LEFT, padx=6)
    self.btn_enviar_menu = ttk.Button(barra, text="Enviar por correo", command=self.abrir_ventana_correo, state=tk.DISABLED)
    self.btn_enviar_menu.pack(side=tk.RIGHT, padx=(7, 0))

    contenido = ttk.Frame(principal, style="App.TFrame")
    contenido.pack(fill=tk.BOTH, expand=True)
    visor_card = ttk.Frame(contenido, style="Card.TFrame", padding=12)
    visor_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 14))
    ttk.Label(visor_card, text="VISTA PREVIA", style="Section.TLabel").pack(anchor="w", pady=(0, 9))
    self.canvas_imagen = tk.Canvas(visor_card, background=c["canvas"], highlightthickness=0, bd=0)
    self.canvas_imagen.pack(fill=tk.BOTH, expand=True)
    self.canvas_imagen.bind("<ButtonPress-1>", self.on_mouse_press)
    self.canvas_imagen.bind("<B1-Motion>", self.on_mouse_drag)
    self.canvas_imagen.bind("<ButtonRelease-1>", self.on_mouse_release)
    self.canvas_imagen.bind("<Configure>", self._on_canvas_configure)

    panel = ttk.Frame(contenido, style="Card.TFrame", padding=17, width=250)
    panel.pack(side=tk.RIGHT, fill=tk.Y)
    panel.pack_propagate(False)
    ttk.Label(panel, text="AJUSTES DE IMAGEN", style="Section.TLabel").pack(anchor="w", pady=(0, 4))

    ttk.Label(panel, text="☼  Brillo", style="Body.TLabel").pack(anchor="w", pady=(3, 0))
    self.slider_brillo = ttk.Scale(panel, from_=0.1, to=2.0, value=1.0, command=self.en_cambio_slider)
    self.slider_brillo.pack(fill=tk.X, pady=(7, 14))
    ttk.Label(panel, text="◐  Contraste", style="Body.TLabel").pack(anchor="w", pady=(3, 0))
    self.slider_contraste = ttk.Scale(panel, from_=0.1, to=2.0, value=1.0, command=self.en_cambio_slider)
    self.slider_contraste.pack(fill=tk.X, pady=(7, 14))
    ttk.Label(panel, text="✿  Saturación", style="Body.TLabel").pack(anchor="w", pady=(3, 0))
    self.slider_saturacion = ttk.Scale(panel, from_=0.0, to=3.0, value=1.0, command=self.en_cambio_slider)
    self.slider_saturacion.pack(fill=tk.X, pady=(7, 20))

    ttk.Separator(panel, orient="horizontal").pack(fill=tk.X, pady=(0, 15))
    self.btn_confirmar_ajustes = ttk.Button(panel, text="Aplicar ajustes", style="Accent.TButton", command=self.confirmar_ajustes, state=tk.DISABLED)
    self.btn_confirmar_ajustes.pack(fill=tk.X, pady=5)
    self.btn_cancelar_ajustes = ttk.Button(panel, text="Restablecer", command=self.cancelar_ajustes, state=tk.DISABLED)
    self.btn_cancelar_ajustes.pack(fill=tk.X, pady=5)

  def _on_canvas_configure(self, event):
    if not self.recortando:
      self.actualizar_vista()

  def actualizar_vista(self):
    canvas_width = self.canvas_imagen.winfo_width()
    canvas_height = self.canvas_imagen.winfo_height()

    if canvas_width < 10:
      canvas_width = 700
    if canvas_height < 10:
      canvas_height = 550

    if self.imagen_procesada:
      self.canvas_imagen.delete("all")
      img_temp = self.imagen_procesada.copy()
      if img_temp.mode == "1":
        img_temp = img_temp.convert("L")
      img_temp.thumbnail((max(1, canvas_width - 20), max(1, canvas_height - 20)))

      self.tk_image = ImageTk.PhotoImage(img_temp)
      self.img_width, self.img_height = img_temp.size

      self.pos_x = (canvas_width - self.img_width) // 2
      self.pos_y = (canvas_height - self.img_height) // 2

      self.canvas_imagen.create_image(
          self.pos_x, self.pos_y, anchor=tk.NW, image=self.tk_image
      )
    else:
      self.canvas_imagen.delete("all")

  def registrar_cambio(self, nueva_imagen):
    self.historial = self.historial[: self.indice_historial + 1]
    self.historial.append(nueva_imagen.copy())
    self.indice_historial += 1
    self.imagen_procesada = nueva_imagen
    self.actualizar_vista()
    self.actualizar_estado_botones()

  def actualizar_estado_botones(self):
    activo = self.imagen_procesada is not None
    if activo:
      self.btn_modo_recorte.config(state=tk.NORMAL)
      self.btn_enviar_menu.config(state=tk.NORMAL)
    else:
      self.btn_modo_recorte.config(state=tk.DISABLED)
      self.btn_enviar_menu.config(state=tk.DISABLED)

    if self.indice_historial > 0:
      self.btn_deshacer.config(state=tk.NORMAL)
      self.menu_editar.entryconfig("Deshacer", state=tk.NORMAL)
    else:
      self.btn_deshacer.config(state=tk.DISABLED)
      self.menu_editar.entryconfig("Deshacer", state=tk.DISABLED)

    if self.indice_historial < len(self.historial) - 1:
      self.btn_rehacer.config(state=tk.NORMAL)
      self.menu_editar.entryconfig("Rehacer", state=tk.NORMAL)
    else:
      self.btn_rehacer.config(state=tk.DISABLED)
      self.menu_editar.entryconfig("Rehacer", state=tk.DISABLED)

  def deshacer(self):
    if self.indice_historial > 0:
      self.indice_historial -= 1
      self.imagen_procesada = self.historial[self.indice_historial].copy()
      self.resetear_sliders_silencioso()
      self.actualizar_vista()
      self.actualizar_estado_botones()

  def rehacer(self):
    if self.indice_historial < len(self.historial) - 1:
      self.indice_historial += 1
      self.imagen_procesada = self.historial[self.indice_historial].copy()
      self.resetear_sliders_silencioso()
      self.actualizar_vista()
      self.actualizar_estado_botones()

  def resetear_sliders_silencioso(self):
    self.slider_brillo.set(1.0)
    self.slider_contraste.set(1.0)
    self.slider_saturacion.set(1.0)
    self.btn_confirmar_ajustes.config(state=tk.DISABLED)
    self.btn_cancelar_ajustes.config(state=tk.DISABLED)

  def previsualizar_accion(self, nombre_accion, imagen_resultado):
    if self.imagen_procesada is None:
      return

    ventana_preview = tk.Toplevel(self.root)
    ventana_preview.title(f"Vista Previa - {nombre_accion}")
    ventana_preview.geometry("900x560")
    ventana_preview.configure(bg=self.colores["fondo"])
    ventana_preview.grab_set()

    frame_imgs = ttk.Frame(ventana_preview)
    frame_imgs.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    frame_antes = ttk.LabelFrame(frame_imgs, text="Antes (Original actual)")
    frame_antes.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
    lbl_antes = ttk.Label(frame_antes)
    lbl_antes.pack(fill=tk.BOTH, expand=True)

    frame_despues = ttk.LabelFrame(
        frame_imgs, text=f"Después ({nombre_accion})"
    )
    frame_despues.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
    lbl_despues = ttk.Label(frame_despues)
    lbl_despues.pack(fill=tk.BOTH, expand=True)

    img_a = self.imagen_procesada.copy()
    if img_a.mode == "1":
      img_a = img_a.convert("L")
    img_a.thumbnail((380, 380))
    tk_a = ImageTk.PhotoImage(img_a)
    lbl_antes.config(image=tk_a)
    lbl_antes.image = tk_a

    img_d = imagen_resultado.copy()
    if img_d.mode == "1":
      img_d = img_d.convert("L")
    img_d.thumbnail((380, 380))
    tk_d = ImageTk.PhotoImage(img_d)
    lbl_despues.config(image=tk_d)
    lbl_despues.image = tk_d

    frame_botones = ttk.Frame(ventana_preview, padding=10)
    frame_botones.pack(fill=tk.X)

    def confirmar():
      self.registrar_cambio(imagen_resultado)
      self.reproducir_sonido_exito()
      ventana_preview.destroy()

    ttk.Button(frame_botones, text="✔ Confirmar", command=confirmar).pack(
        side=tk.LEFT, expand=True, fill=tk.X, padx=10
    )
    ttk.Button(
        frame_botones,
        text="✖ Cancelar",
        command=ventana_preview.destroy,
    ).pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=10)

  def aplicar_negativo_con_preview(self):
    if not self._hay_imagen():
      return
    modo_original = self.imagen_procesada.mode
    if modo_original == "RGBA":
      r, g, b, a = self.imagen_procesada.split()
      rgb_inv = ImageOps.invert(Image.merge("RGB", (r, g, b)))
      r_i, g_i, b_i = rgb_inv.split()
      img_neg = Image.merge("RGBA", (r_i, g_i, b_i, a))
    else:
      img_rgb = self.imagen_procesada.convert("RGB")
      img_neg = ImageOps.invert(img_rgb)
      if modo_original in ("L", "1"):
        img_neg = img_neg.convert("L")
    self.previsualizar_accion("Negativo", img_neg)

  def en_cambio_slider(self, val):
    if self.imagen_procesada is None or not self.historial:
      return

    brillo = self.slider_brillo.get()
    contraste = self.slider_contraste.get()
    saturacion = self.slider_saturacion.get()

    self.btn_confirmar_ajustes.config(state=tk.NORMAL)
    self.btn_cancelar_ajustes.config(state=tk.NORMAL)

    base = self.historial[self.indice_historial]
    if base.mode == "1":
      base = base.convert("L")
    img_temp = ImageEnhance.Brightness(base).enhance(brillo)
    img_temp = ImageEnhance.Contrast(img_temp).enhance(contraste)
    if img_temp.mode != "L":
      img_temp = ImageEnhance.Color(img_temp).enhance(saturacion)

    self.imagen_procesada = img_temp
    self.actualizar_vista()

  def confirmar_ajustes(self):
    if self.imagen_procesada:
      self.registrar_cambio(self.imagen_procesada)
      self.reproducir_sonido_exito()
      self.resetear_sliders_silencioso()
      messagebox.showinfo(
          "Éxito", "Ajustes de brillo, contraste y saturación aplicados."
      )

  def cancelar_ajustes(self):
    if self.historial:
      self.imagen_procesada = self.historial[self.indice_historial].copy()
    self.resetear_sliders_silencioso()
    self.actualizar_vista()

  def alternar_modo_recorte(self):
    if not self._hay_imagen():
      return
    self.recortando = not self.recortando
    if self.recortando:
      self.lbl_modo.config(
          text="[Modo Recorte Activo: Arrastre el mouse sobre la imagen]"
      )
      messagebox.showinfo(
          "Modo Recorte",
          "Haga clic y arrastre el mouse sobre la imagen para seleccionar el"
          " área a recortar.",
      )
    else:
      self.lbl_modo.config(text="")
      if self.rect_id:
        self.canvas_imagen.delete(self.rect_id)
        self.rect_id = None

  def on_mouse_press(self, event):
    if not self.recortando or self.imagen_procesada is None:
      return
    self.inicio_x = event.x
    self.inicio_y = event.y
    if self.rect_id:
      self.canvas_imagen.delete(self.rect_id)
    self.rect_id = self.canvas_imagen.create_rectangle(
        self.inicio_x,
        self.inicio_y,
        self.inicio_x,
        self.inicio_y,
        outline=self.colores["verde"],
        width=2,
        dash=(4, 4),
    )

  def on_mouse_drag(self, event):
    if not self.recortando or not self.rect_id:
      return
    self.canvas_imagen.coords(
        self.rect_id, self.inicio_x, self.inicio_y, event.x, event.y
    )

  def on_mouse_release(self, event):
    if not self.recortando or not self.rect_id or self.imagen_procesada is None:
      return
    fin_x, fin_y = event.x, event.y

    self.canvas_imagen.delete(self.rect_id)
    self.rect_id = None
    self.recortando = False
    self.lbl_modo.config(text="")

    if self.img_width <= 0 or self.img_height <= 0:
      return

    x1 = min(self.inicio_x, fin_x) - self.pos_x
    y1 = min(self.inicio_y, fin_y) - self.pos_y
    x2 = max(self.inicio_x, fin_x) - self.pos_x
    y2 = max(self.inicio_y, fin_y) - self.pos_y

    w_orig, h_orig = self.imagen_procesada.size
    factor_escala_x = w_orig / self.img_width
    factor_escala_y = h_orig / self.img_height

    rx1 = int(max(0, x1 * factor_escala_x))
    ry1 = int(max(0, y1 * factor_escala_y))
    rx2 = int(min(w_orig, x2 * factor_escala_x))
    ry2 = int(min(h_orig, y2 * factor_escala_y))

    if rx2 - rx1 > 10 and ry2 - ry1 > 10:
      img_recortada = self.imagen_procesada.crop((rx1, ry1, rx2, ry2))
      self.previsualizar_accion("Recortar Imagen", img_recortada)
    else:
      messagebox.showwarning(
          "Advertencia", "El área seleccionada es demasiado pequeña."
      )

  def recortar_por_coordenadas(self):
    if not self._hay_imagen():
      return

    w, h = self.imagen_procesada.size
    coords = simpledialog.askstring(
        "Recortar por coordenadas",
        f"Ingrese las coordenadas (x1,y1,x2,y2)\nTamaño actual: {w}x{h}:",
        initialvalue=f"0,0,{w},{h}",
    )
    if not coords:
      return

    try:
      partes = [int(p.strip()) for p in coords.split(",")]
      if len(partes) != 4:
        raise ValueError("Deben ser 4 valores.")
      x1, y1, x2, y2 = partes
      if x1 >= x2 or y1 >= y2 or x1 < 0 or y1 < 0 or x2 > w or y2 > h:
        raise ValueError("Coordenadas fuera de rango o inválidas.")

      img_recortada = self.imagen_procesada.crop((x1, y1, x2, y2))
      self.previsualizar_accion("Recortar por Coordenadas", img_recortada)
    except Exception as e:
      messagebox.showerror(
          "Error",
          (
              "Formato de coordenadas inválido.\nUse números enteros separados"
              f" por comas.\nDetalle: {e}"
          ),
      )

  def abrir_imagen(self):
    tipos_archivo = [
        ("Archivos de Imagen", "*.jpg *.jpeg *.png *.bmp"),
        ("Todos los archivos", "*.*"),
    ]
    ruta = filedialog.askopenfilename(
        title="Seleccionar imagen", filetypes=tipos_archivo
    )

    if not ruta:
      return

    try:
      with Image.open(ruta) as img_verif:
        img_verif.verify()

      with Image.open(ruta) as img_abierta:
        formato = (img_abierta.format or "").upper()
        if formato not in FORMATOS_PERMITIDOS:
          raise ValueError(
              f"Formato '{formato or 'desconocido'}' no soportado. "
              f"Use: {', '.join(FORMATOS_PERMITIDOS)}."
          )
        self.imagen_original = img_abierta.copy()

      self.imagen_procesada = self.imagen_original.copy()
      self.ruta_actual = ruta

      self.historial = [self.imagen_procesada.copy()]
      self.indice_historial = 0
      self.resetear_sliders_silencioso()

      self.actualizar_vista()
      self.actualizar_estado_botones()
    except Exception as e:
      messagebox.showerror(
          "Error al abrir",
          (
              "El archivo seleccionado no es una imagen válida o no está"
              f" permitido.\nDetalle: {e}"
          ),
      )

  def guardar_como(self):
    if not self._hay_imagen():
      return

    ruta = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[
            ("PNG", "*.png"),
            ("JPEG", "*.jpg"),
            ("BMP", "*.bmp"),
            ("Todos los archivos", "*.*"),
        ],
    )

    if not ruta:
      return

    try:
      extension = os.path.splitext(ruta)[1].lower()
      if extension in [".jpg", ".jpeg"] and self.imagen_procesada.mode in (
          "RGBA",
          "LA",
      ):
        imagen_a_guardar = Image.new(
            "RGB", self.imagen_procesada.size, (255, 255, 255)
        )
        imagen_a_guardar.paste(
            self.imagen_procesada,
            mask=self.imagen_procesada.split()[3]
            if self.imagen_procesada.mode == "RGBA"
            else None,
        )
      elif extension in [".jpg", ".jpeg"] and self.imagen_procesada.mode == "1":
        imagen_a_guardar = self.imagen_procesada.convert("RGB")
      else:
        imagen_a_guardar = self.imagen_procesada

      imagen_a_guardar.save(ruta)
      messagebox.showinfo("Éxito", "Imagen guardada correctamente.")
    except Exception as e:
      messagebox.showerror(
          "Error", f"No se pudo guardar la imagen.\nDetalle: {e}"
      )

  def abrir_ventana_correo(self):
    if not self._hay_imagen():
      return

    ventana_mail = tk.Toplevel(self.root)
    ventana_mail.title("SECCION DE MENSAJERIA")
    ventana_mail.geometry("390x710")
    ventana_mail.resizable(0, 0)

    BG_COLOR = "#fff0f3"
    ACCENT_PINK = "#ffb3c6"
    TEXT_COLOR = "#785964"
    WHITE = "#ffffff"
    INPUT_BG = "#fff9fb"

    ventana_mail.config(bd=12, bg=BG_COLOR)

    MI_CORREO_DEFAULT = os.environ.get("VERDANT_EMAIL", "")
    MI_CLAVE_DEFAULT = os.environ.get("VERDANT_EMAIL_APP_PASSWORD", "")

    tk.Label(
        ventana_mail,
        text="💌 ENVIAR CORREO 💌",
        fg=TEXT_COLOR,
        bg=BG_COLOR,
        font=("Helvetica", 14, "bold"),
        padx=5,
        pady=2,
    ).grid(row=0, column=0, columnspan=2)

    try:
      imagen_gmail = Image.open(LOGO_PATH)
      nueva_imagen = imagen_gmail.resize((100, 70))
      render = ImageTk.PhotoImage(nueva_imagen)
      label_imagen = tk.Label(ventana_mail, image=render, bg=BG_COLOR)
      label_imagen.image = render
      label_imagen.grid(row=1, column=0, columnspan=2, pady=5)
    except Exception:
      tk.Label(
          ventana_mail,
          text="୨ৎ",
          fg=ACCENT_PINK,
          bg=BG_COLOR,
          font=("Helvetica", 18),
      ).grid(row=1, column=0, columnspan=2, pady=5)

    usar_predeterminado = tk.BooleanVar(value=False)
    remitente_correo = tk.StringVar(ventana_mail)
    remitente_clave = tk.StringVar(ventana_mail)
    destinatario = tk.StringVar(ventana_mail)
    asunto = tk.StringVar(ventana_mail, value="Imagen Modificada")
    opcion_seleccionada = tk.StringVar(ventana_mail)

    lista_correos = [
        "Seleccionar contacto...",
        "fjcoronati@gmail.com",
        "mfedullo@gmail.com",
        "lafortaleza246@gmail.com",
        "Katsukibakugouteamo20@gmail.com",
    ]
    opcion_seleccionada.set(lista_correos[0])

    def actualizar_destinatario(*args):
      seleccion = opcion_seleccionada.get()
      if seleccion != "Seleccionar contacto...":
        destinatario.set(seleccion)

    opcion_seleccionada.trace("w", actualizar_destinatario)

    label_font = ("Helvetica", 9, "bold")
    entry_font = ("Helvetica", 10)

    chk_predeterminado = tk.Checkbutton(
        ventana_mail,
        text="Usar correo predeterminado del sistema",
        variable=usar_predeterminado,
        bg=BG_COLOR,
        fg=TEXT_COLOR,
        selectcolor=WHITE,
        font=("Helvetica", 9, "bold"),
    )
    chk_predeterminado.grid(row=2, column=0, columnspan=2, pady=4, sticky="w")

    tk.Label(
        ventana_mail,
        text="Tu Correo:",
        fg=TEXT_COLOR,
        bg=BG_COLOR,
        font=label_font,
    ).grid(row=3, column=0, sticky="e", pady=5, padx=5)
    entry_remitente = tk.Entry(
        ventana_mail,
        textvariable=remitente_correo,
        width=26,
        bg=INPUT_BG,
        fg=TEXT_COLOR,
        font=entry_font,
        bd=1,
        relief="solid",
        highlightcolor=ACCENT_PINK,
        state=tk.DISABLED,
    )
    entry_remitente.grid(row=3, column=1, pady=5, ipady=2, sticky="w")

    tk.Label(
        ventana_mail,
        text="Contraseña App:",
        fg=TEXT_COLOR,
        bg=BG_COLOR,
        font=label_font,
    ).grid(row=4, column=0, sticky="e", pady=5, padx=5)
    entry_clave = tk.Entry(
        ventana_mail,
        textvariable=remitente_clave,
        width=26,
        show="*",
        bg=INPUT_BG,
        fg=TEXT_COLOR,
        font=entry_font,
        bd=1,
        relief="solid",
        highlightcolor=ACCENT_PINK,
        state=tk.DISABLED,
    )
    entry_clave.grid(row=4, column=1, pady=5, ipady=2, sticky="w")

    def alternar_estado_campos():
      if usar_predeterminado.get():
        entry_remitente.config(state=tk.DISABLED)
        entry_clave.config(state=tk.DISABLED)
      else:
        entry_remitente.config(state=tk.NORMAL)
        entry_clave.config(state=tk.NORMAL)

    chk_predeterminado.config(command=alternar_estado_campos)
    alternar_estado_campos()

    tk.Label(
        ventana_mail,
        text="Contactos:",
        fg=TEXT_COLOR,
        bg=BG_COLOR,
        font=label_font,
    ).grid(row=5, column=0, sticky="e", pady=5, padx=5)

    opt_menu = tk.OptionMenu(
        ventana_mail, opcion_seleccionada, *lista_correos
    )
    opt_menu.config(
        bg=WHITE,
        fg=TEXT_COLOR,
        activebackground=ACCENT_PINK,
        activeforeground=WHITE,
        font=("Helvetica", 9),
        highlightthickness=0,
        bd=1,
        relief="solid",
    )
    opt_menu["menu"].config(bg=WHITE, fg=TEXT_COLOR, font=("Helvetica", 9))
    opt_menu.grid(row=5, column=1, sticky="ew", pady=5)

    tk.Label(
        ventana_mail,
        text="Destinatario:",
        fg=TEXT_COLOR,
        bg=BG_COLOR,
        font=label_font,
    ).grid(row=6, column=0, sticky="e", pady=5, padx=5)
    entry_dest = tk.Entry(
        ventana_mail,
        textvariable=destinatario,
        width=26,
        bg=INPUT_BG,
        fg=TEXT_COLOR,
        font=entry_font,
        bd=1,
        relief="solid",
        highlightcolor=ACCENT_PINK,
    )
    entry_dest.grid(row=6, column=1, pady=5, ipady=2, sticky="w")

    tk.Label(
        ventana_mail, text="Asunto:", fg=TEXT_COLOR, bg=BG_COLOR, font=label_font
    ).grid(row=7, column=0, sticky="e", pady=5, padx=5)
    entry_asunto = tk.Entry(
        ventana_mail,
        textvariable=asunto,
        width=26,
        bg=INPUT_BG,
        fg=TEXT_COLOR,
        font=entry_font,
        bd=1,
        relief="solid",
        highlightcolor=ACCENT_PINK,
    )
    entry_asunto.grid(row=7, column=1, pady=5, ipady=2, sticky="w")

    tk.Label(
        ventana_mail,
        text="Mensaje:",
        fg=TEXT_COLOR,
        bg=BG_COLOR,
        font=label_font,
    ).grid(row=8, column=0, sticky="ne", pady=5, padx=5)
    mensaje_txt = tk.Text(
        ventana_mail,
        height=4,
        width=24,
        padx=6,
        pady=6,
        bg=INPUT_BG,
        fg=TEXT_COLOR,
        font=("Helvetica", 9),
        bd=1,
        relief="solid",
    )
    mensaje_txt.insert("1.0", "Hola, envio la imagen modificada.")
    mensaje_txt.grid(row=8, column=1, pady=5, sticky="w")

    def validar_email(email_str):
      patron = r"^[\w\.-]+@[\w\.-]+\.\w+$"
      return re.match(patron, email_str) is not None

    def enviar_email():
      if usar_predeterminado.get():
        mi_email = MI_CORREO_DEFAULT
        mi_clave = MI_CLAVE_DEFAULT
        if not mi_email or not mi_clave:
          messagebox.showwarning(
              "Credenciales no configuradas",
              "No hay credenciales guardadas. Desmarca esta opción e ingresa tu correo y contraseña de aplicación.",
          )
          return
      else:
        mi_email = remitente_correo.get().strip()
        mi_clave = remitente_clave.get().strip()

        if not mi_email or not mi_clave:
          messagebox.showwarning(
              "Atención 💌",
              "Por favor, ingresa tu correo y contraseña de app.",
          )
          return

        if not validar_email(mi_email):
          messagebox.showerror(
              "Error de formato ❌", "Tu correo electrónico no es válido."
          )
          return

      dest_val = destinatario.get().strip()

      if dest_val == "" or dest_val == "Seleccionar contacto...":
        messagebox.showwarning(
            "Atención 💌", "Por favor, ingresa o selecciona un destinatario."
        )
        return

      if not validar_email(dest_val):
        messagebox.showerror(
            "Error de formato ❌",
            "La dirección del destinatario no tiene un formato válido.",
        )
        return

      temp_filename = "temp_envio_imagen.jpg"

      try:
        img_a_enviar = self.imagen_procesada
        if img_a_enviar.mode in ("RGBA", "LA"):
          background = Image.new("RGB", img_a_enviar.size, (255, 255, 255))
          background.paste(
              img_a_enviar,
              mask=img_a_enviar.split()[3]
              if img_a_enviar.mode == "RGBA"
              else None,
          )
          img_a_enviar = background
        else:
          img_a_enviar = img_a_enviar.convert("RGB")

        calidad = 95
        img_a_enviar.save(temp_filename, "JPEG", quality=calidad)

        LIMITE_BYTES = 25 * 1024 * 1024  # 25 MB
        fue_comprimida = False

        while (
            os.path.getsize(temp_filename) * 1.35 > LIMITE_BYTES and calidad > 10
        ):
          calidad -= 10
          img_a_enviar.save(temp_filename, "JPEG", quality=calidad)
          fue_comprimida = True

        while os.path.getsize(temp_filename) * 1.35 > LIMITE_BYTES:
          w, h = img_a_enviar.size
          img_a_enviar = img_a_enviar.resize(
              (int(w * 0.8), int(h * 0.8)), Image.Resampling.LANCZOS
          )
          img_a_enviar.save(temp_filename, "JPEG", quality=calidad)
          fue_comprimida = True

        if fue_comprimida:
          messagebox.showwarning(
              "Aviso de Compresión 📦",
              "La imagen fue comprimida automáticamente para no superar el"
              " límite de 25 MB de los servidores de correo.",
          )

        email = EmailMessage()
        email["From"] = mi_email
        email["To"] = dest_val
        email["Subject"] = asunto.get()
        email.set_content(str(mensaje_txt.get("1.0", "end").strip()))

        with open(temp_filename, "rb") as f:
          file_data = f.read()
          file_name = "imagen_procesada.jpg"

        email.add_attachment(
            file_data,
            maintype="image",
            subtype="jpeg",
            filename=file_name,
        )

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
          smtp.login(mi_email, mi_clave)
          smtp.sendmail(mi_email, dest_val, email.as_string())

        messagebox.showinfo(
            "¡Éxito! 🎀", "Mensaje con imagen adjunta enviado correctamente ✨"
        )
        ventana_mail.destroy()

      except smtplib.SMTPAuthenticationError:
        messagebox.showerror(
            "Error de Inicio",
            "Fallo de autenticación. Verifica que el correo y la contraseña"
            " sean correctos.",
        )
      except (socket.gaierror, smtplib.SMTPException):
        messagebox.showerror(
            "Error de Conexión",
            "Sin conexión a internet o error del servidor SMTP.",
        )
      except Exception as e:
        messagebox.showerror("Error", f"Ocurrió un error al enviar: {e}")
      finally:
        if os.path.exists(temp_filename):
          try:
            os.remove(temp_filename)
          except OSError:
            pass

    btn_enviar = tk.Button(
        ventana_mail,
        text="ENVIAR 🎀",
        command=enviar_email,
        height=1,
        width=14,
        bg=ACCENT_PINK,
        fg=WHITE,
        font=("Helvetica", 10, "bold"),
        bd=0,
        activebackground="#ff8fab",
        activeforeground=WHITE,
        cursor="hand2",
    )
    btn_enviar.grid(row=9, column=0, columnspan=2, padx=5, pady=10)


if __name__ == "__main__":
  root = tk.Tk()
  app = VisorEditorApp(root)
  root.mainloop()