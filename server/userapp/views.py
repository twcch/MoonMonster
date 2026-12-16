import json
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import IntegrityError
from .models import CustomerUser, LotteryRecord
from django.contrib.auth import logout as auth_logout

# Create your views here.

import json
from django.contrib.auth import authenticate, login
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


from django.utils import timezone
from .models import CustomerUser, LotteryRecord, RedemptionCode, RedemptionHistory, CoinTransaction
from django.db import transaction


@csrf_exempt
def redeem_code(request):
    """
    使用兌換序號
    POST /users/redeem-code/
    
    Request Body:
    {
        "user_id": 1,
        "code": "ABCD1234EFGH5678IJKL"
    }
    
    Response:
    {
        "success": 200,
        "message": "Code redeemed successfully",
        "data": {
            "points_received": 100,
            "new_point_balance": 150,
            "redeemed_at": "2024-01-15T10:30:00"
        }
    }
    """
    if request.method != "POST":
        return JsonResponse({"error": "Only POST method allowed"}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
        user_id = data.get("user_id")
        code = data.get("code", "").strip().upper()

        # 驗證必要欄位
        if not user_id:
            return JsonResponse({"error": "user_id is required"}, status=400)
        if not code:
            return JsonResponse({"error": "code is required"}, status=400)

        # 檢查序號格式（20碼英數字）
        if len(code) != 20:
            return JsonResponse({"error": "Invalid code format"}, status=400)
        if not code.isalnum():
            return JsonResponse({"error": "Code must contain only letters and numbers"}, status=400)

        # 使用交易確保資料一致性
        with transaction.atomic():
            # 檢查使用者是否存在（使用鎖定避免並發問題）
            try:
                user = CustomerUser.objects.select_for_update().get(id=user_id)
            except CustomerUser.DoesNotExist:
                return JsonResponse({"error": f"User with id {user_id} not found"}, status=404)

            # 檢查序號是否存在（使用鎖定避免並發問題）
            try:
                redemption_code = RedemptionCode.objects.select_for_update().get(code=code)
            except RedemptionCode.DoesNotExist:
                return JsonResponse({"error": "Invalid redemption code"}, status=404)

            # 檢查是否已使用過此序號
            if RedemptionHistory.objects.filter(user=user, code=redemption_code).exists():
                return JsonResponse({"error": "You have already used this code"}, status=400)

            # 檢查序號是否啟用
            if not redemption_code.is_active:
                return JsonResponse({"error": "This code is inactive"}, status=400)

            # 檢查使用次數
            if redemption_code.current_usage >= redemption_code.max_usage:
                return JsonResponse({"error": "This code has reached maximum usage limit"}, status=400)

            # 檢查有效期限
            now = timezone.now()
            if now < redemption_code.valid_from:
                return JsonResponse({
                    "error": f"This code is not yet valid. Valid from {redemption_code.valid_from.strftime('%Y-%m-%d %H:%M')}"
                }, status=400)
            if now > redemption_code.valid_until:
                return JsonResponse({
                    "error": f"This code has expired on {redemption_code.valid_until.strftime('%Y-%m-%d %H:%M')}"
                }, status=400)

            # 所有檢核通過，開始兌換流程
            # 1. 增加使用者代幣
            user.point += redemption_code.point_amount
            user.save(update_fields=['point'])

            # 2. 更新序號使用次數
            redemption_code.current_usage += 1
            redemption_code.save(update_fields=['current_usage'])

            # 3. 建立兌換紀錄
            history = RedemptionHistory.objects.create(
                user=user,
                code=redemption_code,
                point_amount=redemption_code.point_amount
            )
            
            # 4. ✅ 記錄序號兌換交易
            CoinTransaction.objects.create(
                user=user,
                transaction_type='redeem',
                amount=redemption_code.point_amount,
                balance_after=user.point,
                description=f'序號兌換 - {redemption_code.code}',
                reference_id=redemption_code.code
            )

            return JsonResponse({
                "success": 200,
                "message": "Code redeemed successfully",
                "data": {
                    "points_received": redemption_code.point_amount,
                    "new_point_balance": user.point,
                    "redeemed_at": history.redeemed_at.isoformat(),
                    "code_remaining_usage": redemption_code.max_usage - redemption_code.current_usage
                }
            }, status=200)

    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON format"}, status=400)
    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

@csrf_exempt
def user_login(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode('utf-8'))
            username = data.get("username")
            password = data.get("password")

            if not username or not password:
                return JsonResponse({"error": "Missing username or password"}, status=400)

            user = authenticate(request, username=username, password=password)

            if user is not None:
                login(request, user)

                # ✅ 返回完整用戶資料
                user_data = {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "phone_number": user.phone_number,
                    "address": user.address,
                    "point": user.point,  # ✅ 代幣
                    "date_joined": user.date_joined.isoformat() if user.date_joined else None,
                    "last_login": user.last_login.isoformat() if user.last_login else None,
                }

                return JsonResponse({
                    "success": 200,
                    "message": "Login successful",
                    "data": user_data
                }, status=200)

            else:
                return JsonResponse({"error": "Invalid username or password"}, status=401)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)


@csrf_exempt
def user_logout(request):
    """
    用戶登出
    POST /users/logout/
    """
    if request.method == "POST":
        auth_logout(request)
        return JsonResponse({
            "success": 200,
            "message": "Logout successful"
        }, status=200)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)


@csrf_exempt
def user_register(request):
    if request.method == "POST":
        try:
            # 1) 解析 JSON body
            data = json.loads(request.body.decode('utf-8'))
            username = data.get("username", "").strip()
            email = data.get("email", "").strip()
            password = data.get("password", "").strip()
            phone_number = data.get("phone_number", "").strip()
            first_name = data.get("first_name", "").strip()
            last_name = data.get("last_name", "").strip()
            address = data.get("address", "").strip()

            # 2) 驗證必要欄位
            if not username:
                return JsonResponse({"error": "Username is required"}, status=400)
            if not email:
                return JsonResponse({"error": "Email is required"}, status=400)
            if not password:
                return JsonResponse({"error": "Password is required"}, status=400)
            if not phone_number:
                return JsonResponse({"error": "Phone number is required"}, status=400)

            # 3) 檢查重複性
            # 檢查 username 是否已存在
            if CustomerUser.objects.filter(username=username).exists():
                return JsonResponse({"error": "Username already exists"}, status=409)

            # 檢查 email 是否已存在
            if CustomerUser.objects.filter(email=email).exists():
                return JsonResponse({"error": "Email already exists"}, status=409)

            # 檢查 phone_number 是否已存在
            if CustomerUser.objects.filter(phone_number=phone_number).exists():
                return JsonResponse({"error": "Phone number already exists"}, status=409)

            # 4) 創建新用戶
            try:
                user = CustomerUser.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    phone_number=phone_number,
                    first_name=first_name,
                    last_name=last_name,
                    address=address if address else None
                )

                # 5) 透過 ID 查詢完整用戶資訊
                created_user = CustomerUser.objects.get(id=user.id)

                # 6) 準備回傳資料
                user_data = {
                    "id": created_user.id,
                    "username": created_user.username,
                    "email": created_user.email,
                    "first_name": created_user.first_name,
                    "last_name": created_user.last_name,
                    "phone_number": created_user.phone_number,
                    "address": created_user.address,
                    "point": created_user.point,
                    "date_joined": created_user.date_joined.isoformat() if created_user.date_joined else None,
                    "is_active": created_user.is_active,
                }

                return JsonResponse({
                    "success": 200,
                    "message": "Registration successful",
                    "data": user_data
                }, status=201)

            except IntegrityError as e:
                return JsonResponse({"error": "Registration failed due to data integrity error"}, status=400)
            except Exception as e:
                return JsonResponse({"error": f"Registration failed: {str(e)}"}, status=500)

        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON format"}, status=400)
        except Exception as e:
            return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

    return JsonResponse({"error": "Only POST method allowed"}, status=405)


@csrf_exempt
def get_user(request, user_id):
    if request.method == "GET":
        try:
            # 查詢用戶
            user = CustomerUser.objects.get(id=user_id)

            # 準備回傳資料
            user_data = {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "phone_number": user.phone_number,
                "address": user.address,
                "point": user.point,
                "date_joined": user.date_joined.isoformat() if user.date_joined else None,
                "last_login": user.last_login.isoformat() if user.last_login else None,
                "is_active": user.is_active,
                "is_staff": user.is_staff,
                "is_superuser": user.is_superuser,
            }

            return JsonResponse({
                "success": 200,
                "message": "User found",
                "data": user_data
            }, status=200)

        except CustomerUser.DoesNotExist:
            return JsonResponse({
                "error": f"User with id {user_id} not found"
            }, status=404)
        except Exception as e:
            return JsonResponse({
                "error": f"Unexpected error: {str(e)}"
            }, status=500)

    return JsonResponse({"error": "Only GET method allowed"}, status=405)

@csrf_exempt
def update_user(request, user_id):
    """
    更新用戶資料
    PUT /users/<user_id>/update/
    
    Request Body:
    {
        "email": "newemail@example.com",        // 選填
        "phone_number": "0912345678",           // 選填
        "address": "新地址",                     // 選填
        "old_password": "oldpass123",           // 變更密碼時必填
        "new_password": "newpass123"            // 選填（要變更密碼時提供）
    }
    
    Response:
    {
        "success": 200,
        "message": "User updated successfully",
        "data": {
            "id": 1,
            "username": "user123",
            "email": "newemail@example.com",
            "phone_number": "0912345678",
            "address": "新地址",
            "password_changed": true,
            ...
        }
    }
    """
    if request.method != "PUT":
        return JsonResponse({"error": "Only PUT method allowed"}, status=405)
    
    try:
        # 1) 檢查用戶是否存在
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({
                "error": f"User with id {user_id} not found"
            }, status=404)
        
        # 2) 解析 JSON body
        data = json.loads(request.body.decode('utf-8'))
        email = data.get("email", "").strip()
        phone_number = data.get("phone_number", "").strip()
        address = data.get("address", "").strip()
        old_password = data.get("old_password", "").strip()
        new_password = data.get("new_password", "").strip()
        
        password_changed = False
        
        # 3) 處理密碼變更
        if new_password:
            # 驗證舊密碼
            if not old_password:
                return JsonResponse({
                    "error": "Old password is required to change password"
                }, status=400)
            
            # 驗證舊密碼是否正確
            if not user.check_password(old_password):
                return JsonResponse({
                    "error": "Old password is incorrect"
                }, status=401)
            
            # 驗證新密碼長度
            if len(new_password) < 6:
                return JsonResponse({
                    "error": "New password must be at least 6 characters long"
                }, status=400)
            
            # 驗證新舊密碼不能相同
            if old_password == new_password:
                return JsonResponse({
                    "error": "New password must be different from old password"
                }, status=400)
            
            # 設定新密碼
            user.set_password(new_password)
            password_changed = True
        
        # 4) 驗證並更新 email
        if email:
            # 檢查 email 格式
            if "@" not in email or "." not in email:
                return JsonResponse({"error": "Invalid email format"}, status=400)
            
            # 檢查 email 是否已被其他用戶使用
            if CustomerUser.objects.filter(email=email).exclude(id=user_id).exists():
                return JsonResponse({"error": "Email already exists"}, status=409)
            
            user.email = email
        
        # 5) 驗證並更新 phone_number
        if phone_number:
            # 檢查 phone_number 是否已被其他用戶使用
            if CustomerUser.objects.filter(phone_number=phone_number).exclude(id=user_id).exists():
                return JsonResponse({"error": "Phone number already exists"}, status=409)
            
            user.phone_number = phone_number
        
        # 6) 更新 address
        if address:
            user.address = address
        
        # 7) 儲存變更
        user.save()
        
        # 8) 準備回傳資料
        user_data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "phone_number": user.phone_number,
            "address": user.address,
            "point": user.point,
            "password_changed": password_changed,
            "date_joined": user.date_joined.isoformat() if user.date_joined else None,
            "last_login": user.last_login.isoformat() if user.last_login else None,
            "is_active": user.is_active,
        }
        
        return JsonResponse({
            "success": 200,
            "message": "User updated successfully" + (" (password changed)" if password_changed else ""),
            "data": user_data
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
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({"error": f"User with id {user_id} not found"}, status=404)

        status = request.GET.get("status")
        qs = LotteryRecord.objects.filter(user=user)
        if status:
            qs = qs.filter(status=status)
        qs = qs.select_related("product").order_by("-created_at")

        def get_prize_image(product, prize_name):
            """根據獎項名稱取得對應的商品圖片"""
            # 建立獎項名稱對應的圖片欄位映射
            prize_mapping = {}
            
            if product.prize_0_name:
                prize_mapping[product.prize_0_name] = 'image_1'   # 特賞 -> image_1
            if product.prize_1_name:
                prize_mapping[product.prize_1_name] = 'image_2'   # 一等獎 -> image_2
            if product.prize_2_name:
                prize_mapping[product.prize_2_name] = 'image_3'   # 二等獎 -> image_3
            if product.prize_3_name:
                prize_mapping[product.prize_3_name] = 'image_4'   # 三等獎 -> image_4
            if product.prize_4_name:
                prize_mapping[product.prize_4_name] = 'image_5'   # 四等獎 -> image_5
            if product.prize_5_name:
                prize_mapping[product.prize_5_name] = 'image_6'   # 五等獎 -> image_6
            if product.prize_6_name:
                prize_mapping[product.prize_6_name] = 'image_7'   # 六等獎 -> image_7
            if product.prize_7_name:
                prize_mapping[product.prize_7_name] = 'image_8'   # 七等獎 -> image_8
            if product.prize_8_name:
                prize_mapping[product.prize_8_name] = 'image_9'   # 八等獎 -> image_9
            if product.prize_9_name:
                prize_mapping[product.prize_9_name] = 'image_10'  # 九等獎 -> image_10
            if product.prize_10_name:
                prize_mapping[product.prize_10_name] = 'image_11' # 十等獎 -> image_11
            if product.prize_other_name:
                prize_mapping[product.prize_other_name] = 'image_12' # 其他獎 -> image_12
            
            # 找到對應的圖片欄位
            image_field = prize_mapping.get(prize_name)
            if image_field:
                image = getattr(product, image_field, None)
                if image and hasattr(image, 'url'):
                    return image.url
            
            # 如果找不到對應，回傳 None（不顯示圖片）
            return None

        records = []
        for r in qs:
            records.append({
                "id": r.id,
                "product_id": r.product.id,
                "product_name": r.product.product_name,
                "product_image": get_prize_image(r.product, r.prize_name),  # ✅ 新增獎項對應圖片
                "prize_key": r.prize_key,
                "prize_name": r.prize_name,
                "status": r.status,
                "status_display": r.get_status_display(),
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "updated_at": r.updated_at.isoformat() if r.updated_at else None,
            })

        return JsonResponse({
            "success": 200,
            "message": "Lottery records retrieved",
            "count": len(records),
            "data": records
        }, status=200)

    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)

@csrf_exempt
def get_user_topup_records(request, user_id):
    """
    查詢用戶的儲值紀錄
    GET /users/<user_id>/topup-records/
    
    Response:
    {
        "success": 200,
        "message": "Topup records retrieved",
        "count": 10,
        "data": [
            {
                "id": 1,
                "amount": 500,
                "balance_after": 1500,
                "description": "代幣儲值",
                "reference_id": "TOPUP20240115001",
                "created_at": "2024-01-15T10:30:00"
            }
        ]
    }
    """
    if request.method != "GET":
        return JsonResponse({"error": "Only GET method allowed"}, status=405)
    
    try:
        # 驗證用戶是否存在
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({"error": f"User with id {user_id} not found"}, status=404)
        
        # 查詢儲值紀錄（包含儲值和序號兌換）
        transactions = CoinTransaction.objects.filter(
            user=user,
            transaction_type__in=['topup', 'redeem']
        ).order_by('-created_at')
        
        # 準備回傳資料
        records = []
        for transaction in transactions:
            records.append({
                "id": transaction.id,
                "transaction_type": transaction.transaction_type,
                "transaction_type_display": transaction.get_transaction_type_display(),
                "amount": transaction.amount,
                "balance_after": transaction.balance_after,
                "description": transaction.description,
                "reference_id": transaction.reference_id,
                "created_at": transaction.created_at.isoformat() if transaction.created_at else None,
            })
        
        return JsonResponse({
            "success": 200,
            "message": "Topup records retrieved",
            "count": len(records),
            "data": records
        }, status=200)
    
    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)


@csrf_exempt
def get_user_coin_consumption_records(request, user_id):
    """
    查詢用戶的代幣消費紀錄
    GET /users/<user_id>/coin-consumption/
    
    Response:
    {
        "success": 200,
        "message": "Coin consumption records retrieved",
        "count": 10,
        "data": [
            {
                "id": 1,
                "amount": -100,
                "balance_after": 900,
                "description": "抽獎消費 - 海賊王一番賞",
                "reference_id": "123",
                "created_at": "2024-01-15T10:30:00"
            }
        ]
    }
    """
    if request.method != "GET":
        return JsonResponse({"error": "Only GET method allowed"}, status=405)
    
    try:
        # 驗證用戶是否存在
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({"error": f"User with id {user_id} not found"}, status=404)
        
        # 查詢消費紀錄（只包含抽獎消費）
        transactions = CoinTransaction.objects.filter(
            user=user,
            transaction_type='lottery'
        ).order_by('-created_at')
        
        # 準備回傳資料
        records = []
        for transaction in transactions:
            records.append({
                "id": transaction.id,
                "transaction_type": transaction.transaction_type,
                "transaction_type_display": transaction.get_transaction_type_display(),
                "amount": transaction.amount,  # 這會是負數
                "balance_after": transaction.balance_after,
                "description": transaction.description,
                "reference_id": transaction.reference_id,
                "created_at": transaction.created_at.isoformat() if transaction.created_at else None,
            })
        
        return JsonResponse({
            "success": 200,
            "message": "Coin consumption records retrieved",
            "count": len(records),
            "data": records
        }, status=200)
    
    except Exception as e:
        return JsonResponse({"error": f"Unexpected error: {str(e)}"}, status=500)


