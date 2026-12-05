from io import BytesIO
from openpyxl import load_workbook
import pytest


@pytest.mark.parametrize('report', ['ventas','compras','inventario'])
def test_excel_export_is_a_readable_workbook(client, headers, report):
    response = client.get('/api/reportes/' + report + '/excel', headers=headers)
    assert response.status_code == 200, response.data[:500]
    workbook = load_workbook(BytesIO(response.data), read_only=True, data_only=True)
    assert workbook.sheetnames
    assert workbook.active['A1'].value
    workbook.close()
