# Guía de Despliegue en la Nube con PythonAnywhere

> **Aplicación publicada y activa en producción:** [https://valegoro502.pythonanywhere.com/](https://valegoro502.pythonanywhere.com/)

Esta guía documenta paso a paso cómo se publicó **KanbanLab** en una cuenta gratuita (*Beginner*) de [PythonAnywhere](https://www.pythonanywhere.com/) conectada al repositorio de GitHub (`https://github.com/Valegoro502/kanbanlab`), manteniendo **SQLite** sin cambios en el código.

---

## Paso 1 — Subir el repositorio local a GitHub

1. Crear un repositorio público llamado **`kanbanlab`** en [github.com/Valegoro502/kanbanlab](https://github.com/Valegoro502/kanbanlab).
2. Desde una terminal (PowerShell) dentro de la carpeta `kanbanlab` de la computadora:

```powershell
cd c:\Users\valen\OneDrive\Desktop\PracticasLab\kanbanlab
git add .
git commit -m "Version 1.0 completa de KanbanLab"
git branch -M main
git remote add origin https://github.com/Valegoro502/kanbanlab.git
git push -u origin main
```

---

## Paso 2 — Cuenta gratuita en PythonAnywhere

1. Ingresar a [www.pythonanywhere.com](https://www.pythonanywhere.com/) -> **Pricing & signup** -> **Create a Beginner account** (100% gratuita, sin tarjeta de crédito).
2. Usuario configurado: **`valegoro502`**, con URL pública:
   `https://valegoro502.pythonanywhere.com/`

> **Nota importante sobre cuentas gratuitas:** Las aplicaciones gratuitas de PythonAnywhere requieren hacer clic en el botón **"Run until 1 month / 3 months from today"** dentro de la pestaña *Web* para mantenerse activas. Revisarlo el día previo al examen final (`16/12/2026`) para asegurarse de que esté encendida.

---

## Paso 3 — Clonar el proyecto y crear el entorno virtual en PythonAnywhere

1. En el panel superior de PythonAnywhere entrar a **Consoles** y abrir una consola **Bash**.
2. Clonar el repositorio desde GitHub:

```bash
git clone https://github.com/Valegoro502/kanbanlab.git
cd kanbanlab
```

3. Crear el entorno virtual con **Python 3.12** (coincidiendo con la versión elegida en el Paso 4) e instalar Flask:

```bash
mkvirtualenv kanbanlab-env --python=/usr/bin/python3.12
pip install -r requirements.txt
```

---

## Paso 4 — Configurar la Web App

1. En la barra superior de PythonAnywhere abrir la pestaña **Web**.
2. Hacer clic en **Add a new web app** -> **Next**.
3. Seleccionar **Manual configuration** *(para utilizar el entorno virtual propio)*.
4. Elegir **Python 3.12** -> **Next**.

Campos configurados dentro de la pestaña **Web**:

### A. Sección *Code* -> **Source code**
```text
/home/valegoro502/kanbanlab
```

### B. Sección *Virtualenv*
```text
/home/valegoro502/.virtualenvs/kanbanlab-env
```

### C. Sección *Code* -> **WSGI configuration file**
1. Abrir el archivo `/var/www/valegoro502_pythonanywhere_com_wsgi.py`.
2. Reemplazar el contenido por defecto dejando únicamente:

```python
import sys

project_home = '/home/valegoro502/kanbanlab'
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from wsgi import application  # noqa
```

3. Guardar con **Save** y volver a la pestaña **Web**.

---

## Paso 5 — Encender y verificar la aplicación en vivo

1. En la pestaña **Web**, presionar el botón verde **Reload `valegoro502.pythonanywhere.com`**.
2. Acceder a **[https://valegoro502.pythonanywhere.com/](https://valegoro502.pythonanywhere.com/)**.
3. La aplicación inicia con HTTPS y genera automáticamente la base de datos SQLite (`/home/valegoro502/kanbanlab/kanbanlab.db`) con el tablero inicial.

---

## Cómo actualizar la nube si hacés un cambio en tu PC

Después de hacer `git commit` y `git push` desde tu computadora, abrí la consola **Bash** en PythonAnywhere y corré:

```bash
cd ~/kanbanlab
git pull
```
Y luego presioná el botón verde **Reload `valegoro502.pythonanywhere.com`** en la pestaña **Web**.
