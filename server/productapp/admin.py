from django.contrib import admin
from .models import Product


# Register your models here.
@admin.register(Product)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ("id", "product_name", "product_type", "price", "count")
    
    
    """網站設定 Admin"""

    fieldsets = (
        (
            "產品資訊",
            {
                "fields": (
                    "product_type",
                    "jg_type",
                    "product_name",
                    "ad_title",
                    "description",
                    "is_recommended",
                    "price_ori",
                    "price",
                    "count",
                    "total_count",
                )
            },
        ),
        (
            "產品圖片",
            {
                "fields": (
                    "image_1",
                    "image_2",
                    "image_3",
                    "image_4",
                    "image_5",
                    "image_6",
                    "image_7",
                    "image_8",
                    "image_9",
                    "image_10",
                    "image_11",
                    "image_12",
                )
            },
        ),
        (
            "獎項設定",
            {
                "fields": (
                    "lottery_pool",
                    "prize_0_name",
                    "prize_0_count",
                    "prize_1_name",
                    "prize_1_count",
                    "prize_2_name",
                    "prize_2_count",
                    "prize_3_name",
                    "prize_3_count",
                    "prize_4_name",
                    "prize_4_count",
                    "prize_5_name",
                    "prize_5_count",
                    "prize_6_name",
                    "prize_6_count",
                    "prize_7_name",
                    "prize_7_count",
                    "prize_8_name",
                    "prize_8_count",
                    "prize_9_name",
                    "prize_9_count",
                    "prize_10_name",
                    "prize_10_count",
                    "prize_other_name",
                    "prize_other_count",
                )
            },
        ),
    )

    def get_readonly_fields(self, request, obj=None):
        """
        如果是編輯現有資料（obj 不為 None），則鎖定指定欄位
        如果是新增資料（obj 為 None），則不鎖定
        """
        if obj:  # 編輯模式 - 資料已存在
            # 返回要鎖定的欄位列表
            return [
                "product_type",
                "count",
                "total_count",
                "lottery_pool",
                "prize_0_name",
                "prize_0_count",
                "prize_1_name",
                "prize_1_count",
                "prize_2_name",
                "prize_2_count",
                "prize_3_name",
                "prize_3_count",
                "prize_4_name",
                "prize_4_count",
                "prize_5_name",
                "prize_5_count",
                "prize_6_name",
                "prize_6_count",
                "prize_7_name",
                "prize_7_count",
                "prize_8_name",
                "prize_8_count",
                "prize_9_name",
                "prize_9_count",
                "prize_10_name",
                "prize_10_count",
                "prize_other_name",
                "prize_other_count",
            ]
        return []  # 新增模式 - 所有欄位可編輯
