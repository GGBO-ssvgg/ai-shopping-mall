import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useToastStore = defineStore('toast', () => {
  const visible = ref(false)
  const text = ref('已加入购物车')
  let timer = null

  function show(msg) {
    text.value = msg || '已加入购物车'
    visible.value = true
    clearTimeout(timer)
    timer = setTimeout(() => { visible.value = false }, 1800)
  }

  return { visible, text, show }
})
