<template>
  <div class="ai-copilot">
    <div class="admin-welcome">
      <div><h1>✦ AI 运营助手</h1><p>智能分析经营数据，回答运营问题</p></div>
    </div>

    <div class="chat-panel">
      <div class="chat-messages" ref="msgBox">
        <div v-if="!messages.length && !streaming" class="empty-chat">
          <strong>AI 运营助手已就绪</strong>
          <p>试试问我：今天的销售怎么样？/ 哪些商品库存告急？/ 帮我分析转化率下降原因</p>
        </div>

        <div v-for="(m, i) in messages" :key="i" :class="'chat-bubble ' + m.role">
          <div class="bubble-text">{{ m.content }}</div>
        </div>

        <div v-if="streaming" class="chat-bubble assistant">
          <div class="bubble-text">{{ streamText }}<span class="cursor">|</span></div>
        </div>
      </div>

      <div class="chat-input">
        <input v-model="input" placeholder="输入运营问题..." @keydown.enter="send" :disabled="streaming" />
        <button @click="send" :disabled="!input.trim() || streaming">发送</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, onBeforeUnmount } from 'vue'
import { useAuthStore } from '../../stores/auth'

const auth = useAuthStore()
const messages = ref([])
const input = ref('')
const streaming = ref(false)
const streamText = ref('')
const msgBox = ref(null)
let abortCtrl = null

async function send() {
  const text = input.value.trim()
  if (!text || streaming.value) return

  messages.value.push({ role: 'user', content: text })
  input.value = ''
  streaming.value = true
  streamText.value = ''

  abortCtrl = new AbortController()

  try {
    const token = auth.accessToken
    const resp = await fetch('/api/v1/admin/ai/chat', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify({ message: text }),
      signal: abortCtrl.signal,
    })

    const reader = resp.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (!line.startsWith('data:')) continue
        try {
          const data = JSON.parse(line.slice(5).trim())
          if (data.event === 'message' || data.event === 'agent_message') {
            streamText.value += data.answer || ''
          } else if (data.event === 'error') {
            streamText.value = '[错误] ' + data.message
          }
        } catch {}
      }
    }

    messages.value.push({ role: 'assistant', content: streamText.value })
  } catch (e) {
    if (e.name !== 'AbortError') {
      messages.value.push({ role: 'assistant', content: '[请求失败: ' + e.message + ']' })
    }
  } finally {
    streaming.value = false
    streamText.value = ''
    abortCtrl = null
    nextTick(() => { msgBox.value?.scrollTo(0, msgBox.value.scrollHeight) })
  }
}

onBeforeUnmount(() => { abortCtrl?.abort() })
</script>
