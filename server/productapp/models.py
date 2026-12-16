from django.db import models
from django.core.exceptions import ValidationError


# Create your models here.
class Product(models.Model):
    PRODUCT_TYPES = (
        ("preorder", "預購專區"),
        ("japan", "日本一番賞"),
        ("gk", "GK 一番賞"),
        ("normal", "一般商品"),
    )

    product_name = models.CharField(verbose_name="產品名稱", max_length=100)
    description = models.TextField(verbose_name="產品描述", blank=True, null=True)
    ad_title = models.TextField(verbose_name="產品副標題", blank=True, null=True)
    is_recommended = models.CharField(
        verbose_name="推薦", max_length=10, blank=True, null=True
    )
    price_ori = models.DecimalField(
        verbose_name="價格 (原始)",
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
    )
    price = models.DecimalField(
        verbose_name="價格", max_digits=10, decimal_places=2, blank=False, null=False
    )
    product_type = models.CharField(
        verbose_name="商品類型", max_length=20, choices=PRODUCT_TYPES, default="normal"
    )
    
    jg_type = models.CharField(
        verbose_name="一番賞與GK商品分類", max_length=20, blank=True, null=True
    )
    
    count = models.IntegerField(verbose_name="實際數量", default=0)
    total_count = models.IntegerField(verbose_name="總數量 (初始)", default=0)  # ✅ 新增欄位
    
    # ✅ 移除舊的 property，改用新欄位
    @property
    def count_ori(self):
        """原始數量（回傳 total_count）"""
        return self.total_count if self.total_count > 0 else self.count

    # 新增 JSONField 儲存抽獎狀態
    lottery_pool = models.JSONField(verbose_name="抽獎池", default=dict, blank=True)

    image_1 = models.ImageField(
        verbose_name="產品圖片 1", upload_to="products/", null=True, blank=True
    )
    image_2 = models.ImageField(
        verbose_name="產品圖片 2", upload_to="products/", null=True, blank=True
    )
    image_3 = models.ImageField(
        verbose_name="產品圖片 3", upload_to="products/", null=True, blank=True
    )
    image_4 = models.ImageField(
        verbose_name="產品圖片 4", upload_to="products/", null=True, blank=True
    )
    image_5 = models.ImageField(
        verbose_name="產品圖片 5", upload_to="products/", null=True, blank=True
    )
    image_6 = models.ImageField(
        verbose_name="產品圖片 6", upload_to="products/", null=True, blank=True
    )
    image_7 = models.ImageField(
        verbose_name="產品圖片 7", upload_to="products/", null=True, blank=True
    )
    image_8 = models.ImageField(
        verbose_name="產品圖片 8", upload_to="products/", null=True, blank=True
    )
    image_9 = models.ImageField(
        verbose_name="產品圖片 9", upload_to="products/", null=True, blank=True
    )
    image_10 = models.ImageField(
        verbose_name="產品圖片 10", upload_to="products/", null=True, blank=True
    )
    image_11 = models.ImageField(
        verbose_name="產品圖片 11", upload_to="products/", null=True, blank=True
    )
    image_12 = models.ImageField(
        verbose_name="產品圖片 12", upload_to="products/", null=True, blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    prize_0_name = models.CharField(
        verbose_name="特賞名稱", max_length=100, blank=True, null=True
    )
    prize_0_count = models.IntegerField(verbose_name="特賞數量", default=0)
    prize_1_name = models.CharField(
        verbose_name="一等獎名稱", max_length=100, blank=True, null=True
    )
    prize_1_count = models.IntegerField(verbose_name="一等獎數量", default=0)
    prize_2_name = models.CharField(
        verbose_name="二等獎名稱", max_length=100, blank=True, null=True
    )
    prize_2_count = models.IntegerField(verbose_name="二等獎數量", default=0)
    prize_3_name = models.CharField(
        verbose_name="三等獎名稱", max_length=100, blank=True, null=True
    )
    prize_3_count = models.IntegerField(verbose_name="三等獎數量", default=0)
    prize_4_name = models.CharField(
        verbose_name="四等獎名稱", max_length=100, blank=True, null=True
    )
    prize_4_count = models.IntegerField(verbose_name="四等獎數量", default=0)
    prize_5_name = models.CharField(
        verbose_name="五等獎名稱", max_length=100, blank=True, null=True
    )
    prize_5_count = models.IntegerField(verbose_name="五等獎數量", default=0)
    prize_6_name = models.CharField(
        verbose_name="六等獎名稱", max_length=100, blank=True, null=True
    )
    prize_6_count = models.IntegerField(verbose_name="六等獎數量", default=0)
    prize_7_name = models.CharField(
        verbose_name="七等獎名稱", max_length=100, blank=True, null=True
    )
    prize_7_count = models.IntegerField(verbose_name="七等獎數量", default=0)
    prize_8_name = models.CharField(
        verbose_name="八等獎名稱", max_length=100, blank=True, null=True
    )
    prize_8_count = models.IntegerField(verbose_name="八等獎數量", default=0)
    prize_9_name = models.CharField(
        verbose_name="九等獎名稱", max_length=100, blank=True, null=True
    )
    prize_9_count = models.IntegerField(verbose_name="九等獎數量", default=0)
    prize_10_name = models.CharField(
        verbose_name="十等獎名稱", max_length=100, blank=True, null=True
    )
    prize_10_count = models.IntegerField(verbose_name="十等獎數量", default=0)
    prize_other_name = models.CharField(
        verbose_name="其他獎名稱", max_length=100, blank=True, null=True
    )
    prize_other_count = models.IntegerField(verbose_name="其他獎數量", default=0)

    class Meta:
        verbose_name = "產品管理"
        verbose_name_plural = "產品管理"

    def __str__(self):
        return self.product_name

    def save(self, *args, **kwargs):
        # 檢查是否為新建立的物件
        is_new = self.pk is None

        # 計算所有獎項的總數量
        total_prizes = (
            self.prize_0_count + self.prize_1_count + self.prize_2_count +
            self.prize_3_count + self.prize_4_count + self.prize_5_count +
            self.prize_6_count + self.prize_7_count + self.prize_8_count +
            self.prize_9_count + self.prize_10_count + self.prize_other_count
        )

        # ✅ 新建立時，自動設定 total_count = count
        if is_new and self.total_count == 0:
            self.total_count = self.count

        # 檢查是否需要初始化抽獎池（僅限 japan 和 gk 類型）
        should_init_pool = (
            is_new
            and self.product_type in ["japan", "gk"]
            and (not self.lottery_pool or self.lottery_pool == {})
        )

        super().save(*args, **kwargs)

        # 新建立且為一番賞類型時才初始化 lottery_pool
        if should_init_pool:
            self.lottery_pool = self._initialize_lottery_pool()
            # 使用 update_fields 避免遞迴觸發 save
            Product.objects.filter(pk=self.pk).update(lottery_pool=self.lottery_pool)

    def _initialize_lottery_pool(self):
        """
        根據各獎項數量建立抽獎池
        key: 獎項名稱_流水號 (例如: 特賞_1, 一等獎_1, 一等獎_2)
        value: False (未被抽走)
        """
        pool = {}
        serial_number = 1  # 全域流水號，確保 key 不重複

        # 獎項對應: (欄位前綴, 名稱欄位, 數量欄位)
        prize_configs = [
            ("prize_0", self.prize_0_name, self.prize_0_count),
            ("prize_1", self.prize_1_name, self.prize_1_count),
            ("prize_2", self.prize_2_name, self.prize_2_count),
            ("prize_3", self.prize_3_name, self.prize_3_count),
            ("prize_4", self.prize_4_name, self.prize_4_count),
            ("prize_5", self.prize_5_name, self.prize_5_count),
            ("prize_6", self.prize_6_name, self.prize_6_count),
            ("prize_7", self.prize_7_name, self.prize_7_count),
            ("prize_8", self.prize_8_name, self.prize_8_count),
            ("prize_9", self.prize_9_name, self.prize_9_count),
            ("prize_10", self.prize_10_name, self.prize_10_count),
            ("prize_other", self.prize_other_name, self.prize_other_count),
        ]

        for prefix, prize_name, prize_count in prize_configs:
            if prize_name and prize_count > 0:
                for i in range(1, prize_count + 1):
                    # key 格式: 獎項名稱_全域流水號 (確保唯一)
                    key = f"{prize_name}_{serial_number}"
                    pool[key] = False
                    serial_number += 1

        return pool

    def reset_lottery_pool(self):
        """重置抽獎池（將所有值設為 False）"""
        if self.product_type in ["japan", "gk"]:
            self.lottery_pool = self._initialize_lottery_pool()
            self.save(update_fields=["lottery_pool"])
