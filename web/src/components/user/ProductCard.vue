<template>
  <div class="product-card" @click="goDetail">
    <div class="product-visual" :class="product.tone">
      <span class="badge">✦ {{ product.badge }}</span>
      <!-- 收藏按钮，stop 阻止冒泡 -->
      <button
        class="fav"
        aria-label="收藏"
        :class="{ active: isFav }"
        @click.stop="toggleFav"
      >
        {{ isFav ? '♥' : '♡' }}
      </button>
      <span class="art-symbol">{{ product.symbol }}</span>
    </div>
    <div class="product-meta">
      <small>{{ product.brand }}</small>
      <h3>{{ product.name }}</h3>
      <p>{{ product.desc }}</p>
      <div class="product-bottom">
        <strong>¥{{ product.price }}</strong>
        <del>¥{{ product.old }}</del>
        <span>★ {{ product.rating }}</span>
        <!-- 加购按钮，stop 阻止冒泡 -->
        <button @click.stop="addToCart">＋</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '../../stores/cart'
import { useAuthStore } from '../../stores/auth'
import { useFavoriteStore } from '../../stores/favorites'

const props = defineProps({ product: Object, index: Number })
const router = useRouter()
const cart = useCartStore()
const auth = useAuthStore()
const favorite = useFavoriteStore()

const productId = computed(() => props.product.productId || props.product.id)

const isFav = computed(() =>
  auth.isLoggedIn ? favorite.isFavorite(productId.value) : localFav.value
)

// 未登录时的本地兜底状态
const localFav = ref(false)

// 跳转商品详情页，使用真实商品 id
function goDetail() {
  router.push({ name: 'Detail', params: { id: props.product.id } })
}

// 切换收藏：登录用户同步后端，未登录仅本地
async function toggleFav() {
  if (!auth.isLoggedIn) {
    localFav.value = !localFav.value
    return
  }
  if (favorite.isFavorite(productId.value)) {
    await favorite.removeFavorite(productId.value)
  } else {
    await favorite.addFavorite(productId.value)
  }
}

// 加入购物车：优先使用传入的 skuId，否则使用商品首个 SKU
function addToCart() {
  const skuId = props.product.skuId || props.product.firstSkuId
  if (!skuId) {
    return
  }
  cart.addItem(skuId, 1)
}
</script>

<style scoped>
.product-card {
  border-radius: var(--radius-lg); overflow: hidden;
  border: 1px solid var(--line); cursor: pointer;
  transition: transform .15s, box-shadow .15s; background: #fff;
}
.product-card:hover { transform: translateY(-3px); box-shadow: var(--shadow-lg); }

.product-visual {
  height: 170px; display: flex; align-items: center; justify-content: center;
  position: relative; font-size: 56px; background: var(--bg);
}
.badge {
  position: absolute; top: 10px; left: 10px;
  background: #fff; font-size: 10px; font-weight: 700;
  color: var(--accent); padding: 3px 10px;
  border-radius: 20px; border: 1px solid var(--line);
}
.fav {
  position: absolute; top: 8px; right: 8px;
  background: #fff; border: 1px solid var(--line);
  width: 28px; height: 28px; border-radius: 50%;
  cursor: pointer; font-size: 14px; display: grid; place-items: center;
  transition: all .15s; color: var(--muted);
}
.fav:hover { border-color: var(--accent); color: var(--accent); }
.fav.active { color: var(--accent); border-color: var(--accent); }

.product-meta { padding: 14px; }
.product-meta small { font-size: 10px; color: var(--muted); letter-spacing: 1px; font-weight: 600; }
.product-meta h3 { font-size: 14px; font-weight: 700; margin: 4px 0; line-height: 1.3; color: var(--ink); }
.product-meta p { font-size: 11px; color: var(--muted); margin: 0 0 10px; }

.product-bottom { display: flex; align-items: center; gap: 6px; }
.product-bottom strong { font-size: 16px; font-weight: 800; color: var(--accent); }
.product-bottom del { font-size: 11px; color: var(--muted); }
.product-bottom span { font-size: 11px; color: var(--amber); margin-left: auto; }
.product-bottom button {
  background: var(--accent); color: #fff; border: 0;
  width: 28px; height: 28px; border-radius: var(--radius-sm);
  cursor: pointer; font-size: 16px; display: grid; place-items: center;
  margin-left: 4px; transition: background .15s;
}
.tone-purple { background: var(--purple-soft); }
.tone-orange { background: #fff5f0; }
.tone-blue { background: var(--blue-soft); }
.tone-mint { background: var(--green-soft); }
.tone-pink { background: #fef0f0; }
.tone-gray { background: var(--bg); }

.art-symbol { font-size: 60px; }
</style>
