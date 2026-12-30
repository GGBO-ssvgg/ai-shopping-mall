import { defineStore } from 'pinia'
import { ref } from 'vue'
import { guideChat, customerChat } from '../api/ai'

// 模拟 AI Agent 回复数据（后端不可用时回退使用）
const agentReplies = {
  guide: [
    '明白了。我综合预算、场景和近期口碑，优先推荐这款。它的降噪和舒适度评价很稳定，价格也在近 30 天低位。<div class="recommend-card"><div class="tiny-art tone-purple">◖</div><span><strong>云感降噪耳机 Pro</strong><small>匹配度 95% · 2,386 条评价</small><b>¥699</b></span></div><p>你更在意音质、佩戴舒适度，还是续航？我可以继续缩小范围。</p>',
    '好的，我帮你筛选了 3 款高匹配度的商品。请告诉我你的预算区间，我可以进一步帮你对比。',
    '根据你的需求，这几款都很合适。需要我帮你看看评价里提到最多的优缺点吗？'
  ],
  order: [
    '好的，帮你查一下订单状态。<br><br>你最近一笔订单（ZM202606201028）包裹已到达【上海浦东分拨中心】，预计明天 18:00 前送达，无需担心 ✅',
    '查到了，订单 ZM202606210037 已发货，物流单号 SF1234567890，可点击查看实时物流。',
    '你的订单 ZM202606200015 已完成，评价入口已开放，期待你的反馈 🙏'
  ],
  aftersale: [
    '不好意思给你带来不好的体验，我们来帮你处理。<br><br>请选择你遇到的问题类型：<div class="quick-prompts"><button>商品质量问题</button><button>物流损坏/丢失</button><button>尺寸/颜色发错</button><button>其他</button></div>',
    '已收到你的售后申请，会在 2 个工作日内审核。审核通过后退款将原路返回，请注意查收。',
    '请提供一下商品问题的照片，这样我们可以更快帮你处理售后。'
  ]
}

export const useAIStore = defineStore('ai', () => {
  const open = ref(false)
  const messages = ref([
    { role: 'agent', html: '你好呀，我是你的智选购物助手 👋<p>告诉我想买什么、预算和使用场景，我会帮你筛选、比较并解释推荐理由。</p>' }
  ])
  const typing = ref(false)
  const currentMode = ref('guide')
  const currentSessionId = ref(null)
  const backendAvailable = ref(true)
  let replyIdx = { guide: 0, order: 0, aftersale: 0 }
  let abortController = null

  /** 打开 AI 导购抽屉，可传入预设问题 */
  function openDrawer(seed = '') {
    open.value = true
    if (seed) sendMessage(seed)
  }

  function closeDrawer() {
    open.value = false
    abortController?.abort()
    abortController = null
  }

  function sendMessage(text, mode = 'guide') {
    if (!text.trim()) return
    currentMode.value = mode
    messages.value.push({ role: 'user', html: text.replace(/[<>]/g, '') })
    typing.value = true

    const aiMsg = { role: 'agent', html: '', productCards: [] }
    messages.value.push(aiMsg)

    // 如果后端之前失败或没有 token，直接走模拟回复
    const token = localStorage.getItem('access_token')
    if (!token || !backendAvailable.value) {
      fallbackReply(aiMsg, mode)
      return
    }

    const chatFn = mode === 'customer' ? customerChat : guideChat
    abortController = chatFn(
      text,
      currentSessionId.value,
      {
        onMessage: (data) => {
          const chunk = data.content || data.answer || ''
          aiMsg.html += chunk
        },
        onProductCard: (data) => {
          const card = data.product || data
          aiMsg.productCards.push(card)
          aiMsg.html += `<div class="recommend-card"><div class="tiny-art tone-purple">${card.productName?.slice(0, 1) || '◖'}</div><span><strong>${card.productName}</strong><small>¥${card.currentPrice}</small></span></div>`
        },
        onEnd: (data) => {
          currentSessionId.value = data.sessionId || data.session_id || currentSessionId.value
          typing.value = false
        },
        onError: (err) => {
          backendAvailable.value = false
          // 后端失败时回退到模拟回复，保证 UI 不中断
          aiMsg.html = ''
          fallbackReply(aiMsg, mode)
        },
      }
    )
  }

  function fallbackReply(aiMsg, mode) {
    setTimeout(() => {
      const replies = agentReplies[mode] || agentReplies.guide
      const idx = replyIdx[mode] % replies.length
      replyIdx[mode]++
      aiMsg.html = replies[idx]
      typing.value = false
    }, 650)
  }

  return { open, messages, typing, currentMode, openDrawer, closeDrawer, sendMessage }
})
