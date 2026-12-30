<template>
  <div class="toast" :class="{ show: visible }">
    <span>✓</span>
    <p>{{ text }}</p>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useToastStore } from '../../stores/toast'

// 从 toast store 中解构响应式状态和方法
const store = useToastStore()
const visible = computed(() => store.visible)
const text = computed(() => store.text)
</script>

<style scoped>
.toast {
  position: fixed; bottom: 40px; left: 50%; transform: translateX(-50%) translateY(20px);
  background: var(--ink); color: #fff; padding: 10px 22px; border-radius: 10px;
  display: flex; align-items: center; gap: 8px; font-size: 13px;
  opacity: 0; pointer-events: none; transition: all .3s ease;
  z-index: 9999; white-space: nowrap;
}
.toast.show { opacity: 1; transform: translateX(-50%) translateY(0); pointer-events: auto; }
</style>
