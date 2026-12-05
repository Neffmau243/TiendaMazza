<!-- components/common/BaseInput.vue -->
<template>
  <div class="base-input">
    <label v-if="label" :for="id" class="input-label">
      {{ label }}
      <span v-if="required" class="required">*</span>
    </label>
    <div class="input-wrapper">
      <i v-if="icon" :class="['input-icon', 'fas', icon]"></i>
      <input
        ref="inputRef"
        :id="id"
        :type="type"
        :value="modelValue"
        :placeholder="placeholder"
        :disabled="disabled"
        :required="required"
        :aria-label="label || placeholder"
        :aria-invalid="!!error"
        :aria-describedby="error || hint ? `${id}-help` : undefined"
        :min="min"
        :step="step"
        @keydown.enter="$emit('enter', $event)"
        :class="['input-field', { 'has-icon': icon, 'has-error': error }]"
        @input="$emit('update:modelValue', $event.target.value)"
        @blur="$emit('blur')"
        @focus="$emit('focus')"
      />
    </div>
    <span v-if="error" :id="`${id}-help`" class="input-error" role="alert">{{ error }}</span>
    <span v-else-if="hint" :id="`${id}-help`" class="input-hint">{{ hint }}</span>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  id: {
    type: String,
    default: () => `input-${Math.random().toString(36).substr(2, 9)}`
  },
  modelValue: {
    type: [String, Number],
    default: ''
  },
  type: {
    type: String,
    default: 'text'
  },
  label: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: ''
  },
  icon: {
    type: String,
    default: ''
  },
  error: {
    type: String,
    default: ''
  },
  hint: {
    type: String,
    default: ''
  },
  disabled: {
    type: Boolean,
    default: false
  },
  required: {
    type: Boolean,
    default: false
  },
  min: {
    type: [String, Number],
    default: undefined
  },
  step: {
    type: [String, Number],
    default: undefined
  }
})

defineEmits(['update:modelValue', 'blur', 'focus', 'enter'])

const inputRef = ref(null)

const focus = () => {
  inputRef.value?.focus()
}

defineExpose({
  focus
})
</script>
