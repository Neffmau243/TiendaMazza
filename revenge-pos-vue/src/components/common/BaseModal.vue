<script setup>
import { ref, watch, onMounted, onBeforeUnmount, useId } from 'vue'
const props=defineProps({show:Boolean,title:{type:String,required:true},size:{type:String,default:'medium'},closeOnOverlay:{type:Boolean,default:true}})
const emit=defineEmits(['close'])
const modal=ref(null)
const titleId=useId()
let previousOverflow=''
const sync=()=>{
  if(!modal.value)return
  if(props.show && !modal.value.open){
    previousOverflow=document.documentElement.style.overflow
    document.documentElement.style.overflow='hidden'
    modal.value.showModal()
    modal.value.querySelector('input:not([disabled]),select:not([disabled])')?.focus()
  }else if(!props.show && modal.value.open){modal.value.close();document.documentElement.style.overflow=previousOverflow}
}
watch(()=>props.show,sync,{flush:'post'})
onMounted(sync)
onBeforeUnmount(()=>{if(modal.value?.open){modal.value.close();document.documentElement.style.overflow=previousOverflow}})
const closeOnBackdrop=event=>{if(!props.closeOnOverlay || event.target!==modal.value)return;const r=modal.value.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)emit('close')}
</script>

<template>
  <Teleport to="body"><dialog ref="modal" :aria-labelledby="titleId" :class="['modal-dialog',`modal-${size}`]" @cancel.prevent="emit('close')" @click="closeOnBackdrop">
    <div class="modal-header"><h2 :id="titleId">{{ title }}</h2><button class="modal-close" type="button" aria-label="Cerrar ventana" @click="emit('close')"><i class="fas fa-xmark" aria-hidden="true"></i></button></div>
    <div class="modal-body"><slot /></div>
    <div v-if="$slots.footer" class="modal-footer"><slot name="footer" /></div>
  </dialog></Teleport>
</template>

<style scoped>
.modal-dialog{position:fixed;inset:0;border:0;border-radius:16px;margin:auto;width:calc(100% - 32px);max-width:540px;max-height:calc(100dvh - 48px);padding:0;color:var(--color-text);background:#fff;box-shadow:var(--shadow-xl);overflow-y:auto}.modal-dialog::backdrop{background:#17251f70}.modal-large{max-width:860px}.modal-small{max-width:420px}.modal-header{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:20px 24px;border-bottom:1px solid var(--color-border);position:sticky;top:0;background:#fff;z-index:2}.modal-header h2{font-size:18px}.modal-close{display:grid;place-items:center;width:40px;height:40px;background:#f3f3f3;border:0;border-radius:8px;color:var(--color-text-light)}.modal-close:hover{background:#eeeeee}.modal-body{padding:24px}.modal-body :deep(.base-input){margin-bottom:16px}.modal-footer{display:flex;justify-content:flex-end;gap:10px;flex-wrap:wrap;padding:18px 24px;border-top:1px solid var(--color-border);background:#fafafa;position:sticky;bottom:0}
@media(max-width:600px){.modal-dialog{max-height:calc(100dvh - 24px);border-radius:12px}.modal-body{padding:20px}.modal-header,.modal-footer{padding:16px 20px}}
</style>
