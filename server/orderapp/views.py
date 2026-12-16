import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db import transaction, IntegrityError
from .models import Order, OrderItem
from productapp.models import Product

from userapp.models import CustomerUser

# Create your views here.
@csrf_exempt
@require_http_methods(["POST"])
def create_order(request):
    """
    建立新訂單
    POST /orders/create/

    Request Body:
    {
        "user_id": 1,
        "name": "收件人姓名",
        "phone": "0912345678",
        "email": "收件人Email",
        "address": "收件地址",
        "items": [
            {"product_id": 1, "quantity": 2},
            {"product_id": 2, "quantity": 1}
        ]
    }
    """
    if request.method == "POST":
        try:
            # 1) 解析 JSON body
            data = json.loads(request.body.decode("utf-8"))
            user_id = data.get("user_id")
            name = data.get("name", "").strip()
            phone = data.get("phone", "").strip()
            email = data.get("email", "").strip()
            address = data.get("address", "").strip()
            items = data.get("items", [])

            # 2) 驗證必要欄位
            if not user_id:
                return JsonResponse({"error": "user_id is required"}, status=400)

            if not name:
                return JsonResponse({"error": "name is required"}, status=400)

            if not phone:
                return JsonResponse({"error": "phone is required"}, status=400)
            
            if not email:
                return JsonResponse({"error": "email is required"}, status=400)

            if not address:
                return JsonResponse({"error": "address is required"}, status=400)

            if not items or len(items) == 0:
                return JsonResponse({"error": "items cannot be empty"}, status=400)

            # 3) 驗證用戶是否存在
            try:
                user = CustomerUser.objects.get(id=user_id)
            except CustomerUser.DoesNotExist:
                return JsonResponse(
                    {"error": f"User with id {user_id} not found"}, status=404
                )

            # 4) 使用交易確保資料一致性
            try:
                with transaction.atomic():
                    # 計算總金額並驗證商品
                    total_amount = 0
                    order_items_data = []

                    for item in items:
                        product_id = item.get("product_id")
                        quantity = item.get("quantity")

                        # 驗證商品資料
                        if not product_id or not quantity:
                            return JsonResponse(
                                {
                                    "error": "Each item must have product_id and quantity"
                                },
                                status=400,
                            )

                        try:
                            quantity = int(quantity)
                            if quantity <= 0:
                                return JsonResponse(
                                    {"error": "Quantity must be greater than 0"},
                                    status=400,
                                )
                        except (ValueError, TypeError):
                            return JsonResponse(
                                {"error": "Invalid quantity format"}, status=400
                            )

                        # 查詢商品
                        try:
                            product = Product.objects.get(id=product_id)
                        except Product.DoesNotExist:
                            return JsonResponse(
                                {"error": f"Product with id {product_id} not found"},
                                status=404,
                            )

                        # 計算小計
                        item_amount = float(product.price) * quantity
                        total_amount += item_amount

                        order_items_data.append(
                            {
                                "product_id": product_id,
                                "product_name": product.product_name,
                                "price": float(product.price),
                                "quantity": quantity,
                                "amount": item_amount,
                            }
                        )

                    # 生成訂單編號（時間戳 + 用戶ID）
                    from datetime import datetime
                    import random
                    
                    now = datetime.now()
                    timestamp_part = now.strftime("%m%d%H%M")  # 8位數：月日時分
                    random_part = random.randint(100, 999)     # 3位數隨機數
                    order_id = int(f"{timestamp_part}{random_part}")  # 總共11位數
                    
                    # 確保訂單編號唯一性
                    while Order.objects.filter(order_id=order_id).exists():
                        random_part = random.randint(100, 999)
                        order_id = int(f"{timestamp_part}{random_part}")

                    # 建立訂單
                    order = Order.objects.create(
                        order_id=order_id,
                        user_id=user_id,
                        name=name,
                        phone=phone,
                        email=email,
                        address=address,
                        total_amount=total_amount,
                        order_type="1",  # 預設為「處理中」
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

                    # 準備回傳資料
                    order_data = {
                        "order_id": order.order_id,
                        "user_id": order.user_id,
                        "total_amount": str(order.total_amount),
                        "name": order.name,
                        "phone": order.phone,
                        "email": order.email,
                        "address": order.address,
                        "order_type": order.order_type,
                        "order_type_display": order.get_order_type_display(),
                        "created_at": order.created_at.isoformat(),
                        "updated_at": order.updated_at.isoformat(),
                        "items": order_items_data,
                    }

                    return JsonResponse(
                        {
                            "success": 200,
                            "message": "Order created successfully",
                            "data": order_data,
                        },
                        status=201,
                    )

            except IntegrityError as e:
                return JsonResponse(
                    {
                        "error": f"Failed to create order due to data integrity error: {str(e)}"
                    },
                    status=400,
                )

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        except Exception as e:
            return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)


@csrf_exempt
@require_http_methods(["GET"])
def get_user_orders(request, user_id):
    """
    查詢用戶的所有訂單
    GET /orders/user/<user_id>/
    """
    try:
        # 1) 驗證用戶是否存在
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse(
                {"error": f"User with id {user_id} not found"}, status=404
            )

        # 2) 查詢該用戶的所有訂單
        orders = Order.objects.filter(user_id=user_id).order_by("-created_at")

        # 3) 準備回傳資料
        orders_list = []
        for order in orders:
            # 查詢該訂單的所有項目
            order_items = OrderItem.objects.filter(order_id=order.order_id)

            items_list = []
            for item in order_items:
                items_list.append(
                    {
                        "order_item_id": item.order_item_id,
                        "product_id": item.product_id,
                        "product_name": item.product_name,
                        "price": str(item.price),
                        "quantity": item.quantity,
                        "amount": str(item.amount),
                    }
                )

            order_data = {
                "order_id": order.order_id,
                "user_id": order.user_id,
                "total_amount": str(order.total_amount),
                "name": order.name,
                "phone": order.phone,
                "email": order.email,
                "address": order.address,
                "order_type": order.order_type,
                "order_type_display": order.get_order_type_display(),
                "remarks": order.remarks,
                "created_at": order.created_at.isoformat(),
                "updated_at": order.updated_at.isoformat(),
                "items": items_list,
            }
            orders_list.append(order_data)

        return JsonResponse(
            {
                "success": 200,
                "message": "Orders retrieved successfully",
                "count": len(orders_list),
                "data": orders_list,
            },
            status=200,
        )

    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def get_order(request, order_id):
    """
    查詢單一訂單詳情
    GET /orders/<order_id>/
    """
    try:
        # 1) 查詢訂單
        try:
            order = Order.objects.get(order_id=order_id)
        except Order.DoesNotExist:
            return JsonResponse(
                {"error": f"Order with id {order_id} not found"}, status=404
            )

        # 2) 查詢訂單項目
        order_items = OrderItem.objects.filter(order_id=order.order_id)

        items_list = []
        for item in order_items:
            items_list.append(
                {
                    "order_item_id": item.order_item_id,
                    "product_id": item.product_id,
                    "product_name": item.product_name,
                    "price": str(item.price),
                    "quantity": item.quantity,
                    "amount": str(item.amount),
                }
            )

        # 3) 準備回傳資料
        order_data = {
            "order_id": order.order_id,
            "user_id": order.user_id,
            "total_amount": str(order.total_amount),
            "name": order.name,
            "phone": order.phone,
            "email": order.email,
            "address": order.address,
            "order_type": order.order_type,
            "order_type_display": order.get_order_type_display(),
            "remarks": order.remarks,
            "created_at": order.created_at.isoformat(),
            "updated_at": order.updated_at.isoformat(),
            "items": items_list,
        }

        return JsonResponse(
            {"success": 200, "message": "Order found", "data": order_data}, status=200
        )

    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)


@csrf_exempt
@require_http_methods(["PUT"])
def update_order_status(request, order_id):
    """
    更新訂單狀態
    PUT /orders/<order_id>/status/

    Request Body:
    {
        "order_type": "2",  // 1=處理中, 2=待收貨, 3=已完成, 4=已取消
        "remarks": "備註（選填）"
    }
    """
    try:
        # 1) 查詢訂單
        try:
            order = Order.objects.get(order_id=order_id)
        except Order.DoesNotExist:
            return JsonResponse(
                {"error": f"Order with id {order_id} not found"}, status=404
            )

        # 2) 解析 JSON body
        data = json.loads(request.body.decode("utf-8"))
        order_type = data.get("order_type", "").strip()
        remarks = data.get("remarks", "").strip()

        # 3) 驗證 order_type
        valid_types = ["1", "2", "3", "4"]
        if order_type not in valid_types:
            return JsonResponse(
                {
                    "error": f"Invalid order_type. Must be one of: {', '.join(valid_types)}"
                },
                status=400,
            )

        # 4) 更新訂單
        order.order_type = order_type
        if remarks:
            order.remarks = remarks
        order.save()

        # 5) 查詢訂單項目
        order_items = OrderItem.objects.filter(order_id=order.order_id)

        items_list = []
        for item in order_items:
            items_list.append(
                {
                    "order_item_id": item.order_item_id,
                    "product_id": item.product_id,
                    "product_name": item.product_name,
                    "price": str(item.price),
                    "quantity": item.quantity,
                    "amount": str(item.amount),
                }
            )

        # 6) 準備回傳資料
        order_data = {
            "order_id": order.order_id,
            "user_id": order.user_id,
            "total_amount": str(order.total_amount),
            "name": order.name,
            "phone": order.phone,
            "email": order.email,
            "address": order.address,
            "order_type": order.order_type,
            "order_type_display": order.get_order_type_display(),
            "remarks": order.remarks,
            "created_at": order.created_at.isoformat(),
            "updated_at": order.updated_at.isoformat(),
            "items": items_list,
        }

        return JsonResponse(
            {
                "success": 200,
                "message": "Order status updated successfully",
                "data": order_data,
            },
            status=200,
        )

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format"}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)
