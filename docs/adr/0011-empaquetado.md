# 0011. Empaquetado: instalación editable, servicios separados y Caddy en Docker

Estado: aceptada (fase 8)

## Contexto

Hay que instalar la plataforma de dos formas: el paquete clásico (Apache y systemd en Debian/Ubuntu) y el paquete Docker. Las dos deben dejarla funcionando en menos de 30 minutos, con SQLite o MySQL, con o sin GPU.

## Decisiones

- **Instalación editable** (`pip install -e`) en `/opt/entrenamodelosml` y en la imagen. El servidor sirve `web/` y `locales/` desde la carpeta del código, así que un paquete normal dentro de `site-packages` no los tendría.
- **Dos servicios.** `entrenamodelosml-web` arranca `servir --sin-trabajadores`, la API y las tareas periódicas. `entrenamodelosml-trabajador` arranca la cola. Así se puede reiniciar uno sin el otro y los entrenamientos tienen menos prioridad (`Nice=5`). En Docker son los contenedores `api` y `trabajadores`, con la misma imagen.
- **Clásico con Apache**, como pidió el centro. Apache sirve los archivos estáticos y pasa `/api/` a `127.0.0.1:8000`. El certificado autofirmado de 10 años lleva como SAN el nombre del servidor, `localhost` y sus IP. También se puede usar Let's Encrypt con certbot.
- **Docker con Caddy**, porque da HTTPS sin configurar nada: certificado propio en la red local o Let's Encrypt con un dominio público. Caddy lo pasa todo a la API, que sirve también los estáticos.
- **La configuración en Docker va en variables de entorno.** `ENTRENAMODELOSML_BD_URL`, `_TRABAJADORES`, `_COOKIE_SEGURA` y `_PROXIES` mandan sobre `config.toml`, y los ajustes del panel mandan sobre todo (ADR 0010).
- **Recursos.** Se detectan teniendo en cuenta los límites del contenedor (cgroup `memory.max` y `cpu.max`). Así el perfil recomendado es correcto con `mem_limit` o `--cpus`.
- **Las redes preentrenadas van dentro de la imagen**, en la caché de Keras del usuario. Al usarse se copian a `/datos` sin internet.
- **Certificado de la red al construir.** Si la red inspecciona HTTPS, su certificado se pasa como secreto de BuildKit (`--secret id=ca`). No queda en ninguna capa de la imagen.

## Consecuencias

- Actualizar es copiar el código nuevo sobre `/opt/entrenamodelosml`, sin tocar el `venv` (que guarda las dependencias de los módulos), y ejecutar `pip install -e` y `bd-actualizar`.
- La imagen CPU ocupa 1 GB comprimida, casi toda TensorFlow. La variante `basica` existe para servidores con poca RAM.
