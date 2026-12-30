/**
 * 智选商城 · AI 导购/客服 SSE 接口
 * 后端优先：如果后端 /ai/chat 可用则走 SSE 流式；
 * 否则由调用方（stores/ai.js）回退到模拟回复。
 */

const AI_BASE = '/api/v1/ai'

/**
 * 通用 SSE 流式调用
 * @param {string} url - 完整 API URL
 * @param {object} body - 请求体
 * @param {object} callbacks - { onMessage, onProductCard, onEnd, onError }
 * @returns {AbortController}
 */
export function streamChat(url, body, callbacks = {}) {
  const controller = new AbortController()
  const token = localStorage.getItem('access_token')

  fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': token ? `Bearer ${token}` : '',
    },
    body: JSON.stringify(body),
    signal: controller.signal,
  })
    .then(async (response) => {
      if (!response.ok) {
        let errMsg = '请求失败'
        try {
          const err = await response.json()
          errMsg = err.message || err.detail || '请求失败'
        } catch {
          errMsg = `请求失败 (${response.status})`
        }
        throw new Error(errMsg)
      }

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let currentEvent = 'message'

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (let i = 0; i < lines.length; i++) {
          const line = lines[i]
          if (line.startsWith('event:')) {
            currentEvent = line.slice(6).trim()
          } else if (line.startsWith('data:')) {
            const raw = line.slice(5).trim()
            if (raw === '[DONE]') continue
            try {
              const data = JSON.parse(raw)
              if (currentEvent === 'product_card') {
                callbacks.onProductCard?.(data)
              } else {
                callbacks.onMessage?.(data)
              }
              if (currentEvent === 'message_end') {
                callbacks.onEnd?.(data)
              }
            } catch {
              // 忽略解析失败的行
            }
          }
        }
      }

      callbacks.onEnd?.({})
    })
    .catch((err) => {
      if (err.name !== 'AbortError') {
        callbacks.onError?.(err)
      }
    })

  return controller
}

/**
 * 智能导购对话（SSE）
 * @param {string} message
 * @param {number|null} sessionId
 * @param {object} callbacks
 */
export const guideChat = (message, sessionId, callbacks) =>
  streamChat(`${AI_BASE}/chat`, { message, sessionId, mode: 'guide' }, callbacks)

/**
 * 智能客服对话（SSE）
 * @param {string} message
 * @param {number|null} sessionId
 * @param {object} callbacks
 */
export const customerChat = (message, sessionId, callbacks) =>
  streamChat(`${AI_BASE}/chat`, { message, sessionId, mode: 'customer' }, callbacks)
