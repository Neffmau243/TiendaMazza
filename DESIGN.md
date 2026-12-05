# TiendaMazza — sistema de interfaz

Modo Operate: herramientas de trabajo para caja e inventario. El usuario pide
conservar la gama original roja y amarilla. El contenido real dirige la jerarquia.

- Marca: TiendaMazza. Logo original vectorial: bolsa comercial con una M geometrica,
  rojo y amarillo; version invertida para fondos rojos. Sin contactos de terceros.
- Tipografia: Manrope variable, alojada localmente; pesos 400, 500 y 600.
- Paleta original: rojo #FF0000, amarillo #FFF200 y blanco #FFFFFF.
- Fondo #F5F5F5, texto #333333 y secundario #666666.
- Acciones y sidebar en rojo #D90000 (variante con contraste para texto blanco).
  Seleccion de navegacion blanca con texto rojo; controles seleccionados en rojo
  suave. Sin fondos amarillos ni crema para destacar cifras, filtros o pagos.
  El amarillo se conserva unicamente en detalles de la marca.
- Estados semanticos diferenciados para activo, stock bajo y error.
- Espaciado: escala de 4 px. Controles de al menos 44 px. Radios 8 px en
  controles y 12 px en superficies. Bordes discretos; sombras solo en overlays.
- Una unica columna de desplazamiento vertical, la del documento. Sin scroll
  propio en sidebar, paneles de dashboard o carrito. Tablas paginadas y scroll
  horizontal solo cuando los datos no caben; barra fina y teclado accesible.
- Sidebar de 224 px a partir de 1024 px; drawer accesible en pantallas menores.
- Formularios con etiquetas persistentes, foco visible y errores asociados.
  Modales con dialog nativo, Escape, foco atrapado y restaurado al cerrar.
- Numeros tabulares. Un solo formato de soles. Graficos con datos reales,
  etiquetas accesibles y sin comparaciones o porcentajes inventados.
- Movimiento de estado de 160 ms; respetar prefers-reduced-motion.

Direccion mantenida para dashboard, caja, productos, compras, historial,
categorias, proveedores, usuarios, reportes e inicio de sesion.

Pulido de interaccion (Emil / Impeccable 4.13.1 / Taste Skill):
- Navegacion por puntero: entrada de contenido de 180 ms con opacidad y 8 px de
  desplazamiento vertical, usando --ease-out. Sin esperar una animacion de salida.
  Menu y cabecera permanecen fijos. Teclado y movimiento reducido instantaneos;
  filtros y anclas de una misma pagina no reinician la vista.
- Respuesta de pulsacion 120 ms solo con puntero; teclado y movimiento reducido instantaneos.
- Estados hover, foco, carga y deshabilitado coherentes. Texto de interfaz de 12 px o mas.
- Paleta roja/amarilla indicada por el usuario por encima de recetas de las skills.

Dashboard: ventas de hoy en un bloque rojo, indicadores enlazados al inventario,
grafico diario con consulta por puntero y botones accesibles, periodos de 7/30 dias
en control segmentado (sin desplegable del sistema), salud de inventario, ranking
de productos y metodos de pago. Todas las cifras proceden de los registros reales.
Sin amarillo en resaltados ni scrolls internos; distribucion adaptada a 375/768/1440 px.
