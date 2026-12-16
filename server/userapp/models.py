from django.db import models
from django.contrib.auth.models import AbstractUser

from productapp.models import Product

import secrets
import string
from django.utils import timezone

class CustomerUser(AbstractUser):
    phone_number = models.CharField(verbose_name='電話號碼', max_length=50, blank=False, null=True, unique=True)
    address = models.CharField(verbose_name='地址', max_length=255, blank=True, null=True)
    point = models.IntegerField(verbose_name='點數', default=0)

    class Meta:
        verbose_name = "使用者管理"
        verbose_name_plural = "使用者管理"


class RedemptionCode(models.Model):
    """兌換序號"""
    code = models.CharField(max_length=20, unique=True, db_index=True, verbose_name="兌換碼")
    point_amount = models.IntegerField(verbose_name="代幣數量")
    max_usage = models.IntegerField(verbose_name="最大使用次數")
    current_usage = models.IntegerField(default=0, verbose_name="已使用次數")
    valid_from = models.DateTimeField(verbose_name="有效期間起")
    valid_until = models.DateTimeField(verbose_name="有效期間訖")
    is_active = models.BooleanField(default=True, verbose_name="是否啟用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")
    created_by = models.ForeignKey(
        CustomerUser, 
        on_delete=models.SET_NULL, 
        null=True,
        blank=True,
        related_name="created_codes",
        verbose_name="建立者"
    )

    class Meta:
        db_table = "redemption_code"
        verbose_name = "兌換序號管理"
        verbose_name_plural = "兌換序號管理"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.code} ({self.point_amount} points)"

    def is_valid(self):
        """檢查序號是否有效"""
        now = timezone.now()
        return (
            self.is_active
            and self.current_usage < self.max_usage
            and self.valid_from <= now <= self.valid_until
        )

    @staticmethod
    def generate_unique_code(length=20):
        """生成唯一的兌換碼"""
        characters = string.ascii_uppercase + string.digits  # A-Z, 0-9
        while True:
            code = ''.join(secrets.choice(characters) for _ in range(length))
            if not RedemptionCode.objects.filter(code=code).exists():
                return code


class RedemptionHistory(models.Model):
    """兌換紀錄"""
    user = models.ForeignKey(CustomerUser, on_delete=models.CASCADE, verbose_name="使用者")
    code = models.ForeignKey(RedemptionCode, on_delete=models.CASCADE, verbose_name="兌換碼")
    point_amount = models.IntegerField(verbose_name="獲得代幣")
    redeemed_at = models.DateTimeField(auto_now_add=True, verbose_name="兌換時間")

    class Meta:
        db_table = "redemption_history"
        verbose_name = "序號兌換紀錄"
        verbose_name_plural = "序號兌換紀錄"
        ordering = ["-redeemed_at"]
        # 確保同一用戶不能重複使用同一序號
        unique_together = [['user', 'code']]

    def __str__(self):
        return f"{self.user.username} - {self.code.code}"

class LotteryRecord(models.Model):
    """抽獎紀錄（紀錄使用者抽到的獎項與兌換狀態）"""
    STATUS_PENDING = "pending"
    STATUS_PROCESSING = "processing"
    STATUS_SHIPPED = "shipped"

    STATUS_CHOICES = (
        (STATUS_PENDING, "未兌換"),
        (STATUS_PROCESSING, "已兌換發貨中"),
        (STATUS_SHIPPED, "已兌換已發貨"),
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="lottery_records", verbose_name="產品")
    user = models.ForeignKey(CustomerUser, on_delete=models.CASCADE, related_name="lottery_records", verbose_name="使用者")
    prize_key = models.CharField(max_length=255, verbose_name="獎項 Key")
    prize_name = models.CharField(max_length=100, verbose_name="獎項名稱")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, verbose_name="兌換狀態")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="建立時間")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新時間")

    class Meta:
        verbose_name = "抽獎紀錄"
        verbose_name_plural = "抽獎紀錄"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.product.product_name} - {self.prize_name} ({self.get_status_display()})"

class CoinTransaction(models.Model):
    """代幣交易紀錄"""
    TRANSACTION_TYPE_TOPUP = "topup"
    TRANSACTION_TYPE_LOTTERY = "lottery"
    TRANSACTION_TYPE_REDEEM = "redeem"
    TRANSACTION_TYPE_REFUND = "refund"
    
    TRANSACTION_TYPES = (
        (TRANSACTION_TYPE_TOPUP, "儲值"),
        (TRANSACTION_TYPE_LOTTERY, "抽獎消費"),
        (TRANSACTION_TYPE_REDEEM, "序號兌換"),
        (TRANSACTION_TYPE_REFUND, "退款"),
    )
    
    user = models.ForeignKey(CustomerUser, on_delete=models.CASCADE, related_name="coin_transactions", verbose_name="使用者")
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES, verbose_name="交易類型")
    amount = models.IntegerField(verbose_name="代幣數量")  # 正數為增加，負數為減少
    balance_after = models.IntegerField(verbose_name="交易後餘額")
    description = models.CharField(max_length=255, blank=True, verbose_name="說明")
    reference_id = models.CharField(max_length=100, blank=True, verbose_name="關聯ID")  # 如：訂單編號、抽獎紀錄ID
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="交易時間")
    
    class Meta:
        db_table = "coin_transaction"
        verbose_name = "代幣交易紀錄"
        verbose_name_plural = "代幣交易紀錄"
        ordering = ["-created_at"]
    
    def __str__(self):
        return f"{self.user.username} - {self.get_transaction_type_display()} - {self.amount}"
