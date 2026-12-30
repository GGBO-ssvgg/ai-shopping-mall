<template>
  <!-- 页脚：深色背景，左品牌 / 中提示 / 右链接 -->
  <footer>
    <div class="footer-brand">
      <span class="brand-mark">智</span>
      <div>
        <strong>智选商城</strong>
        <small>懂你的智能购物平台</small>
      </div>
    </div>
    <p>AI 建议仅供参考，请结合实际需求理性消费</p>
    <div class="footer-links">
      <a href="#">帮助中心</a>
      <a href="#">隐私政策</a>
      <a href="#">关于我们</a>
    </div>
  </footer>
</template>

<style scoped>
/* 页脚 — 深色底，三栏 space-between 布局（对齐原型 styles.css 2201-2218） */
footer {
  margin-top: auto;
  padding: 32px max(24px, calc((100vw - 1320px) / 2));
  background: var(--ink);
  color: rgba(255, 255, 255, 0.6);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 品牌标识 */
.footer-brand {
  gap: 8px;
  display: flex;
  align-items: center;
}
.footer-brand .brand-mark {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  background: var(--accent);
  color: #fff;
  display: grid;
  place-items: center;
  font-size: 16px;
  font-weight: 700;
  flex-shrink: 0;
}
.footer-brand div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.footer-brand strong {
  color: rgba(255, 255, 255, 0.85);
  font-size: 14px;
  line-height: 1.2;
}
.footer-brand small {
  font-size: 8px;
  color: rgba(255, 255, 255, 0.35);
  letter-spacing: 1px;
  line-height: 1.2;
}

/* 中间提示文字 */
footer p {
  font-size: 12px;
  margin: 0;
}

/* 右侧链接组 */
.footer-links {
  display: flex;
  gap: 18px;
}
footer a {
  color: rgba(255, 255, 255, 0.5);
  font-size: 12px;
  cursor: pointer;
  text-decoration: none;
}
footer a:hover {
  color: rgba(255, 255, 255, 0.8);
}
</style>
