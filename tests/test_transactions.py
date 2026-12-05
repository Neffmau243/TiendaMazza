from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

import pytest
from config.database import Database


def sale(stock, items=None):
    return {'cajero_id':1,'metodo_pago_id':1,'items': items or [{'producto_id':stock['product'],'cantidad':1,'precio_unitario':'10.10'}]}


def product(stock):
    return Database.execute_query('SELECT * FROM productos WHERE id=%s', (stock['product'],), fetch_one=True)


@pytest.mark.parametrize('quantity', [0, -1, 1.5, True, 'NaN', None])
def test_sale_rejects_bad_quantity(client, headers, stock, quantity):
    data = sale(stock)
    data['items'][0]['cantidad'] = quantity
    assert client.post('/api/ventas', json=data, headers=headers).status_code == 400
    assert product(stock)['stock'] == 5


def test_repeated_product_cannot_oversell(client, headers, stock):
    item = {'producto_id':stock['product'],'cantidad':4,'precio_unitario':10}
    result = client.post('/api/ventas', json=sale(stock,[item,item]), headers=headers)
    assert result.status_code == 400, result.json
    assert product(stock)['stock'] == 5


@pytest.mark.parametrize('changes', [
    {'precio_unitario':-1}, {'precio_unitario':'NaN'},
    {'descuento_unitario':11}, {'descuento_unitario':-1},
])
def test_sale_rejects_invalid_prices_and_discounts(client, headers, stock, changes):
    data = sale(stock)
    data['items'][0].update(changes)
    assert client.post('/api/ventas', json=data, headers=headers).status_code == 400
    assert product(stock)['stock'] == 5


def test_sale_rejects_wrong_tax_and_excessive_discount(client, headers, stock):
    assert client.post('/api/ventas', json={**sale(stock),'impuestos':0}, headers=headers).status_code == 400
    assert client.post('/api/ventas', json={**sale(stock),'descuento':100}, headers=headers).status_code == 400
    assert product(stock)['stock'] == 5


def test_failed_purchase_does_not_partially_update_inventory(client, headers, stock):
    data = {'proveedor_id':stock['provider'],'items':[{'producto_id':stock['product'],'cantidad':2,'precio_unitario':5}, {'producto_id':2147483647,'cantidad':1,'precio_unitario':5}]}
    assert client.post('/api/compras', json=data, headers=headers).status_code == 400
    assert product(stock)['stock'] == 5


def test_repeated_product_and_money_are_consistent(client, headers, stock):
    items = [{'producto_id':stock['product'],'cantidad':q,'precio_unitario':'10.10','descuento_unitario':'0.10'} for q in (2,3)]
    data = {**sale(stock,items), 'descuento':1}
    response = client.post('/api/ventas', json=data, headers=headers)
    assert response.status_code == 201, response.json
    assert response.json['data']['total'] == 57.82
    assert product(stock)['stock'] == 0
    details = client.get('/api/ventas/' + str(response.json['data']['venta_id']), headers=headers).json['data']
    assert details['subtotal'] == 50
    assert sum(d['subtotal'] for d in details['detalles']) == 50
    movements = Database.execute_query('SELECT stock_anterior, stock_nuevo FROM movimientos_inventario WHERE producto_id=%s ORDER BY id', (stock['product'],))
    assert movements == [{'stock_anterior':5,'stock_nuevo':3},{'stock_anterior':3,'stock_nuevo':0}]


def test_concurrent_sales_cannot_oversell(app, headers, stock):
    barrier = Barrier(2)
    def buy():
        with app.test_client() as client:
            barrier.wait(timeout=5)
            return client.post('/api/ventas', json=sale(stock,[{'producto_id':stock['product'],'cantidad':4,'precio_unitario':10}]), headers=headers).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: buy(), range(2)))
    assert sorted(results) == [201,400]
    assert product(stock)['stock'] == 1


def test_barcode_stock_is_fresh_after_sale(client, headers, stock):
    path = '/api/productos/buscar?codigo=' + stock['code']
    assert client.get(path, headers=headers).json['data']['stock'] == 5
    assert client.post('/api/ventas', json=sale(stock), headers=headers).status_code == 201
    assert client.get(path, headers=headers).json['data']['stock'] == 4


def test_purchase_updates_stock_details_and_tax(client, headers, stock):
    data = {'proveedor_id':stock['provider'],'items':[{'producto_id':stock['product'],'cantidad':2,'precio_unitario':'5.15'}]}
    result = client.post('/api/compras', json=data, headers=headers)
    assert result.status_code == 201, result.json
    assert result.json['data']['total'] == 12.15
    assert product(stock)['stock'] == 7
    details = client.get('/api/compras/' + str(result.json['data']['compra_id']), headers=headers).json['data']
    assert details['detalles'][0]['cantidad'] == 2
    assert details['detalles'][0]['subtotal'] == 10.30


@pytest.mark.parametrize('quantity,price', [(-1,5),(0,5),(1,-1),(1,'NaN')])
def test_bad_purchase_rolls_back(client, headers, stock, quantity, price):
    data = {'proveedor_id':stock['provider'],'items':[{'producto_id':stock['product'],'cantidad':quantity,'precio_unitario':price}]}
    assert client.post('/api/compras', json=data, headers=headers).status_code == 400
    assert product(stock)['stock'] == 5


def test_cashier_identity_comes_from_session(client, stock):
    token = client.post('/api/auth/login', json={'email':'cajero@revenge.com','password':'123456'}).json['data']['token']
    headers = {'Authorization':'Bearer ' + token}
    response = client.post('/api/ventas', json=sale(stock), headers=headers)
    assert response.status_code == 201
    record = Database.execute_query('SELECT cajero_id FROM ventas WHERE id=%s', (response.json['data']['venta_id'],), fetch_one=True)
    assert record['cajero_id'] == 2


def test_filters_pagination_and_full_totals(client, headers, stock):
    prefix = 'PG-' + uuid4().hex[:8]
    with Database.get_cursor(commit=True) as c:
        c.executemany('INSERT INTO ventas (numero_boleta,cajero_id,subtotal,impuestos,total,metodo_pago_id,fecha) VALUES (%s,1,5,0,5,1,%s)',
                      [(f'{prefix}-{i}', '2030-01-10 12:00:00' if i < 130 else '2030-02-10 12:00:00') for i in range(131)])
    path = '/api/ventas?fecha_inicio=2030-01-10&fecha_fin=2030-01-10&buscar=' + prefix
    first = client.get(path + '&limite=25', headers=headers).json
    last = client.get(path + '&limite=25&offset=125', headers=headers).json
    assert first['pagination']['total'] == 130
    assert first['pagination']['monto_total'] == 650
    assert len(first['data']) == 25
    assert len(last['data']) == 5
    assert not {r['id'] for r in first['data']} & {r['id'] for r in last['data']}
    assert client.get('/api/ventas?fecha_inicio=2030-02-01&fecha_fin=2030-01-01', headers=headers).status_code == 400


def test_purchase_filter(client, headers, stock):
    with Database.get_cursor(commit=True) as c:
        c.execute('INSERT INTO compras (numero_factura,proveedor_id,usuario_id,subtotal,impuestos,total,fecha) VALUES (%s,%s,1,10,1.8,11.8,%s)',
                  ('ONLY-' + stock['code'], stock['provider'], '2031-04-10 09:00:00'))
    result = client.get('/api/compras?fecha_desde=2031-04-10&fecha_hasta=2031-04-10&buscar=ONLY-' + stock['code'], headers=headers).json
    assert result['pagination']['total'] == 1
    assert result['pagination']['monto_total'] == 11.8
