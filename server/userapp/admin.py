from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomerUser
from .models import LotteryRecord

# 調整介面
admin.site.site_header = "玥球人管理後台"  # 左上角標題
admin.site.site_title = "玥球人後台"  # 瀏覽器標籤頁標題
admin.site.index_title = "歡迎使用玥球人管理系統"  # 首頁標題

from .models import CustomerUser, LotteryRecord, RedemptionCode, RedemptionHistory, CoinTransaction
from django.utils.html import format_html

@admin.register(RedemptionCode)
class RedemptionCodeAdmin(admin.ModelAdmin):
    """兌換序號管理介面"""
    list_display = ("code", "point_amount", "usage_display", "valid_period", "is_active_display", "created_at")
    list_filter = ("is_active", "created_at", "valid_from", "valid_until")
    search_fields = ("code",)
    readonly_fields = ("code", "current_usage", "created_at", "created_by")
    ordering = ("-created_at",)
    
    fieldsets = (
        ("序號資訊", {
            "fields": ("code", "point_amount", "is_active")
        }),
        ("使用限制", {
            "fields": ("max_usage", "current_usage", "valid_from", "valid_until")
        }),
        ("系統資訊", {
            "fields": ("created_at", "created_by")
        }),
    )
    
    def usage_display(self, obj):
        """顯示使用狀態"""
        percentage = (obj.current_usage / obj.max_usage * 100) if obj.max_usage > 0 else 0
        color = "green" if percentage < 80 else "orange" if percentage < 100 else "red"
        return format_html(
            '<span style="color: {};">{}/{}</span>',
            color,
            obj.current_usage,
            obj.max_usage
        )
    usage_display.short_description = "使用狀況"
    
    def valid_period(self, obj):
        """顯示有效期間"""
        return f"{obj.valid_from.strftime('%Y-%m-%d')} ~ {obj.valid_until.strftime('%Y-%m-%d')}"
    valid_period.short_description = "有效期間"
    
    def is_active_display(self, obj):
        """顯示啟用狀態"""
        if obj.is_valid():
            return format_html('<span style="color: green;">✓ 有效</span>')
        elif not obj.is_active:
            return format_html('<span style="color: gray;">✗ 已停用</span>')
        elif obj.current_usage >= obj.max_usage:
            return format_html('<span style="color: red;">✗ 已用完</span>')
        else:
            return format_html('<span style="color: orange;">✗ 已過期</span>')
    is_active_display.short_description = "狀態"
    
    def save_model(self, request, obj, form, change):
        """新增序號時自動生成唯一碼"""
        if not change:  # 新增時
            obj.code = RedemptionCode.generate_unique_code()
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(RedemptionHistory)
class RedemptionHistoryAdmin(admin.ModelAdmin):
    """兌換紀錄管理介面"""
    list_display = ("user", "code", "point_amount", "redeemed_at")
    list_filter = ("redeemed_at",)
    search_fields = ("user__username", "code__code")
    readonly_fields = ("user", "code", "point_amount", "redeemed_at")
    ordering = ("-redeemed_at",)
    
    def has_add_permission(self, request):
        """禁止手動新增兌換紀錄"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """禁止修改兌換紀錄"""
        return False

@admin.register(CustomerUser)
class CustomerUserAdmin(UserAdmin):
    """自訂使用者管理介面"""
    list_display = ("username", "email", "first_name", "last_name", "phone_number", "point", "is_active", "date_joined")
    list_filter = ("is_active", "is_staff", "date_joined")
    search_fields = ("username", "email", "first_name", "last_name", "phone_number")
    ordering = ("-date_joined",)
    
    # 繼承原本的 fieldsets 並加入自訂欄位
    fieldsets = UserAdmin.fieldsets + (
        ("額外資訊", {"fields": ("phone_number", "address", "point")}),
    )
    
    # 新增使用者時的欄位
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("額外資訊", {"fields": ("phone_number", "address", "point")}),
    )

    def get_readonly_fields(self, request, obj=None):
        """控制 is_superuser 欄位的編輯權限"""
        readonly_fields = list(super().get_readonly_fields(request, obj))
        
        # 如果當前登入的使用者不是 superuser，則鎖定 is_superuser 欄位
        if not request.user.is_superuser:
            if 'is_superuser' not in readonly_fields:
                readonly_fields.append('is_superuser')
        
        return readonly_fields

    def get_queryset(self, request):
        """過濾查詢結果：隱藏超級使用者"""
        qs = super().get_queryset(request)
        
        # 如果當前使用者不是 superuser，則過濾掉所有 superuser
        if not request.user.is_superuser:
            qs = qs.filter(is_superuser=False)
        
        return qs

@admin.register(LotteryRecord)
class LotteryRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "user", "prize_name", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("prize_key", "prize_name", "user__username", "product__product_name")

@admin.register(CoinTransaction)
class CoinTransactionAdmin(admin.ModelAdmin):
    """代幣交易紀錄管理介面"""
    list_display = ("user", "transaction_type_display", "amount", "balance_after", "description", "created_at")
    list_filter = ("transaction_type", "created_at")
    search_fields = ("user__username", "reference_id", "description")
    readonly_fields = ("user", "transaction_type", "amount", "balance_after", "description", "reference_id", "created_at")
    ordering = ("-created_at",)
    
    def transaction_type_display(self, obj):
        """顯示交易類型"""
        return obj.get_transaction_type_display()
    transaction_type_display.short_description = "交易類型"
    
    def has_add_permission(self, request):
        """禁止手動新增交易紀錄"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """禁止修改交易紀錄"""
        return False