"""
Collaborative filtering recommendation engine.

Approach: Item-based CF (ItemCF)
  - Build user-item rating matrix from UserBehavior data
  - Compute item similarity via cosine similarity
  - Recommend items most similar to what the user has interacted with
  - Cold start: fallback to popularity ranking
"""
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from app.models.product import Product
from app.models.behavior import UserBehavior


def _get_item_similarity_matrix():
    """Build item-item similarity matrix from user behavior data."""
    # load behaviors as rating matrix (users x products)
    behaviors = UserBehavior.query.all()
    if not behaviors:
        return pd.DataFrame(), None

    rows = []
    for b in behaviors:
        # convert action to implicit rating
        weight = {"view": 1.0, "cart": 2.0, "purchase": 4.0, "rate": 1.0}
        rows.append({
            "user_id": b.user_id,
            "product_id": b.product_id,
            "rating": weight.get(b.action, 1.0) + (b.rating if b.rating else 0),
        })

    df = pd.DataFrame(rows)
    # aggregate duplicate interactions (max rating per user-product)
    df = df.groupby(["user_id", "product_id"])["rating"].max().reset_index()

    # pivot to user-item matrix
    matrix = df.pivot_table(index="user_id", columns="product_id", values="rating", fill_value=0)

    if matrix.shape[1] < 2:
        return pd.DataFrame(), None

    # item-item cosine similarity
    item_ids = matrix.columns.tolist()
    sim = cosine_similarity(matrix.T)
    sim_df = pd.DataFrame(sim, index=item_ids, columns=item_ids)
    return sim_df, matrix


def get_recommendations(user_id: int, limit: int = 10) -> list[dict]:
    """
    Recommend products for a user via item-based CF.
    Falls back to hot products if no behavior data exists.
    """
    sim_df, matrix = _get_item_similarity_matrix()
    if sim_df.empty or matrix is None:
        return get_hot_products(limit)

    if user_id not in matrix.index:
        return get_hot_products(limit)

    # Products the user has interacted with
    user_row = matrix.loc[user_id]
    interacted = set(user_row[user_row > 0].index)

    # Score each candidate product by similarity to interacted ones
    scores = {}
    for candidate in sim_df.columns:
        if candidate in interacted:
            continue
        score = 0.0
        weight_sum = 0.0
        for item in interacted:
            sim = sim_df.loc[candidate, item]
            if sim > 0:
                score += sim * user_row[item]
                weight_sum += sim
        if weight_sum > 0:
            scores[candidate] = score / weight_sum

    # sort by score desc
    sorted_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:limit]

    if not sorted_items:
        return get_hot_products(limit)

    product_ids = [pid for pid, _ in sorted_items]
    products = Product.query.filter(Product.id.in_(product_ids), Product.is_active == True).all()
    product_map = {p.id: p for p in products}

    result = []
    for pid, score in sorted_items:
        if pid in product_map:
            d = product_map[pid].to_dict()
            d["score"] = round(float(score), 4)
            result.append(d)
    return result


def get_hot_products(limit: int = 10) -> list[dict]:
    """Hot products ranked by sales_count + view_count"""
    products = Product.query.filter_by(is_active=True)\
        .order_by(Product.sales_count.desc(), Product.view_count.desc())\
        .limit(limit).all()
    return [p.to_dict() for p in products]
