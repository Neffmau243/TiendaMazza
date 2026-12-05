<script setup>
import { computed, ref, watch, useId } from 'vue'
import { formatCurrency } from '@/utils/formatters'
const props=defineProps({points:{type:Array,default:()=>[]}})
const selected=ref(0)
const titleId=useId()
watch(()=>props.points,points=>{selected.value=Math.max(0,points.length-1)},{immediate:true})
const current=computed(()=>props.points[selected.value])
const maximum=computed(()=>Math.max(100,Math.ceil(Math.max(0,...props.points.map(point=>point.total))/100)*100))
const x=index=>52+index*548/Math.max(1,props.points.length-1)
const y=value=>196-value/maximum.value*152
const line=computed(()=>props.points.map((point,index)=>`${index?'L':'M'} ${x(index)} ${y(point.total)}`).join(' '))
const area=computed(()=>props.points.length?`${line.value} L ${x(props.points.length-1)} 196 L 52 196 Z`:'')
const step=direction=>{selected.value=Math.max(0,Math.min(props.points.length-1,selected.value+direction))}
</script>
<template>
  <figure class="daily-trend">
    <div class="day-detail"><div aria-live="polite"><span>{{ current?.label || 'Sin actividad' }}</span><strong>{{ formatCurrency(current?.total || 0) }}<small v-if="current">{{ current.count }} {{ current.count===1?'venta':'ventas' }}</small></strong></div><div class="day-controls"><button aria-label="Consultar día anterior" :disabled="selected===0" @click="step(-1)"><i class="fas fa-chevron-left" aria-hidden="true"></i></button><button aria-label="Consultar día siguiente" :disabled="selected>=points.length-1" @click="step(1)"><i class="fas fa-chevron-right" aria-hidden="true"></i></button></div></div>
    <svg viewBox="0 0 640 234" role="img" :aria-labelledby="titleId"><title :id="titleId">Evolución de ventas diarias en soles. Consulta cada día con los botones anterior y siguiente.</title><g v-for="tick in [maximum,maximum/2,0]" :key="tick"><line x1="48" x2="614" :y1="y(tick)" :y2="y(tick)" stroke="#eeeeee" stroke-dasharray="3 5"/><text x="0" :y="y(tick)+4" fill="#666666" font-size="11">{{ tick.toLocaleString('es-PE') }}</text></g><path :d="area" fill="#fff0f0"/><path :d="line" fill="none" stroke="#d90000" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/><g v-if="current"><line :x1="x(selected)" :x2="x(selected)" y1="35" y2="196" stroke="#d90000" stroke-dasharray="3 4" opacity=".35"/><circle :cx="x(selected)" :cy="y(current.total)" r="8" fill="#fff" stroke="#d90000" stroke-width="2"/><circle :cx="x(selected)" :cy="y(current.total)" r="3" fill="#d90000"/></g><g v-for="(point,index) in points" :key="point.date"><rect :x="x(index)-274/Math.max(1,points.length-1)" y="20" :width="548/Math.max(1,points.length-1)" height="180" fill="transparent" @pointerenter="selected=index"/><text v-if="points.length<=7 || index%5===0 || index===points.length-1" :x="x(index)" y="222" text-anchor="middle" :fill="index===selected?'#b80000':'#666666'" font-size="11">{{ point.shortLabel }}</text></g></svg>
    <figcaption><span><i class="chart-key" aria-hidden="true"></i> Ventas diarias, incluido IGV</span><span>Importes en S/</span></figcaption><ul class="sr-only"><li v-for="point in points" :key="point.date">{{ point.label }}: {{ formatCurrency(point.total) }}, {{ point.count }} ventas</li></ul>
  </figure>
</template>
<style scoped>
.daily-trend{margin:0;min-width:0}.daily-trend svg{width:100%;display:block;max-height:270px;overflow:visible}.day-detail{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:0 0 8px;padding:12px 14px;background:#fafafa;border-radius:8px}.day-detail span{font-size:12px;color:var(--color-text-light)}.day-detail strong{display:flex;gap:12px;align-items:baseline;font-size:18px;font-weight:600;font-variant-numeric:tabular-nums}.day-detail small{font-size:12px;font-weight:400;color:var(--color-text-light)}.day-controls{display:flex;gap:4px}.day-controls button{width:36px;height:36px;border:1px solid var(--color-border);border-radius:7px;background:#fff;font-size:12px}.day-controls button:hover:not(:disabled){background:var(--color-primary-soft);color:var(--color-action)}.day-controls button:disabled{opacity:.3}.daily-trend figcaption{display:flex;justify-content:space-between;gap:12px;font-size:12px;color:var(--color-text-light);margin-top:6px}.daily-trend figcaption>span:first-child{display:flex;align-items:center;gap:6px}.chart-key{display:inline-block;width:13px;height:2px;background:var(--color-action)}
@media(max-width:600px){.day-controls button{height:44px;width:44px}.day-detail strong{flex-wrap:wrap;gap:0 10px;font-size:17px}.daily-trend figcaption{font-size:11px}.daily-trend svg{min-height:150px}}
</style>
