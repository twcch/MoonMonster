from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.utils.html import format_html
from .models import SiteSettings, FAQ


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """網站設定 Admin"""

    fieldsets = (
        (
            "基本資訊",
            {
                "fields": (
                    "site_name",
                    "site_name_en",
                    "url",
                    "site_description",
                )
            },
        ),
        (
            "公司資訊",
            {
                "fields": (
                    "company_name",
                    "company_tax_id",
                    "contact_address",
                    "contact_phone",
                    "contact_email",
                    "business_hours",
                    "line_id",
                    "instagram_handle",
                    "facebook_page",
                )
            },
        ),
        (
            "圖片設定",
            {
                "fields": (
                    ("site_logo", "logo_preview"),
                    ("site_logo_footer", "site_logo_footer_preview"),
                    ("banner_1", "banner_1_preview"),
                    ("banner_2", "banner_2_preview"),
                    ("banner_3", "banner_3_preview"),
                    ("banner_4", "banner_4_preview"),
                    ("banner_5", "banner_5_preview"),
                ),
                "description": "輪播圖設定 (建議圖片尺寸: 1920x600 px)"
            },
        ),
        (
            "營運設定",
            {
                "fields": (
                    "g_shipping_fee",
                    "announcement",
                    "service_terms",
                    "private_policy",
                    "trade_intro",
                )
            },
        ),
        (
            "商品提醒設定",
            {
                "fields": (
                    "po_things_to_notes",
                    ("po_things_to_notes_img", "po_things_to_notes_img_preview"),
                    ("po_order_ins_img", "po_order_ins_img_preview"),
                    "g_things_to_notes",
                    ("g_things_to_notes_img", "g_things_to_notes_img_preview"),
                    ("g_order_ins_img", "g_order_ins_img_preview"),
                    "jp_things_to_notes",
                    "jp_order_ins",
                    "gk_things_to_notes",
                    "gk_order_ins",
                )
            },
        ),
        (
            "其他資訊",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",)
            }
        ),
    )

    list_display = ("site_name", "site_name_en", "contact_phone", "updated_at")
    
    readonly_fields = (
        "created_at", 
        "updated_at", 
        "logo_preview",
        "site_logo_footer_preview",
        "banner_1_preview",
        "banner_2_preview",
        "banner_3_preview",
        "banner_4_preview",
        "banner_5_preview",
        "po_things_to_notes_img_preview",
        "po_order_ins_img_preview",
        "g_things_to_notes_img_preview",
        "g_order_ins_img_preview",
    )

    def logo_preview(self, obj):
        """Logo 預覽"""
        if obj.site_logo:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 200px;" />',
                obj.site_logo.url
            )
        return "未上傳"
    
    logo_preview.short_description = "Logo 預覽"

    def site_logo_footer_preview(self, obj):
        """頁尾 Logo 預覽"""
        if obj.site_logo_footer:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 200px;" />',
                obj.site_logo_footer.url
            )
        return "未上傳"
    
    site_logo_footer_preview.short_description = "Logo (頁尾) 預覽"

    def banner_1_preview(self, obj):
        """輪播圖1預覽"""
        if obj.banner_1:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.banner_1.url
            )
        return "未上傳"
    banner_1_preview.short_description = "預覽"

    def banner_2_preview(self, obj):
        """輪播圖2預覽"""
        if obj.banner_2:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.banner_2.url
            )
        return "未上傳"
    banner_2_preview.short_description = "預覽"

    def banner_3_preview(self, obj):
        """輪播圖3預覽"""
        if obj.banner_3:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.banner_3.url
            )
        return "未上傳"
    banner_3_preview.short_description = "預覽"

    def banner_4_preview(self, obj):
        """輪播圖4預覽"""
        if obj.banner_4:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.banner_4.url
            )
        return "未上傳"
    banner_4_preview.short_description = "預覽"

    def banner_5_preview(self, obj):
        """輪播圖5預覽"""
        if obj.banner_5:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.banner_5.url
            )
        return "未上傳"
    banner_5_preview.short_description = "預覽"

    def po_things_to_notes_img_preview(self, obj):
        """預購商品注意事項圖片預覽"""
        if obj.po_things_to_notes_img:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.po_things_to_notes_img.url
            )
        return "未上傳"
    po_things_to_notes_img_preview.short_description = "預覽"

    def po_order_ins_img_preview(self, obj):
        """預購商品下單須知圖片預覽"""
        if obj.po_order_ins_img:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.po_order_ins_img.url
            )
        return "未上傳"
    po_order_ins_img_preview.short_description = "預覽"

    def g_things_to_notes_img_preview(self, obj):
        """一般商品注意事項圖片預覽"""
        if obj.g_things_to_notes_img:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.g_things_to_notes_img.url
            )
        return "未上傳"
    g_things_to_notes_img_preview.short_description = "預覽"

    def g_order_ins_img_preview(self, obj):
        """一般商品下單須知圖片預覽"""
        if obj.g_order_ins_img:
            return format_html(
                '<img src="{}" style="max-height: 100px; max-width: 300px;" />',
                obj.g_order_ins_img.url
            )
        return "未上傳"
    g_order_ins_img_preview.short_description = "預覽"

    def has_add_permission(self, request):
        """如果已有設定,禁止新增"""
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """禁止刪除"""
        return False

    def changelist_view(self, request, extra_context=None):
        """如果已有設定,直接跳轉到編輯頁面"""
        if SiteSettings.objects.exists():
            obj = SiteSettings.objects.first()
            return self.change_view(request, str(obj.pk), "", extra_context)
        return super().changelist_view(request, extra_context)

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    """常見問題 Admin"""
    
    list_display = ('question_preview', 'is_active', 'order', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('question', 'answer')
    list_editable = ('is_active', 'order')
    
    fieldsets = (
        (
            "問題與解答",
            {
                "fields": (
                    "question",
                    "answer",
                )
            },
        ),
        (
            "顯示設定",
            {
                "fields": (
                    "order",
                    "is_active",
                )
            },
        ),
    )
    
    def question_preview(self, obj):
        """顯示問題預覽（前50字）"""
        return obj.question[:50] + "..." if len(obj.question) > 50 else obj.question
    question_preview.short_description = "問題"

LogEntry._meta.verbose_name = "操作日誌"
LogEntry._meta.verbose_name_plural = "操作日誌"

@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    """管理員操作日誌"""

    list_display = (
        "action_time",
        "user_link",
        "content_type",
        "object_repr_display",
        "action_flag_display",
        "change_message_display",
    )
    list_filter = ("action_flag", "content_type", "user", "action_time")
    search_fields = ("object_repr", "change_message", "user__username")
    readonly_fields = (
        "action_time",
        "user",
        "content_type",
        "object_id",
        "object_repr",
        "action_flag",
        "change_message",
    )
    ordering = ("-action_time",)
    date_hierarchy = "action_time"
    
    list_per_page = 50
    
    def has_add_permission(self, request):
        """禁止手動新增日誌"""
        return False
    
    def has_change_permission(self, request, obj=None):
        """禁止修改日誌"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """只有超級管理員可以刪除日誌"""
        return request.user.is_superuser
    
    def user_link(self, obj):
        """顯示操作使用者（帶連結）"""
        if obj.user:
            return format_html(
                '<a href="/cp/userapp/customeruser/{}/change/">{}</a>',
                obj.user.id,
                obj.user.username
            )
        return "-"
    user_link.short_description = "操作人員"
    user_link.admin_order_field = "user"
    
    def action_flag_display(self, obj):
        """顯示操作類型（帶顏色標籤）"""
        from django.contrib.admin.models import ADDITION, CHANGE, DELETION
        
        if obj.action_flag == ADDITION:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px;">新增</span>'
            )
        elif obj.action_flag == CHANGE:
            return format_html(
                '<span style="background: #ffc107; color: #212529; padding: 3px 8px; border-radius: 4px; font-size: 11px;">修改</span>'
            )
        elif obj.action_flag == DELETION:
            return format_html(
                '<span style="background: #dc3545; color: white; padding: 3px 8px; border-radius: 4px; font-size: 11px;">刪除</span>'
            )
        return obj.action_flag
    action_flag_display.short_description = "操作類型"
    action_flag_display.admin_order_field = "action_flag"
    
    def object_repr_display(self, obj):
        """顯示操作對象（限制長度）"""
        text = obj.object_repr
        if len(text) > 50:
            return text[:50] + "..."
        return text
    object_repr_display.short_description = "操作對象"
    
    def change_message_display(self, obj):
        """顯示變更內容"""
        message = obj.get_change_message()
        if not message:
            return "-"
        if len(message) > 100:
            return message[:100] + "..."
        return message
    change_message_display.short_description = "變更內容"
