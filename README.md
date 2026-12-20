# Grata Luz — tienda y panel de administración (Coolify)

Se ha conservado el estilo, textos, imágenes, animaciones, catálogo inicial de 20 productos y funcionamiento de la tienda original proporcionada en `Grata Luz.html`. Se agregó un panel de gestión protegido en `/admin`, una API Node.js y persistencia en PostgreSQL.

## Desplegar en Coolify

1. Conecta el repositorio GitHub `jm181987/grataluz` como **Application** en Coolify.
2. Selecciona **Dockerfile** como *Build Pack*. Ruta Dockerfile: `./Dockerfile`, puerto de aplicación: **3000**.
3. Configura en Coolify las variables de entorno privadas:
   - `DATABASE_URL`: URL PostgreSQL facilitada, sin publicarla en el repositorio.
   - `ADMIN_EMAIL`: correo para el primer administrador.
   - `ADMIN_PASSWORD`: contraseña segura de al menos 14 caracteres para el primer administrador.
   - `SESSION_SECRET`: valor aleatorio, preferentemente generado con `openssl rand -hex 32`.
   - `PORT=3000` (opcional, preconfigurado).
   - `PGSSL=require` solo si tu servidor PostgreSQL requiere TLS.
4. Asigna un dominio HTTPS a la aplicación y despliega. La aplicación crea sus tablas `gl_*` automáticamente **sin eliminar tablas preexistentes**. Si no hay productos en `gl_products`, importa los 20 productos de referencia del HTML original.
5. Abre `/admin`, inicia sesión con `ADMIN_EMAIL` y `ADMIN_PASSWORD`, y gestiona la tienda.

### Rutas

- `/` — tienda pública sin cambio de diseño.
- `/admin` — panel de administración.
- `/health` — comprobación básica de salud.

### Funcionalidad del panel

- Resumen: indicadores de productos, solicitudes, importe de referencia y alertas de stock.
- Productos: altas, cambios, bajas, imágenes, descripción, precio, talles, inventario y publicación.
- Categorías: altas, cambios, bajas, orden y visibilidad.
- Pedidos: consultas recibidas, seguimiento, notas y datos de contacto si se completan posteriormente.
- Contenido: textos principales, imágenes de portada, colecciones, tienda física, galería e Instagram.
- Administradores: alta, roles y bajas (solo propietario).
- Seguridad: autenticación por sesión HttpOnly, contraseñas con scrypt y cambio de contraseña.

### Notas importantes

- El HTML inicial contiene precios y talles de **demostración**. Revísalos antes de vender. Los pedidos se envían a Instagram para coordinación; la aplicación **no cobra** ni confirma pagos automáticamente.
- Las imágenes subidas se guardan en PostgreSQL (`gl_media`), por lo que no se pierden al redeplegar el contenedor.
- No se almacena la contraseña de PostgreSQL en el código ni en la imagen Docker.
- Usa el dominio de producción bajo HTTPS. Considera rotar las credenciales de PostgreSQL suministradas en el chat.
- El backend es necesario para que el panel guarde cambios. Para ejecución local: `npm install`, define las variables de entorno en tu terminal y ejecuta `npm start`.

## Vista previa al compartir

En Coolify puedes configurar `SITE_URL` con la URL pública completa de la tienda (incluido https://). Si la omites, se usan el encabezado Host y el protocolo indicado por X-Forwarded-Proto. La portada usa la foto site-02.jpg para Open Graph y X.
