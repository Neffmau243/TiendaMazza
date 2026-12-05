import { computed } from 'vue'
import { useAuthStore } from '@/stores/auth'

const groups = [
  { label: 'Tu tienda', items: [
    { path: '/dashboard', label: 'Resumen', icon: 'fa-chart-simple', roles: [1, 2, 3] },
    { path: '/punto-venta', label: 'Punto de venta', icon: 'fa-cash-register', roles: [1, 2] }
  ] },
  { label: 'Operaciones', items: [
    { path: '/productos', label: 'Productos', icon: 'fa-box', roles: [1, 2, 3] },
    { path: '/ventas', label: 'Ventas', icon: 'fa-receipt', roles: [1, 2] },
    { path: '/compras', label: 'Compras', icon: 'fa-bag-shopping', roles: [1, 3] }
  ] },
  { label: 'Administración', items: [
    { path: '/categorias', label: 'Categorías', icon: 'fa-layer-group', roles: [1] },
    { path: '/proveedores', label: 'Proveedores', icon: 'fa-truck', roles: [1] },
    { path: '/usuarios', label: 'Equipo', icon: 'fa-user-group', roles: [1] },
    { path: '/reportes', label: 'Reportes', icon: 'fa-chart-pie', roles: [1] }
  ] }
]

export function useNavigation() {
  const auth = useAuthStore()
  return computed(() => groups.map(group => ({ ...group, items: group.items.filter(item => item.roles.includes(auth.user?.rol_id)) })).filter(group => group.items.length))
}
