"""
Controlador de Compras
"""

from flask import request
from services.compra_service import CompraService
from utils.error_handler import success_response, error_response
from utils.decorators import validar_json, validar_campos_requeridos


class CompraController:
    """Controlador para endpoints de compras"""
    
    @staticmethod
    @validar_json
    @validar_campos_requeridos('proveedor_id', 'items')
    def crear():
        """POST /api/compras"""
        try:
            data = request.get_json()
            
            resultado = CompraService.crear_compra(
                numero_factura=data.get('numero_factura'),
                proveedor_id=data['proveedor_id'],
                usuario_id=request.usuario_actual['id'],
                items=data['items'],
                impuestos=data.get('impuestos'),
                observaciones=data.get('observaciones')
            )
            
            return success_response(
                data=resultado,
                message="Compra registrada exitosamente",
                status_code=201
            )
        except ValueError as e:
            return error_response(str(e), 400)
        except Exception as e:
            return error_response(str(e), 500)
    
    @staticmethod
    def listar():
        try:
            result = CompraService.listar_compras(
                request.args.get('limite', 25), request.args.get('offset', 0),
                fecha_inicio=request.args.get('fecha_inicio') or request.args.get('fecha_desde'),
                fecha_fin=request.args.get('fecha_fin') or request.args.get('fecha_hasta'),
                buscar=request.args.get('buscar', ''),
                **{name: request.args.get(name) for name in ('proveedor',)},
            )
            return {'success': True, 'data': result['items'], 'pagination': result['pagination']}
        except ValueError as e:
            return error_response(str(e), 400)
        except Exception as e:
            return error_response(str(e), 500)

    @staticmethod
    def obtener(compra_id):
        """GET /api/compras/<id>"""
        try:
            compra = CompraService.obtener_compra(compra_id)
            if not compra:
                return error_response("Compra no encontrada", 404)
            return success_response(data=compra)
        except Exception as e:
            return error_response(str(e), 500)
