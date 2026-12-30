/* ============================
   DATA
   ============================ */
const products = [
  {brand:'NOVA AUDIO',name:'云感降噪耳机 Pro',desc:'45dB 深度降噪 · 40h 续航',price:699,old:899,rating:'4.9',badge:'AI 匹配 95%',tone:'tone-purple',symbol:'◖◗'},
  {brand:'LIGHT MOMENT',name:'拾光氛围台灯',desc:'日落光影 · 无线便携',price:329,old:399,rating:'4.9',badge:'送礼首选',tone:'tone-orange',symbol:'◒'},
  {brand:'ISLAND SOUND',name:'小岛蓝牙音箱',desc:'360° 环绕声 · IPX7 防水',price:299,old:369,rating:'4.8',badge:'近期好价',tone:'tone-blue',symbol:'◉'},
  {brand:'MORNING LAB',name:'恒温智能马克杯',desc:'全天恒温 · APP 智控',price:249,old:299,rating:'4.7',badge:'口碑推荐',tone:'tone-mint',symbol:'◐'},
  {brand:'PETAL CARE',name:'花屿香氛礼盒',desc:'三款木质花香 · 高级礼盒',price:459,old:529,rating:'4.9',badge:'礼物灵感',tone:'tone-pink',symbol:'✿'},
  {brand:'MOVE FREE',name:'轻量城市双肩包',desc:'防泼水 · 16 英寸电脑仓',price:389,old:459,rating:'4.8',badge:'通勤精选',tone:'tone-gray',symbol:'▰'}
];

/* ============================
   RENDER PRODUCTS
   ============================ */
const renderProducts = (target, items) => {
  const el = document.getElementById(target);
  if (!el) return;
  el.innerHTML = items.map((p,i)=>`<article class="product-card" data-product="${i}"><div class="product-visual ${p.tone}"><span class="badge">✦ ${p.badge}</span><button class="fav" aria-label="收藏">♡</button><span class="art-symbol">${p.symbol}</span></div><div class="product-meta"><small>${p.brand}</small><h3>${p.name}</h3><p>${p.desc}</p><div class="product-bottom"><strong>¥${p.price}</strong><del>¥${p.old}</del><span>★ ${p.rating}</span><button data-add-cart aria-label="加入购物车">＋</button></div></div></article>`).join('');
};
renderProducts('homeProducts', products.slice(0,4));
renderProducts('catalogProducts', products);
renderProducts('favProducts', products.slice(0,3));

/* ============================
   NAVIGATION
   ============================ */
const pages = [...document.querySelectorAll('.page')];
const navLinks = [...document.querySelectorAll('.nav-link[data-nav]')];

function navigate(name) {
  pages.forEach(p => p.classList.toggle('active', p.id === `page-${name}`));
  navLinks.forEach(b => b.classList.toggle('active', b.dataset.nav === name));
  window.scrollTo({top:0, behavior:'smooth'});
  history.replaceState(null, '', `#${name}`);
  // Show/hide footer for auth page
  const footer = document.querySelector('footer');
  if (footer) footer.style.display = name === 'login' ? 'none' : '';
}

document.addEventListener('click', e => {
  const nav = e.target.closest('[data-nav]');
  if (nav) { navigate(nav.dataset.nav); return; }
  const product = e.target.closest('.product-card');
  if (product && !e.target.closest('[data-add-cart],.fav')) navigate('detail');
});

/* ============================
   AI DRAWER
   ============================ */
const drawer = document.getElementById('aiDrawer');
const backdrop = document.getElementById('drawerBackdrop');

function openAI(seed='') {
  drawer.classList.add('open');
  backdrop.classList.add('open');
  if (seed) { document.getElementById('chatInput').value = seed; setTimeout(sendChat, 250); }
}
function closeAI() {
  drawer.classList.remove('open');
  backdrop.classList.remove('open');
}

document.querySelectorAll('[data-open-ai]').forEach(b => b.addEventListener('click', () => openAI()));
document.getElementById('closeAI').onclick = closeAI;
backdrop.onclick = closeAI;
document.querySelectorAll('[data-prompt]').forEach(b => b.onclick = () => {
  document.getElementById('heroPrompt').value = b.dataset.prompt;
});
document.querySelector('[data-ask-ai]').onclick = () => openAI(document.getElementById('heroPrompt').value);
document.querySelectorAll('[data-chat-prompt]').forEach(b => b.onclick = () => {
  document.getElementById('chatInput').value = b.dataset.chatPrompt;
  sendChat();
});
document.querySelectorAll('.agent-mode button').forEach((b,i) => b.onclick = () => {
  document.querySelectorAll('.agent-mode button').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
});

/* ============================
   CHAT
   ============================ */
const agentReplies = [
  '明白了。我综合预算、场景和近期口碑，优先推荐这款。它的降噪和舒适度评价很稳定，价格也在近 30 天低位。<div class="recommend-card"><div class="tiny-art tone-purple">◖</div><span><strong>云感降噪耳机 Pro</strong><small>匹配度 95% · 2,386 条评价</small><b>¥699</b></span></div><p>你更在意音质、佩戴舒适度，还是续航？我可以继续缩小范围。</p>',
  '好的，帮你查一下订单状态。<br><br>你最近一笔订单（ZM202606201028）包裹已到达【上海浦东分拨中心】，预计明天 18:00 前送达，无需担心 ✅',
  '针对你的需求，我筛选出 3 件高匹配商品，综合评价和价格都很不错。如果你有具体预算或使用场景，我可以进一步帮你对比。'
];
let replyIdx = 0;

const chatInput = document.getElementById('chatInput');
const chatBody = document.getElementById('chatBody');

function sendChat() {
  const text = chatInput.value.trim();
  if (!text) return;
  chatBody.insertAdjacentHTML('beforeend', `<div class="message user-message"><div><p>${text.replace(/[<>]/g,'')}</p></div></div>`);
  chatInput.value = '';
  chatBody.scrollTop = chatBody.scrollHeight;
  const typing = document.createElement('div');
  typing.className = 'message agent-message';
  typing.innerHTML = '<span class="agent-face">✦</span><div><p>正在理解你的需求 ···</p></div>';
  chatBody.appendChild(typing);
  chatBody.scrollTop = chatBody.scrollHeight;
  const reply = agentReplies[replyIdx % agentReplies.length];
  replyIdx++;
  setTimeout(() => {
    typing.innerHTML = `<span class="agent-face">✦</span><div>${reply}</div>`;
    chatBody.scrollTop = chatBody.scrollHeight;
  }, 850);
}

document.getElementById('sendChat').onclick = sendChat;
chatInput.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendChat(); }
});

/* ============================
   CART & TOAST
   ============================ */
let cartCount = 2;
const toast = document.getElementById('toast');

function showToast(text = '已加入购物车') {
  toast.querySelector('p').textContent = text;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 1800);
}

document.addEventListener('click', e => {
  if (e.target.closest('[data-add-cart]')) {
    e.stopPropagation();
    cartCount++;
    document.getElementById('cartBadge').textContent = cartCount;
    showToast();
  }
});

const buyNowBtn = document.querySelector('[data-buy-now]');
if (buyNowBtn) buyNowBtn.onclick = () => navigate('pay');

/* ============================
   PAY PAGE
   ============================ */
// Payment method selection
document.querySelectorAll('.pay-method-item').forEach(item => {
  item.addEventListener('click', () => {
    document.querySelectorAll('.pay-method-item').forEach(x => {
      x.classList.remove('active');
      x.querySelector('.check-mark').textContent = '';
    });
    item.classList.add('active');
    item.querySelector('.check-mark').textContent = '✓';
    item.querySelector('input').checked = true;
  });
});

// Countdown timer
let countSeconds = 14 * 60 + 59;
const countdownEl = document.getElementById('countdown');
const countdownInterval = setInterval(() => {
  if (countSeconds <= 0) { clearInterval(countdownInterval); if (countdownEl) countdownEl.textContent = '已超时'; return; }
  countSeconds--;
  const m = Math.floor(countSeconds / 60);
  const s = countSeconds % 60;
  if (countdownEl) countdownEl.textContent = `${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;
}, 1000);

// Do pay
const doPayBtn = document.getElementById('doPayBtn');
if (doPayBtn) {
  doPayBtn.onclick = () => {
    const activeMethod = document.querySelector('.pay-method-item.active div strong');
    const methodName = activeMethod ? activeMethod.textContent : '支付宝';
    const paidMethodEl = document.getElementById('paidMethod');
    if (paidMethodEl) paidMethodEl.textContent = methodName;
    navigate('pay-success');
  };
}

// Cart checkout → navigate to pay
document.querySelectorAll('[data-checkout]').forEach(b => {
  b.onclick = () => navigate('pay');
});

/* ============================
   DETAIL TABS
   ============================ */
document.querySelectorAll('.detail-tabs button').forEach(b => {
  b.onclick = () => {
    b.closest('.detail-tabs').querySelectorAll('button').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
  };
});

/* ============================
   ORDER TABS
   ============================ */
document.querySelectorAll('.order-tabs button').forEach(b => {
  b.onclick = () => {
    b.closest('.order-tabs').querySelectorAll('button').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
  };
});

/* ============================
   DELETE CART ITEM
   ============================ */
document.querySelectorAll('.delete').forEach(b => b.onclick = () => {
  b.closest('.cart-item').remove();
  cartCount = Math.max(0, cartCount - 1);
  document.getElementById('cartBadge').textContent = cartCount;
  showToast('已从购物车移除');
});

/* ============================
   QUANTITY BUTTONS
   ============================ */
document.querySelectorAll('.quantity').forEach(q => q.addEventListener('click', e => {
  if (e.target.tagName !== 'BUTTON') return;
  const s = q.querySelector('span');
  s.textContent = Math.max(1, Number(s.textContent) + (e.target.textContent === '+' ? 1 : -1));
}));

/* ============================
   GALLERY THUMBS
   ============================ */
document.querySelectorAll('.thumbs button').forEach(b => b.onclick = () => {
  b.closest('.thumbs').querySelectorAll('button').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
});

/* ============================
   FILTER CHIPS
   ============================ */
document.querySelectorAll('.check-chips button').forEach(b => b.onclick = () => b.classList.toggle('active'));

/* ============================
   SORTS
   ============================ */
document.querySelectorAll('.sorts button').forEach(b => b.onclick = () => {
  b.closest('.sorts').querySelectorAll('button').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
});

/* ============================
   SEARCH
   ============================ */
document.getElementById('globalSearch').addEventListener('keydown', e => {
  if (e.key === 'Enter') {
    navigate('products');
    if (e.target.value) showToast(`已搜索：${e.target.value}`);
  }
});

/* ============================
   ROLE SWITCH (User <-> Merchant)
   ============================ */
const roleSwitch = document.getElementById('roleSwitch');
let admin = false;

function setAdminMode(enabled) {
  admin = enabled;
  document.body.classList.toggle('admin-mode', enabled);
  document.getElementById('roleName').textContent = enabled ? '木屿生活馆' : '林小满';
  document.getElementById('roleLabel').textContent = enabled ? '切换至用户端' : '切换至商家端';
  roleSwitch.querySelector('.avatar').textContent = enabled ? '木' : '林';
}

roleSwitch.onclick = () => {
  setAdminMode(!admin);
  navigate(admin ? 'admin' : 'home');
};

/* ============================
   ADMIN TABS
   ============================ */
const adminPanels = {
  dashboard: 'adminDashboard',
  products: 'adminProducts',
  'orders-admin': 'adminOrdersAdmin',
  customers: 'adminCustomers',
  ai: 'adminAI',
  copywriting: 'adminCopywriting',
  reviews: 'adminReviews'
};

function switchAdminTab(tab) {
  Object.values(adminPanels).forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.add('hidden');
  });
  const target = adminPanels[tab];
  if (target) {
    const el = document.getElementById(target);
    if (el) el.classList.remove('hidden');
  }
  document.querySelectorAll('.admin-sidebar button[data-admin-tab]').forEach(b => {
    b.classList.toggle('active', b.dataset.adminTab === tab);
  });
}

document.querySelectorAll('[data-admin-tab]').forEach(b => {
  b.onclick = () => {
    const tab = b.dataset.adminTab;
    if (!admin) { setAdminMode(true); navigate('admin'); }
    switchAdminTab(tab);
  };
});

/* ============================
   PROFILE TABS
   ============================ */
const profileTabs = {
  info: 'ptab-info',
  favorites: 'ptab-favorites',
  address: 'ptab-address',
  aftersale: 'ptab-aftersale',
  settings: 'ptab-settings'
};

function switchProfileTab(tab) {
  Object.values(profileTabs).forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.remove('active');
  });
  const target = profileTabs[tab] || 'ptab-info';
  const el = document.getElementById(target);
  if (el) el.classList.add('active');
  document.querySelectorAll('[data-profile-tab]').forEach(b => {
    b.classList.toggle('active', b.dataset.profileTab === tab);
  });
}

document.querySelectorAll('[data-profile-tab]').forEach(b => {
  b.onclick = () => {
    navigate('profile');
    switchProfileTab(b.dataset.profileTab);
    document.querySelectorAll('.account-nav>button').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
  };
});

/* ============================
   LOGIN / REGISTER TABS
   ============================ */
const loginTab = document.getElementById('loginTab');
const registerTab = document.getElementById('registerTab');
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');

if (loginTab && registerTab) {
  loginTab.onclick = () => {
    loginTab.classList.add('active'); registerTab.classList.remove('active');
    loginForm.classList.add('active'); registerForm.classList.remove('active');
  };
  registerTab.onclick = () => {
    registerTab.classList.add('active'); loginTab.classList.remove('active');
    registerForm.classList.add('active'); loginForm.classList.remove('active');
  };
}

const doLoginBtn = document.getElementById('doLoginBtn');
if (doLoginBtn) {
  doLoginBtn.onclick = () => {
    showToast('登录成功，欢迎回来 👋');
    navigate('home');
  };
}

const doRegisterBtn = document.getElementById('doRegisterBtn');
if (doRegisterBtn) {
  doRegisterBtn.onclick = () => {
    showToast('注册成功，开始你的 AI 购物之旅 ✨');
    navigate('home');
  };
}

/* ============================
   COPYWRITING GENERATOR
   ============================ */
const copyStyles = {
  marketing: {
    title: '✨ 拾光氛围台灯——把每个夜晚变成专属你的电影场景',
    desc: '日落色调渐变，仿佛将黄昏收进灯盏。无线设计，随手移动，让温暖光晕跟随你的每一个角落。超过 1,200 人选择它作为送礼首选，高颜值礼盒开箱即惊艳。\n\n📦 精美礼盒包装 | 🔋 无线续航 8h | 🌅 3 档色温可调',
    tags: ['氛围台灯', '网红灯', '卧室氛围灯', '送礼物', '日落灯', '无线台灯', '生日礼物']
  },
  pro: {
    title: '拾光氛围台灯 | 日落色调光源 · 三档调色 · 无线便携',
    desc: '产品参数：色温范围 2700K~4000K（暖白三档可调），亮度 ≤ 200lm，USB-C 充电，内置 2000mAh 电池，续航约 8 小时。IPX4 生活防水，适合卧室、书房、餐桌等多种场景。\n\n材质：PC+ABS 复合外壳，底座防滑硅胶垫。证书：CE / RoHS 认证。',
    tags: ['氛围台灯', '调色台灯', '无线充电灯', 'USB-C台灯', '暖色调光']
  },
  simple: {
    title: '拾光氛围台灯，日落色，无线便携',
    desc: '简单好用的氛围灯，三档调色，无线设计，电充满用一整晚。颜值在线，自用送礼都合适。',
    tags: ['氛围灯', '台灯', '送礼', '无线']
  },
  story: {
    title: '你有没有那种时刻——夜深了，想要一点温暖',
    desc: '不是刺眼的白炽灯，不是冰冷的屏幕光。拾光台灯像是日落最后一抹橘红，把傍晚留在了你的桌上。\n\n那天朋友生日，我把它装进礼盒送出去。她说：收到的一瞬间，眼眶有点热。\n\n有些光，是陪伴，不只是照明。',
    tags: ['生活美学', '氛围感', '礼物故事', '拾光台灯', '温暖家居']
  }
};

let currentStyle = 'marketing';

document.querySelectorAll('.style-btn').forEach(b => {
  b.onclick = () => {
    document.querySelectorAll('.style-btn').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    currentStyle = b.dataset.style;
  };
});

const genCopyBtn = document.getElementById('genCopyBtn');
if (genCopyBtn) {
  genCopyBtn.onclick = () => {
    genCopyBtn.textContent = '✦ 生成中...';
    genCopyBtn.disabled = true;
    setTimeout(() => {
      const data = copyStyles[currentStyle];
      const titleEl = document.getElementById('copyTitle');
      const descEl = document.getElementById('copyDesc');
      const tagsEl = document.getElementById('copyTags');
      const placeholder = document.getElementById('copyPlaceholder');
      const output = document.getElementById('copyOutput');
      const actions = document.getElementById('copyActions');
      if (titleEl) titleEl.textContent = data.title;
      if (descEl) descEl.textContent = data.desc;
      if (tagsEl) tagsEl.innerHTML = data.tags.map(t => `<span>${t}</span>`).join('');
      if (placeholder) placeholder.classList.add('hidden');
      if (output) output.classList.remove('hidden');
      if (actions) actions.classList.remove('hidden');
      genCopyBtn.textContent = '✦ 重新生成';
      genCopyBtn.disabled = false;
      showToast('文案生成成功');
    }, 1200);
  };
}

const regenBtn = document.getElementById('regenBtn');
if (regenBtn) regenBtn.onclick = () => genCopyBtn && genCopyBtn.click();

const publishCopyBtn = document.getElementById('publishCopyBtn');
if (publishCopyBtn) publishCopyBtn.onclick = () => showToast('文案已发布到商品详情页 ✓');

/* ============================
   ADD PRODUCT BTN (Admin)
   ============================ */
const addProductBtn = document.getElementById('addProductBtn');
if (addProductBtn) addProductBtn.onclick = () => showToast('新增商品功能（原型演示）');

/* ============================
   HEART / FAV TOGGLE
   ============================ */
document.querySelectorAll('.heart').forEach(b => {
  b.onclick = e => {
    e.stopPropagation();
    b.textContent = b.textContent === '♡' ? '♥' : '♡';
    b.style.color = b.textContent === '♥' ? '#ff6948' : '';
    showToast(b.textContent === '♥' ? '已加入收藏' : '已取消收藏');
  };
});

/* ============================
   COLOR OPTIONS
   ============================ */
document.querySelectorAll('.color-options button').forEach(b => b.onclick = () => {
  b.closest('.color-options').querySelectorAll('button').forEach(x => x.classList.remove('active'));
  b.classList.add('active');
});

/* ============================
   PROFILE SAVE
   ============================ */
document.querySelectorAll('.save-btn').forEach(b => b.onclick = () => showToast('信息保存成功 ✓'));
document.querySelectorAll('.code-btn').forEach(b => b.onclick = () => showToast('验证码已发送'));

/* ============================
   ADDRESS ACTIONS
   ============================ */
document.getElementById('addAddressBtn') && (document.getElementById('addAddressBtn').onclick = () => showToast('新增地址功能（原型演示）'));

/* ============================
   INITIAL ROUTE
   ============================ */
const initial = location.hash.replace('#', '');
if (initial && document.getElementById(`page-${initial}`)) {
  if (initial === 'admin') setAdminMode(true);
  navigate(initial);
} else {
  navigate('home');
}
