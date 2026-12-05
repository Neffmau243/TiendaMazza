import { test, beforeEach } from 'node:test'
import assert from 'node:assert/strict'
import { createPinia, setActivePinia } from 'pinia'
import { useCartStore } from '../src/stores/cart.js'
import { useForm } from '../src/composables/useForm.js'
import { localDate, formatCurrency } from '../src/utils/formatters.js'
import { transactionParams } from '../src/utils/transactionParams.js'

beforeEach(() => setActivePinia(createPinia()))

test('date and page filters use the API contract', () => {
  const params = transactionParams({ fecha_inicio: '2026-12-01', fecha_fin: '2026-12-05', offset: 125, buscar: 'B-001' })
  assert.equal(params.fecha_inicio, '2026-12-01')
  assert.equal(params.fecha_fin, '2026-12-05')
  assert.equal(params.offset, 125)
  assert.equal(params.buscar, 'B-001')
  assert.equal(transactionParams({ fechaInicio: '2026-12-02' }).fecha_inicio, '2026-12-02')
})

test('today uses Lima rather than the UTC date', () => {
  assert.equal(localDate('2026-12-06T01:30:00Z'), '2026-12-05')
})

test('cart accumulates repeated products, caps stock and rounds tax', () => {
  const cart = useCartStore()
  const product = { id: 1, nombre: 'Prueba', precio_venta: '10.10', stock: 3 }
  assert.equal(cart.addItem(product, 2).success, true)
  assert.equal(cart.addItem(product, 1).success, true)
  assert.equal(cart.addItem(product, 1).success, false)
  assert.equal(cart.items.length, 1)
  assert.equal(cart.iva, 5.45)
  assert.equal(cart.total, 35.75)
  assert.equal(formatCurrency(cart.total), 'S/. 35.75')
})

test('cart rejects negative and fractional quantities', () => {
  const cart = useCartStore()
  const product = { id: 1, precio_venta: 5, stock: 3 }
  assert.equal(cart.addItem(product, -1).success, false)
  assert.equal(cart.addItem(product, 1.5).success, false)
  cart.addItem(product)
  assert.equal(cart.updateQuantity(1, -1).success, false)
  assert.equal(cart.items[0].cantidad, 1)
})

test('form validates all fields and resets purchase items without retaining an old ID', () => {
  const form = useForm({ nombre: '', items: [] }, { nombre: [value => !!value || 'Obligatorio'] })
  assert.equal(form.validate(), false)
  form.values.nombre = 'Compra'
  form.values.items.push({ producto_id: 1 })
  form.setValues({ id: 99 })
  assert.equal(form.validate(), true)
  form.reset()
  assert.deepEqual([...form.values.items], [])
  assert.equal(form.values.id, undefined)
  assert.equal(form.values.nombre, '')
})
