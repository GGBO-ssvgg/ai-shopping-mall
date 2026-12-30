"""
智选商城 · 商品服务
"""

from typing import Optional
from sqlalchemy import select, func, desc, asc, text
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.product import Product
from app.models.product_sku import ProductSku
from app.models.category import Category
from app.models.review import Review
from app.models.user import User
from app.schemas.product import (
    ProductBrief,
    ProductDetail,
    SkuBrief,
    CategoryNode,
    CategoryBrief,
    ReviewBrief,
    ProductFilterParams,
    ReviewSummaryData,
)
from app.schemas.common import ListData


class ProductService:
    """商品相关业务逻辑"""

    # ----------------------------------------------------------------
    # 商品列表
    # ----------------------------------------------------------------

    @staticmethod
    def list_products(db: Session, params: ProductFilterParams) -> ListData:
        """商品列表：搜索 / 分类 / 筛选 / 排序 / 分页"""

        # 基础查询
        query = db.query(Product).filter(Product.is_on_sale == 1)

        # ---- 搜索（MySQL FULLTEXT）----
        if params.keyword and params.keyword.strip():
            kw = params.keyword.strip()
        # 使用 MySQL FULLTEXT 搜索的 BOOLEAN MODE（支持 + - ~ 等操作符）
            safe_kw = kw.replace("'", "\\'")
            query = query.filter(
                text("MATCH(name, description) AGAINST(:kw IN BOOLEAN MODE)")
            ).params(kw=safe_kw)

        # ---- 分类筛选 ----
        if params.categoryId:
            query = query.filter(Product.category_id == params.categoryId)

        # ---- 品牌筛选 ----
        if params.brand:
            query = query.filter(Product.brand == params.brand)

        # ---- 价格区间（子查询 min SKU price）----
        if params.minPrice is not None or params.maxPrice is not None:
            min_price_sub = (
                db.query(func.min(ProductSku.current_price))
                .filter(ProductSku.product_id == Product.id, ProductSku.is_active == 1)
                .correlate(Product)
                .scalar_subquery()
            )
            if params.minPrice is not None:
                query = query.filter(min_price_sub >= params.minPrice)
            if params.maxPrice is not None:
                query = query.filter(min_price_sub <= params.maxPrice)

        # ---- 排序 ----
        sort_map = {
            "price_asc": (asc, "min_price"),
            "price_desc": (desc, "min_price"),
            "sales": (desc, Product.sales_count),
            "rating": (desc, Product.avg_rating),
            "newest": (desc, Product.created_at),
        }

        if params.sortBy and params.sortBy in sort_map:
            direction, field = sort_map[params.sortBy]
            if field == "min_price":
                # 按最低 SKU 价格排序
                min_price_col = (
                    db.query(func.min(ProductSku.current_price))
                    .filter(ProductSku.product_id == Product.id, ProductSku.is_active == 1)
                    .correlate(Product)
                    .scalar_subquery()
                )
                query = query.order_by(direction(min_price_col))
            else:
                query = query.order_by(direction(field))
        else:
            # 默认：综合排序（先上架、高销量）
            query = query.order_by(desc(Product.sales_count), desc(Product.id))

        # ---- 分页 ----
        total = query.count()
        products = (
            query
            .options(joinedload(Product.category))
            .offset((params.pageNum - 1) * params.pageSize)
            .limit(params.pageSize)
            .all()
        )

        # ---- 组装响应：填充 minPrice / maxPrice ----
        items = []
        for p in products:
            min_price, max_price = _get_product_price_range(db, p.id)
            brief = ProductBrief(
                id=p.id,
                name=p.name,
                brand=p.brand,
                mainImage=p.main_image,
                avgRating=float(p.avg_rating),
                reviewCount=p.review_count,
                salesCount=p.sales_count,
                tags=p.tags,
                minPrice=min_price,
                maxPrice=max_price,
                category=CategoryBrief.model_validate(p.category) if p.category else None,
            )
            items.append(brief)

        return ListData(
            items=items,
            total=total,
            page=params.pageNum,
            pageSize=params.pageSize,
        )

    # ----------------------------------------------------------------
    # 商品详情
    # ----------------------------------------------------------------

    @staticmethod
    def get_product_detail(db: Session, product_id: int) -> Optional[ProductDetail]:
        """商品详情：含 SKU、分类、AI 评价总结"""

        product = (
            db.query(Product)
            .options(joinedload(Product.category), selectinload(Product.skus))
            .filter(Product.id == product_id)
            .first()
        )

        if not product:
            return None

        # SKU 列表
        skus = []
        for sku in product.skus:
            skus.append(SkuBrief(
                id=sku.id,
                skuCode=sku.sku_code,
                spec=sku.spec or {},
                currentPrice=float(sku.current_price),
                originalPrice=float(sku.original_price),
                stockQuantity=sku.stock_quantity,
                image=sku.image,
                stockStatus=sku.stock_status,
                discountRate=sku.discount_rate,
            ))

        # AI 评价总结（暂不查询 Dify，Phase 5 再集成）
        review_summary = None
        # TODO Phase 5: 查 review_summaries 表 / Redis 缓存

        return ProductDetail(
            id=product.id,
            name=product.name,
            brand=product.brand,
            description=product.description,
            mainImage=product.main_image,
            detailImages=product.detail_images,
            tags=product.tags,
            avgRating=float(product.avg_rating),
            reviewCount=product.review_count,
            salesCount=product.sales_count,
            isOnSale=bool(product.is_on_sale),
            category=CategoryBrief.model_validate(product.category) if product.category else None,
            skus=skus,
            reviewSummary=review_summary,
            createdAt=product.created_at,
        )

    # ----------------------------------------------------------------
    # 商品评价
    # ----------------------------------------------------------------

    @staticmethod
    def get_product_reviews(
        db: Session, product_id: int, page: int = 1, page_size: int = 20
    ) -> ListData:
        """商品评价列表（分页）"""

        query = (
            db.query(Review)
            .options(joinedload(Review.user))
            .filter(Review.product_id == product_id)
            .order_by(desc(Review.created_at))
        )

        total = query.count()
        reviews = query.offset((page - 1) * page_size).limit(page_size).all()

        items = []
        for r in reviews:
            items.append(ReviewBrief(
                id=r.id,
                rating=r.rating,
                content=r.content,
                images=r.images,
                createdAt=r.created_at,
                user={
                    "id": r.user.id,
                    "nickname": r.user.nickname,
                    "avatar": r.user.avatar,
                } if r.user else None,
            ))

        return ListData(items=items, total=total, page=page, pageSize=page_size)

    # ----------------------------------------------------------------
    # 分类树
    # ----------------------------------------------------------------

    @staticmethod
    def get_category_tree(db: Session) -> list[CategoryNode]:
        """获取完整分类树（两级）"""

        all_cats = db.query(Category).order_by(Category.sort_order, Category.id).all()

        # 构建 map
        cat_map: dict[int, CategoryNode] = {}
        roots: list[CategoryNode] = []

        for c in all_cats:
            node = CategoryNode(
                id=c.id,
                name=c.name,
                icon=c.icon,
                parentId=c.parent_id,
                sortOrder=c.sort_order,
                children=[],
            )
            cat_map[c.id] = node

        for c in all_cats:
            node = cat_map[c.id]
            if c.parent_id and c.parent_id in cat_map:
                cat_map[c.parent_id].children.append(node)
            else:
                roots.append(node)

        return roots


# ============================================
# 工具函数
# ============================================

def _get_product_price_range(db: Session, product_id: int) -> tuple[Optional[float], Optional[float]]:
    """获取商品的最低和最高 SKU 售价"""
    result = (
        db.query(
            func.min(ProductSku.current_price),
            func.max(ProductSku.current_price),
        )
        .filter(
            ProductSku.product_id == product_id,
            ProductSku.is_active == 1,
        )
        .first()
    )
    if result and result[0] is not None:
        return float(result[0]), float(result[1])
    return None, None
