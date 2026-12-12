# SmartBooking – Backend (API REST)

API REST del sistema de reservas del espacio de coworking de **SmartBooking Solutions**. La consume la aplicación móvil Android ([smartbooking-app](https://github.com/smartbooking-ivo-konstantinow/smartbooking-app)).

Proyecto del Final Libre del módulo **Programador de Aplicaciones para Móviles** (ISPC).

📚 **Documentación completa:** [Wiki del proyecto](https://github.com/smartbooking-ivo-konstantinow/smartbooking-app/wiki) · Diseño, Plan de Seguridad, Testing y Accesibilidad.

## Tecnologías

- Python 3.12 o superior · Django 6.1 · Django REST Framework
- Autenticación JWT con djangorestframework-simplejwt (rotación y blacklist)
- MySQL 8.4 en Docker
- Variables de entorno con python-dotenv
- Pruebas de la API con Postman + Newman

## Requisitos previos

- [Git](https://git-scm.com/)
- [Python 3.12 o superior](https://www.python.org/downloads/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/), **abierto** antes de empezar
- [Node.js](https://nodejs.org/) (solo para ejecutar las pruebas con Newman)

> **Importante (Windows):** usar una terminal **sin** permisos de administrador. Los archivos creados como administrador generan errores de permisos al trabajar con el usuario normal.

## Instalación paso a paso

Los comandos son para **PowerShell** (Windows). Las variantes para Linux/Mac se indican aparte.

### 1. Clonar el repositorio

```powershell
git clone https://github.com/smartbooking-ivo-konstantinow/smartbooking-backend.git
cd smartbooking-backend
```

### 2. Crear el entorno virtual e instalar las dependencias

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux/Mac: `source venv/bin/activate`.

El prompt debe empezar con `(venv)`. Si PowerShell bloquea la activación, ejecutar una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y repetir.

### 3. Configurar las variables de entorno

Copiar el archivo de ejemplo:

```powershell
Copy-Item .env.example .env
```

Completar en `.env` los valores vacíos:

| Variable | Valor |
|---|---|
| `SECRET_KEY` | Una clave aleatoria. Generarla con el comando de abajo |
| `DB_PASSWORD` | Una contraseña para el usuario de la base |
| `DB_ROOT_PASSWORD` | Otra contraseña, para el usuario root de MySQL |

```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Las demás variables pueden quedar con los valores del ejemplo:

| Variable | Para qué sirve |
|---|---|
| `DB_NAME`, `DB_USER`, `DB_HOST`, `DB_PORT` | Conexión con la base de datos del contenedor |
| `DEBUG` | `True` en desarrollo. En producción debe ser `False`. Si falta, vale `False` (valor seguro por defecto) y el Django Admin se ve sin estilos |
| `ALLOWED_HOSTS` | Hosts desde los que se acepta la API, separados por comas. El valor del ejemplo (`localhost,127.0.0.1,10.0.2.2`) permite usar la app con el emulador (`10.0.2.2`) y con un celular por USB (`127.0.0.1`) |

El archivo `.env` está excluido del repositorio y nunca debe subirse.

### 4. Levantar la base de datos

```powershell
docker compose up -d
docker compose ps
```

El contenedor `smartbooking-db` debe figurar como **running**. Esperar unos 20 segundos la primera vez, mientras MySQL se inicializa.

### 5. Crear las tablas

```powershell
python manage.py migrate
```

### 6. Crear los usuarios de demostración

```powershell
python manage.py crear_datos_demo
```

### 7. Iniciar el servidor

```powershell
python manage.py runserver
```

Debe mostrar `Starting development server at http://127.0.0.1:8000/`. Dejar esa terminal abierta.

**Verificación:** en otra terminal, `curl.exe http://127.0.0.1:8000/api/perfil/` debe responder un JSON con `"detail"` (401: el endpoint exige token). Eso confirma que la API funciona.

## Credenciales de demostración

Usuarios de prueba creados por `crear_datos_demo`. **Son de demostración, no reales:** no deben existir en un entorno productivo.

| Rol | Email | Contraseña | Uso |
|---|---|---|---|
| Administrador | admin@smartbooking.com | Admin#2026 | Gestión de usuarios y de todas las reservas |
| Usuario | prueba@mail.com | Clave#123 | Flujo normal de un cliente |
| Usuario | atacante@mail.com | Clave#123 | Pruebas de acceso indebido a datos de terceros |

El Administrador también puede ingresar al panel de Django Admin: http://127.0.0.1:8000/admin/ (permite verificar que lo hecho desde la app se refleja en la base, y viceversa).

## Endpoints

### Autenticación y perfil

| Método | Endpoint | Descripción | Acceso |
|---|---|---|---|
| POST | `/api/auth/register/` | Registro de usuario | Público |
| POST | `/api/auth/login/` | Obtención de access y refresh | Público |
| POST | `/api/auth/refresh/` | Renovación del access (con rotación) | Con refresh |
| POST | `/api/auth/logout/` | Cierre de sesión (blacklist del refresh) | Autenticado |
| GET | `/api/perfil/` | Datos del usuario autenticado | Autenticado |
| PUT | `/api/perfil/` | Edición del nombre y apellido (`rol` y `email` son de solo lectura) | Autenticado |

### Reservas

| Método | Endpoint | Descripción | Acceso |
|---|---|---|---|
| GET | `/api/reservas/` | Listado de reservas | Usuario: las propias · Administrador: todas |
| POST | `/api/reservas/` | Creación de una reserva | Autenticado |
| GET | `/api/reservas/{id}/` | Detalle de una reserva | Dueño o Administrador |
| PUT | `/api/reservas/{id}/` | Modificación completa | Dueño o Administrador |
| PATCH | `/api/reservas/{id}/` | Modificación parcial | Dueño o Administrador |
| DELETE | `/api/reservas/{id}/` | Cancelación | Dueño o Administrador |

Si un usuario intenta acceder a una reserva ajena, la API responde **404** (no revela que la reserva existe).

### Usuarios (solo Administrador)

| Método | Endpoint | Descripción | Acceso |
|---|---|---|---|
| GET | `/api/usuarios/` | Listado de usuarios | Administrador |
| GET | `/api/usuarios/{id}/` | Detalle de un usuario | Administrador |
| PATCH | `/api/usuarios/{id}/` | Activar/desactivar (`is_active`) o cambiar el rol (`rol`) | Administrador |

Un Usuario común recibe **403**. El Administrador no puede desactivarse ni quitarse el rol a sí mismo (**400**). Cada modificación queda registrada en `logs/security.log` (`accion=modificar_usuario`).

### Errores

Las respuestas de error son JSON estructurados que la app muestra al usuario: `{"detail": "..."}` para errores generales (401, 403, 404) y `{"campo": ["..."]}` para errores de validación (400).

## Reglas de negocio

| Regla | Descripción | Dónde se valida |
|---|---|---|
| RN01 | Dos reservas no pueden superponerse en la misma franja horaria | Backend (`ReservaSerializer`) |
| RN02 | No se puede reservar en una fecha u horario pasados | App y backend |
| RN03 | La hora de fin debe ser posterior a la de inicio | App, backend y base de datos (CHECK) |
| RN04 | Un Usuario solo puede ver, modificar o cancelar sus propias reservas | Backend (queryset filtrado por usuario → 404 en reservas ajenas) |
| RN05 | Solo el Administrador puede gestionar usuarios y ver reservas de terceros | Backend (permiso `EsAdministrador` y filtrado por rol) |

## Base de datos

- Script completo: [`docs/smartbooking.sql`](docs/smartbooking.sql) (13 tablas; regenerable con `python manage.py exportar_esquema`)
- DER: [`docs/DER-Smart.jpg`](docs/DER-Smart.jpg)
- Modelo relacional y diagrama de clases: página [Diseño de la Wiki](https://github.com/smartbooking-ivo-konstantinow/smartbooking-app/wiki/Diseño)

## Pruebas de la API (Postman + Newman)

La colección (`tests/api/smartbooking.postman_collection.json`) tiene **31 requests y 51 aserciones** (AUT-API-01 a 31), organizados en carpetas por recurso: `auth`, `reservas` y `usuarios`. Es reproducible: busca los IDs por email, genera la fecha de mañana en un pre-request y limpia al final lo que crea.

**Requisito:** el servidor corriendo y los datos de demostración cargados (pasos 6 y 7).

### Con Newman (línea de comandos)

```powershell
npm install -g newman newman-reporter-htmlextra
newman run tests/api/smartbooking.postman_collection.json -e tests/api/smartbooking.postman_environment.json -r "cli,htmlextra" --reporter-htmlextra-export tests/api/reporte-newman.html
```

Resultado esperado: **31/31 requests, 51/51 aserciones**. El reporte queda en `tests/api/reporte-newman.html`.

> En PowerShell, `"cli,htmlextra"` va entre comillas: sin ellas, la coma se interpreta como separador de argumentos.

### Con Postman (interfaz gráfica)

1. **Import** → elegir la colección y el environment `tests/api/smartbooking.postman_environment.json` (define `base_url = http://127.0.0.1:8000/api`).
2. Seleccionar el environment **SmartBooking local** arriba a la derecha.
3. Ejecutar la colección completa con **Run collection**, o los requests en orden: los de login guardan los tokens para los demás.

## Seguridad

- Contraseñas con mínimo 9 caracteres, letras, números y un carácter especial
- JWT: access de 15 minutos, refresh de 1 día, rotación y blacklist
- Permiso por defecto `IsAuthenticated` (cerrado por defecto)
- Cada usuario accede solo a sus propias reservas (protección contra IDOR)
- El usuario de una reserva se toma del token, nunca del cuerpo de la solicitud
- Campos sensibles (`rol`, `email`, `usuario`) de solo lectura: protección contra asignación masiva
- Secretos y configuración en `.env`, fuera del repositorio; `DEBUG` en `False` por defecto
- `ALLOWED_HOSTS` restringido a los hosts conocidos
- Auditoría en `logs/security.log`: intentos de login fallidos, accesos denegados (403), intentos sobre recursos ajenos (404) y modificaciones administrativas. Cada registro incluye fecha y hora, usuario, acción, recurso y resultado, sin contraseñas ni tokens

El Plan de Seguridad completo está en la [Wiki del proyecto](https://github.com/smartbooking-ivo-konstantinow/smartbooking-app/wiki/Ciberseguridad).

## Solución de problemas

| Problema | Solución |
|---|---|
| `docker compose` no conecta con Docker | Abrir Docker Desktop y esperar a que diga *Engine running* |
| El puerto 3306 está ocupado | Hay otro MySQL instalado: en `docker-compose.yml` cambiar a `"3307:3306"` y en `.env` poner `DB_PORT=3307` |
| `MySQL 8.4 or later is required` | Usar la imagen `mysql:8.4` del `docker-compose.yml` (no otra versión) |
| `400 Bad Request` / `DisallowedHost` | El host no está en `ALLOWED_HOSTS`: revisar esa variable en `.env` (paso 3) y reiniciar el servidor |
| El Django Admin se ve sin estilos | Falta `DEBUG=True` en el `.env` (paso 3): agregarlo y reiniciar el servidor |
| Newman: `getaddrinfo ENOTFOUND {{base_url}}` | Falta el environment: agregar `-e tests/api/smartbooking.postman_environment.json` al comando |
| `detected dubious ownership` en Git | La carpeta se clonó como administrador: volver a clonarla desde una terminal normal |
| El servidor deja de responder | En Windows, un clic dentro de la terminal la pausa: presionar **Esc** |