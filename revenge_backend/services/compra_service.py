"""
Servicio de Compras
Aplica SOLID con cola para pedidos pendientes
"""

from models.compra_model import CompraModel
from models.detalle_compra_model import DetalleCompraModel
from models.producto_model import ProductoModel
from models.proveedor_model import ProveedorModel
from config.database import Database
from decimal import Decimal
from models.usuario_model import UsuarioModel
from utils.validation import integer, money, validate_items


class CompraService:
    """
    Servicio para lógica de negocio de compras
    Usa cola (FIFO) para pedidos pendientes
    """
    
    @staticmethod
    def crear_compra(numero_factura, proveedor_id, usuario_id, items,
                     impuestos=None, observaciones=None):
        proveedor_id = integer(proveedor_id, 'Proveedor')
        usuario_id = integer(usuario_id, 'Usuario')
        provider = ProveedorModel.obtener_por_id(proveedor_id)
        user = UsuarioModel.obtener_por_id(usuario_id)
        if not provider or provider['estado_id'] != 1:
            raise ValueError('Proveedor no disponible')
        if not user or user['estado_id'] != 1 or user['rol_id'] not in (1, 3):
            raise ValueError('Usuario no autorizado para compras')
        validate_items(items)
        parsed = []
        for item in items:
            parsed.append((integer(item.get('producto_id'), 'Producto'),
                           integer(item.get('cantidad'), 'Cantidad'),
                           money(item.get('precio_unitario'), 'Precio de compra')))
        subtotal = sum((quantity * price for _, quantity, price in parsed), Decimal('0.00'))
        tax = money(subtotal * Decimal('0.18'))
        if impuestos is not None and money(impuestos, 'Impuestos') != tax:
            raise ValueError('Los impuestos no coinciden con el IGV del 18%')
        total = subtotal + tax
        if total <= 0:
            raise ValueError('El total debe ser mayor a cero')
        with Database.get_cursor(commit=True) as cursor:
            products = {}
            for product_id in sorted({p[0] for p in parsed}):
                cursor.execute('SELECT * FROM productos WHERE id = %s AND estado_id = 1 AND deleted_at IS NULL FOR UPDATE', (product_id,))
                product = cursor.fetchone()
                if not product:
                    raise ValueError(f'Producto {product_id} no disponible')
                products[product_id] = product
            cursor.execute('INSERT INTO compras (numero_factura,proveedor_id,usuario_id,subtotal,impuestos,total,observaciones) VALUES (%s,%s,%s,%s,%s,%s,%s)',
                           (numero_factura, proveedor_id, usuario_id, subtotal, tax, total, observaciones))
            purchase_id = cursor.lastrowid
            for product_id, quantity, price in parsed:
                previous = products[product_id]['stock']
                current = previous + quantity
                integer(current, 'Stock', minimum=0)
                cursor.execute('INSERT INTO detalle_compra (compra_id,producto_id,cantidad,precio_unitario) VALUES (%s,%s,%s,%s)',
                               (purchase_id, product_id, quantity, price))
                cursor.execute('UPDATE productos SET stock = %s, precio_compra = GREATEST(precio_compra,%s), updated_at = NOW() WHERE id = %s',
                               (current, price, product_id))
                cursor.execute("INSERT INTO movimientos_inventario (producto_id,tipo,cantidad,stock_anterior,stock_nuevo,referencia_id,referencia_tipo,motivo,usuario_id) VALUES (%s,'entrada',%s,%s,%s,%s,'compra','Compra a proveedor',%s)",
                               (product_id, quantity, previous, current, purchase_id, usuario_id))
                products[product_id]['stock'] = current
        return {'compra_id': purchase_id, 'numero_factura': numero_factura, 'total': total, 'items': len(parsed)}

    @staticmethod
    def obtener_compra(compra_id):
        """Obtiene una compra completa"""
        return CompraModel.obtener_por_id(compra_id)
    
    @staticmethod
    def listar_compras(limite=25, offset=0, **filters):
        """Lista compras con paginación"""
        return CompraModel.listar_pagina(limite, offset, **filters)
    
    @staticmethod
    def obtener_compras_proveedor(proveedor_id):
        """Obtiene compras de un proveedor"""
        return CompraModel.obtener_por_proveedor(proveedor_id)
    
    @staticmethod
    def obtener_compras_por_fecha(fecha_inicio, fecha_fin):
        """Obtiene compras por rango de fechas"""
        return CompraModel.obtener_por_fecha(fecha_inicio, fecha_fin)
    
    @staticmethod
    def obtener_resumen_mes(año=None, mes=None):
        """Obtiene resumen de compras del mes"""
        return CompraModel.obtener_resumen_mes(año, mes)
    
    @staticmethod
    def agregar_pedido_pendiente(compra_id):
        """Agrega una compra a la cola de pedidos pendientes"""
        CompraModel.agregar_a_cola_pendientes(compra_id)
    
    @staticmethod
    def procesar_siguiente_pedido():
        """Procesa el siguiente pedido de la cola (FIFO)"""
        return CompraModel.obtener_siguiente_pendiente()
    
    @staticmethod
    def obtener_cola_pendientes():
        """Obtiene la cola de pedidos pendientes"""
        return CompraModel.obtener_cola_pendientes()
