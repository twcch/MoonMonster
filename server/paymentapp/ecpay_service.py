import hashlib
from datetime import datetime
from urllib.parse import quote_plus
from django.conf import settings
import logging
import uuid

logger = logging.getLogger(__name__)


class ECPayService:
    """綠界金流服務類"""

    @staticmethod
    def generate_order_no():
        """生成訂單編號（需唯一且不重複）"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        unique_id = str(uuid.uuid4())[:8]
        return f"{timestamp}{unique_id}"

    @staticmethod
    def generate_check_mac_value(params, hash_key, hash_iv):
        """
        生成檢查碼 (符合綠界規範)
        https://developers.ecpay.com.tw/?p=2902
        """
        logger.info("=== 開始生成 CheckMacValue ===")
        
        # 1. 排序參數（依照 key 的字母順序）
        sorted_params = sorted(params.items())
        logger.info(f"排序後參數: {sorted_params}")

        # 2. 組合字串
        param_str = '&'.join([f"{key}={value}" for key, value in sorted_params])
        logger.info(f"Step 2 - 組合字串: {param_str}")

        # 3. 前後加上 HashKey 和 HashIV
        raw_str = f"HashKey={hash_key}&{param_str}&HashIV={hash_iv}"
        logger.info(f"Step 3 - 加上 HashKey/IV: {raw_str}")

        # 4. URL encode (使用 quote_plus，空格會變成 +，與瀏覽器行為一致)
        encoded_str = quote_plus(raw_str, safe='')
        logger.info(f"Step 4 - URL encode: {encoded_str}")

        # 5. 轉小寫
        lower_str = encoded_str.lower()
        logger.info(f"Step 5 - 轉小寫: {lower_str}")

        # 6. SHA256 加密後轉大寫（EncryptType=1 使用 SHA256）
        check_mac_value = hashlib.sha256(lower_str.encode('utf-8')).hexdigest().upper()
        logger.info(f"Step 6 - 最終 CheckMacValue: {check_mac_value}")
        logger.info("=== CheckMacValue 生成完成 ===")

        return check_mac_value

    @staticmethod
    def create_payment_form(order_id, amount, item_name, user_email='test@test.com'):
        """
        建立綠界付款表單資料
        """
        logger.info("=== 開始建立綠界付款表單 ===")
        logger.info(f"訂單編號: {order_id}")
        logger.info(f"金額: {amount}")
        logger.info(f"商品名稱: {item_name}")
        
        # 基本參數（移除空格，避免編碼問題）
        params = {
            'MerchantID': settings.ECPAY_MERCHANT_ID,
            'MerchantTradeNo': order_id,
            'MerchantTradeDate': datetime.now().strftime('%Y/%m/%d %H:%M:%S'),
            'PaymentType': 'aio',
            'TotalAmount': int(amount),
            'TradeDesc': 'WishBox',
            'ItemName': item_name.replace(' ', ''),  # 移除空格
            'ReturnURL': settings.ECPAY_ORDER_RESULT_URL,
            'ChoosePayment': 'ALL',
            'EncryptType': 1,
        }

        # 選填參數
        if settings.ECPAY_RETURN_URL:
            params['OrderResultURL'] = settings.ECPAY_RETURN_URL

        if settings.ECPAY_CLIENT_BACK_URL:
            params['ClientBackURL'] = settings.ECPAY_CLIENT_BACK_URL

        logger.info(f"生成 CheckMacValue 前的參數: {params}")

        # 生成檢查碼
        check_mac_value = ECPayService.generate_check_mac_value(
            params,
            settings.ECPAY_HASH_KEY,
            settings.ECPAY_HASH_IV
        )

        # 加入 CheckMacValue
        params['CheckMacValue'] = check_mac_value
        
        logger.info(f"最終提交參數: {params}")
        logger.info("=== 付款表單建立完成 ===")

        return {
            'action': settings.ECPAY_PAYMENT_URL,
            'params': params
        }

    @staticmethod
    def verify_check_mac_value(params):
        """
        驗證綠界回傳的檢查碼
        """
        received_check_mac = params.pop('CheckMacValue', None)

        if not received_check_mac:
            return False

        calculated_check_mac = ECPayService.generate_check_mac_value(
            params,
            settings.ECPAY_HASH_KEY,
            settings.ECPAY_HASH_IV
        )

        return received_check_mac == calculated_check_mac