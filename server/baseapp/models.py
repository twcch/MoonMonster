from django.db import models
from django.core.exceptions import ValidationError


class SiteSettings(models.Model):
    """網站全局設定 (單例模式)"""

    # 基本資訊
    site_name = models.CharField(verbose_name="網站名稱", max_length=100)
    site_name_en = models.CharField(verbose_name="網站名稱 (英文)", max_length=100)
    site_logo = models.ImageField(verbose_name="網站Logo", upload_to="site/")
    site_logo_footer = models.ImageField(verbose_name="網站Logo (頁尾)", upload_to="site/")
    url = models.URLField(verbose_name="網站網址")
    
    site_description = models.TextField(verbose_name="網站描述", blank=True)

    # 公司資訊
    company_name = models.CharField(verbose_name="公司名稱", max_length=200)
    company_tax_id = models.CharField(verbose_name="統一編號", max_length=20)
    contact_address = models.CharField(verbose_name="公司地址")
    contact_phone = models.CharField(verbose_name="客服電話")
    contact_email = models.EmailField(verbose_name="客服信箱")
    business_hours = models.CharField(verbose_name="營業時間", max_length=200)
    
    # 社群媒體
    line_id = models.CharField(verbose_name="官方 LINE ID", max_length=100)
    instagram_handle = models.CharField(verbose_name="官方 Instagram 帳號", max_length=100)
    facebook_page = models.URLField(verbose_name="官方 Facebook 專頁")

    # 營運設定
    g_shipping_fee = models.DecimalField(
        verbose_name="基本運費 (NTD)",
        max_digits=10,
        decimal_places=2,
        default=120.00,
        help_text="訂單未達免運門檻時所收取的運費",
    )

    announcement = models.TextField(verbose_name="公告", blank=True, help_text="首頁顯示的公告內容")
    service_terms = models.TextField(verbose_name="服務條款", blank=True, help_text="網站的服務條款內容")
    private_policy = models.TextField(verbose_name="隱私政策", blank=True, help_text="網站的隱私政策內容")
    trade_intro = models.TextField(verbose_name="交易說明", blank=True, help_text="網站的交易說明內容")

    po_things_to_notes = models.TextField(
        verbose_name="預購商品注意事項",
        help_text="預購商品注意事項",
        blank=True,
        null=True,
    )

    po_things_to_notes_img = models.ImageField(
        verbose_name="預購商品注意事項 (圖片)",
        upload_to="products/",
        blank=True,
        null=True,
    )

    po_order_ins_img = models.ImageField(
        verbose_name="預購商品下單須知 (圖片)",
        upload_to="products/",
        blank=True,
        null=True,
    )

    g_things_to_notes = models.TextField(
        verbose_name="一般商品注意事項",
        help_text="一般商品注意事項",
        blank=True,
        null=True,
    )

    g_things_to_notes_img = models.ImageField(
        verbose_name="一般商品注意事項 (圖片)",
        upload_to="products/",
        blank=True,
        null=True,
    )

    g_order_ins_img = models.ImageField(
        verbose_name="一般商品下單須知 (圖片)",
        upload_to="products/",
        blank=True,
        null=True,
    )

    jp_things_to_notes = models.TextField(
        verbose_name="日本一番賞注意事項",
        help_text="日本一番賞注意事項",
        blank=True,
        null=True,
    )

    jp_order_ins = models.TextField(
        verbose_name="日本一番賞下單須知",
        help_text="日本一番賞下單須知",
        blank=True,
        null=True,
    )

    gk_things_to_notes = models.TextField(
        verbose_name="GK商品注意事項",
        help_text="GK商品注意事項",
        blank=True,
        null=True,
    )

    gk_order_ins = models.TextField(
        verbose_name="GK商品下單須知",
        help_text="GK商品下單須知",
        blank=True,
        null=True,
    )
    
    # 輪播圖
    banner_1 = models.ImageField(
        verbose_name="輪播圖1", upload_to="banners/", blank=True, null=True
    )
    banner_2 = models.ImageField(
        verbose_name="輪播圖2", upload_to="banners/", blank=True, null=True
    )
    banner_3 = models.ImageField(
        verbose_name="輪播圖3", upload_to="banners/", blank=True, null=True
    )
    banner_4 = models.ImageField(
        verbose_name="輪播圖4", upload_to="banners/", blank=True, null=True
    )
    banner_5 = models.ImageField(
        verbose_name="輪播圖5", upload_to="banners/", blank=True, null=True
    )

    # 其他設定
    created_at = models.DateTimeField(verbose_name="建立時間", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="更新時間", auto_now=True)

    class Meta:
        verbose_name = "網站設定"
        verbose_name_plural = "網站設定"

    def save(self, *args, **kwargs):
        """確保只能有一筆資料"""
        if not self.pk and SiteSettings.objects.exists():
            raise ValidationError("只能有一筆網站設定資料,請編輯現有設定")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        """防止刪除"""
        raise ValidationError("無法刪除網站設定")

    def __str__(self):
        return self.site_name

    @classmethod
    def load(cls):
        """載入網站設定 (如果不存在則建立預設值)"""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

class FAQ(models.Model):
    """常見問題"""
    
    question = models.TextField(verbose_name="問題", help_text="輸入常見問題")
    answer = models.TextField(verbose_name="解答", help_text="輸入問題的解答")
    
    order = models.IntegerField(
        verbose_name="排序",
        default=0,
        help_text="數字越小越靠前顯示"
    )
    
    is_active = models.BooleanField(
        verbose_name="是否啟用",
        default=True,
        help_text="停用後將不會在前端顯示"
    )
    
    created_at = models.DateTimeField(verbose_name="建立時間", auto_now_add=True)
    updated_at = models.DateTimeField(verbose_name="更新時間", auto_now=True)
    
    class Meta:
        verbose_name = "常見問題"
        verbose_name_plural = "常見問題"
        ordering = ['order', '-created_at']
    
    def __str__(self):
        return f"{self.question[:50]}..."
