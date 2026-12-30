# Biblioteca de aula · Django y SQLite

En esta práctica, cada lector inicia sesión, ve sus propios préstamos y los descarga en Excel. La persona encargada registra y modifica préstamos en el panel de Django. Las cuentas de prueba usan nombres de usuario.

## Preparar el proyecto en Windows

1. Abre en VS Code la carpeta que contiene `manage.py` y abre una terminal de PowerShell allí.
2. Comprueba la instalación de Python con `python --version`. Usa Python 3.10 o posterior compatible con Django 5.2. Si el comando no funciona, comprueba `py --version` y usa `py` en el primer comando, o instala Python.
3. Crea el entorno e instala Django y openpyxl. Los comandos apuntan al entorno directamente:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py preparar_demo
.\.venv\Scripts\python.exe manage.py runserver
```

4. Abre http://127.0.0.1:8000/. Para detener el servidor presiona **Ctrl+C**. Las cuentas y los datos quedan guardados en `db.sqlite3`, que se crea al migrar.

Si ya tienes el proyecto funcionando, conserva tu base y tu entorno. Detén el servidor, ejecuta `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` para agregar openpyxl y vuelve a iniciar el servidor. La descarga mantiene la estructura existente de la base de datos.

## Prueba de la clase

La contraseña inicial de las tres cuentas ficticias es `Biblioteca-Aula-26!`. Al repetir `preparar_demo` se conservan las contraseñas existentes.

| Cuenta | Dirección | Qué debe poder hacer |
| --- | --- | --- |
| `ana` | http://127.0.0.1:8000/ | Ve «El viaje de las estrellas» y «Mapa de los pájaros». |
| `bruno` | http://127.0.0.1:8000/ | Ve «Historias de la lluvia». |
| `encargada` | http://127.0.0.1:8000/admin/ | Abre **Biblioteca → Préstamos** y puede ver, agregar o cambiar un registro. |

Para probar con otra cuenta, cierra primero la sesión. Comprueba también que un lector no tenga acceso al panel y que al abrir la página del lector sin sesión se pida ingresar. Con `encargada`, agrega un préstamo a Bruno y verifica el resultado con ambas cuentas. La fecha prevista de devolución debe coincidir con la fecha del préstamo o ser posterior.

En **Mis préstamos**, pulsa **Exportar a Excel**. Abre `mis_prestamos.xlsx` y coteja sus filas con la tabla de la página. Repite la descarga con la otra cuenta y compara los resultados. La planilla tiene encabezados aunque el lector no tenga préstamos. Si abres `http://127.0.0.1:8000/exportar/` tras cerrar sesión, Django te pedirá iniciar sesión.

Si quieres crear una cuenta lectora nueva, crea primero un superusuario desde otra terminal mediante `.\.venv\Scripts\python.exe manage.py createsuperuser`. Usa esa cuenta de administración para entrar al panel y crear un usuario en **Autenticación y autorización → Usuarios**. Confirma que el lector esté activo y deja desmarcados **Es staff** y **Estado de superusuario**. `encargada` tiene permisos solo sobre préstamos.

## Archivos para leer

- `prestamos/models.py`: define los datos y vincula cada préstamo con una cuenta mediante una clave foránea.
- `prestamos/views.py`: filtra los préstamos por la cuenta de la sesión y usa la misma consulta para mostrar la tabla y generar el archivo Excel.
- `prestamos/admin.py`: registra el modelo y define las columnas, filtros y búsqueda del panel.
- `prestamos/templates/prestamos/`: plantillas de ingreso y consulta.
- `prestamos/urls.py` y `configuracion/urls.py`: rutas del sitio y del panel.

Las páginas de clase utilizan HTML y CSS. El panel incorpora el JavaScript que trae Django. Todos los datos y credenciales son ficticios y la configuración está destinada al servidor local.

Puedes ejecutar las pruebas con `.\.venv\Scripts\python.exe manage.py test prestamos`. Django usa una base de prueba separada.
