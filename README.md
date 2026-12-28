# Loterías RD

Descarga los resultados de todas las loterías dominicanas desde
[loteriasdominicanas.com](https://loteriasdominicanas.com), los guarda en una base de datos
local y aplica tus reglas para sugerir números. También prueba cada regla con los sorteos
pasados para ver si de verdad funciona mejor que el azar.

## Instalación (una sola vez)

1. Instala [Python 3.10 o más nuevo](https://www.python.org/downloads/) (en Windows, marca
   **"Add Python to PATH"**) y la extensión **Python** de VS Code.
2. Abre esta carpeta en VS Code (**Archivo → Abrir carpeta**).
3. Abre la terminal (**Terminal → Nueva terminal**) y ejecuta:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## Uso

```bash
python main.py historial --dias 90     # descarga los últimos 90 días (tarda un minuto)
python main.py actualizar              # descarga lo de hoy y ayer (úsalo cada día)
python main.py web                     # interfaz en el navegador (http://localhost:8000)
python main.py loterias                # lista las loterías guardadas
python main.py ver "Quiniela Leidsa"   # últimos resultados de una lotería
python main.py predecir                # predicciones de hoy según tus reglas
python main.py probar --dias 60        # cómo les habría ido a tus reglas
python main.py probar --detalle        # lo mismo, desglosado por lotería
```

También puedes lanzarlos desde **Ejecutar y depurar** (Ctrl+Shift+D) en VS Code.

¿Sin internet o quieres probar primero? `python main.py demo` crea datos al azar y luego
`python main.py --demo probar`.

## Alojamiento en un VPS Ubuntu con Caddy

La aplicación tiene una entrada WSGI en `loterias/wsgi.py`. Gunicorn ejecuta la aplicación y
Caddy recibe el tráfico HTTPS y lo reenvía a Gunicorn. Las selecciones se guardan en
`datos/selecciones.json`; el historial está en `datos/loterias.db`. Ambos archivos quedan en el
disco del VPS. No se necesita Supabase.

1. En el DNS de tu dominio, apunta un registro `A` al IPv4 del VPS. Asegúrate de que los puertos
   `80` y `443` estén permitidos en el firewall del proveedor y del VPS.
2. Conéctate por SSH al VPS y clona el proyecto en tu directorio personal:

   ```bash
   git clone https://github.com/Isma-Battle/loterias-rd.git
   cd loterias-rd
   python3 -m venv .venv
   .venv/bin/pip install -r requirements-vps.txt
   ```

3. Instala Caddy siguiendo [sus instrucciones oficiales para Ubuntu](https://caddyserver.com/docs/install#debian-ubuntu-raspbian).
4. Copia las plantillas y edítalas:

   ```bash
   sudo cp deploy/loterias.service.example /etc/systemd/system/loterias.service
   sudo cp deploy/loterias-update.service.example /etc/systemd/system/loterias-update.service
   sudo cp deploy/loterias-update.timer.example /etc/systemd/system/loterias-update.timer
   sudo cp deploy/Caddyfile.example /etc/caddy/Caddyfile
   sudo nano /etc/systemd/system/loterias.service
   sudo nano /etc/systemd/system/loterias-update.service
   sudo nano /etc/caddy/Caddyfile
   ```

   En ambos archivos systemd, cambia `TU_USUARIO` por tu usuario Linux. En el Caddyfile, cambia
   `TU_DOMINIO` por el dominio que apuntaste al VPS.
5. Inicia los servicios:

   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now loterias
   sudo systemctl enable --now loterias-update.timer
   sudo systemctl reload caddy
   ```

   El timer ejecuta `python main.py actualizar` cada hora. Caddy obtiene y renueva HTTPS
   automáticamente cuando el DNS y los puertos están bien configurados.
6. Abre el dominio y comprueba que puedes cambiar una selección, reiniciar `loterias` y verla
   todavía guardada. Comprueba también desde otro dispositivo. Mantén Render activo hasta pasar
   esas pruebas; luego se puede retirar.

## Escribir tus reglas

Todo se hace en **`loterias/reglas/mis_reglas.py`**. Ahí está explicado qué datos tienes
disponibles y hay un ejemplo listo para copiar. En `loterias/reglas/ejemplos.py` hay más
modelos (espejo, calientes, atrasados).

## Estructura

```
main.py                    comandos
loterias/recolector.py     lee la página de resultados
loterias/db.py             base de datos (datos/loterias.db)
loterias/motor.py          aplica las reglas y hace la prueba histórica
loterias/reglas/           tus reglas y los ejemplos
tests/                     pruebas automáticas
```

## De dónde salen los datos

La página carga los resultados desde su propia API en JSON
(`api.loteriasdominicanas.com`), y el recolector la consulta directamente: una sola
consulta por día trae los ~110 juegos de las 13 loterías (Leidsa, Nacional, Real, Loteka,
Americanas, Nueva York, Florida, La Primera, La Suerte, LoteDom, Anguila, King Lottery y
Haiti Bolet). Hay historial desde abril de 2026; para bajarlo todo:
`python main.py historial --desde 2026-04-01`.

Si algún día deja de descargar, todo lo que depende de la página está en
`loterias/recolector.py`.

## Importante

Los sorteos son aleatorios: ninguna regla puede predecirlos. La prueba histórica existe para
comprobarlo con datos reales. Juega solo lo que estés dispuesto a perder.
