El martes se cayó la pasarela de pagos a las nueve de la mañana. Nadie recibió la alerta porque el webhook apuntaba a un entorno de pruebas antiguo.

Tardé veinte minutos en localizar el fallo. Revisé los logs de Nginx, vi el error 502 repetido cada tres segundos y corregí la URL en el panel de despliegue. A las 9:24 volvieron a entrar pedidos.

El problema no tenía misterio técnico. Faltaba una prueba automática tras cada despliegue que comprobara el destino real del webhook. La añadí esa misma tarde en doce líneas de bash. Desde entonces, si alguien rompe esa ruta en staging o en producción, el pipeline frena antes de publicar.
