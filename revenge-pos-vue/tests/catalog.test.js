import { test } from 'node:test'
import assert from 'node:assert/strict'
import { filterProducts, normalizeSearch } from '../src/utils/catalog.js'
const products=[
  {id:1,nombre:'Café molido',codigo_barras:'200001',categoria_nombre:'Desayuno',categoria_id:2,stock:5,stock_minimo:5},
  {id:2,nombre:'Agua',codigo_barras:'200002',categoria_nombre:'Bebidas',categoria_id:3,stock:0,stock_minimo:8},
  {id:3,nombre:'Cereal',codigo_barras:'200003',categoria_nombre:'Desayuno',categoria_id:2,stock:12,stock_minimo:5}
]
test('catalog search ignores accents/case and matches names, barcodes or categories',()=>{
  assert.equal(normalizeSearch(' CAFÉ '),'cafe')
  assert.deepEqual(filterProducts(products,'cafe').map(p=>p.id),[1])
  assert.deepEqual(filterProducts(products,'200002').map(p=>p.id),[2])
  assert.deepEqual(filterProducts(products,'desayuno').map(p=>p.id),[1,3])
})
test('catalog combines category and stock filters, including the minimum boundary',()=>{
  assert.deepEqual(filterProducts(products,'','2','bajo').map(p=>p.id),[1])
  assert.deepEqual(filterProducts(products,'','','agotado').map(p=>p.id),[2])
  assert.deepEqual(filterProducts(products,'agua','2'),[])
  assert.equal(filterProducts(products).length,3)
})
