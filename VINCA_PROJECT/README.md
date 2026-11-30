# Cafetería VINCA - Proyecto Web (Django)

## Mejoras implementadas
1. **Panel de Administración en `http://127.0.0.1:8000/admin/`:**
   - **Productos del Menú:** Agrega, edita o elimina cada producto de forma independiente con su nombre, categoría, descripción, precio, disponibilidad y **fotografía**.
   - **Categorías del Menú:** Organiza los productos por categorías separadas.
   - **Usuarios Registrados:** Consulta todos los usuarios que se han registrado en la plataforma, su correo, teléfono, fecha de registro y último inicio de sesión.
   - **Historial de Inicios de Sesión:** Registro automático con fecha, hora e IP cada vez que un usuario inicia sesión.
2. **Carga y visualización de Imágenes:**
   - Configurado `MEDIA_URL` y `MEDIA_ROOT` junto con `ImageField` para que las imágenes subidas desde `/admin` se muestren en **Menú (`productos`)**, **Detalle de Producto**, **Inicio** y **Gestión de Menú**.
3. **Registro e Inicio de Sesión funcionales:**
   - Los formularios de `/registro/` y `/login/` crean cuentas reales en Django e inician sesión, reflejándose al instante en `/admin`.

## Cómo ejecutarlo en tu computadora (Windows PowerShell)

1. Abre la carpeta `VINCA_PROJECT` (donde está `manage.py`) en VS Code y activa tu entorno virtual:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Instala las dependencias (incluye **Pillow** para el manejo de imágenes):
   ```powershell
   pip install -r requirements.txt
   ```
3. Crea las tablas en la base de datos:
   ```powershell
   python manage.py makemigrations
   python manage.py migrate
   ```
4. Crea tu cuenta de administrador para entrar a `/admin`:
   ```powershell
   python manage.py createsuperuser
   ```
5. Ejecuta el servidor:
   ```powershell
   python manage.py runserver
   ```
6. Abre en tu navegador:
   - Sitio web: `http://127.0.0.1:8000/`
   - Panel Admin: `http://127.0.0.1:8000/admin/`
