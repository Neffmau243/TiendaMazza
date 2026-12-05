<script setup>
import { ref, computed, onMounted, nextTick } from 'vue'
import { reportesService } from '@/services/reportesService'
import { useToast } from '@/composables/useToast'
import { formatCurrency, formatDate, localDate } from '@/utils/formatters'
import BaseInput from '@/components/common/BaseInput.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseTable from '@/components/common/BaseTable.vue'
import MetricCard from '@/components/dashboard/MetricCard.vue'
import SalesChart from '@/components/dashboard/SalesChart.vue'
import PaginationControls from '@/components/common/PaginationControls.vue'
const toast=useToast()
const active=ref('ventas')
const tabs=[{id:'ventas',label:'Ventas',icon:'fa-receipt'},{id:'compras',label:'Compras',icon:'fa-bag-shopping'},{id:'inventario',label:'Inventario',icon:'fa-boxes-stacked'},{id:'productos',label:'Más vendidos',icon:'fa-arrow-trend-up'}]
const start=ref(localDate(Date.now()-29*86400000)),end=ref(localDate())
const applied=ref({start:start.value,end:end.value})
const report=ref(null),loading=ref(false),exporting=ref(''),error=ref(''),page=ref(1)
let requestVersion=0
const load=async()=>{
  const version=++requestVersion
  if(active.value!=='inventario' && (!start.value || !end.value || start.value>end.value)){error.value='Selecciona un rango válido: la fecha inicial debe ser anterior o igual a la final.';return}
  loading.value=true;error.value='';report.value=null;page.value=1
  try{
    const result=active.value==='inventario'?await reportesService.getReporteInventario():active.value==='compras'?await reportesService.getReporteCompras(start.value,end.value):await reportesService.getReporteVentas(start.value,end.value)
    if(!result.success)throw new Error(result.message)
    if(version!==requestVersion)return
    report.value=result.data;applied.value={start:start.value,end:end.value}
  }catch(e){if(version!==requestVersion)return;error.value=e.message||'No pudimos cargar el reporte. Vuelve a intentarlo.'}finally{if(version===requestVersion)loading.value=false}
}
const selectTab=id=>{if(active.value!==id){active.value=id;load()}}
const tabKey=async(event,index)=>{const keys={ArrowRight:(index+1)%4,ArrowLeft:(index+3)%4,Home:0,End:3};if(!(event.key in keys))return;event.preventDefault();const next=keys[event.key];selectTab(tabs[next].id);await nextTick();document.getElementById('report-tab-'+tabs[next].id)?.focus()}
const metrics=computed(()=>{
  const data=report.value?.resumen||{}
  if(active.value==='inventario')return [{title:'Productos registrados',value:Number(data.total_productos||0)},{title:'Valor de inventario',value:formatCurrency(data.valor_inventario)},{title:'Productos con stock bajo',value:Number(data.productos_stock_bajo||0)}]
  if(active.value==='compras')return [{title:'Total comprado',value:formatCurrency(data.monto_total)},{title:'Compras registradas',value:Number(data.total_compras||0)},{title:'Promedio por compra',value:formatCurrency(data.promedio_compra)}]
  return [{title:'Total vendido',value:formatCurrency(data.monto_total)},{title:'Ventas registradas',value:Number(data.total_ventas||0)},{title:'Promedio por venta',value:formatCurrency(data.promedio_venta)}]
})
const rows=computed(()=>{if(!report.value)return [];if(active.value==='inventario')return report.value.productos_por_categoria||[];if(active.value==='compras')return report.value.compras_por_proveedor||[];if(active.value==='productos')return report.value.productos_mas_vendidos||[];return report.value.ventas_por_dia||[]})
const visibleRows=computed(()=>rows.value.slice((page.value-1)*10,page.value*10))
const tableTitle=computed(()=>({ventas:'Ventas por día',compras:'Compras por proveedor',inventario:'Inventario por categoría',productos:'Productos más vendidos'}[active.value]))
const columns=computed(()=>({ventas:[{key:'fecha',label:'Fecha'},{key:'cantidad',label:'Ventas',align:'text-right'},{key:'total',label:'Total vendido',align:'text-right'}],compras:[{key:'proveedor',label:'Proveedor'},{key:'cantidad',label:'Compras',align:'text-right'},{key:'total',label:'Total comprado',align:'text-right'}],inventario:[{key:'categoria',label:'Categoría'},{key:'cantidad',label:'Productos',align:'text-right'},{key:'stock_total',label:'Unidades',align:'text-right'},{key:'valor',label:'Valor de inventario',align:'text-right'}],productos:[{key:'producto',label:'Producto'},{key:'categoria',label:'Categoría'},{key:'cantidad',label:'Unidades vendidas',align:'text-right'},{key:'total',label:'Total',align:'text-right'}]}[active.value]))
const chartPoints=computed(()=>(report.value?.ventas_por_dia||[]).map(day=>({date:day.fecha,total:Number(day.total),label:day.fecha,shortLabel:day.fecha.slice(8)+'/'+day.fecha.slice(5,7)})))
const exportReport=async format=>{
  exporting.value=format
  try{
    const name=active.value==='inventario'?'Inventario':active.value==='compras'?'Compras':'Ventas'
    const method=reportesService['descargar'+name+(format==='pdf'?'PDF':'Excel')]
    const result=name==='Inventario'?await method():await method(applied.value.start,applied.value.end)
    if(!result.success)throw new Error(result.message)
    toast.success('Reporte descargado')
  }catch(e){toast.error(e.message||'No se pudo descargar el reporte')}finally{exporting.value=''}
}
onMounted(load)
</script>

<template>
  <div class="reportes"><div class="page-header"><div><h1>Reportes</h1><p>Los números de tu tienda, con el detalle que necesitas.</p></div><div class="filter-actions"><BaseButton variant="secondary" icon="fa-file-pdf" :loading="exporting==='pdf'" :disabled="!report || loading || !!exporting" @click="exportReport('pdf')">Exportar PDF</BaseButton><BaseButton variant="secondary" icon="fa-file-excel" :loading="exporting==='excel'" :disabled="!report || loading || !!exporting" @click="exportReport('excel')">Exportar Excel</BaseButton></div></div>
    <div class="report-tabs" role="tablist" aria-label="Tipo de reporte"><button v-for="(tab,index) in tabs" :id="'report-tab-'+tab.id" :key="tab.id" role="tab" :aria-selected="active===tab.id" aria-controls="report-content" :tabindex="active===tab.id?0:-1" :class="{active:active===tab.id}" @click="selectTab(tab.id)" @keydown="tabKey($event,index)"><i :class="['fas',tab.icon]" aria-hidden="true"></i>{{ tab.label }}</button></div>
    <section id="report-content" role="tabpanel" :aria-labelledby="'report-tab-'+active" :aria-busy="loading"><div class="report-toolbar"><div v-if="active!=='inventario'" class="report-dates"><BaseInput v-model="start" type="date" label="Desde" /><BaseInput v-model="end" type="date" label="Hasta" /><BaseButton variant="secondary" :loading="loading" @click="load">Consultar</BaseButton></div><p v-else class="inventory-report-note"><i class="fas fa-box" aria-hidden="true"></i>Estado actual de tus existencias.</p><p v-if="report && active!=='inventario'" class="report-period">{{ formatDate(applied.start+'T12:00:00-05:00') }} — {{ formatDate(applied.end+'T12:00:00-05:00') }}</p></div>
    <p v-if="error" class="error-message" role="alert">{{ error }}</p><div class="report-metrics"><MetricCard v-for="(metric,index) in metrics" :key="metric.title" :title="metric.title" :value="metric.value" :featured="index===0" :loading="loading" /></div>
    <section v-if="active==='ventas' && report && chartPoints.length" class="card report-chart"><div class="card-header"><h2>Actividad del período</h2><span>{{ report.resumen.total_ventas }} ventas</span></div><div class="card-body"><SalesChart :points="chartPoints" /></div></section>
    <section class="card"><div class="card-header"><h2>{{ tableTitle }}</h2><span class="report-row-count">{{ rows.length }} resultados</span></div><div class="card-body"><BaseTable :columns="columns" :data="visibleRows" :loading="loading" :label="tableTitle" empty-text="No hay movimientos para este período. Prueba con otro rango de fechas."><template #cell-total="{value}">{{ formatCurrency(value) }}</template><template #cell-valor="{value}">{{ formatCurrency(value) }}</template><template #cell-fecha="{value}">{{ formatDate(value+'T12:00:00-05:00') }}</template></BaseTable><PaginationControls v-if="rows.length>10" :page="page" :total="rows.length" :page-size="10" @change="page=$event" /></div></section></section>
  </div>
</template>

<style scoped>
.report-tabs{display:flex;gap:8px;border-bottom:1px solid var(--color-border);margin-bottom:24px}.report-tabs button{display:flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:12px 18px;border:0;background:transparent;font-size:12px;color:var(--color-text-light);position:relative}.report-tabs button.active{color:var(--color-primary);font-weight:600}.report-tabs button.active::after{content:'';position:absolute;bottom:-1px;left:16px;right:16px;height:2px;background:var(--color-primary);border-radius:2px}.report-tabs button:hover{color:var(--color-text)}.report-tabs button i{font-size:13px}.report-toolbar{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:24px}.report-dates{display:flex;align-items:flex-end;gap:12px}.report-dates .base-input{max-width:180px}.report-period,.inventory-report-note{font-size:12px;color:var(--color-text-light)}.inventory-report-note{display:flex;gap:8px;align-items:center;min-height:44px}.report-metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));background:#fff;border:1px solid var(--color-border);border-radius:12px;margin-bottom:24px}.card-header h2{font-size:15px}.report-chart{margin-bottom:24px}.report-chart .card-header>span,.report-row-count{font-size:12px;color:var(--color-text-light)}.report-chart .sales-chart{max-width:960px}.report-chart .card-body{padding-bottom:16px}
@media(max-width:650px){.report-tabs{gap:0;justify-content:space-between}.report-tabs button{padding:10px 8px;gap:5px;font-size:12px}.report-tabs button i{display:none}.report-dates{gap:8px;flex-wrap:wrap}.report-dates>.base-input{flex:1;min-width:120px}.report-metrics{grid-template-columns:1fr}.report-metrics :deep(.metric-card){border-right:0;border-bottom:1px solid var(--color-border)}.report-metrics :deep(.metric-card:last-child){border-bottom:0}.report-metrics :deep(.metric-featured){border-radius:11px 11px 0 0}.report-metrics :deep(.metric-value){font-size:26px}.report-toolbar{margin-bottom:18px}}
</style>
