r"""Carga datos ficticios una sola vez, en una transaccion y sin borrar registros.

Desde la raiz: .\.venv\Scripts\python.exe -X utf8 revenge_backend/seed_demo.py
"""

from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
import random

from dotenv import dotenv_values
import pymysql


MARKER = '[DEMO-MAZZA]'
CATALOG = {
    'Arroz, pastas y harinas': 'Arroz extra 1 kg@5.50|Arroz integral 1 kg@7.90|Arroz superior 5 kg@23.90|Fideos spaghetti 500 g@3.80|Fideos tallarin 500 g@3.80|Fideos tornillo 250 g@2.50|Fideos cabello de angel 250 g@2.40|Harina sin preparar 1 kg@5.90|Harina preparada 1 kg@6.50|Harina integral 1 kg@7.50|Quinua blanca 500 g@9.90|Lentejas 500 g@4.90|Frejol canario 500 g@6.90|Garbanzo 500 g@5.90|Maiz cancha 500 g@4.50',
    'Aceites y condimentos': 'Aceite vegetal 1 L@9.90|Aceite vegetal 5 L@44.90|Aceite de oliva 500 ml@22.90|Aceite de girasol 1 L@12.90|Sal de mesa 1 kg@2.00|Sal marina 500 g@3.90|Pimienta molida 30 g@3.50|Comino molido 30 g@2.90|Oregano seco 20 g@2.50|Ajo molido 100 g@3.90|Aji amarillo molido 200 g@5.90|Aji panca molido 200 g@5.90|Vinagre tinto 500 ml@4.50|Sillao 500 ml@6.50|Sazonador completo 100 g@4.90',
    'Conservas y salsas': 'Atun en trozos 170 g@7.50|Atun desmenuzado 170 g@5.90|Filete de atun 170 g@9.90|Sardinas en tomate 425 g@8.90|Duraznos en almibar 820 g@12.90|Pina en conserva 565 g@10.90|Choclo en conserva 340 g@6.90|Arvejas en conserva 300 g@5.90|Pasta de tomate 160 g@3.50|Salsa de tomate 400 g@5.90|Mayonesa 500 g@9.90|Ketchup 400 g@7.90|Mostaza 200 g@5.50|Salsa golf 200 g@5.90|Aceitunas verdes 250 g@8.50',
    'Agua y gaseosas': 'Agua sin gas 625 ml@1.50|Agua sin gas 1 L@2.50|Agua sin gas 2.5 L@3.90|Agua sin gas 7 L@9.90|Agua con gas 625 ml@2.00|Agua con gas 2 L@4.90|Gaseosa cola 500 ml@3.00|Gaseosa cola 1.5 L@6.90|Gaseosa cola 3 L@10.90|Gaseosa sabor nacional 500 ml@3.00|Gaseosa sabor nacional 1.5 L@6.90|Gaseosa sabor nacional 3 L@10.90|Gaseosa naranja 500 ml@2.50|Gaseosa lima limon 1.5 L@5.90|Agua saborizada limon 600 ml@2.90',
    'Jugos y bebidas': 'Nectar durazno 1 L@4.90|Nectar mango 1 L@4.90|Nectar naranja 1 L@4.90|Nectar pina 1 L@4.90|Nectar pera 1 L@4.90|Jugo de naranja 300 ml@2.50|Jugo de manzana 300 ml@2.50|Jugo de uva 300 ml@2.50|Chicha morada 1 L@5.90|Emoliente embotellado 500 ml@3.50|Bebida isotónica limon 500 ml@3.90|Bebida isotónica naranja 500 ml@3.90|Bebida de coco 1 L@8.90|Te helado durazno 500 ml@3.50|Bebida de avena 1 L@9.90',
    'Leches y derivados': 'Leche evaporada entera 390 g@4.50|Leche evaporada light 390 g@4.90|Leche fresca entera 1 L@5.90|Leche fresca descremada 1 L@6.50|Leche sin lactosa 1 L@7.50|Leche chocolatada 1 L@6.90|Leche chocolatada 200 ml@2.00|Leche condensada 393 g@7.90|Crema de leche 200 ml@5.90|Mantequilla con sal 200 g@9.90|Mantequilla sin sal 200 g@10.50|Margarina 250 g@5.90|Manjar blanco 250 g@6.90|Bebida de soya 1 L@7.90|Leche en polvo 400 g@19.90',
    'Yogures y quesos': 'Yogur fresa 1 kg@8.90|Yogur vainilla 1 kg@8.90|Yogur durazno 1 kg@8.90|Yogur natural 1 kg@9.90|Yogur griego natural 150 g@4.50|Yogur griego arandanos 150 g@4.90|Yogur bebible fresa 180 ml@2.20|Yogur bebible vainilla 180 ml@2.20|Queso fresco 250 g@10.90|Queso edam 200 g@12.90|Queso mozzarella 250 g@14.90|Queso parmesano 100 g@8.90|Queso crema 200 g@11.90|Queso gouda 200 g@13.90|Queso andino 250 g@12.50',
    'Panaderia': 'Pan de molde blanco 500 g@7.90|Pan de molde integral 500 g@8.90|Pan de molde multigrano 500 g@9.90|Pan hamburguesa 6 unidades@6.90|Pan hot dog 6 unidades@6.50|Tostadas clasicas 200 g@4.90|Tostadas integrales 200 g@5.90|Pan pita 6 unidades@5.90|Tortillas de trigo 10 unidades@7.90|Queque de vainilla 350 g@8.90|Queque de chocolate 350 g@9.90|Muffins de arandanos 4 unidades@8.50|Croissants 4 unidades@7.50|Paneton clasico 900 g@24.90|Pionono de manjar 300 g@10.90',
    'Galletas': 'Galletas de soda 6 paquetes@4.90|Galletas de vainilla 6 paquetes@5.50|Galletas de chocolate 6 paquetes@5.90|Galletas rellenas fresa 144 g@3.50|Galletas rellenas vainilla 144 g@3.50|Galletas rellenas chocolate 144 g@3.90|Galletas integrales 200 g@4.90|Galletas de avena 200 g@5.50|Galletas con chispas 180 g@5.90|Galletas de coco 150 g@3.90|Wafer vainilla 100 g@2.50|Wafer chocolate 100 g@2.50|Wafer fresa 100 g@2.50|Rosquitas tradicionales 200 g@4.50|Galletas de agua 200 g@3.90',
    'Snacks salados': 'Papas fritas clasicas 150 g@6.90|Papas fritas onduladas 150 g@7.50|Papas sabor pollo 150 g@7.50|Tortillas de maiz 150 g@6.90|Palitos de queso 100 g@4.50|Chifles salados 150 g@5.90|Chifles dulces 150 g@5.90|Camote frito 150 g@5.50|Cancha serrana 200 g@4.90|Mani salado 100 g@3.50|Mani con pasas 150 g@5.50|Habas tostadas 150 g@4.50|Mix de frutos secos 200 g@12.90|Popcorn para microondas 90 g@3.90|Pretzels salados 150 g@5.90',
    'Golosinas y chocolates': 'Chocolate de leche 100 g@5.90|Chocolate bitter 100 g@7.90|Chocolate con mani 100 g@6.50|Chocolate blanco 100 g@6.90|Barra de chocolate 30 g@2.00|Bombones surtidos 200 g@14.90|Caramelos de limon 100 g@3.00|Caramelos de menta 100 g@3.00|Caramelos de cafe 100 g@3.50|Gomitas de frutas 100 g@3.90|Gomitas acidas 100 g@4.50|Chupetines surtidos 20 unidades@5.90|Chicle de menta 10 unidades@2.50|Marshmallows 200 g@5.90|Turron tradicional 500 g@15.90',
    'Desayuno y cereales': 'Avena en hojuelas 500 g@4.90|Avena instantanea 500 g@5.90|Cereal de maiz 300 g@9.90|Cereal de chocolate 300 g@11.90|Cereal integral 300 g@12.90|Granola con miel 400 g@14.90|Miel de abeja 250 g@16.90|Mermelada de fresa 320 g@7.50|Mermelada de durazno 320 g@7.50|Mermelada de naranja 320 g@7.50|Cafe molido 250 g@14.90|Cafe instantaneo 100 g@12.90|Cacao en polvo 200 g@8.90|Azucar rubia 1 kg@4.50|Azucar blanca 1 kg@4.90',
    'Infusiones y reposteria': 'Te negro 25 sobres@3.90|Te verde 25 sobres@5.90|Manzanilla 25 sobres@3.90|Anis 25 sobres@3.50|Hierba luisa 25 sobres@3.90|Boldo 25 sobres@4.50|Canela entera 20 g@2.90|Clavo de olor 15 g@2.90|Esencia de vainilla 100 ml@3.50|Polvo de hornear 100 g@3.90|Gelatina fresa 150 g@3.50|Gelatina pina 150 g@3.50|Flan de vainilla 100 g@3.90|Cobertura de chocolate 200 g@7.90|Coco rallado 100 g@4.90',
    'Congelados y helados': 'Papas prefritas 1 kg@12.90|Hamburguesas de res 6 unidades@15.90|Nuggets de pollo 500 g@16.90|Croquetas de pollo 500 g@14.90|Pizza mozzarella 400 g@18.90|Pizza americana 400 g@19.90|Mix de verduras 500 g@7.90|Arvejas congeladas 500 g@6.90|Choclo desgranado 500 g@7.50|Fresas congeladas 500 g@12.90|Helado vainilla 1 L@15.90|Helado chocolate 1 L@15.90|Helado lucuma 1 L@16.90|Paleta de frutas 6 unidades@10.90|Hielo en bolsa 2 kg@5.90',
    'Carnes y embutidos': 'Pechuga de pollo 500 g@12.90|Filete de pollo 500 g@14.90|Alitas de pollo 500 g@8.90|Carne molida de res 500 g@15.90|Bistec de res 500 g@19.90|Chuleta de cerdo 500 g@14.90|Lomo de cerdo 500 g@16.90|Salchicha tipo hot dog 250 g@6.90|Jamon ingles 200 g@8.90|Jamon de pavita 200 g@10.90|Jamonada 200 g@5.90|Chorizo parrillero 400 g@13.90|Tocino ahumado 200 g@12.90|Salame 150 g@11.90|Huevos rosados 15 unidades@10.50',
    'Frutas': 'Manzana roja 1 kg@6.90|Manzana verde 1 kg@7.90|Platano de seda 1 kg@3.90|Naranja de jugo 1 kg@3.50|Mandarina 1 kg@4.90|Limon sutil 500 g@3.50|Papaya 1 kg@4.50|Pina golden por unidad@6.90|Mango 1 kg@5.90|Uva red globe 500 g@5.50|Fresa 250 g@4.90|Arandanos 125 g@6.90|Palta fuerte 500 g@5.90|Granadilla 500 g@5.50|Maracuya 500 g@4.50',
    'Verduras y hortalizas': 'Papa blanca 1 kg@2.90|Papa amarilla 1 kg@4.50|Cebolla roja 1 kg@3.50|Tomate italiano 1 kg@4.50|Zanahoria 1 kg@2.90|Zapallo macre 500 g@2.50|Camote amarillo 1 kg@3.50|Yuca 1 kg@3.90|Pepino por unidad@1.90|Lechuga americana por unidad@2.50|Brocoli por unidad@3.90|Coliflor por unidad@4.90|Espinaca 250 g@2.90|Ajo entero 200 g@3.50|Culantro por atado@1.50',
    'Limpieza del hogar': 'Detergente en polvo 800 g@9.90|Detergente liquido 1 L@14.90|Lavavajilla pasta 500 g@5.90|Lavavajilla liquido 750 ml@8.90|Lejia 1 L@3.50|Desinfectante lavanda 1 L@6.90|Limpiador multiuso 900 ml@7.90|Limpiavidrios 500 ml@6.90|Suavizante de ropa 900 ml@9.90|Jabon de lavar 220 g@2.90|Esponjas de cocina 3 unidades@3.90|Bolsas de basura 10 unidades@5.90|Papel toalla 2 rollos@6.90|Servilletas 100 unidades@2.90|Ambientador en aerosol 360 ml@8.90',
    'Cuidado personal': 'Papel higienico 4 rollos@6.90|Papel higienico 12 rollos@17.90|Jabon de tocador 90 g@2.50|Jabon liquido manos 400 ml@8.90|Shampoo familiar 400 ml@14.90|Acondicionador 400 ml@14.90|Pasta dental 90 g@5.90|Cepillo dental suave@4.90|Enjuague bucal 250 ml@12.90|Desodorante roll on 50 ml@9.90|Desodorante aerosol 150 ml@12.90|Toallas higienicas 10 unidades@5.90|Panales talla M 20 unidades@22.90|Toallitas humedas 80 unidades@8.90|Protector solar FPS50 100 ml@29.90',
    'Mascotas': 'Alimento perro adulto pollo 1 kg@12.90|Alimento perro adulto carne 1 kg@13.90|Alimento cachorro 1 kg@15.90|Alimento perro adulto 3 kg@34.90|Alimento perro raza pequena 1 kg@16.90|Alimento gato adulto 1 kg@18.90|Alimento gatito 1 kg@21.90|Alimento gato esterilizado 1 kg@22.90|Comida humeda gato atun 85 g@3.90|Comida humeda gato pollo 85 g@3.90|Comida humeda perro carne 100 g@4.50|Galletas para perro 200 g@6.90|Arena sanitaria 5 kg@19.90|Shampoo para perro 250 ml@14.90|Bolsas sanitarias 3 rollos@8.90',
}


def money(value):
    return Decimal(str(value)).quantize(Decimal('0.01'))


def barcode(number):
    body = f'200999{number:06d}'
    check = (-sum(int(n) * (1 if i % 2 == 0 else 3) for i, n in enumerate(body))) % 10
    return body + str(check)


def restock_today(cur, products, providers, warehouse, now, rng):
    """Veinte reposiciones de hoy para poblar tambien los reportes recientes."""
    healthy = [p for p in products if p['stock'] > 8]
    selected = rng.sample(healthy, 100)
    for batch in range(20):
        items = [(p, rng.randint(2, 8)) for p in selected[batch * 5:batch * 5 + 5]]
        subtotal = sum((p['cost'] * quantity for p, quantity in items), Decimal(0))
        tax = money(subtotal * Decimal('0.18'))
        cur.execute('INSERT INTO compras (numero_factura,proveedor_id,usuario_id,subtotal,impuestos,total,observaciones,fecha,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                    (f'DEMO-R-{batch + 1:05d}', providers[batch], warehouse, subtotal, tax, subtotal + tax, MARKER + ' Reposicion ficticia de hoy', now, now))
        purchase_id = cur.lastrowid
        for p, quantity in items:
            cur.execute('INSERT INTO detalle_compra (compra_id,producto_id,cantidad,precio_unitario) VALUES (%s,%s,%s,%s)',
                        (purchase_id, p['id'], quantity, p['cost']))
            cur.execute('INSERT INTO movimientos_inventario (producto_id,tipo,cantidad,stock_anterior,stock_nuevo,referencia_id,referencia_tipo,motivo,usuario_id,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                        (p['id'], 'entrada', quantity, p['stock'], p['stock'] + quantity, purchase_id, 'compra', MARKER + ' Reposicion de prueba', warehouse, now))
            p['stock'] += quantity
            p['target'] += quantity


def main():
    rng = random.Random(20261205)
    now = datetime.now(timezone(timedelta(hours=-5))).replace(tzinfo=None, microsecond=0)
    config = dotenv_values(Path(__file__).with_name('.env'))
    connection = pymysql.connect(
        host=config['DB_HOST'], port=int(config['DB_PORT']),
        user=config['DB_USER'], password=config['DB_PASSWORD'],
        database=config['DB_NAME'], charset='utf8mb4', autocommit=False,
        cursorclass=pymysql.cursors.DictCursor,
    )
    try:
        with connection.cursor() as cur:
            cur.execute('SELECT id FROM productos WHERE descripcion LIKE %s LIMIT 1', (MARKER + '%',))
            if cur.fetchone():
                print('Los datos de ejemplo ya estan cargados; no se duplicaron.')
                return
            cur.execute('SELECT id, rol_id FROM usuarios WHERE estado_id = 1 AND deleted_at IS NULL')
            users = cur.fetchall()
            admin = next(u['id'] for u in users if u['rol_id'] == 1)
            cashier = next((u['id'] for u in users if u['rol_id'] == 2), admin)
            warehouse = next((u['id'] for u in users if u['rol_id'] == 3), admin)
            products = []
            for category, entries in CATALOG.items():
                entries = entries.split('|')
                assert len(entries) == 15, category
                cur.execute('SELECT id FROM categorias WHERE nombre = %s AND deleted_at IS NULL LIMIT 1', (category,))
                row = cur.fetchone()
                if row:
                    category_id = row['id']
                else:
                    cur.execute('INSERT INTO categorias (nombre, descripcion, created_by) VALUES (%s, %s, %s)',
                                (category, MARKER + ' Categoria de demostracion', admin))
                    category_id = cur.lastrowid
                for entry in entries:
                    name, price = entry.rsplit('@', 1)
                    price = money(price)
                    cost = money(price * Decimal(rng.randint(65, 82)) / 100)
                    number = len(products) + 1
                    cur.execute('INSERT INTO productos (codigo_barras, nombre, descripcion, categoria_id, precio_compra, precio_venta, stock, stock_minimo, created_by) VALUES (%s,%s,%s,%s,%s,%s,0,8,%s)',
                                (barcode(number), name, MARKER + ' Producto ficticio para pruebas; precio referencial en soles.', category_id, cost, price, admin))
                    target = 0 if number % 25 == 0 else rng.randint(1, 5) if number % 25 in (1, 2, 3) else rng.randint(20, 180)
                    products.append({'id': cur.lastrowid, 'price': price, 'cost': cost, 'target': target, 'stock': 0})
            assert len(products) == 300
            providers = []
            names = ['Abarrotes del Pacifico', 'Alimentos Valle Verde', 'Bebidas Costa Azul', 'Lacteos La Pradera', 'Distribuidora El Trigal', 'Conservas Puerto Norte', 'Frutas del Valle', 'Hortalizas Santa Rosa', 'Limpieza Hogar Claro', 'Cuidado Vida Sana', 'Mascotas Buen Amigo', 'Congelados Sierra Sur', 'Panificadora El Molino', 'Dulces La Estrella', 'Carnes Campo Fresco', 'Cereales Sol Andino', 'Especias Del Buen Sabor', 'Aceites Olivar Dorado', 'Snacks El Encuentro', 'Mayorista Mercado Central']
            for i, name in enumerate(names, 1):
                cur.execute('INSERT INTO proveedores (ruc, nombre, direccion, email, contacto, created_by) VALUES (%s,%s,%s,%s,%s,%s)',
                            (f'DEMO-{i:05d}', name + ' (Demo)', f'Av. Ejemplo {100 + i}, Lima - direccion ficticia', f'proveedor{i:02d}@example.test', 'Contacto de demostracion', admin))
                providers.append(cur.lastrowid)

            # Cada producto participa en una venta; las compras cubren esas ventas y el stock final.
            sales = []
            sold = Counter()
            for i in range(320):
                indices = {i} if i < 300 else set()
                item_count = rng.randint(2, 6)
                while len(indices) < item_count:
                    indices.add(rng.randrange(300))
                items = []
                for index in sorted(indices):
                    quantity = rng.randint(1, 4)
                    unit_discount = money('0.20') if i % 5 == 0 else money(0)
                    items.append((index, quantity, unit_discount))
                    sold[index] += quantity
                if i < 300:
                    date = (now - timedelta(days=rng.randint(1, 44))).replace(hour=rng.randint(8, 20), minute=rng.randrange(60), second=rng.randrange(60))
                else:
                    elapsed = int((now - now.replace(hour=0, minute=0, second=0)).total_seconds())
                    date = now - timedelta(seconds=(i - 299) * min(120, elapsed // 21))
                sales.append((date, items))
            sales.sort(key=lambda item: item[0])

            movement_sql = 'INSERT INTO movimientos_inventario (producto_id,tipo,cantidad,stock_anterior,stock_nuevo,referencia_id,referencia_tipo,motivo,usuario_id,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)'
            for batch in range(60):
                date = (now - timedelta(days=60 - batch // 4)).replace(hour=8 + batch % 4, minute=0, second=0)
                indices = list(range(batch * 5, batch * 5 + 5))
                subtotal = sum((products[k]['cost'] * (products[k]['target'] + sold[k]) for k in indices), Decimal(0))
                tax = money(subtotal * Decimal('0.18'))
                cur.execute('INSERT INTO compras (numero_factura,proveedor_id,usuario_id,subtotal,impuestos,total,observaciones,fecha,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                            (f'DEMO-F-{batch + 1:05d}', providers[batch % 20], warehouse, subtotal, tax, subtotal + tax, MARKER + ' Compra ficticia', date, date))
                purchase_id = cur.lastrowid
                for index in indices:
                    p = products[index]
                    quantity = p['target'] + sold[index]
                    assert quantity > 0
                    cur.execute('INSERT INTO detalle_compra (compra_id,producto_id,cantidad,precio_unitario) VALUES (%s,%s,%s,%s)',
                                (purchase_id, p['id'], quantity, p['cost']))
                    cur.execute(movement_sql, (p['id'], 'entrada', quantity, 0, quantity, purchase_id, 'compra', MARKER + ' Abastecimiento inicial', warehouse, date))
                    p['stock'] = quantity
            # Respeta la numeracion B-00001 que utiliza el generador de boletas existente.
            cur.execute('SELECT numero_boleta FROM ventas')
            used = {r['numero_boleta'] for r in cur.fetchall()}
            sequence = 1
            for i, (date, items) in enumerate(sales):
                while f'B-{sequence:05d}' in used:
                    sequence += 1
                number = f'B-{sequence:05d}'
                used.add(number)
                sequence += 1
                subtotal = sum((quantity * (products[index]['price'] - discount) for index, quantity, discount in items), Decimal(0))
                discount = money(subtotal * Decimal('0.05')) if i % 11 == 0 else money(0)
                tax = money((subtotal - discount) * Decimal('0.18'))
                total = subtotal - discount + tax
                cur.execute('INSERT INTO ventas (numero_boleta,cajero_id,subtotal,descuento,impuestos,total,metodo_pago_id,observaciones,fecha,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                            (number, cashier if i % 4 else admin, subtotal, discount, tax, total, i % 3 + 1, MARKER + ' Venta ficticia', date, date))
                sale_id = cur.lastrowid
                for index, quantity, unit_discount in items:
                    p = products[index]
                    previous = p['stock']
                    p['stock'] -= quantity
                    assert p['stock'] >= 0
                    cur.execute('INSERT INTO detalle_venta (venta_id,producto_id,cantidad,precio_unitario,descuento_unitario) VALUES (%s,%s,%s,%s,%s)',
                                (sale_id, p['id'], quantity, p['price'], unit_discount))
                    cur.execute(movement_sql, (p['id'], 'salida', -quantity, previous, p['stock'], sale_id, 'venta', MARKER + ' Venta de prueba', cashier if i % 4 else admin, date))
            restock_today(cur, products, providers, warehouse, now, rng)
            for p in products:
                assert p['stock'] == p['target']
            cur.executemany('UPDATE productos SET stock = %s WHERE id = %s', [(p['stock'], p['id']) for p in products])

            # Verificaciones antes de confirmar: importes, detalles y movimientos coherentes.
            cur.execute('SELECT COUNT(*) AS total FROM ventas v WHERE observaciones LIKE %s AND (subtotal != (SELECT SUM(subtotal) FROM detalle_venta WHERE venta_id = v.id) OR total != subtotal - descuento + impuestos)', (MARKER + '%',))
            assert cur.fetchone()['total'] == 0, 'Totales de ventas inconsistentes'
            cur.execute('SELECT COUNT(*) AS total FROM compras c WHERE observaciones LIKE %s AND (subtotal != (SELECT SUM(subtotal) FROM detalle_compra WHERE compra_id = c.id) OR total != subtotal + impuestos)', (MARKER + '%',))
            assert cur.fetchone()['total'] == 0, 'Totales de compras inconsistentes'
            cur.execute('SELECT COUNT(*) AS total FROM productos p WHERE descripcion LIKE %s AND stock != (SELECT COALESCE(SUM(cantidad),0) FROM movimientos_inventario WHERE producto_id = p.id)', (MARKER + '%',))
            assert cur.fetchone()['total'] == 0, 'Stock y movimientos inconsistentes'
        connection.commit()
        print('Carga confirmada: 300 productos, 20 categorias, 20 proveedores, 320 ventas y 80 compras.')
        print('20 ventas de hoy; 48 productos con stock bajo, incluidos 12 agotados. MySQL:', config['DB_PORT'])
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


if __name__ == '__main__':
    main()
