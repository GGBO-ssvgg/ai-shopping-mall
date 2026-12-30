<template>
  <aside class="ai-drawer" :class="{ open }" aria-label="AI 导购对话">
    <header>
      <div>
        <span class="agent-face">✦</span>
        <div>
          <strong>智选 Agent</strong>
          <small><i></i> 在线 · 随时为你服务</small>
        </div>
      </div>
      <button @click="closeDrawer">×</button>
    </header>

    <!-- 模式切换：选品导购 / 订单客服 / 售后咨询 -->
    <div class="agent-mode">
      <button :class="{ active: mode === 'guide' }" @click="mode = 'guide'">选品导购</button>
      <button :class="{ active: mode === 'order' }" @click="mode = 'order'">订单客服</button>
      <button :class="{ active: mode === 'aftersale' }" @click="mode = 'aftersale'">售后咨询</button>
    </div>

    <!-- 消息列表 -->
    <div class="chat-body" ref="chatBody">
      <div class="date-chip">{{ today }}</div>
      <div v-for="(msg, i) in messages" :key="i"
           class="message" :class="msg.role === 'user' ? 'user-message' : 'agent-message'">
        <span v-if="msg.role === 'agent'" class="agent-face">✦</span>
        <div v-html="msg.html"></div>
      </div>
      <!-- 打字指示器 -->
      <div v-if="typing" class="message agent-message typing-indicator">
        <span class="agent-face">✦</span>
        <div><p>正在理解你的需求 ···</p></div>
      </div>
    </div>

    <!-- 输入区域 -->
    <div class="chat-composer">
      <div>
        <button>＋</button>
        <textarea v-model="input" rows="1" placeholder="描述你的需求，越具体推荐越准确" @keyup.enter.exact="send"></textarea>
        <button class="send-button" @click="send">↑</button>
      </div>
      <small>AI 生成内容仅供参考 · 按 Enter 发送</small>
    </div>
  </aside>
  <!-- 背景遮罩，点击关闭 -->
  <div class="drawer-backdrop" :class="{ open }" @click="closeDrawer"></div>
</template>

<script setup>
import { ref, watch, nextTick, computed } from 'vue'
import { storeToRefs } from 'pinia'
import { useAIStore } from '../../stores/ai'

// 从 AI store 解构响应式状态（用 storeToRefs 保持响应性）
const store = useAIStore()
const { open, messages, typing } = storeToRefs(store)
const { closeDrawer, sendMessage } = store

const input = ref('')
const chatBody = ref(null)
const mode = ref('guide')

// 今日日期，显示在消息顶部
const today = computed(() =>
  new Date().toLocaleDateString('zh-CN', { month: 'long', day: 'numeric', weekday: 'long' })
)

// 消息列表变化时，自动滚动到底部
watch(messages, async () => {
  await nextTick()
  if (chatBody.value) chatBody.value.scrollTop = chatBody.value.scrollHeight
}, { deep: true })

// 发送消息（回车或点击发送按钮触发）
function send() {
  const text = input.value.trim()
  if (!text) return
  sendMessage(text, mode.value)
  input.value = ''
}
</script>

<style scoped>
/* AI 抽屉面板 —— 右侧滑出（对齐原型 styles.css 2233-2244） */
.ai-drawer {
  position: fixed;
  right: -440px; top: 0; bottom: 0;
  width: 420px;
  background: #fff;
  box-shadow: -8px 0 40px rgba(0,0,0,.12);
  z-index: 91;
  display: flex; flex-direction: column;
  transition: right .3s ease;
}
.ai-drawer.open { right: 0; }

/* 背景遮罩（对齐原型 2223-2231） */
.drawer-backdrop {
  position: fixed; inset: 0;
  background: rgba(0,0,0,.3);
  z-index: 90;
  display: none;
  backdrop-filter: blur(2px);
}
.drawer-backdrop.open { display: block; }

/* 头部（对齐原型 2246-2256） */
.ai-drawer header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--line);
}
.ai-drawer header > div { display: flex; align-items: center; gap: 10px; }
.agent-face {
  width: 34px; height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--purple), #9b8cf7);
  color: #fff;
  display: grid; place-items: center;
  font-size: 15px;
  flex-shrink: 0;
}
.ai-drawer header strong { font-size: 15px; font-weight: 700; display: block; }
.ai-drawer header small { font-size: 11px; color: var(--muted); }
.ai-drawer header small i { width: 7px; height: 7px; background: var(--green); border-radius: 50%; display: inline-block; margin-right: 4px; }
.ai-drawer header > button { background: none; border: 0; font-size: 22px; cursor: pointer; color: var(--muted); padding: 4px 8px; }

/* 模式切换标签（对齐原型 2258-2274） */
.agent-mode { display: flex; gap: 2px; padding: 12px 20px; border-bottom: 1px solid var(--line-soft); }
.agent-mode button {
  padding: 6px 14px;
  border: 0; background: none;
  border-radius: 20px;
  font-size: 12px;
  cursor: pointer;
  color: var(--muted);
  transition: all .15s;
}
.agent-mode button.active { background: var(--accent-soft); color: var(--accent); font-weight: 700; }

/* 消息区域（对齐原型 2276-2291） */
.chat-body {
  flex: 1; overflow-y: auto;
  padding: 16px 20px;
  display: flex; flex-direction: column; gap: 0;
}
.date-chip { text-align: center; font-size: 11px; color: var(--muted); margin-bottom: 14px; }

.message { display: flex; gap: 10px; margin-bottom: 16px; max-width: 100%; }
.user-message { margin-left: auto; flex-direction: row-reverse; }
.user-message > div { background: var(--purple); color: #fff; border-radius: 14px 14px 4px 14px; padding: 12px 16px; font-size: 13px; line-height: 1.6; max-width: 85%; }
.agent-message > span { flex-shrink: 0; }
.agent-message > div { background: var(--bg); border-radius: 14px; padding: 12px 16px; max-width: 85%; }
.agent-message p { font-size: 13px; color: var(--ink-soft); line-height: 1.6; margin: 0; }
.agent-message p + p { margin-top: 8px; }

/* 快捷提示按钮（对齐原型 2293-2305） */
.quick-prompts { display: flex; flex-direction: column; gap: 8px; margin-bottom: 14px; }
.quick-prompts button {
  padding: 10px 14px;
  border: 1px solid var(--line);
  background: #fff;
  border-radius: 10px;
  font-size: 13px;
  cursor: pointer;
  text-align: left;
  color: var(--ink-soft);
  transition: all .15s;
}
.quick-prompts button:hover { border-color: var(--purple); color: var(--purple); }

/* 输入区域（对齐原型 2307-2335） */
.chat-composer { padding: 12px 20px; border-top: 1px solid var(--line); }
.chat-composer > div { display: flex; gap: 8px; align-items: center; }
.chat-composer > div > button:first-child {
  width: 32px; height: 32px;
  border-radius: var(--radius-sm);
  border: 0; background: var(--bg);
  cursor: pointer;
  font-size: 16px;
}
.chat-composer textarea {
  flex: 1; border: 0; outline: 0;
  resize: none; font-size: 13px;
  min-height: 20px; max-height: 80px;
  color: var(--ink);
  font-family: inherit;
}
.send-button {
  width: 32px; height: 32px;
  border-radius: var(--radius-sm);
  border: 0;
  background: var(--purple);
  color: #fff;
  cursor: pointer;
  font-size: 16px;
}
.chat-composer small { display: block; font-size: 10px; color: var(--muted); margin-top: 6px; text-align: center; }
</style>
