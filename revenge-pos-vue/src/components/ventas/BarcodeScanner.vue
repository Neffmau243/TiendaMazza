<template>
  <div class="barcode-scanner-wrapper">
    <!-- Botón compacto para abrir el escáner -->
    <button 
      @click="toggleScanner" 
      class="scanner-toggle-btn"
      :class="{ active: isActive }"
      title="Escanear con cámara"
    >
      <i class="fas fa-camera"></i>
      <span>{{ isActive ? 'Cerrar Cámara' : 'Escanear' }}</span>
    </button>

    <!-- Modal del escáner -->
    <BaseModal :show="showScanner" title="Escanear código de barras" size="large" @close="closeScanner">
          <div class="scanner-modal-body">
            <!-- Área de la cámara -->
            <div class="scanner-container" :class="{ 'scanner-active': isActive }">
              <div id="barcode-scanner" ref="scannerElement"></div>
              
              <!-- Overlay con guía visual -->
              <div v-if="isActive" class="scanner-overlay">
                <div class="scanner-guide">
                  <div class="scanner-corners corner-tl"></div>
                  <div class="scanner-corners corner-tr"></div>
                  <div class="scanner-corners corner-bl"></div>
                  <div class="scanner-corners corner-br"></div>
                  <div class="scanner-line"></div>
                </div>
                <div class="scanner-instruction">
                  <i class="fas fa-barcode"></i>
                  Coloca el código de barras dentro del marco
                </div>
                <div class="scanner-status">
                  <div class="pulse-dot"></div>
                  Buscando código...
                </div>
              </div>

              <!-- Estado de carga -->
              <div v-if="loading" class="scanner-loading">
                <i class="fas fa-spinner fa-spin"></i>
                <p>Iniciando cámara...</p>
              </div>

              <!-- Mensaje de error -->
              <div v-if="error" class="scanner-error">
                <i class="fas fa-exclamation-circle"></i>
                <p>{{ error }}</p>
              </div>
            </div>

            <!-- Último código escaneado -->
            <div v-if="lastScannedCode" class="last-scanned">
              <div class="last-scanned-label">
                <i class="fas fa-check-circle"></i>
                Último código escaneado:
              </div>
              <div class="last-scanned-code">{{ lastScannedCode }}</div>
            </div>

            <!-- Instrucciones -->
            <div class="scanner-tips">
              <div class="tip">
                <i class="fas fa-lightbulb"></i>
                <span>Asegúrate de tener buena iluminación</span>
              </div>
              <div class="tip">
                <i class="fas fa-barcode"></i>
                <span>Solo se aceptan códigos EAN-13 (13 dígitos)</span>
              </div>
            </div>
          </div>

          <template #footer>
            <button 
              @click="startScanner" 
              :disabled="isActive || loading"
              class="btn btn-primary"
            >
              <i class="fas fa-play"></i>
              {{ isActive ? 'Escaneando...' : 'Iniciar Escáner' }}
            </button>
            <button 
              @click="stopScanner" 
              :disabled="!isActive"
              class="btn btn-secondary"
            >
              <i class="fas fa-stop"></i>
              Detener
            </button>
          </template>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref, onBeforeUnmount } from 'vue'
import Quagga from 'quagga'
import BaseModal from '@/components/common/BaseModal.vue'

const emit = defineEmits(['code-scanned'])

const showScanner = ref(false)
const isActive = ref(false)
const loading = ref(false)
const error = ref('')
const lastScannedCode = ref('')
const scannerElement = ref(null)
const lastDetectionTime = ref(0)
const detectionCooldown = 2000 // 2 segundos entre detecciones

const toggleScanner = () => {
  showScanner.value = !showScanner.value
  if (!showScanner.value) {
    stopScanner()
  }
}

const closeScanner = () => {
  stopScanner()
  showScanner.value = false
}

const startScanner = async () => {
  if (isActive.value) return

  loading.value = true
  error.value = ''

  // Verificar si estamos en contexto seguro
  const isSecureContext = window.isSecureContext || 
                         window.location.hostname === 'localhost' || 
                         window.location.hostname === '127.0.0.1'

  if (!isSecureContext) {
    error.value = 'La cámara solo funciona en HTTPS o localhost. Accede desde: http://localhost:5000 o http://127.0.0.1:5000'
    loading.value = false
    return
  }

  // Verificar soporte del navegador
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    error.value = 'Tu navegador no soporta acceso a la cámara'
    loading.value = false
    return
  }

  // Intentar obtener permiso de cámara primero
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true })
    // Detener el stream de prueba
    stream.getTracks().forEach(track => track.stop())
  } catch (err) {
    console.error('Error al obtener permiso de cámara:', err)
    if (err.name === 'NotAllowedError') {
      error.value = 'Permiso de cámara denegado. Por favor, permite el acceso a la cámara en la configuración de tu navegador.'
    } else if (err.name === 'NotFoundError') {
      error.value = 'No se encontró ninguna cámara en tu dispositivo.'
    } else if (err.name === 'NotReadableError') {
      error.value = 'La cámara está siendo usada por otra aplicación. Cierra otras aplicaciones que usen la cámara.'
    } else {
      error.value = 'Error al acceder a la cámara. Asegúrate de usar http://localhost:5000'
    }
    loading.value = false
    return
  }

  const config = {
    inputStream: {
      name: "Live",
      type: "LiveStream",
      target: scannerElement.value,
      constraints: {
        width: { ideal: 640 },
        height: { ideal: 480 },
        facingMode: "environment"
      }
    },
    locator: {
      patchSize: "medium",
      halfSample: true
    },
    numOfWorkers: navigator.hardwareConcurrency || 2,
    frequency: 10,
    decoder: {
      readers: [
        "ean_reader",
        "ean_8_reader",
        "code_128_reader",
        "upc_reader"
      ]
    },
    locate: true
  }

  Quagga.init(config, (err) => {
    loading.value = false

    if (err) {
      console.error('Error al inicializar escáner:', err)
      
      // Mensajes de error más amigables
      if (err.name === 'NotAllowedError') {
        error.value = 'Permiso de cámara denegado. Por favor, permite el acceso a la cámara.'
      } else if (err.name === 'NotFoundError') {
        error.value = 'No se encontró ninguna cámara en tu dispositivo.'
      } else if (err.name === 'NotReadableError') {
        error.value = 'La cámara está siendo usada por otra aplicación.'
      } else {
        error.value = 'Error al acceder a la cámara. Intenta recargar la página.'
      }
      return
    }

    Quagga.start()
    isActive.value = true
    lastDetectionTime.value = 0

    // Configurar callback de detección
    Quagga.onDetected(onBarcodeDetected)
    
    // Optimizar canvas para múltiples lecturas
    setTimeout(() => {
      const canvas = document.querySelector('#barcode-scanner canvas')
      if (canvas) {
        const ctx = canvas.getContext('2d', { willReadFrequently: true })
      }
    }, 100)
  })
}

const stopScanner = () => {
  if (!isActive.value) return

  try {
    Quagga.stop()
    Quagga.offDetected(onBarcodeDetected)
  } catch (e) {
    console.error('Error al detener escáner:', e)
  }

  isActive.value = false
}

const onBarcodeDetected = (result) => {
  const code = result.codeResult.code
  const currentTime = Date.now()

  // Verificar cooldown
  if (currentTime - lastDetectionTime.value < detectionCooldown) {
    return
  }

  // Solo aceptar códigos EAN-13 de 13 dígitos
  if (code && code.length === 13 && /^\d{13}$/.test(code)) {
    lastScannedCode.value = code
    lastDetectionTime.value = currentTime

    // Reproducir beep
    playBeep()

    // Emitir evento al componente padre
    emit('code-scanned', code)

    // Auto-cerrar después de escanear
    setTimeout(() => {
      closeScanner()
    }, 1000)
  }
}

const playBeep = () => {
  try {
    const audioContext = new (window.AudioContext || window.webkitAudioContext)()
    const oscillator = audioContext.createOscillator()
    const gainNode = audioContext.createGain()

    oscillator.connect(gainNode)
    gainNode.connect(audioContext.destination)

    oscillator.frequency.value = 800
    oscillator.type = 'sine'

    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime)
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.1)

    oscillator.start(audioContext.currentTime)
    oscillator.stop(audioContext.currentTime + 0.1)
  } catch (error) {
    console.log('No se pudo reproducir el sonido:', error)
  }
}

// Limpiar al desmontar
onBeforeUnmount(() => {
  stopScanner()
})
</script>

<style scoped>
.scanner-toggle-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:10px 16px;background:#fff;color:var(--color-text);border:1px solid var(--color-border);border-radius:8px;font-size:13px;font-weight:600;white-space:nowrap}.scanner-toggle-btn:hover{background:#f3f3f3;border-color:#aaaaaa}.scanner-container{position:relative;height:340px;background:#18211c;border-radius:10px;overflow:hidden;margin-bottom:16px}#barcode-scanner{height:100%;width:100%}#barcode-scanner :deep(video),#barcode-scanner :deep(canvas){width:100%!important;height:100%!important;object-fit:cover}.scanner-overlay{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;pointer-events:none}.scanner-guide{position:relative;width:80%;max-width:400px;height:160px}.scanner-corners{position:absolute;width:30px;height:30px;border-color:#c5dba6;border-style:solid}.corner-tl{top:0;left:0;border-width:3px 0 0 3px}.corner-tr{top:0;right:0;border-width:3px 3px 0 0}.corner-bl{bottom:0;left:0;border-width:0 0 3px 3px}.corner-br{bottom:0;right:0;border-width:0 3px 3px 0}.scanner-line{position:absolute;width:100%;height:1px;background:#c5dba6;top:50%}.scanner-instruction,.scanner-status{color:#fff;background:#17251fe6;border-radius:6px;padding:8px 12px;font-size:12px;display:flex;gap:8px;align-items:center}.scanner-instruction{margin-top:16px}.scanner-status{position:absolute;bottom:12px}.pulse-dot{width:6px;height:6px;border-radius:50%;background:#c5dba6}.scanner-loading,.scanner-error{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-direction:column;gap:12px;padding:24px;text-align:center;color:#fff;background:#18211cd9;font-size:13px}.scanner-loading i,.scanner-error i{font-size:26px}.last-scanned{padding:16px;background:#edf4ed;border-radius:8px;margin-bottom:16px}.last-scanned-label{font-size:12px;color:var(--color-success);margin-bottom:6px}.last-scanned-code{font-size:20px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}.scanner-tips{display:grid;gap:8px}.tip{display:flex;align-items:center;gap:10px;font-size:12px;color:var(--color-text-light)}.tip i{color:var(--color-primary)}
@media(max-width:600px){.scanner-container{height:260px}.scanner-instruction{font-size:12px;text-align:center}.scanner-toggle-btn{padding:10px 12px}}
</style>
