<script setup>
import { computed, useId } from 'vue'
import { formatCurrency } from '@/utils/formatters'
const props=defineProps({points:{type:Array,default:()=>[]}})
const titleId=useId()
const maximum=computed(()=>Math.max(100,Math.ceil(Math.max(...props.points.map(p=>p.total),0)/100)*100))
const ticks=computed(()=>[maximum.value,maximum.value/2,0])
const barWidth=computed(()=>Math.min(44,480/Math.max(props.points.length,1)))
const x=index=>56+index*540/Math.max(props.points.length,1)
const y=value=>190-(value/maximum.value)*155
</script>
<template><figure class="sales-chart"><svg viewBox="0 0 640 230" role="img" :aria-labelledby="titleId"><title :id="titleId">Ventas diarias en soles</title><g v-for="tick in ticks" :key="tick"><line x1="48" x2="626" :y1="y(tick)" :y2="y(tick)" stroke="#eeeeee" stroke-dasharray="3 4" /><text x="0" :y="y(tick)+4" fill="#666666" font-size="10">{{ tick.toLocaleString('es-PE') }}</text></g><g v-for="(point,index) in points" :key="point.date"><rect :x="x(index)" :y="y(point.total)" :width="barWidth" :height="Math.max(point.total?3:0,190-y(point.total))" rx="4" :fill="index===points.length-1?'#d90000':'#ffcaca'"><title>{{ point.label }}: {{ formatCurrency(point.total) }}</title></rect><text v-if="points.length<=7 || index%5===0 || index===points.length-1" :x="x(index)+barWidth/2" y="214" text-anchor="middle" fill="#666666" font-size="10">{{ point.shortLabel }}</text></g></svg><figcaption><span><span class="chart-dot"></span>Ventas diarias, incluido IGV</span><span>Importes en S/</span></figcaption><ul class="sr-only"><li v-for="point in points" :key="point.date">{{ point.label }}: {{ formatCurrency(point.total) }}</li></ul></figure></template>
<style scoped>.sales-chart{width:100%;margin:0}.sales-chart svg{display:block;width:100%;height:auto;max-height:260px}.sales-chart figcaption{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;font-size:12px;color:var(--color-text-light);padding-top:10px}.sales-chart figcaption>span:first-child{display:flex;gap:7px;align-items:center}.chart-dot{height:6px;width:6px;border-radius:50%;background:#d90000}</style>
