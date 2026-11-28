# Guía de Despliegue en la Nube con PythonAnywhere

Esta guía explica paso a paso cómo publicar **KanbanLab** en una cuenta gratuita (*Beginner*) de [PythonAnywhere](https://www.pythonanywhere.com/) conectada a tu repositorio de GitHub, manteniendo **SQLite** sin cambios en el código.

---

## Paso 1 — Subir tu repositorio local a GitHub

1. Entrá a [github.com](https://github.com/) y creá un repositorio nuevo vacío llamado **`kanbanlab`** (Público, **sin** tildar *"Add a README"* porque ya tenemos el nuestro).
2. Abrí una terminal (PowerShell) dentro de la carpeta `kanbanlab` de tu computadora y ejecutá:

```powershell
cd c:\Users\valen\OneDrive\Desktop\PracticasLab\kanbanlab
git add .
git commit -m "Version 1.0 completa de KanbanLab"
git branch -M main
git remote add origin https://github.com/TU_USUARIO_GITHUB/kanbanlab.git
git push -u origin main
```
*(Reemplazá `TU_USUARIO_GITHUB` por tu nombre de usuario real de GitHub).*

---

## Paso 2 — Crear cuenta gratuita en PythonAnywhere

1. Ingresá a [www.pythonanywhere.com](https://www.pythonanywhere.com/) -> **Pricing & signup** -> **Create a Beginner account** (es 100% gratuita, sin tarjeta de crédito).
2. Elegí un nombre de usuario (por ejemplo `valenkanban`). Tu URL pública será:
   `https://TU_USUARIO.pythonanywhere.com`

> **Nota importante sobre cuentas gratuitas:** Las aplicaciones gratuitas de PythonAnywhere requieren hacer clic en el botón **"Run until 1 month / 3 months from today"** dentro de la pestaña *Web* para mantenerse activas. Revisalo el día previo al examen final (`16/12/2026`) para asegurarte de que esté encendida.

---

## Paso 3 — Clonar el proyecto y crear el entorno virtual en PythonAnywhere

1. En el panel superior de PythonAnywhere entrá a **Consoles** y hacé clic en **Bash**.
2. En la consola negra que se abre, cloná tu repositorio de GitHub:

```bash
git clone https://github.com/TU_USUARIO_GITHUB/kanbanlab.git
cd kanbanlab
```

3. Creá un entorno virtual con **Python 3.12** (o la versión 3.11 / 3.13 que elijas en el Paso 4; **debe ser exactamente el mismo número de versión**) e instalá Flask:

```bash
mkvirtualenv kanbanlab-env --python=/usr/bin/python3.12
pip install -r requirements.txt
```

---

## Paso 4 — Configurar la Web App

1. En la barra superior de PythonAnywhere abrí la pestaña **Web** (si te conviene sin cerrar la consola, abrila en otra pestaña del navegador).
2. Hacé clic en **Add a new web app** -> **Next**.
3. Seleccioná **Manual configuration** *(importante: NO elijas el asistente "Flask", elegí "Manual configuration" para usar tu propio entorno virtual)*.
4. Elegí **Python 3.12** (la misma versión que usaste en `mkvirtualenv`) -> **Next**.

Ahora, dentro de la página de configuración de la pestaña **Web**, completá estos 3 campos:

### A. Sección *Code* -> **Source code**
Escribí la ruta a tu carpeta:
```text
/home/TU_USUARIO/kanbanlab
```
*(Reemplazando `TU_USUARIO` por tu usuario de PythonAnywhere).*

### B. Sección *Virtualenv*
Ingresá la ruta del entorno virtual que creaste en el Paso 3:
```text
/home/TU_USUARIO/.virtualenvs/kanbanlab-env
```

### C. Sección *Code* -> **WSGI configuration file**
1. Hacé clic en el enlace `/var/www/tu_usuario_pythonanywhere_com_wsgi.py`.
2. **Borrá todo** el contenido de ejemplo que trae ese archivo y dejá únicamente estas líneas (cambiando `TU_USUARIO` por tu usuario de PythonAnywhere):

```python
import sys

project_home = '/home/TU_USUARIO/kanbanlab'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from wsgi import application  # noqa
```

3. Hacé clic en el botón verde **Save** (arriba a la derecha) y volvé a la pestaña **Web**.

---

## Paso 5 — Encender y probar la aplicación en vivo

1. Arriba de todo en la pestaña **Web**, hacé clic en el botón verde grande **Reload `tu_usuario.pythonanywhere.com`**.
2. Hacé clic en el enlace de tu sitio (`https://tu_usuario.pythonanywhere.com`).
3. ¡Listo! Vas a ver **KanbanLab** funcionando en internet con HTTPS y el tablero inicial creado automáticamente en SQLite (`/home/TU_USUARIO/kanbanlab/kanbanlab.db`).

---

## Cómo actualizar la nube si hacés un cambio más adelante

Si modificás algo en tu PC y hacés `git push`, en la consola **Bash** de PythonAnywhere solo corrés:

```bash
cd ~/kanbanlab
git pull
```
Y luego tocás el botón verde **Reload** en la pestaña **Web**.
