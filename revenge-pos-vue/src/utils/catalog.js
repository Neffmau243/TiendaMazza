export function normalizeSearch(value) {
  return String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLocaleLowerCase('es').trim()
}

export function filterProducts(products, query='', category='', status='todos') {
  const term=normalizeSearch(query)
  return products.filter(product=>{
    if(category && String(product.categoria_id)!==String(category))return false
    if(status==='bajo' && Number(product.stock)>Number(product.stock_minimo))return false
    if(status==='agotado' && Number(product.stock)!==0)return false
    return !term || normalizeSearch(`${product.nombre} ${product.codigo_barras} ${product.categoria_nombre}`).includes(term)
  })
}
