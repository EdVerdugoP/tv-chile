# TV Chile – lista M3U para VLC

Lista de canales chilenos de transmisión **gratuita** (TV abierta, señales digitales de 13 y Mega,
noticias, canales regionales, radios con video y canales religiosos), organizada por grupos.
Se regenera sola todos los días desde la lista pública de [iptv-org](https://github.com/iptv-org/iptv):
quita los enlaces caídos y excluye los canales de cable de pago.

## Usar en VLC (siempre actualizada)
1. VLC → **Medio → Abrir ubicación de red** (Ctrl+N).
2. Pega la URL "raw" de `chile.m3u`:
   `https://raw.githubusercontent.com/EdVerdugoP/tv-chile/main/chile.m3u`
3. Ver → **Lista de reproducción** (Ctrl+L) para elegir canal.
   Para guardarla como favorito: en la lista, botón derecho → *Guardar lista de reproducción*... o
   añade la URL a "Favoritos" en el panel lateral.

Funciona igual en VLC para iPhone/iPad (Red → Flujo de red) y en Android.

## Notas
- Solo se incluyen señales publicadas por los propios canales. Las retransmisiones desde servidores
  de terceros (IP sin dominio, redes de operadores de cable) se excluyen. TVN, Canal 13, Chilevisión,
  La Red y Mega se ven gratis en sus sitios y apps oficiales.
- Los canales marcados `[Not 24/7]` solo transmiten en ciertos horarios.
- Guía de programación (EPG) incluida en la cabecera (`x-tvg-url`).
- Para actualizar a mano: pestaña **Actions → Actualizar lista → Run workflow**,
  o localmente: `python scripts/actualizar.py chile.m3u`.
