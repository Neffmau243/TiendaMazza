"""
Servicio de Ventas
Aplica SOLID con procesamiento de listas para items de venta
"""

from models.venta_model import VentaModel
from models.detalle_venta_model import DetalleVentaModel
from models.producto_model import ProductoModel
from models.usuario_model import UsuarioModel
from config.database import Database
from datetime import datetime
from decimal import Decimal
from uuid import uuid4
from utils.validation import integer, money, validate_items


class VentaService:
    """
    Servicio para lógica de negocio de ventas
    Procesa ventas con estructura de lista (items)
    """
    
    @staticmethod
    def crear_venta(cajero_id, items, metodo_pago_id, descuento_general=0,
                    impuestos=None, observaciones=None):
        cajero_id = integer(cajero_id, 'Cajero')
        metodo_pago_id = integer(metodo_pago_id, 'Metodo de pago')
        cajero = UsuarioModel.obtener_por_id(cajero_id)
        if not cajero or cajero['estado_id'] != 1 or cajero['rol_id'] not in (1, 2):
            raise ValueError('Cajero no autorizado')
        validate_items(items)
        parsed = []
        quantities = {}
        for item in items:
            product_id = integer(item.get('producto_id'), 'Producto')
            quantity = integer(item.get('cantidad'), 'Cantidad')
            parsed.append((product_id, quantity, item))
            quantities[product_id] = quantities.get(product_id, 0) + quantity
        discount = money(descuento_general, 'Descuento')
        with Database.get_cursor(commit=True) as cursor:
            cursor.execute('SELECT id FROM metodos_pago WHERE id = %s AND estado_id = 1', (metodo_pago_id,))
            if not cursor.fetchone():
                raise ValueError('Metodo de pago invalido')
            products = {}
            # Bloquear en orden estable evita sobreventas y reduce interbloqueos entre cajas.
            for product_id in sorted(quantities):
                cursor.execute('SELECT * FROM productos WHERE id = %s AND estado_id = 1 AND deleted_at IS NULL FOR UPDATE', (product_id,))
                product = cursor.fetchone()
                if not product:
                    raise ValueError(f'Producto {product_id} no disponible')
                if product['stock'] < quantities[product_id]:
                    raise ValueError(f"Stock insuficiente para {product['nombre']}")
                products[product_id] = product
            details = []
            subtotal = Decimal('0.00')
            for product_id, quantity, item in parsed:
                price = money(item.get('precio_unitario', products[product_id]['precio_venta']), 'Precio')
                unit_discount = money(item.get('descuento_unitario', 0), 'Descuento unitario')
                if price <= 0 or unit_discount > price:
                    raise ValueError('El precio debe ser positivo y el descuento no debe superarlo')
                subtotal += quantity * (price - unit_discount)
                details.append((product_id, quantity, price, unit_discount))
            if discount > subtotal:
                raise ValueError('El descuento supera el subtotal')
            tax = money((subtotal - discount) * Decimal('0.18'))
            if impuestos is not None and money(impuestos, 'Impuestos') != tax:
                raise ValueError('Los impuestos no coinciden con el IGV del 18%')
            total = subtotal - discount + tax
            if total <= 0:
                raise ValueError('El total debe ser mayor a cero')
            cursor.execute('INSERT INTO ventas (numero_boleta,cajero_id,subtotal,descuento,impuestos,total,metodo_pago_id,observaciones) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)',
                           ('TMP-' + uuid4().hex, cajero_id, subtotal, discount, tax, total, metodo_pago_id, observaciones))
            sale_id = cursor.lastrowid
            number = VentaModel.generar_numero_boleta(sale_id)
            cursor.execute('UPDATE ventas SET numero_boleta = %s WHERE id = %s', (number, sale_id))
            for product_id, quantity, price, unit_discount in details:
                cursor.execute('INSERT INTO detalle_venta (venta_id,producto_id,cantidad,precio_unitario,descuento_unitario) VALUES (%s,%s,%s,%s,%s)',
                               (sale_id, product_id, quantity, price, unit_discount))
                previous = products[product_id]['stock']
                current = previous - quantity
                cursor.execute('UPDATE productos SET stock = %s, updated_at = NOW() WHERE id = %s', (current, product_id))
                cursor.execute("INSERT INTO movimientos_inventario (producto_id,tipo,cantidad,stock_anterior,stock_nuevo,referencia_id,referencia_tipo,motivo,usuario_id) VALUES (%s,'salida',%s,%s,%s,%s,'venta','Venta realizada',%s)",
                               (product_id, -quantity, previous, current, sale_id, cajero_id))
                products[product_id]['stock'] = current
        return {'venta_id': sale_id, 'numero_boleta': number, 'total': total, 'items': len(details)}

    @staticmethod
    def obtener_venta(venta_id):
        """Obtiene una venta completa"""
        return VentaModel.obtener_por_id(venta_id)
    
    @staticmethod
    def listar_ventas(limite=25, offset=0, **filters):
        """Lista ventas con paginación"""
        return VentaModel.listar_pagina(limite, offset, **filters)
    
    @staticmethod
    def obtener_ventas_por_fecha(fecha_inicio, fecha_fin):
        """Obtiene ventas por rango de fechas"""
        return VentaModel.obtener_por_fecha(fecha_inicio, fecha_fin)
    
    @staticmethod
    def obtener_ventas_cajero(cajero_id, fecha_inicio=None, fecha_fin=None):
        """Obtiene ventas de un cajero"""
        return VentaModel.obtener_por_cajero(cajero_id, fecha_inicio, fecha_fin)
    
    @staticmethod
    def obtener_resumen_dia(fecha=None):
        """Obtiene resumen de ventas del día"""
        return VentaModel.obtener_resumen_dia(fecha)
    
    @staticmethod
    def obtener_productos_mas_vendidos(limite=10, fecha_inicio=None, fecha_fin=None):
        """Obtiene estadísticas de productos más vendidos"""
        return VentaModel.obtener_productos_mas_vendidos(limite, fecha_inicio, fecha_fin)
    
    @staticmethod
    def calcular_comision_cajero(cajero_id, fecha_inicio, fecha_fin, porcentaje=0.02):
        """Calcula la comisión de un cajero por ventas realizadas"""
        ventas = VentaModel.obtener_por_cajero(cajero_id, fecha_inicio, fecha_fin)
        
        total_ventas = sum(venta['total'] for venta in ventas)
        comision = total_ventas * porcentaje
        
        return {
            'cajero_id': cajero_id,
            'total_ventas': len(ventas),
            'monto_total': total_ventas,
            'porcentaje_comision': porcentaje * 100,
            'comision': comision
        }
