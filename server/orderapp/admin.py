from django.contrib import admin
from .models import Order, OrderItem

# Register your models here.
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_type", "name", "phone", "email", "address", "total_amount", "shipping_fee")

    # 在列表頁面上方顯示公告
    def changelist_view(self, request, extra_context=None):
        """在訂單列表頁面顯示公告提醒"""
        extra_context = extra_context or {}
        
        # 從網站設定取得公告內容
        from baseapp.models import SiteSettings
        try:
            settings = SiteSettings.objects.first()
            if settings and settings.announcement:
                extra_context['announcement'] = settings.announcement
        except:
            pass
            
        return super().changelist_view(request, extra_context=extra_context)
        
    fieldsets = (
        (
            "訂單資訊",
            {
                "fields": (
                    "order_id",
                    "user_id",
                    "order_type",
                    "remarks",
                    "total_amount",
                    "shipping_fee",
                )
            },
        ),
        (
            "收件人資訊",
            {
                "fields": (
                    "name",
                    "phone",
                    "email",
                    "address",
                )
            },
        ),
        (
            "其他資訊",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )
    
    readonly_fields = ("created_at", "updated_at")
    
    def get_readonly_fields(self, request, obj=None):
        """新增時可編輯，編輯時鎖定特定欄位"""
        if obj:  # 編輯現有訂單
            return self.readonly_fields + (
                "order_id",
                "user_id", 
                "total_amount", 
                "shipping_fee",
            )
        return self.readonly_fields  # 新增訂單

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order_item_id", "order_id", "product_name", "quantity", "amount", "price")
    
    readonly_fields = ()  # 新增這行
    
    def get_readonly_fields(self, request, obj=None):
        """新增時可編輯，編輯時鎖定特定欄位"""
        if obj:  # 編輯現有訂單項目
            return self.readonly_fields + (
                "order_item_id",
                "order_id", 
                "product_id", 
                "quantity",
                "amount",
                "product_name",
                "price",
            )
        return self.readonly_fields  # 新增訂單項目