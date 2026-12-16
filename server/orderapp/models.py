from django.db import models


# Create your models here.
class Order(models.Model):
    ORDER_TYPES = (
        ("1", "處理中"),
        ("2", "待收貨"),
        ("3", "已完成"),
        ("4", "已取消"),
    )

    order_type = models.CharField(
        verbose_name="訂單狀態", max_length=20, choices=ORDER_TYPES, default="1"
    )
    remarks = models.TextField(verbose_name="備註", blank=True, null=True)
    total_amount = models.DecimalField(verbose_name="訂單總金額", max_digits=10, decimal_places=2, blank=False, null=False)
    shipping_fee = models.DecimalField(verbose_name="訂單運費", max_digits=10, decimal_places=2, blank=False, null=False)
    
    order_id = models.BigIntegerField(blank=False, null=False)
    user_id = models.IntegerField(blank=False, null=False)
    
    name = models.CharField(verbose_name="收件人姓名", max_length=100, blank=False, null=False)
    phone = models.CharField(verbose_name="收件人電話", max_length=20, blank=False, null=False)
    email = models.EmailField(verbose_name="收件人電子郵件", max_length=100, blank=True, null=True)
    address = models.CharField(verbose_name="收件人地址", max_length=255, blank=False, null=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "訂單管理"
        verbose_name_plural = "訂單管理"

    def __str__(self):
        return str(self.order_id)

class OrderItem(models.Model):
    order_item_id = models.IntegerField(blank=False, null=False)
    order_id = models.BigIntegerField(blank=False, null=False)
    product_id = models.IntegerField(blank=False, null=False)
    quantity = models.IntegerField(verbose_name='數量', blank=False, null=False)
    amount = models.DecimalField(verbose_name='總額', max_digits=10, decimal_places=2, blank=False, null=False)

    product_name = models.CharField(verbose_name='產品名稱', max_length=100, blank=False, null=False)
    price = models.DecimalField(verbose_name='價格', max_digits=10, decimal_places=2, blank=False, null=False)

    class Meta:
        verbose_name = "訂單項目管理"
        verbose_name_plural = "訂單項目管理"

    def __str__(self):
        return str(self.order_item_id)