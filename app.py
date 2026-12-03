
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3
import db


class LavaderoApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Lavadero Ruta - Sistema de Gestión")
        self.root.geometry("1050x680")
        self.root.minsize(900, 580)

        self.configurar_estilos()

        db.crear_tablas()
        db.insertar_servicios_iniciales()

        self.crear_interfaz()
        self.actualizar_todo()

    def configurar_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "TNotebook.Tab",
            padding=(15, 8),
            font=("Arial", 10)
        )

        estilo.configure(
            "Treeview",
            rowheight=27,
            font=("Arial", 9)
        )

        estilo.configure(
            "Treeview.Heading",
            font=("Arial", 9, "bold")
        )

        estilo.configure(
            "Titulo.TLabel",
            font=("Arial", 20, "bold"),
            foreground="#24445a"
        )

    def crear_interfaz(self):
        encabezado = tk.Frame(self.root, bg="#24445a", height=85)
        encabezado.pack(fill="x")
        encabezado.pack_propagate(False)

        tk.Label(
            encabezado,
            text="LAVADERO RUTA",
            font=("Arial", 21, "bold"),
            bg="#24445a",
            fg="white"
        ).pack(anchor="w", padx=25, pady=(15, 0))

        tk.Label(
            encabezado,
            text="Sistema de administración de clientes y reservas",
            font=("Arial", 10),
            bg="#24445a",
            fg="#dce6ed"
        ).pack(anchor="w", padx=27)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

        self.p_inicio = ttk.Frame(self.notebook)
        self.p_clientes = ttk.Frame(self.notebook)
        self.p_lavados = ttk.Frame(self.notebook)
        self.p_reservas = ttk.Frame(self.notebook)

        self.notebook.add(self.p_inicio, text="Inicio")
        self.notebook.add(self.p_clientes, text="Clientes")
        self.notebook.add(self.p_lavados, text="Tipos de lavado")
        self.notebook.add(self.p_reservas, text="Reservas")

        self.crear_inicio()
        self.crear_clientes()
        self.crear_lavados()
        self.crear_reservas()

    def crear_inicio(self):
        tk.Label(
            self.p_inicio,
            text="Panel principal",
            font=("Arial", 18, "bold"),
            fg="#24445a"
        ).pack(anchor="w", padx=20, pady=20)

        resumen = ttk.Frame(self.p_inicio)
        resumen.pack(fill="x", padx=20)

        self.lbl_clientes = ttk.Label(
            resumen, text="Clientes registrados: 0",
            font=("Arial", 12)
        )
        self.lbl_clientes.pack(side="left", padx=10)

        self.lbl_reservas = ttk.Label(
            resumen, text="Reservas de hoy: 0",
            font=("Arial", 12)
        )
        self.lbl_reservas.pack(side="left", padx=30)

        tk.Label(
            self.p_inicio,
            text="Reservas del día",
            font=("Arial", 13, "bold")
        ).pack(anchor="w", padx=25, pady=(30, 10))

        columnas = ("codigo", "hora", "cliente", "lavado", "estado")

        self.tabla_hoy = ttk.Treeview(
            self.p_inicio,
            columns=columnas,
            show="headings",
            height=12
        )

        encabezados = {
            "codigo": "N° Reserva",
            "hora": "Hora",
            "cliente": "Cliente",
            "lavado": "Tipo de lavado",
            "estado": "Estado"
        }

        for columna, titulo in encabezados.items():
            self.tabla_hoy.heading(columna, text=titulo)

        self.tabla_hoy.column("codigo", width=150)
        self.tabla_hoy.column("hora", width=90)
        self.tabla_hoy.column("cliente", width=220)
        self.tabla_hoy.column("lavado", width=220)
        self.tabla_hoy.column("estado", width=130)

        self.tabla_hoy.pack(fill="both", expand=True, padx=20, pady=10)

        ttk.Button(
            self.p_inicio,
            text="Actualizar información",
            command=self.actualizar_todo
        ).pack(anchor="e", padx=20, pady=10)

    # ----------------------------------
    # CLIENTES
    # ----------------------------------

    def crear_clientes(self):
        tk.Label(
            self.p_clientes,
            text="Administración de clientes",
            font=("Arial", 17, "bold"),
            fg="#24445a"
        ).pack(anchor="w", padx=15, pady=15)

        formulario = ttk.LabelFrame(
            self.p_clientes,
            text="Datos del cliente",
            padding=12
        )
        formulario.pack(fill="x", padx=15)

        self.cliente_nombre = tk.StringVar()
        self.cliente_apellido = tk.StringVar()
        self.cliente_telefono = tk.StringVar()
        self.cliente_edicion = None

        ttk.Label(formulario, text="Nombre:").grid(row=0, column=0, padx=5)
        ttk.Entry(
            formulario, textvariable=self.cliente_nombre, width=23
        ).grid(row=0, column=1, padx=5)

        ttk.Label(formulario, text="Apellido:").grid(row=0, column=2, padx=5)
        ttk.Entry(
            formulario, textvariable=self.cliente_apellido, width=23
        ).grid(row=0, column=3, padx=5)

        ttk.Label(formulario, text="Teléfono:").grid(row=1, column=0, padx=5, pady=10)
        ttk.Entry(
            formulario, textvariable=self.cliente_telefono, width=23
        ).grid(row=1, column=1, padx=5, pady=10)

        ttk.Button(
            formulario, text="Guardar",
            command=self.guardar_cliente
        ).grid(row=1, column=2, padx=5)

        ttk.Button(
            formulario, text="Limpiar",
            command=self.limpiar_cliente
        ).grid(row=1, column=3, padx=5)

        columnas = ("id", "nombre", "apellido", "telefono")

        self.tabla_clientes = ttk.Treeview(
            self.p_clientes,
            columns=columnas,
            show="headings",
            height=13
        )

        for col, titulo in zip(
            columnas,
            ("ID", "Nombre", "Apellido", "Teléfono")
        ):
            self.tabla_clientes.heading(col, text=titulo)

        self.tabla_clientes.column("id", width=50)
        self.tabla_clientes.column("nombre", width=200)
        self.tabla_clientes.column("apellido", width=200)
        self.tabla_clientes.column("telefono", width=160)

        self.tabla_clientes.pack(fill="both", expand=True, padx=15, pady=15)

        acciones = ttk.Frame(self.p_clientes)
        acciones.pack(anchor="w", padx=15, pady=5)

        ttk.Button(
            acciones, text="Cargar para editar",
            command=self.seleccionar_cliente
        ).pack(side="left", padx=5)

        ttk.Button(
            acciones, text="Eliminar cliente",
            command=self.eliminar_cliente
        ).pack(side="left", padx=5)

        ttk.Button(
            acciones, text="Actualizar lista",
            command=self.cargar_clientes
        ).pack(side="left", padx=5)

    def guardar_cliente(self):
        nombre = self.cliente_nombre.get().strip()
        apellido = self.cliente_apellido.get().strip()
        telefono = self.cliente_telefono.get().strip()

        if not nombre or not apellido or not telefono:
            messagebox.showwarning(
                "Atención", "Complete todos los campos."
            )
            return

        if not telefono.isdigit():
            messagebox.showwarning(
                "Atención", "El teléfono debe contener solamente números."
            )
            return

        try:
            if self.cliente_edicion is None:
                db.crear_cliente(nombre, apellido, telefono)
                messagebox.showinfo(
                    "Correcto", "Cliente registrado correctamente."
                )
            else:
                db.actualizar_cliente(
                    self.cliente_edicion,
                    nombre, apellido, telefono
                )
                messagebox.showinfo(
                    "Correcto", "Datos del cliente actualizados."
                )

            self.limpiar_cliente()
            self.actualizar_todo()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "Ese número de teléfono ya está registrado."
            )
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def seleccionar_cliente(self):
        seleccionado = self.tabla_clientes.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Atención", "Seleccione un cliente de la lista."
            )
            return

        valores = self.tabla_clientes.item(seleccionado[0])["values"]

        self.cliente_edicion = valores[0]
        self.cliente_nombre.set(valores[1])
        self.cliente_apellido.set(valores[2])
        self.cliente_telefono.set(valores[3])

    def limpiar_cliente(self):
        self.cliente_nombre.set("")
        self.cliente_apellido.set("")
        self.cliente_telefono.set("")
        self.cliente_edicion = None

    def eliminar_cliente(self):
        seleccionado = self.tabla_clientes.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Atención", "Seleccione un cliente."
            )
            return

        valores = self.tabla_clientes.item(seleccionado[0])["values"]

        confirmar = messagebox.askyesno(
            "Confirmar",
            "¿Desea eliminar este cliente y sus reservas?"
        )

        if confirmar:
            try:
                db.eliminar_cliente(valores[0])
                self.actualizar_todo()
                self.limpiar_cliente()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def cargar_clientes(self):
        for item in self.tabla_clientes.get_children():
            self.tabla_clientes.delete(item)

        for cliente in db.obtener_clientes():
            self.tabla_clientes.insert(
                "", "end",
                values=(
                    cliente["id"],
                    cliente["nombre"],
                    cliente["apellido"],
                    cliente["telefono"]
                )
            )

    # ----------------------------------
    # TIPOS DE LAVADO
    # ----------------------------------

    def crear_lavados(self):
        tk.Label(
            self.p_lavados,
            text="Tipos de lavado disponibles",
            font=("Arial", 17, "bold"),
            fg="#24445a"
        ).pack(anchor="w", padx=15, pady=15)

        formulario = ttk.LabelFrame(
            self.p_lavados,
            text="Información del lavado",
            padding=12
        )
        formulario.pack(fill="x", padx=15)

        self.lavado_nombre = tk.StringVar()
        self.lavado_descripcion = tk.StringVar()
        self.lavado_precio = tk.StringVar()
        self.lavado_duracion = tk.StringVar()
        self.lavado_edicion = None

        ttk.Label(formulario, text="Nombre:").grid(row=0, column=0, padx=5)
        ttk.Entry(
            formulario, textvariable=self.lavado_nombre, width=22
        ).grid(row=0, column=1, padx=5)

        ttk.Label(formulario, text="Descripción:").grid(row=0, column=2, padx=5)
        ttk.Entry(
            formulario, textvariable=self.lavado_descripcion, width=28
        ).grid(row=0, column=3, padx=5)

        ttk.Label(formulario, text="Precio:").grid(row=1, column=0, padx=5, pady=10)
        ttk.Entry(
            formulario, textvariable=self.lavado_precio, width=22
        ).grid(row=1, column=1, padx=5, pady=10)

        ttk.Label(formulario, text="Duración (min):").grid(row=1, column=2, padx=5)
        ttk.Entry(
            formulario, textvariable=self.lavado_duracion, width=28
        ).grid(row=1, column=3, padx=5)

        ttk.Button(
            formulario, text="Guardar",
            command=self.guardar_lavado
        ).grid(row=2, column=1, pady=8)

        ttk.Button(
            formulario, text="Limpiar",
            command=self.limpiar_lavado
        ).grid(row=2, column=2, pady=8)

        columnas = ("id", "nombre", "descripcion", "precio", "duracion")

        self.tabla_lavados = ttk.Treeview(
            self.p_lavados,
            columns=columnas,
            show="headings",
            height=13
        )

        titulos = (
            "ID", "Nombre", "Descripción", "Precio", "Duración"
        )

        for col, titulo in zip(columnas, titulos):
            self.tabla_lavados.heading(col, text=titulo)

        self.tabla_lavados.column("id", width=45)
        self.tabla_lavados.column("nombre", width=170)
        self.tabla_lavados.column("descripcion", width=300)
        self.tabla_lavados.column("precio", width=100)
        self.tabla_lavados.column("duracion", width=100)

        self.tabla_lavados.pack(
            fill="both", expand=True, padx=15, pady=15
        )

        acciones = ttk.Frame(self.p_lavados)
        acciones.pack(anchor="w", padx=15, pady=5)

        ttk.Button(
            acciones, text="Editar",
            command=self.seleccionar_lavado
        ).pack(side="left", padx=5)

        ttk.Button(
            acciones, text="Eliminar",
            command=self.eliminar_lavado
        ).pack(side="left", padx=5)

    def guardar_lavado(self):
        nombre = self.lavado_nombre.get().strip()
        descripcion = self.lavado_descripcion.get().strip()

        try:
            precio = float(self.lavado_precio.get())
            duracion = int(self.lavado_duracion.get())

            if not nombre or precio < 0 or duracion <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Atención",
                "Ingrese un nombre, precio válido y duración mayor a cero."
            )
            return

        try:
            if self.lavado_edicion is None:
                db.crear_servicio(
                    nombre, descripcion, precio, duracion
                )
            else:
                db.actualizar_servicio(
                    self.lavado_edicion,
                    nombre, descripcion, precio, duracion
                )

            self.limpiar_lavado()
            self.actualizar_todo()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def seleccionar_lavado(self):
        seleccionado = self.tabla_lavados.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Atención", "Seleccione un tipo de lavado."
            )
            return

        valores = self.tabla_lavados.item(seleccionado[0])["values"]

        self.lavado_edicion = valores[0]
        self.lavado_nombre.set(valores[1])
        self.lavado_descripcion.set(valores[2])
        self.lavado_precio.set(valores[3])
        self.lavado_duracion.set(valores[4])

    def limpiar_lavado(self):
        self.lavado_nombre.set("")
        self.lavado_descripcion.set("")
        self.lavado_precio.set("")
        self.lavado_duracion.set("")
        self.lavado_edicion = None

    def eliminar_lavado(self):
        seleccionado = self.tabla_lavados.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Atención", "Seleccione un tipo de lavado."
            )
            return

        valores = self.tabla_lavados.item(seleccionado[0])["values"]

        if messagebox.askyesno(
            "Confirmar", "¿Desea eliminar este tipo de lavado?"
        ):
            try:
                db.eliminar_servicio(valores[0])
                self.actualizar_todo()
            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Error",
                    "No se puede eliminar porque tiene reservas asociadas."
                )

    def cargar_lavados(self):
        for item in self.tabla_lavados.get_children():
            self.tabla_lavados.delete(item)

        for lavado in db.obtener_servicios():
            self.tabla_lavados.insert(
                "", "end",
                values=(
                    lavado["id"],
                    lavado["nombre"],
                    lavado["descripcion"],
                    lavado["precio"],
                    lavado["duracion_minutos"]
                )
            )

    # ----------------------------------
    # RESERVAS
    # ----------------------------------

    def crear_reservas(self):
        tk.Label(
            self.p_reservas,
            text="Administración de reservas",
            font=("Arial", 17, "bold"),
            fg="#24445a"
        ).pack(anchor="w", padx=15, pady=15)

        formulario = ttk.LabelFrame(
            self.p_reservas,
            text="Nueva reserva",
            padding=12
        )
        formulario.pack(fill="x", padx=15)

        self.res_cliente = tk.StringVar()
        self.res_lavado = tk.StringVar()
        self.res_fecha = tk.StringVar(
            value=datetime.now().strftime("%Y-%m-%d")
        )
        self.res_hora = tk.StringVar(value="09:00")

        ttk.Label(formulario, text="Cliente:").grid(row=0, column=0, padx=5)
        self.combo_cliente = ttk.Combobox(
            formulario, textvariable=self.res_cliente,
            state="readonly", width=25
        )
        self.combo_cliente.grid(row=0, column=1, padx=5)

        ttk.Label(formulario, text="Lavado:").grid(row=0, column=2, padx=5)
        self.combo_lavado = ttk.Combobox(
            formulario, textvariable=self.res_lavado,
            state="readonly", width=25
        )
        self.combo_lavado.grid(row=0, column=3, padx=5)

        ttk.Label(formulario, text="Fecha (AAAA-MM-DD):").grid(
            row=1, column=0, padx=5, pady=10
        )
        ttk.Entry(
            formulario, textvariable=self.res_fecha, width=28
        ).grid(row=1, column=1, padx=5)

        ttk.Label(formulario, text="Hora (HH:MM):").grid(
            row=1, column=2, padx=5
        )
        ttk.Entry(
            formulario, textvariable=self.res_hora, width=28
        ).grid(row=1, column=3, padx=5)

        ttk.Button(
            formulario, text="Guardar reserva",
            command=self.guardar_reserva
        ).grid(row=2, column=1, pady=8)

        ttk.Button(
            formulario, text="Actualizar opciones",
            command=self.cargar_opciones
        ).grid(row=2, column=2, pady=8)

        columnas = (
            "id", "codigo", "fecha", "hora",
            "cliente", "lavado", "precio", "estado"
        )

        self.tabla_reservas = ttk.Treeview(
            self.p_reservas,
            columns=columnas,
            show="headings",
            height=12
        )

        titulos = (
            "ID", "N° Reserva", "Fecha", "Hora",
            "Cliente", "Lavado", "Precio", "Estado"
        )

        anchos = (40, 145, 100, 65, 150, 150, 85, 100)

        for col, titulo, ancho in zip(columnas, titulos, anchos):
            self.tabla_reservas.heading(col, text=titulo)
            self.tabla_reservas.column(col, width=ancho)

        self.tabla_reservas.pack(
            fill="both", expand=True, padx=15, pady=12
        )

        acciones = ttk.Frame(self.p_reservas)
        acciones.pack(anchor="w", padx=15, pady=5)

        ttk.Button(
            acciones, text="Marcar realizada",
            command=lambda: self.cambiar_estado("realizado")
        ).pack(side="left", padx=5)

        ttk.Button(
            acciones, text="Cancelar reserva",
            command=lambda: self.cambiar_estado("cancelado")
        ).pack(side="left", padx=5)

        ttk.Button(
            acciones, text="Eliminar",
            command=self.eliminar_reserva
        ).pack(side="left", padx=5)

    def cargar_opciones(self):
        clientes = db.obtener_clientes()
        lavados = db.obtener_servicios()

        self.datos_clientes = {
            f'{c["nombre"]} {c["apellido"]} - {c["telefono"]}': c["id"]
            for c in clientes
        }

        self.datos_lavados = {
            f'{s["nombre"]} - ${s["precio"]}': s["id"]
            for s in lavados
        }

        self.combo_cliente["values"] = list(self.datos_clientes.keys())
        self.combo_lavado["values"] = list(self.datos_lavados.keys())

        if self.datos_clientes and self.res_cliente.get() not in self.datos_clientes:
            self.res_cliente.set(list(self.datos_clientes.keys())[0])

        if self.datos_lavados and self.res_lavado.get() not in self.datos_lavados:
            self.res_lavado.set(list(self.datos_lavados.keys())[0])

    def guardar_reserva(self):
        cliente = self.res_cliente.get()
        lavado = self.res_lavado.get()
        fecha = self.res_fecha.get().strip()
        hora = self.res_hora.get().strip()

        if not cliente or not lavado:
            messagebox.showwarning(
                "Atención",
                "Primero debe registrar un cliente y un tipo de lavado."
            )
            return

        try:
            fecha_obj = datetime.strptime(fecha, "%Y-%m-%d")
            datetime.strptime(hora, "%H:%M")

            if fecha_obj.date() < datetime.now().date():
                messagebox.showwarning(
                    "Atención", "No puede seleccionar una fecha pasada."
                )
                return

        except ValueError:
            messagebox.showwarning(
                "Atención",
                "Revise el formato de fecha y hora."
            )
            return

        cliente_id = self.datos_clientes[cliente]
        lavado_id = self.datos_lavados[lavado]

        try:
            resultado = db.crear_turno(
                cliente_id, lavado_id, fecha, hora
            )

            if resultado is None:
                messagebox.showwarning(
                    "Horario ocupado",
                    "Ya existe una reserva para ese horario."
                )
                return

            messagebox.showinfo(
                "Correcto", "La reserva se guardó correctamente."
            )

            self.actualizar_todo()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def cambiar_estado(self, estado):
        seleccionado = self.tabla_reservas.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Atención", "Seleccione una reserva."
            )
            return

        valores = self.tabla_reservas.item(seleccionado[0])["values"]

        db.actualizar_turno(valores[0], estado)
        self.actualizar_todo()

    def eliminar_reserva(self):
        seleccionado = self.tabla_reservas.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Atención", "Seleccione una reserva."
            )
            return

        valores = self.tabla_reservas.item(seleccionado[0])["values"]

        if messagebox.askyesno(
            "Confirmar", "¿Desea eliminar esta reserva?"
        ):
            db.eliminar_turno(valores[0])
            self.actualizar_todo()

    def cargar_reservas(self):
        for item in self.tabla_reservas.get_children():
            self.tabla_reservas.delete(item)

        for reserva in db.obtener_turnos():
            self.tabla_reservas.insert(
                "", "end",
                values=(
                    reserva["id"],
                    reserva["codigo_turno"],
                    reserva["fecha_turno"],
                    reserva["hora"],
                    reserva["cliente_nombre"],
                    reserva["servicio_nombre"],
                    reserva["precio"],
                    reserva["estado"]
                )
            )

    # ----------------------------------
    # ACTUALIZAR INFORMACIÓN
    # ----------------------------------

    def actualizar_inicio(self):
        clientes = db.obtener_clientes()
        reservas = db.obtener_turnos_hoy()

        self.lbl_clientes.config(
            text=f"Clientes registrados: {len(clientes)}"
        )

        self.lbl_reservas.config(
            text=f"Reservas de hoy: {len(reservas)}"
        )

        for item in self.tabla_hoy.get_children():
            self.tabla_hoy.delete(item)

        for reserva in reservas:
            self.tabla_hoy.insert(
                "", "end",
                values=(
                    reserva["codigo_turno"],
                    reserva["hora"],
                    reserva["cliente_nombre"],
                    reserva["servicio_nombre"],
                    reserva["estado"]
                )
            )

    def actualizar_todo(self):
        self.cargar_clientes()
        self.cargar_lavados()
        self.cargar_opciones()
        self.cargar_reservas()
        self.actualizar_inicio()


if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = LavaderoApp(ventana)
    ventana.mainloop()
