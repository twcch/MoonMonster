from django.db import models


# Create your models here.
class Payment(models.Model):
    """付款記錄模型"""

    PAYMENT_STATUS = (
        ('pending', '待付款'),
        ('paid', '已付款'),
        ('failed', '付款失敗'),
        ('refunded', '已退款'),
    )

    order_id = models.CharField(verbose_name='訂單編號', max_length=20, unique=True, db_index=True)
    user_id = models.IntegerField(verbose_name='用戶ID', db_index=True)
    amount = models.DecimalField(verbose_name='金額', max_digits=10, decimal_places=2)
    item_name = models.CharField(verbose_name='商品名稱', max_length=200)
    payment_type = models.CharField(verbose_name='付款方式', max_length=50, blank=True)
    trade_no = models.CharField(verbose_name='綠界交易編號', max_length=50, blank=True, null=True, db_index=True)
    status = models.CharField(verbose_name='付款狀態', max_length=20, choices=PAYMENT_STATUS, default='pending',
                              db_index=True)
    payment_date = models.DateTimeField(verbose_name='付款時間', blank=True, null=True)
    ecpay_response = models.JSONField(verbose_name='綠界回傳資料', blank=True, null=True)
    created_at = models.DateTimeField(verbose_name='建立時間', auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name='更新時間', auto_now=True)

    class Meta:
        verbose_name = '付款記錄'
        verbose_name_plural = '付款記錄'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order_id} - {self.get_status_display()}"
