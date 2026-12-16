import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from .models import Product
from django.db import IntegrityError
import random
from django.db import transaction
from userapp.models import CustomerUser, LotteryRecord, CoinTransaction
from django.core.exceptions import ValidationError
from decimal import Decimal, InvalidOperation
from django.db.models import F


def build_product_data(product, include_prizes=False):
    """建立產品回傳資料的輔助函式"""
    data = {
        "id": product.id,
        "product_name": product.product_name,
        "description": product.description,
        "ad_title": product.ad_title,
        "is_recommended": product.is_recommended,
        "price": str(product.price) if product.price else None,
        "price_ori": str(product.price_ori) if product.price_ori else None,
        "product_type": product.product_type,
        "jg_type": product.jg_type,
        "count": product.count,
        "count_ori": product.count_ori,
        "total_count": product.total_count,
        "image_1": product.image_1.url if product.image_1 else None,
        "image_2": product.image_2.url if product.image_2 else None,
        "image_3": product.image_3.url if product.image_3 else None,
        "image_4": product.image_4.url if product.image_4 else None,
        "image_5": product.image_5.url if product.image_5 else None,
        "image_6": product.image_6.url if product.image_6 else None,
        "image_7": product.image_7.url if product.image_7 else None,
        "image_8": product.image_8.url if product.image_8 else None,
        "image_9": product.image_9.url if product.image_9 else None,
        "image_10": product.image_10.url if product.image_10 else None,
        "image_11": product.image_11.url if product.image_11 else None,
        "image_12": product.image_12.url if product.image_12 else None,
        "created_at": product.created_at.isoformat() if product.created_at else None,
        "updated_at": product.updated_at.isoformat() if product.updated_at else None,
    }
    
    # 如果需要獎項資訊（用於一番賞商品）
    if include_prizes:
        data["prizes"] = {
            "prize_0": {"name": product.prize_0_name, "count": product.prize_0_count},
            "prize_1": {"name": product.prize_1_name, "count": product.prize_1_count},
            "prize_2": {"name": product.prize_2_name, "count": product.prize_2_count},
            "prize_3": {"name": product.prize_3_name, "count": product.prize_3_count},
            "prize_4": {"name": product.prize_4_name, "count": product.prize_4_count},
            "prize_5": {"name": product.prize_5_name, "count": product.prize_5_count},
            "prize_6": {"name": product.prize_6_name, "count": product.prize_6_count},
            "prize_7": {"name": product.prize_7_name, "count": product.prize_7_count},
            "prize_8": {"name": product.prize_8_name, "count": product.prize_8_count},
            "prize_9": {"name": product.prize_9_name, "count": product.prize_9_count},
            "prize_10": {"name": product.prize_10_name, "count": product.prize_10_count},
            "prize_other": {"name": product.prize_other_name, "count": product.prize_other_count},
        }
        
        # ✅ 新增：回傳完整的抽獎池資料
        data["lottery_pool"] = product.lottery_pool or {}
        
        # 計算抽獎池統計資訊
        if product.lottery_pool:
            total_items = len(product.lottery_pool)
            drawn_items = sum(1 for v in product.lottery_pool.values() if v)
            remaining_items = total_items - drawn_items
            data["lottery_stats"] = {
                "total": total_items,
                "drawn": drawn_items,
                "remaining": remaining_items
            }
        else:
            data["lottery_stats"] = {
                "total": 0,
                "drawn": 0,
                "remaining": 0
            }
    
    return data

@csrf_exempt
def get_product(request, product_id):
    """
    根據 product_id 查詢單一商品資訊
    GET /products/<product_id>/
    """
    if request.method == "GET":
        try:
            # 查詢商品
            product = Product.objects.get(id=product_id)
            
            # ✅ 檢查並初始化 lottery_pool（如果需要的話）
            if product.product_type in ['japan', 'gk'] and not product.lottery_pool:
                print(f"=== 初始化商品 {product_id} 的抽獎池 ===")
                product.lottery_pool = product._initialize_lottery_pool()
                product.save(update_fields=['lottery_pool'])
                print(f"抽獎池已初始化，共 {len(product.lottery_pool)} 個項目")

            # 準備回傳資料（包含獎項資訊）
            product_data = build_product_data(product, include_prizes=True)
            
            # 除錯：印出獎品資料
            print(f"=== Product {product_id} Debug ===")
            print(f"Product type: {product.product_type}")
            print(f"Include prizes: True")
            print(f"Prizes data: {product_data.get('prizes', 'None')}")
            print(f"Lottery pool: {product_data.get('lottery_pool', 'None')}")

            return JsonResponse({
                "success": 200,
                "message": "Product found",
                "data": product_data
            }, status=200)

        except Product.DoesNotExist:
            return JsonResponse({
                "error": f"Product with id {product_id} not found"
            }, status=404)
        except Exception as e:
            return JsonResponse({
                "error": f"Unexpected error: {str(e)}"
            }, status=500)

    return JsonResponse({"error": "Only GET method allowed"}, status=405)


@csrf_exempt
def get_products(request):
    """
    查詢所有商品列表
    GET /products/
    支援查詢參數: ?product_type=preorder
    """
    if request.method == "GET":
        try:
            # 查詢所有商品
            products = Product.objects.all()

            # 如果有 product_type 參數,進行篩選
            product_type = request.GET.get('product_type')
            if product_type:
                products = products.filter(product_type=product_type)

            # 準備商品列表（列表不包含獎項詳情以減少資料量）
            products_list = []
            for product in products:
                product_data = build_product_data(product, include_prizes=False)
                products_list.append(product_data)

            return JsonResponse({
                "success": 200,
                "message": "Products retrieved successfully",
                "count": len(products_list),
                "data": products_list
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "error": f"Unexpected error: {str(e)}"
            }, status=500)

    return JsonResponse({"error": "Only GET method allowed"}, status=405)


@csrf_exempt
def create_product(request):
    """
    建立新商品
    POST /products/create/
    """
    if request.method == "POST":
        try:
            # 1) 解析 JSON body
            data = json.loads(request.body.decode('utf-8'))
            product_name = data.get("product_name", "").strip()
            ad_title = data.get("ad_title")
            description = data.get("description")
            price_ori = data.get("price_ori")
            price = data.get("price")
            product_type = data.get("product_type", "normal").strip()
            count = data.get("count", 0)

            # 2) 驗證必要欄位
            if not product_name:
                return JsonResponse({"error": "product_name is required"}, status=400)

            if price is None:
                return JsonResponse({"error": "price is required"}, status=400)

            try:
                price = float(price)
                if price < 0:
                    return JsonResponse({"error": "price must be a non-negative number"}, status=400)
            except (ValueError, TypeError):
                return JsonResponse({"error": "Invalid price format"}, status=400)

            if price_ori is not None:
                try:
                    price_ori = float(price_ori)
                    if price_ori < 0:
                        return JsonResponse({"error": "price_ori must be a non-negative number"}, status=400)
                except (ValueError, TypeError):
                    return JsonResponse({"error": "Invalid price_ori format"}, status=400)

            valid_types = ['preorder', 'japan', 'gk', 'normal']
            if product_type not in valid_types:
                return JsonResponse({"error": f"Invalid product_type. Must be one of: {', '.join(valid_types)}"},
                                    status=400)

            # 3) 準備獎項資料（用於一番賞商品）
            prize_data = {}
            if product_type in ['japan', 'gk']:
                prizes = data.get("prizes", {})
                # 處理 prize_0 到 prize_10
                for i in range(11):
                    prize_key = f"prize_{i}"
                    if prize_key in prizes:
                        prize_data[f"prize_{i}_name"] = prizes[prize_key].get("name")
                        prize_data[f"prize_{i}_count"] = prizes[prize_key].get("count", 0)
                
                # 處理 prize_other
                if "prize_other" in prizes:
                    prize_data["prize_other_name"] = prizes["prize_other"].get("name")
                    prize_data["prize_other_count"] = prizes["prize_other"].get("count", 0)

            # 4) 建立商品
            try:
                product = Product(
                    product_name=product_name,
                    ad_title=ad_title,
                    description=description,
                    price_ori=price_ori,
                    price=price,
                    product_type=product_type,
                    count=count,
                    **prize_data
                )
                product.save()

                # 5) 準備回傳資料
                product_data = build_product_data(product, include_prizes=True)

                return JsonResponse({
                    "success": 200,
                    "message": "Product created successfully",
                    "data": product_data
                }, status=201)

            except ValidationError as e:
                return JsonResponse({"error": str(e.message)}, status=400)
            except IntegrityError as e:
                return JsonResponse({
                    "error": f"Failed to create product due to data integrity error: {str(e)}"
                }, status=400)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        except Exception as e:
            return JsonResponse({
                "error": f"Unexpected error: {str(e)}"
            }, status=500)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)


@csrf_exempt
def update_product(request, product_id):
    """
    更新商品資訊
    PUT /products/<product_id>/update/
    """
    if request.method == "PUT":
        try:
            # 1) 檢查商品是否存在
            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                return JsonResponse({
                    "error": f"Product with id {product_id} not found"
                }, status=404)

            # 2) 解析 JSON body
            data = json.loads(request.body.decode('utf-8'))
            product_name = data.get("product_name", "").strip()
            ad_title = data.get("ad_title")
            description = data.get("description")
            price_ori = data.get("price_ori")
            price = data.get("price")
            product_type = data.get("product_type", "").strip()
            count = data.get("count")

            # 3) 驗證並更新欄位
            if product_name:
                product.product_name = product_name

            if ad_title is not None:
                product.ad_title = ad_title

            if description is not None:
                product.description = description

            if price_ori is not None:
                try:
                    price_ori = float(price_ori)
                    if price_ori < 0:
                        return JsonResponse({"error": "price_ori must be a non-negative number"}, status=400)
                    product.price_ori = price_ori
                except (ValueError, TypeError):
                    return JsonResponse({"error": "Invalid price_ori format"}, status=400)

            if price is not None:
                try:
                    price = float(price)
                    if price < 0:
                        return JsonResponse({"error": "price must be a non-negative number"}, status=400)
                    product.price = price
                except (ValueError, TypeError):
                    return JsonResponse({"error": "Invalid price format"}, status=400)

            if product_type:
                valid_types = ['preorder', 'japan', 'gk', 'normal']
                if product_type not in valid_types:
                    return JsonResponse({"error": f"Invalid product_type. Must be one of: {', '.join(valid_types)}"},
                                        status=400)
                product.product_type = product_type

            if count is not None:
                try:
                    count = int(count)
                    if count < 0:
                        return JsonResponse({"error": "Count must be a non-negative number"}, status=400)
                    product.count = count
                except (ValueError, TypeError):
                    return JsonResponse({"error": "Invalid count format"}, status=400)

            # 4) 更新獎項資料（用於一番賞商品）
            prizes = data.get("prizes")
            if prizes is not None:
                # 處理 prize_0 到 prize_10
                for i in range(11):
                    prize_key = f"prize_{i}"
                    if prize_key in prizes:
                        setattr(product, f"prize_{i}_name", prizes[prize_key].get("name"))
                        setattr(product, f"prize_{i}_count", prizes[prize_key].get("count", 0))
                
                # 處理 prize_other
                if "prize_other" in prizes:
                    product.prize_other_name = prizes["prize_other"].get("name")
                    product.prize_other_count = prizes["prize_other"].get("count", 0)

            # 5) 保存更新
            try:
                product.save()

                # 6) 準備回傳資料
                product_data = build_product_data(product, include_prizes=True)

                return JsonResponse({
                    "success": 200,
                    "message": "Product updated successfully",
                    "data": product_data
                }, status=200)

            except ValidationError as e:
                return JsonResponse({"error": str(e.message)}, status=400)
            except IntegrityError as e:
                return JsonResponse({
                    "error": f"Failed to update product due to data integrity error: {str(e)}"
                }, status=400)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        except Exception as e:
            return JsonResponse({
                "error": f"Unexpected error: {str(e)}"
            }, status=500)

    return JsonResponse({"error": "Only PUT method allowed"}, status=405)


@csrf_exempt
def delete_product(request, product_id):
    """
    刪除商品
    DELETE /products/<product_id>/delete/
    """
    if request.method == "DELETE":
        try:
            # 1) 檢查商品是否存在
            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                return JsonResponse({
                    "error": f"Product with id {product_id} not found"
                }, status=404)

            # 2) 保存商品資訊（用於回傳）
            product_data = {
                "id": product.id,
                "product_name": product.product_name,
                "ad_title": product.ad_title,
                "description": product.description,
                "price_ori": str(product.price_ori) if product.price_ori else None,
                "price": str(product.price),
                "product_type": product.product_type,
                "count": product.count,
            }

            # 3) 刪除商品
            try:
                product.delete()

                return JsonResponse({
                    "success": 200,
                    "message": "Product deleted successfully",
                    "data": product_data
                }, status=200)

            except Exception as e:
                return JsonResponse({
                    "error": f"Failed to delete product: {str(e)}"
                }, status=500)

        except Exception as e:
            return JsonResponse({
                "error": f"Unexpected error: {str(e)}"
            }, status=500)

    return JsonResponse({"error": "Only DELETE method allowed"}, status=405)


@csrf_exempt
def reset_lottery_pool(request, product_id):
    """
    重置商品的抽獎池
    POST /products/<product_id>/reset-lottery/
    """
    if request.method == "POST":
        try:
            # 1) 檢查商品是否存在
            try:
                product = Product.objects.get(id=product_id)
            except Product.DoesNotExist:
                return JsonResponse({
                    "error": f"Product with id {product_id} not found"
                }, status=404)

            # 2) 檢查商品類型
            if product.product_type not in ['japan', 'gk']:
                return JsonResponse({
                    "error": "Only japan and gk products can reset lottery pool"
                }, status=400)

            # 3) 重置抽獎池
            product.reset_lottery_pool()

            # 4) 準備回傳資料
            product_data = build_product_data(product, include_prizes=True)

            return JsonResponse({
                "success": 200,
                "message": "Lottery pool reset successfully",
                "data": product_data
            }, status=200)

        except Exception as e:
            return JsonResponse({
                "error": f"Unexpected error: {str(e)}"
            }, status=500)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)

@csrf_exempt
def draw_lottery(request):
    """
    抽獎
    POST /products/draw_lottery/
    Request Body:
    {
        "user_id": 1,
        "product_id": 1,
        "draw_count": 3
    }
    回傳 data 內會包含 "record_ids": [新增的 LotteryRecord id 列表]
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8"))
        user_id = data.get("user_id")
        product_id = data.get("product_id")
        draw_count = data.get("draw_count", 1)

        if not user_id:
            return JsonResponse({"error": "user_id is required"}, status=400)
        if not product_id:
            return JsonResponse({"error": "product_id is required"}, status=400)

        try:
            draw_count = int(draw_count)
            if draw_count <= 0:
                return JsonResponse({"error": "draw_count must be >= 1"}, status=400)
        except (ValueError, TypeError):
            return JsonResponse({"error": "Invalid draw_count"}, status=400)

        # 驗證 user / product（先基本取得）
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({"error": f"User with id {user_id} not found"}, status=404)

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({"error": f"Product with id {product_id} not found"}, status=404)

        if product.product_type not in ["japan", "gk"]:
            return JsonResponse({"error": "Only japan and gk products can perform lottery"}, status=400)

        pool = product.lottery_pool or {}
        if not isinstance(pool, dict) or len(pool) == 0:
            return JsonResponse({"error": "Lottery pool is empty"}, status=400)

        # 計算所需點數（price * draw_count）
        try:
            price = Decimal(str(product.price))
        except (InvalidOperation, TypeError):
            return JsonResponse({"error": "Invalid product price"}, status=500)

        drawn_items = []
        created_record_ids = []

        # 使用交易與資料列鎖確保原子性：在同一交易中再次讀取並鎖定 user/product，檢查點數、扣點、抽獎
        with transaction.atomic():
            # 鎖定使用者與商品，避免競爭條件
            user = CustomerUser.objects.select_for_update().get(id=user_id)
            product = Product.objects.select_for_update().get(id=product_id)

            # 再次檢查抽獎池
            pool = product.lottery_pool or {}
            available_keys = [k for k, v in pool.items() if not v]
            if not available_keys:
                return JsonResponse({"error": "No remaining items to draw"}, status=400)

            # 調整 draw_count（若超過可抽取數量）並重新計算所需點數上限
            if draw_count > len(available_keys):
                draw_count = len(available_keys)
            estimated_required_points = price * Decimal(draw_count)

            # 檢查商品剩餘數量是否足夠（需大於等於 draw_count）
            if product.count < draw_count:
                return JsonResponse({"error": "Insufficient product count"}, status=400)

            # 先檢查使用者點數上限是否足夠
            if Decimal(user.point) < estimated_required_points:
                return JsonResponse({"error": "Insufficient points"}, status=400)

            # 抽獎：隨機抽取未被標記的 key，若抽到已被標記則重抽（直到找到或用盡 available_keys）
            draws_needed = draw_count
            attempts = 0
            max_attempts = max(100, draw_count * 10)
            while draws_needed > 0 and available_keys and attempts < max_attempts:
                attempts += 1
                idx = random.randrange(len(available_keys))
                key = available_keys[idx]

                # 確認當前 pool 狀態（避免極少情況下資料不一致）
                if pool.get(key):
                    # 若已被抽走，將其從 available_keys 移除並繼續
                    available_keys.pop(idx)
                    continue

                # 成功抽中，從 available_keys 移除並標記
                available_keys.pop(idx)
                pool[key] = True
                prize_name = key.rsplit("_", 1)[0]
                drawn_items.append({"key": key, "prize_name": prize_name})

                # 建立抽獎紀錄（立即寫入 DB）
                rec = LotteryRecord.objects.create(
                    product=product,
                    user=user,
                    prize_key=key,
                    prize_name=prize_name,
                )
                created_record_ids.append(rec.id)

                draws_needed -= 1

            # 實際抽中的數量（可能少於原始 draw_count）
            actual_drawn = len(drawn_items)

            # 扣除使用者點數（以實際抽中數量計）
            if actual_drawn > 0:
                points_to_charge = price * Decimal(actual_drawn)
                if user.point >= int(points_to_charge):
                    user.point -= int(points_to_charge)
                    user.save(update_fields=["point"])
                    
                    # ✅ 記錄抽獎消費交易
                    CoinTransaction.objects.create(
                        user=user,
                        transaction_type='lottery',
                        amount=-int(points_to_charge),  # 負數表示消費
                        balance_after=user.point,
                        description=f'抽獎消費 - {product.product_name} x{actual_drawn}',
                        reference_id=','.join([str(rid) for rid in created_record_ids])
                    )
                    
                    # ✅ 使用 update 直接更新資料庫，繞過 model 的 save 驗證
                    Product.objects.filter(pk=product.pk).update(
                        lottery_pool=pool,
                        count=product.count - actual_drawn
                    )
                else:
                    # 理論上前面已檢查過，此為保險
                    return JsonResponse({"error": "Insufficient points (post-draw)"}, status=400)

        # 重新計算統計資訊（使用更新後的 pool）
        total = len(pool)
        drawn_count = sum(1 for v in pool.values() if v)
        remaining = total - drawn_count

        return JsonResponse({
            "success": 200,
            "message": "Draw successful",
            "data": {
                "drawn": drawn_items,
                "record_ids": created_record_ids,
                "lottery_stats": {
                    "total": total,
                    "drawn": drawn_count,
                    "remaining": remaining
                }
            }
        }, status=200)

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format"}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

@csrf_exempt
def get_user_lottery_records(request, user_id):
    """
    取得使用者的獲獎紀錄
    GET /users/<user_id>/lottery-records/?status=<status>
    """
    if request.method != "GET":
        return JsonResponse({"error": "Only GET method allowed"}, status=405)

    try:
        # 驗證使用者是否存在
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({"error": f"User with id {user_id} not found"}, status=404)

        # 取得獲獎紀錄
        records = LotteryRecord.objects.filter(user=user).select_related('product')

        # 如果有 status 參數，進行篩選
        status = request.GET.get('status')
        if status:
            records = records.filter(status=status)

        # 獎項名稱對應圖片欄位的映射
        def get_prize_image(product, prize_name):
            """根據獎項名稱取得對應的商品圖片"""
            # 取得獎項名稱對應的等級
            prize_mapping = {
                product.prize_0_name: 'image_1',   # 特賞 -> image_1
                product.prize_1_name: 'image_2',   # 一等獎 -> image_2
                product.prize_2_name: 'image_3',   # 二等獎 -> image_3
                product.prize_3_name: 'image_4',   # 三等獎 -> image_4
                product.prize_4_name: 'image_5',   # 四等獎 -> image_5
                product.prize_5_name: 'image_6',   # 五等獎 -> image_6
                product.prize_6_name: 'image_7',   # 六等獎 -> image_7
                product.prize_7_name: 'image_8',   # 七等獎 -> image_8
                product.prize_8_name: 'image_9',   # 八等獎 -> image_9
                product.prize_9_name: 'image_10',  # 九等獎 -> image_10
                product.prize_10_name: 'image_11', # 十等獎 -> image_11
                product.prize_other_name: 'image_12', # 其他獎 -> image_12
            }
            
            # 找到對應的圖片欄位
            image_field = prize_mapping.get(prize_name)
            if image_field:
                image = getattr(product, image_field, None)
                if image:
                    return image.url
            
            # 如果找不到對應，回傳第一張圖片
            if product.image_1:
                return product.image_1.url
            return None

        # 準備回傳資料
        records_list = []
        for record in records:
            # Debug: 印出獎項名稱和商品資訊
            print(f"=== Debug: record.prize_name = {record.prize_name}")
            print(f"=== Debug: product.prize_0_name = {record.product.prize_0_name}")
            print(f"=== Debug: product.image_1 = {record.product.image_1}")
            
            prize_image = get_prize_image(record.product, record.prize_name)
            print(f"=== Debug: prize_image = {prize_image}")
            
            records_list.append({
                "id": record.id,
                "product_id": record.product.id,
                "product_name": record.product.product_name,
                "product_image": get_prize_image(record.product, record.prize_name),
                "prize_key": record.prize_key,
                "prize_name": record.prize_name,
                "status": record.status,
                "status_display": record.get_status_display(),
                "created_at": record.created_at.isoformat() if record.created_at else None,
                "updated_at": record.updated_at.isoformat() if record.updated_at else None,
            })

        return JsonResponse({
            "success": 200,
            "message": "Lottery records retrieved successfully",
            "count": len(records_list),
            "data": records_list
        }, status=200)

    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

@csrf_exempt
def redeem_lottery(request):
    """
    兌換抽獎獎品
    POST /users/redeem-lottery/
    
    Request Body:
    {
        "user_id": 1,
        "record_ids": [1, 2, 3],
        "name": "收件人姓名",
        "phone": "收件人電話",
        "email": "收件人電子郵件",
        "address": "收件人地址"
    }
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)
    
    try:
        data = json.loads(request.body.decode("utf-8"))
        user_id = data.get("user_id")
        record_ids = data.get("record_ids", [])
        name = data.get("name", "").strip()
        phone = data.get("phone", "").strip()
        email = data.get("email", "").strip()
        address = data.get("address", "").strip()
        
        # 驗證必填欄位
        if not user_id:
            return JsonResponse({"error": "user_id is required"}, status=400)
        if not record_ids or len(record_ids) == 0:
            return JsonResponse({"error": "record_ids is required"}, status=400)
        if not name:
            return JsonResponse({"error": "name is required"}, status=400)
        if not phone:
            return JsonResponse({"error": "phone is required"}, status=400)
        if not email:
            return JsonResponse({"error": "email is required"}, status=400)
        if not address:
            return JsonResponse({"error": "address is required"}, status=400)
        
        # 驗證使用者
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({"error": f"User with id {user_id} not found"}, status=404)
        
        # 驗證並取得待兌換的紀錄
        records = LotteryRecord.objects.filter(
            id__in=record_ids,
            user=user,
            status=LotteryRecord.STATUS_PENDING
        ).select_related('product')
        
        if records.count() == 0:
            return JsonResponse({"error": "No pending records found"}, status=400)
        
        if records.count() != len(record_ids):
            return JsonResponse({"error": "Some records are not valid or already redeemed"}, status=400)
        
        # 導入 Order 相關模型和 SiteSettings
        from orderapp.models import Order, OrderItem
        from baseapp.models import SiteSettings
        from datetime import datetime
        
        # 取得運費設定
        site_settings = SiteSettings.load()
        shipping_fee = site_settings.g_shipping_fee if site_settings.g_shipping_fee else Decimal('0')
        
        with transaction.atomic():
            # ✅ 先將 records 轉換成 list，避免 update 後查詢結果改變
            records_list = list(records)
            records_count = len(records_list)
            
            # 1. 更新所有紀錄狀態為「已兌換發貨中」
            records.update(status=LotteryRecord.STATUS_PROCESSING)
            
            # 2. 建立兌換訂單
            # 生成訂單編號（時間戳）
            now = datetime.now()
            timestamp_part = now.strftime("%m%d%H%M")  # 8位數：月日時分
            random_part = random.randint(100, 999)     # 3位數隨機數
            order_id = int(f"{timestamp_part}{random_part}")  # 總共11位數，安全範圍內
            
            # 確保訂單編號唯一性
            while Order.objects.filter(order_id=order_id).exists():
                random_part = random.randint(100, 999)
                order_id = int(f"{timestamp_part}{random_part}")
            
            # 準備訂單項目資料和備註內容
            order_items_data = []
            remarks_lines = [f"抽獎獎品兌換，共 {records_count} 件獎品", ""]
            remarks_lines.append("兌換獎項清單：")
            
            # ✅ 使用 records_list 而非 records
            for index, record in enumerate(records_list, start=1):
                order_items_data.append({
                    "product_id": record.product.id,
                    "product_name": f"{record.product.product_name} - {record.prize_name}",
                    "price": 0,  # 兌換獎品不需付費
                    "quantity": 1,
                    "amount": 0,
                    "lottery_record_id": record.id,
                    "prize_key": record.prize_key,
                })
                # 新增到備註
                remarks_lines.append(f"{index}. {record.product.product_name} - {record.prize_name} (編號: {record.prize_key})")
            
            # 組合備註內容
            remarks = "\n".join(remarks_lines)
            
            # 建立訂單（總金額為運費，因為是兌換獎品）
            order = Order.objects.create(
                order_id=order_id,
                user_id=user_id,
                name=name,
                phone=phone,
                email=email,
                address=address,
                total_amount=shipping_fee,  # 總金額 = 運費
                #shipping_fee=shipping_fee,  # ✅ 從 SiteSettings 取得運費
                shipping_fee=0,  # 兌換獎品不需付運費
                order_type="2",  # 設為「待收貨」狀態
                remarks=remarks  # ✅ 包含完整獎項清單
            )
            
            # 建立訂單項目
            for index, item_data in enumerate(order_items_data, start=1):
                OrderItem.objects.create(
                    order_item_id=index,
                    order_id=order_id,
                    product_id=item_data["product_id"],
                    product_name=item_data["product_name"],
                    price=item_data["price"],
                    quantity=item_data["quantity"],
                    amount=item_data["amount"],
                )
        
        return JsonResponse({
            "success": 200,
            "message": "Lottery prizes redeemed successfully",
            "data": {
                "redeemed_count": len(order_items_data),
                "order_id": order_id,
                "shipping_fee": str(shipping_fee),
                "name": name,
                "phone": phone,
                "email": email,
                "address": address,
                "items": order_items_data
            }
        }, status=200)
        
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format"}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

