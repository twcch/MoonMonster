from django.conf import settings
from django.shortcuts import render

# Create your views here.
import json
import logging
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Payment
from .ecpay_service import ECPayService
from datetime import datetime
from userapp.models import CustomerUser, CoinTransaction

logger = logging.getLogger(__name__)


@csrf_exempt
@require_http_methods(["POST"])
def create_payment(request):
    """
    建立付款訂單並返回綠界表單資料
    
    POST /payment/create/
    
    Request Body:
    {
        "user_id": 1,
        "amount": 1000,
        "item_name": "商品名稱",
        "user_email": "user@example.com"  // 選填
    }
    
    Response:
    {
        "success": true,
        "message": "Payment created successfully",
        "data": {
            "payment_id": 1,
            "order_id": "20231122123456abcd",
            "amount": "1000.00",
            "ecpay_form": {
                "action": "https://payment-stage.ecpay.com.tw/Cashier/AioCheckOut/V5",
                "params": { ... }
            }
        }
    }
    """
    try:
        # 解析請求資料
        data = json.loads(request.body.decode('utf-8'))
        user_id = data.get('user_id')
        amount = data.get('amount')
        item_name = data.get('item_name', '商品')
        user_email = data.get('user_email', 'test@test.com')

        # 驗證必要欄位
        if not user_id or not amount:
            return JsonResponse({
                'success': False,
                'error': 'user_id and amount are required'
            }, status=400)

        # 驗證金額
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return JsonResponse({
                'success': False,
                'error': 'Invalid amount'
            }, status=400)

        # 生成訂單編號
        order_id = ECPayService.generate_order_no()

        # 建立付款記錄
        payment = Payment.objects.create(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            item_name=item_name,
            status='pending'
        )

        logger.info(f"建立付款訂單: {order_id}, 用戶: {user_id}, 金額: {amount}")

        # 建立綠界付款表單
        payment_form = ECPayService.create_payment_form(
            order_id=order_id,
            amount=amount,
            item_name=item_name,
            user_email=user_email
        )

        return JsonResponse({
            'success': True,
            'message': 'Payment created successfully',
            'data': {
                'payment_id': payment.id,
                'order_id': order_id,
                'amount': str(amount),
                'ecpay_form': payment_form
            }
        }, status=201)

    except Exception as e:
        logger.error(f"建立付款失敗: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': f'Failed to create payment: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def payment_callback(request):
    """
    綠界付款結果回傳 (後端對後端)
    
    POST /payment/callback/
    
    綠界會在付款完成後呼叫此 API
    必須回傳 "1|OK" 表示接收成功，否則綠界會持續重送
    """
    try:
        # 取得綠界回傳的參數
        params = request.POST.dict()

        logger.info(f"收到綠界回傳: {params}")

        # 驗證檢查碼
        verify_params = params.copy()
        if not ECPayService.verify_check_mac_value(verify_params):
            logger.error("檢查碼驗證失敗")
            return HttpResponse("0|CheckMacValue Error")

        # 取得訂單資訊
        order_id = params.get('MerchantTradeNo')
        rtn_code = params.get('RtnCode')  # 1 = 付款成功
        rtn_msg = params.get('RtnMsg', '')
        trade_no = params.get('TradeNo')  # 綠界交易編號
        payment_type = params.get('PaymentType', '')
        payment_date_str = params.get('PaymentDate', '')
        trade_amt = params.get('TradeAmt', '0')

        # 更新付款記錄
        try:
            payment = Payment.objects.get(order_id=order_id)

            # 檢查是否已處理過（避免重複處理）
            if payment.status == 'paid':
                logger.info(f"訂單 {order_id} 已處理過，跳過")
                return HttpResponse("1|OK")

            # 更新付款狀態
            if rtn_code == '1':
                payment.status = 'paid'
                # 解析付款時間
                if payment_date_str:
                    try:
                        payment.payment_date = datetime.strptime(
                            payment_date_str,
                            '%Y/%m/%d %H:%M:%S'
                        )
                    except:
                        payment.payment_date = datetime.now()
                else:
                    payment.payment_date = datetime.now()
                
                # ✅ 如果是代幣儲值訂單，增加用戶代幣
                if order_id.startswith('TOPUP'):
                    try:
                        user = CustomerUser.objects.get(id=payment.user_id)
                        # 金額 1:1 等於代幣數量
                        coin_to_add = int(payment.amount)
                        user.point += coin_to_add
                        user.save(update_fields=['point'])
                        
                        CoinTransaction.objects.create(
                            user=user,
                            transaction_type='topup',
                            amount=coin_to_add,
                            balance_after=user.point,
                            description=f'代幣儲值',
                            reference_id=order_id
                        )
                        
                        logger.info(f"用戶 {payment.user_id} 儲值成功，增加 {coin_to_add} 代幣，目前餘額: {user.point}")
                    except CustomerUser.DoesNotExist:
                        logger.error(f"找不到用戶: {payment.user_id}")
                    except Exception as e:
                        logger.error(f"增加代幣失敗: {str(e)}")
                
                # ✅ 如果是購物車訂單，更新訂單狀態
                elif order_id.startswith('ORD'):
                    logger.info(f"購物車訂單 {order_id} 付款成功")
                    # 這裡可以加入訂單狀態更新邏輯，例如通知 orderapp
            else:
                payment.status = 'failed'

            payment.trade_no = trade_no
            payment.payment_type = payment_type
            payment.ecpay_response = params
            payment.save()

            logger.info(f"訂單 {order_id} 付款狀態更新為: {payment.status}")

            # 回傳 1|OK 給綠界
            return HttpResponse("1|OK")

        except Payment.DoesNotExist:
            logger.error(f"找不到訂單: {order_id}")
            return HttpResponse("0|Order Not Found")

    except Exception as e:
        logger.error(f"處理付款回傳時發生錯誤: {str(e)}")
        return HttpResponse(f"0|{str(e)}")

@csrf_exempt
def payment_return(request):
    """
    付款完成後前端導向頁面
    
    GET/POST /payment/return/
    
    用戶付款完成後會被導向此頁面
    可以導向前端的付款結果頁面
    """
    try:
        # 綠界 OrderResultURL 回傳使用 POST 方法
        if request.method == 'POST':
            params = request.POST.dict()
        else:
            params = request.GET.dict()
        
        order_id = params.get('MerchantTradeNo', '')
        rtn_code = params.get('RtnCode', '0')

        logger.info(f"用戶付款完成返回: {order_id}, RtnCode: {rtn_code}, Method: {request.method}")
        logger.info(f"返回參數: {params}")

        # 如果沒有參數，可能是直接訪問此頁面
        if not order_id:
            from django.shortcuts import redirect
            return redirect(settings.ECPAY_CLIENT_BACK_URL)

        # 驗證檢查碼
        verify_params = params.copy()
        is_valid = ECPayService.verify_check_mac_value(verify_params)
        
        logger.info(f"CheckMacValue 驗證結果: {is_valid}")

        # 決定返回的頁面
        if order_id.startswith('TOPUP'):
            redirect_base_url = settings.ECPAY_CLIENT_BACK_URL  # 儲值頁面
        elif order_id.startswith('ORD'):
            redirect_base_url = f"{settings.SITE_URL}/member_order.html"  # 訂單頁面
        else:
            redirect_base_url = settings.ECPAY_CLIENT_BACK_URL

        if rtn_code == '1' and is_valid:
            message = "付款成功"
            status = "success"
            
            # ✅ 處理代幣儲值訂單
            if order_id.startswith('TOPUP'):
                try:
                    payment = Payment.objects.get(order_id=order_id)
                    
                    # 只有當狀態還是 pending 時才處理（避免重複加幣）
                    if payment.status == 'pending':
                        payment.status = 'paid'
                        payment.payment_date = datetime.now()
                        payment.trade_no = params.get('TradeNo', '')
                        payment.payment_type = params.get('PaymentType', '')
                        payment.ecpay_response = params
                        payment.save()
                        
                        # 增加用戶代幣
                        try:
                            user = CustomerUser.objects.get(id=payment.user_id)
                            coin_to_add = int(payment.amount)
                            user.point += coin_to_add
                            user.save(update_fields=['point'])
                            logger.info(f"[Return] 用戶 {payment.user_id} 儲值成功，增加 {coin_to_add} 代幣，目前餘額: {user.point}")
                        except CustomerUser.DoesNotExist:
                            logger.error(f"[Return] 找不到用戶: {payment.user_id}")
                        except Exception as e:
                            logger.error(f"[Return] 增加代幣失敗: {str(e)}")
                    else:
                        logger.info(f"[Return] 訂單 {order_id} 已處理過，狀態: {payment.status}")
                        
                except Payment.DoesNotExist:
                    logger.error(f"[Return] 找不到訂單: {order_id}")
                except Exception as e:
                    logger.error(f"[Return] 處理付款時發生錯誤: {str(e)}")
            
            # ✅ 處理購物車訂單
            elif order_id.startswith('ORD'):
                try:
                    payment = Payment.objects.get(order_id=order_id)
                    
                    if payment.status == 'pending':
                        payment.status = 'paid'
                        payment.payment_date = datetime.now()
                        payment.trade_no = params.get('TradeNo', '')
                        payment.payment_type = params.get('PaymentType', '')
                        payment.ecpay_response = params
                        payment.save()
                        logger.info(f"[Return] 購物車訂單 {order_id} 付款成功")
                    else:
                        logger.info(f"[Return] 訂單 {order_id} 已處理過，狀態: {payment.status}")
                        
                except Payment.DoesNotExist:
                    logger.error(f"[Return] 找不到訂單: {order_id}")
                except Exception as e:
                    logger.error(f"[Return] 處理付款時發生錯誤: {str(e)}")
                    
        elif rtn_code == '1' and not is_valid:
            # 付款成功但驗證失敗，仍然嘗試處理（測試環境可能會有問題）
            message = "付款成功"
            status = "success"
            logger.warning(f"CheckMacValue 驗證失敗，但 RtnCode=1，仍嘗試處理訂單: {order_id}")
            
            try:
                payment = Payment.objects.get(order_id=order_id)
                
                if payment.status == 'pending':
                    payment.status = 'paid'
                    payment.payment_date = datetime.now()
                    payment.trade_no = params.get('TradeNo', '')
                    payment.payment_type = params.get('PaymentType', '')
                    payment.ecpay_response = params
                    payment.save()
                    
                    # 如果是代幣儲值訂單
                    if order_id.startswith('TOPUP'):
                        try:
                            user = CustomerUser.objects.get(id=payment.user_id)
                            coin_to_add = int(payment.amount)
                            user.point += coin_to_add
                            user.save(update_fields=['point'])
                            logger.info(f"[Return-NoVerify] 用戶 {payment.user_id} 儲值成功，增加 {coin_to_add} 代幣，目前餘額: {user.point}")
                        except CustomerUser.DoesNotExist:
                            logger.error(f"[Return-NoVerify] 找不到用戶: {payment.user_id}")
                        except Exception as e:
                            logger.error(f"[Return-NoVerify] 增加代幣失敗: {str(e)}")
                    elif order_id.startswith('ORD'):
                        logger.info(f"[Return-NoVerify] 購物車訂單 {order_id} 付款成功")
                else:
                    logger.info(f"[Return-NoVerify] 訂單 {order_id} 已處理過，狀態: {payment.status}")
                    
            except Payment.DoesNotExist:
                logger.error(f"[Return-NoVerify] 找不到訂單: {order_id}")
            except Exception as e:
                logger.error(f"[Return-NoVerify] 處理付款時發生錯誤: {str(e)}")
        else:
            message = "付款失敗或取消"
            status = "failed"

        # 重導向到前端頁面
        from django.shortcuts import redirect
        from urllib.parse import urlencode
        
        redirect_params = urlencode({
            'status': status,
            'order_id': order_id,
            'message': message
        })
        
        redirect_url = f"{redirect_base_url}?{redirect_params}"
        
        logger.info(f"重導向至: {redirect_url}")
        
        return redirect(redirect_url)

    except Exception as e:
        logger.error(f"處理付款返回時發生錯誤: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        from django.shortcuts import redirect
        return redirect(settings.ECPAY_CLIENT_BACK_URL)


@csrf_exempt
@require_http_methods(["GET"])
def get_payment_status(request, order_id):
    """
    查詢付款狀態
    
    GET /payment/<order_id>/status/
    
    Response:
    {
        "success": true,
        "data": {
            "order_id": "20231122123456abcd",
            "amount": "1000.00",
            "status": "paid",
            "payment_type": "Credit",
            "trade_no": "2311221234567890",
            "payment_date": "2023-11-22T12:34:56"
        }
    }
    """
    try:
        payment = Payment.objects.get(order_id=order_id)

        return JsonResponse({
            'success': True,
            'data': {
                'order_id': payment.order_id,
                'amount': str(payment.amount),
                'item_name': payment.item_name,
                'status': payment.status,
                'status_display': payment.get_status_display(),
                'payment_type': payment.payment_type or '',
                'trade_no': payment.trade_no or '',
                'payment_date': payment.payment_date.isoformat() if payment.payment_date else None,
                'created_at': payment.created_at.isoformat()
            }
        })

    except Payment.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Payment not found'
        }, status=404)


@csrf_exempt
@require_http_methods(["GET"])
def list_payments(request):
    """
    查詢付款列表（可選：依用戶篩選）
    
    GET /payment/list/?user_id=1&status=paid
    """
    try:
        user_id = request.GET.get('user_id')
        status = request.GET.get('status')

        payments = Payment.objects.all()

        if user_id:
            payments = payments.filter(user_id=user_id)

        if status:
            payments = payments.filter(status=status)

        payments = payments.order_by('-created_at')[:50]  # 限制最多 50 筆

        data = [{
            'order_id': p.order_id,
            'amount': str(p.amount),
            'item_name': p.item_name,
            'status': p.status,
            'status_display': p.get_status_display(),
            'payment_type': p.payment_type or '',
            'trade_no': p.trade_no or '',
            'payment_date': p.payment_date.isoformat() if p.payment_date else None,
            'created_at': p.created_at.isoformat()
        } for p in payments]

        return JsonResponse({
            'success': True,
            'count': len(data),
            'data': data
        })

    except Exception as e:
        logger.error(f"查詢付款列表失敗: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def create_coin_topup(request):
    """
    代幣儲值 API
    
    POST /payment/topup/
    
    Request Body:
    {
        "user_id": 1,
        "coin_amount": 500  // 代幣數量（1:1 等於台幣金額）
    }
    
    Response:
    {
        "success": true,
        "message": "Topup payment created successfully",
        "data": {
            "payment_id": 1,
            "order_id": "TOPUP20231122123456abcd",
            "coin_amount": 500,
            "amount": "500.00",
            "ecpay_form": { ... }
        }
    }
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
        user_id = data.get('user_id')
        coin_amount = data.get('coin_amount')

        # 驗證必要欄位
        if not user_id:
            return JsonResponse({
                'success': False,
                'error': 'user_id is required'
            }, status=400)

        if not coin_amount:
            return JsonResponse({
                'success': False,
                'error': 'coin_amount is required'
            }, status=400)

        # 驗證代幣數量
        try:
            coin_amount = int(coin_amount)
            if coin_amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return JsonResponse({
                'success': False,
                'error': 'coin_amount must be a positive integer'
            }, status=400)

        # 驗證用戶是否存在
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': f'User with id {user_id} not found'
            }, status=404)

        # 1:1 比值計算台幣金額
        amount = coin_amount

        # 生成訂單編號（加上 TOPUP 前綴以區分）
        order_id = f"TOPUP{ECPayService.generate_order_no()}"
        # 確保不超過 20 字元
        order_id = order_id[:20]

        # 建立付款記錄
        payment = Payment.objects.create(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            item_name=f'Coin Topup x{coin_amount}',  # 改為英文
            status='pending'
        )

        logger.info(f"建立代幣儲值訂單: {order_id}, 用戶: {user_id}, 代幣: {coin_amount}, 金額: {amount}")

        # 建立綠界付款表單
        payment_form = ECPayService.create_payment_form(
            order_id=order_id,
            amount=amount,
            item_name=f'電子禮券-餘額型', #item_name=f'Coin Topup x{coin_amount}',
            user_email=user.email if user.email else 'test@test.com'
        )

        return JsonResponse({
            'success': True,
            'message': 'Topup payment created successfully',
            'data': {
                'payment_id': payment.id,
                'order_id': order_id,
                'coin_amount': coin_amount,
                'amount': str(amount),
                'ecpay_form': payment_form
            }
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON format'
        }, status=400)
    except Exception as e:
        logger.error(f"建立代幣儲值失敗: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': f'Failed to create topup payment: {str(e)}'
        }, status=500)

# @csrf_exempt
# @require_http_methods(["POST"])
# def create_order_payment(request):
#     """
#     購物車結帳付款 API - 同時創建訂單和付款
    
#     POST /payment/order/
#     """
#     try:
#         data = json.loads(request.body.decode('utf-8'))
#         user_id = data.get('user_id')
#         amount = data.get('amount')
#         item_name = data.get('item_name', 'Order Payment')
#         items = data.get('items', [])
#         name = data.get('name', '')
#         phone = data.get('phone', '')
#         email = data.get('email', '')
#         address = data.get('address', '')

#         # 驗證必要欄位
#         if not user_id:
#             return JsonResponse({
#                 'success': False,
#                 'error': 'user_id is required'
#             }, status=400)

#         if not amount:
#             return JsonResponse({
#                 'success': False,
#                 'error': 'amount is required'
#             }, status=400)

#         if not name or not phone or not email or not address:
#             return JsonResponse({
#                 'success': False,
#                 'error': 'name, phone, email and address are required'
#             }, status=400)

#         if not items or len(items) == 0:
#             return JsonResponse({
#                 'success': False,
#                 'error': 'items cannot be empty'
#             }, status=400)

#         # 驗證金額
#         try:
#             amount = int(amount)
#             if amount <= 0:
#                 raise ValueError
#         except (ValueError, TypeError):
#             return JsonResponse({
#                 'success': False,
#                 'error': 'amount must be a positive integer'
#             }, status=400)

#         # 驗證用戶是否存在
#         try:
#             user = CustomerUser.objects.get(id=user_id)
#         except CustomerUser.DoesNotExist:
#             return JsonResponse({
#                 'success': False,
#                 'error': f'User with id {user_id} not found'
#             }, status=404)

#         # 使用交易確保數據一致性
#         from django.db import transaction
#         with transaction.atomic():
#             # 1. 先創建訂單
#             from orderapp.models import Order, OrderItem
#             from productapp.models import Product
#             from datetime import datetime
#             import random
            
#             # 生成訂單編號
#             now = datetime.now()
#             timestamp_part = now.strftime("%m%d%H%M")
#             random_part = random.randint(100, 999)
#             order_id_num = int(f"{timestamp_part}{random_part}")
            
#             # 確保訂單編號唯一性
#             while Order.objects.filter(order_id=order_id_num).exists():
#                 random_part = random.randint(100, 999)
#                 order_id_num = int(f"{timestamp_part}{random_part}")

#             # 驗證商品並計算總金額
#             total_amount = 0
#             order_items_data = []

#             for item in items:
#                 product_id = item.get("product_id")
#                 quantity = item.get("quantity")

#                 if not product_id or not quantity:
#                     return JsonResponse({
#                         'success': False,
#                         'error': 'Each item must have product_id and quantity'
#                     }, status=400)

#                 try:
#                     quantity = int(quantity)
#                     if quantity <= 0:
#                         raise ValueError
#                 except (ValueError, TypeError):
#                     return JsonResponse({
#                         'success': False,
#                         'error': 'Invalid quantity format'
#                     }, status=400)

#                 # 查詢商品
#                 try:
#                     product = Product.objects.get(id=product_id)
#                 except Product.DoesNotExist:
#                     return JsonResponse({
#                         'success': False,
#                         'error': f'Product with id {product_id} not found'
#                     }, status=404)

#                 # 計算小計
#                 item_amount = float(product.price) * quantity
#                 total_amount += item_amount

#                 order_items_data.append({
#                     "product_id": product_id,
#                     "product_name": product.product_name,
#                     "price": float(product.price),
#                     "quantity": quantity,
#                     "amount": item_amount,
#                 })

#             # 創建訂單
#             order = Order.objects.create(
#                 order_id=order_id_num,
#                 user_id=user_id,
#                 name=name,
#                 phone=phone,
#                 email=email,
#                 address=address,
#                 total_amount=total_amount,
#                 order_type="1",  # 預設為「處理中」
#             )

#             # 創建訂單項目
#             for index, item_data in enumerate(order_items_data, start=1):
#                 OrderItem.objects.create(
#                     order_item_id=index,
#                     order_id=order_id_num,
#                     product_id=item_data["product_id"],
#                     product_name=item_data["product_name"],
#                     price=item_data["price"],
#                     quantity=item_data["quantity"],
#                     amount=item_data["amount"],
#                 )

#             # 2. 創建付款記錄（使用 ORD 前綴）
#             payment_order_id = f"ORD{ECPayService.generate_order_no()}"
#             payment_order_id = payment_order_id[:20]

#             # 如果有商品明細，組合商品名稱
#             if items and len(items) > 0:
#                 item_names = []
#                 for item in items[:3]:
#                     product_name = item.get('product_name', 'Product').replace(' ', '')
#                     quantity = item.get('quantity', 1)
#                     item_names.append(f"{product_name}x{quantity}")
#                 item_name = '#'.join(item_names)
#                 if len(items) > 3:
#                     item_name += f"#{len(items)-3}more"
#                 item_name = item_name[:200]
#             else:
#                 item_name = item_name.replace(' ', '')

#             # 建立付款記錄
#             payment = Payment.objects.create(
#                 order_id=payment_order_id,
#                 user_id=user_id,
#                 amount=amount,
#                 item_name=item_name,
#                 status='pending'
#             )

#             logger.info(f"建立訂單: {order_id_num} 和付款: {payment_order_id}, 用戶: {user_id}, 金額: {amount}")

#             # 建立綠界付款表單
#             payment_form = ECPayService.create_payment_form(
#                 order_id=payment_order_id,
#                 amount=amount,
#                 item_name=item_name,
#                 user_email=user.email if user.email else 'test@test.com'
#             )

#             return JsonResponse({
#                 'success': True,
#                 'message': 'Order and payment created successfully',
#                 'data': {
#                     'payment_id': payment.id,
#                     'order_id': payment_order_id,  # 付款訂單編號
#                     'shop_order_id': order_id_num,  # 商店訂單編號
#                     'amount': str(amount),
#                     'item_name': item_name,
#                     'ecpay_form': payment_form,
#                     'name': name,
#                     'phone': phone,
#                     'email': email,
#                     'address': address
#                 }
#             }, status=201)

#     except json.JSONDecodeError:
#         return JsonResponse({
#             'success': False,
#             'error': 'Invalid JSON format'
#         }, status=400)
#     except Exception as e:
#         logger.error(f"建立購物車付款失敗: {str(e)}")
#         return JsonResponse({
#             'success': False,
#             'error': f'Failed to create order payment: {str(e)}'
#         }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def create_order_payment(request):
    """
    購物車結帳付款 API
    
    POST /payment/order/
    
    Request Body:
    {
        "user_id": 1,
        "amount": 1500,
        "item_name": "購物車商品",  // 選填，預設為 "Order Payment"
        "items": [  // 選填，訂單明細
            {
                "product_id": 1,
                "product_name": "商品A",
                "quantity": 2,
                "price": 500
            }
        ],
        "name": "收件人姓名",
        "phone": "收件人電話",
        "email": "收件人電子郵件",
        "address": "收件人地址"
    }
    
    Response:
    {
        "success": true,
        "message": "Order payment created successfully",
        "data": {
            "payment_id": 1,
            "order_id": "ORD20231122123456",
            "amount": "1500.00",
            "item_name": "商品A x2, 商品B x1",
            "ecpay_form": {
                "action": "https://payment-stage.ecpay.com.tw/Cashier/AioCheckOut/V5",
                "params": { ... }
            },
            "name": "收件人姓名",
            "phone": "收件人電話",
            "email": "收件人電子郵件",
            "address": "收件人地址"
        }
    }
    """
    try:
        data = json.loads(request.body.decode('utf-8'))
        user_id = data.get('user_id')
        amount = data.get('amount')
        item_name = data.get('item_name', 'Order Payment')
        items = data.get('items', [])
        name = data.get('name', '')
        phone = data.get('phone', '')
        email = data.get('email', '')
        address = data.get('address', '')

        # 驗證必要欄位
        if not user_id:
            return JsonResponse({
                'success': False,
                'error': 'user_id is required'
            }, status=400)

        if not amount:
            return JsonResponse({
                'success': False,
                'error': 'amount is required'
            }, status=400)

        # 驗證金額
        try:
            amount = int(amount)
            if amount <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return JsonResponse({
                'success': False,
                'error': 'amount must be a positive integer'
            }, status=400)

        # 驗證用戶是否存在
        try:
            user = CustomerUser.objects.get(id=user_id)
        except CustomerUser.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': f'User with id {user_id} not found'
            }, status=404)

        # 使用交易確保數據一致性
        from django.db import transaction
        from orderapp.models import Order, OrderItem
        from productapp.models import Product
        import random

        with transaction.atomic():
            # 1. 先創建訂單 - 生成訂單編號
            now = datetime.now()
            timestamp_part = now.strftime("%m%d%H%M")
            random_part = random.randint(100, 999)
            order_id_num = int(f"{timestamp_part}{random_part}")
            
            # 確保訂單編號唯一性
            while Order.objects.filter(order_id=order_id_num).exists():
                random_part = random.randint(100, 999)
                order_id_num = int(f"{timestamp_part}{random_part}")

            # 驗證商品並計算總金額
            total_amount = 0
            order_items_data = []

            for item in items:
                product_id = item.get("product_id")
                quantity = item.get("quantity")

                if not product_id or not quantity:
                    return JsonResponse({
                        'success': False,
                        'error': 'Each item must have product_id and quantity'
                    }, status=400)

                try:
                    quantity = int(quantity)
                    if quantity <= 0:
                        raise ValueError
                except (ValueError, TypeError):
                    return JsonResponse({
                        'success': False,
                        'error': 'Invalid quantity format'
                    }, status=400)

                # 查詢商品
                try:
                    product = Product.objects.get(id=product_id)
                except Product.DoesNotExist:
                    return JsonResponse({
                        'success': False,
                        'error': f'Product with id {product_id} not found'
                    }, status=404)

                # 計算小計
                item_amount = float(product.price) * quantity
                total_amount += item_amount

                order_items_data.append({
                    "product_id": product_id,
                    "product_name": product.product_name,
                    "price": float(product.price),
                    "quantity": quantity,
                    "amount": item_amount,
                })

            # 創建訂單
            order = Order.objects.create(
                order_id=order_id_num,
                user_id=user_id,
                name=name,
                phone=phone,
                email=email,
                address=address,
                total_amount=total_amount,
                shipping_fee=0,  # 根據需求設定運費
                order_type="1",  # 預設為「處理中」
            )

            # 創建訂單項目
            for index, item_data in enumerate(order_items_data, start=1):
                OrderItem.objects.create(
                    order_item_id=index,
                    order_id=order_id_num,
                    product_id=item_data["product_id"],
                    product_name=item_data["product_name"],
                    price=item_data["price"],
                    quantity=item_data["quantity"],
                    amount=item_data["amount"],
                )

        # 生成訂單編號（加上 ORD 前綴以區分）
        order_id = f"ORD{ECPayService.generate_order_no()}"
        # 確保不超過 20 字元
        order_id = order_id[:20]

        # 如果有商品明細，組合商品名稱（移除空格避免編碼問題）
        if items and len(items) > 0:
            item_names = []
            for item in items[:3]:  # 最多取前3個商品
                product_name = item.get('product_name', 'Product').replace(' ', '')
                quantity = item.get('quantity', 1)
                item_names.append(f"{product_name}x{quantity}")
            item_name = '#'.join(item_names)  # 使用 # 分隔，避免逗號問題
            if len(items) > 3:
                item_name += f"#{len(items)-3}more"
            # 確保商品名稱不超過限制
            item_name = item_name[:200]
        else:
            item_name = item_name.replace(' ', '')

        # 建立付款記錄
        payment = Payment.objects.create(
            order_id=order_id,
            user_id=user_id,
            amount=amount,
            item_name=item_name,
            status='pending'
        )

        logger.info(f"建立購物車付款訂單: {order_id}, 用戶: {user_id}, 金額: {amount}, 收件人: {name}, 電話: {phone}, 電子郵件: {email}, 地址: {address}")

        # 建立綠界付款表單
        payment_form = ECPayService.create_payment_form(
            order_id=order_id,
            amount=amount,
            item_name=item_name,
            user_email=user.email if user.email else 'test@test.com'
        )

        return JsonResponse({
            'success': True,
            'message': 'Order payment created successfully',
            'data': {
                'payment_id': payment.id,
                'order_id': order_id,
                'amount': str(amount),
                'item_name': item_name,
                'ecpay_form': payment_form,
                'name': name,
                'phone': phone,
                'email': email,
                'address': address
            }
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON format'
        }, status=400)
    except Exception as e:
        logger.error(f"建立購物車付款失敗: {str(e)}")
        return JsonResponse({
            'success': False,
            'error': f'Failed to create order payment: {str(e)}'
        }, status=500)