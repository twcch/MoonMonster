# 玥球人 MoonMonster

線上一番賞與模型商品電商網站。會員可以購買一般商品與預購商品，也可以用代幣抽日本一番賞和 GK 一番賞，抽中的獎品可線上申請出貨。

正式站：<https://moonmonster.tw>

## 功能

- **商品**：預購專區、一般商品、日本一番賞、GK 一番賞
- **抽賞**：依獎項數量建立抽獎池，抽獎時扣除代幣並保留紀錄
- **代幣**：以綠界付款儲值（1 代幣 = 新台幣 1 元），或輸入序號兌換
- **會員**：註冊、登入、修改資料與密碼，查詢訂單、獲獎與代幣紀錄
- **訂單**：購物車結帳、獎品兌換出貨
- **後台**：管理商品、訂單、會員、兌換序號、FAQ 與網站設定

## 技術

| 項目 | 使用技術 |
| --- | --- |
| 後端 | Django 5.2 以上、django-jazzmin、django-cors-headers、WhiteNoise |
| 前端 | HTML、Vue 3（CDN）、jQuery、Bootstrap 5 |
| 資料庫 | SQLite |
| 金流 | 綠界 ECPay |

前端不需要建置，頁面由 Django 直接提供。

## 專案結構

```text
MoonMonster/
├── client/             前端
│   ├── html/           頁面，檔名含 _ori、_bak、_bk 者為舊版備份
│   ├── css/
│   ├── js/             vue_common.js 為共用導覽列，vue_member.js 為會員選單
│   └── carasol/        Owl Carousel
├── public/             圖片與後台上傳的檔案（MEDIA_ROOT）
└── server/             Django 專案
    ├── core/           設定與路由
    ├── baseapp/        網站設定、FAQ
    ├── userapp/        會員、代幣交易、兌換序號、抽獎紀錄
    ├── productapp/     商品、抽獎、獎品兌換
    ├── orderapp/       訂單
    ├── paymentapp/     綠界金流
    ├── templates/      後台首頁樣板
    └── staticfiles/    collectstatic 的輸出，請勿直接修改
```

## 快速開始

需要 Python 3.10 以上，建議使用 3.12。

```bash
cd server
python -m venv .venv
source .venv/bin/activate        # Windows：.venv\Scripts\activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- 網站：<http://localhost:8000/>
- 後台：<http://localhost:8000/cp/>

第一次使用請先到後台填寫「網站設定」，前台的網站名稱、Logo、輪播圖、運費與條款都由此讀取。

若本機以 http 無法登入後台，請將 `SESSION_COOKIE_SECURE` 與 `CSRF_COOKIE_SECURE` 暫時改為 `False`。

## 設定

設定集中在 `server/core/settings.py`，目前未使用環境變數。

| 設定 | 說明 |
| --- | --- |
| `SECRET_KEY`、`DEBUG`、`ALLOWED_HOSTS` | Django 基本設定 |
| `DATABASES` | 預設為 `server/db.sqlite3` |
| `CORS_ALLOWED_ORIGINS`、`CSRF_TRUSTED_ORIGINS` | 允許的前端來源 |
| `SITE_URL` | 網站公開網址，用來組成綠界的回傳網址 |
| `ECPAY_MERCHANT_ID`、`ECPAY_HASH_KEY`、`ECPAY_HASH_IV` | 綠界商店參數，預設為測試環境 |
| `ECPAY_PAYMENT_URL` | 綠界付款網址，預設為測試環境 |

## 主要流程

### 抽賞

1. 在後台新增類型為「日本一番賞」或「GK 一番賞」的商品，填寫各獎項的名稱與數量。「實際數量」應等於獎項數量的總和。
2. 儲存時系統自動建立抽獎池。建立後，商品類型、數量與獎項即鎖定，無法在後台修改。
3. 會員抽獎時扣除「價格 × 抽數」的代幣，並寫入抽獎紀錄與代幣交易紀錄。
4. 會員在「獲獎紀錄」選擇獎品並填寫收件資料，系統建立出貨訂單。

### 付款

1. 前端呼叫 `/payment/topup/`（儲值）或 `/payment/order/`（結帳），取得綠界表單後送出。
2. 綠界以 `/payment/callback/` 通知付款結果，儲值訂單在此加上代幣。
3. 使用者經由 `/payment/return/` 回到儲值頁或訂單頁。

付款編號以 `TOPUP` 開頭為儲值，以 `ORD` 開頭為購物車訂單。

綠界必須能連到回傳網址，本機測試時請用 ngrok 之類的工具取得公開網址，並更新 `SITE_URL`。

## API

請求與回應皆為 JSON，綠界回傳的兩支除外。完整欄位請見各 app 的 `views.py`。

| 方法 | 路徑 | 說明 |
| --- | --- | --- |
| GET | `/site-settings/` | 網站設定 |
| GET | `/faqs/` | 常見問題 |
| POST | `/users/register/` | 註冊 |
| POST | `/users/login/` | 登入 |
| GET | `/users/<user_id>/` | 會員資料 |
| PUT | `/users/<user_id>/update/` | 更新資料或密碼 |
| GET | `/users/<user_id>/lottery-records/` | 獲獎紀錄，可用 `status` 篩選 |
| GET | `/users/<user_id>/topup-records/` | 儲值與序號兌換紀錄 |
| GET | `/users/<user_id>/coin-consumption/` | 代幣消費紀錄 |
| POST | `/users/redeem-code/` | 兌換序號 |
| POST | `/users/redeem-lottery/` | 兌換獎品並建立出貨訂單 |
| GET | `/products/` | 商品列表，可用 `product_type` 篩選 |
| GET | `/products/<product_id>/` | 商品明細，含獎項與抽獎池 |
| POST | `/products/draw_lottery/` | 抽獎 |
| POST | `/orders/create/` | 建立訂單，前端結帳改用 `/payment/order/` |
| GET | `/orders/user/<user_id>/` | 會員的所有訂單 |
| GET | `/orders/<order_id>/` | 訂單明細 |
| POST | `/payment/create/` | 建立一般付款 |
| POST | `/payment/topup/` | 代幣儲值 |
| POST | `/payment/order/` | 購物車結帳，同時建立訂單與付款 |
| GET | `/payment/<order_id>/status/` | 付款狀態 |
| GET | `/payment/list/` | 付款列表，可用 `user_id`、`status` 篩選 |
| POST | `/payment/callback/` | 綠界付款結果通知 |
| GET、POST | `/payment/return/` | 付款完成後導回網站 |

`product_type` 可用值：`preorder`（預購）、`normal`（一般）、`japan`（日本一番賞）、`gk`（GK 一番賞）。

## 部署

1. 更換 `SECRET_KEY`，將 `DEBUG` 設為 `False`，`ALLOWED_HOSTS` 限定為正式網域。
2. 將綠界參數與 `ECPAY_PAYMENT_URL` 換成正式環境，並確認 `SITE_URL`。
3. 執行 `python manage.py migrate` 與 `python manage.py collectstatic`。
4. 以 WSGI 伺服器執行 `core.wsgi:application`。`requirements.txt` 未包含 WSGI 伺服器，需另行安裝。
5. `DEBUG=False` 時 Django 不會提供 `/client/` 與 `/public/`，需由 Nginx 等網頁伺服器對應到專案的 `client/` 與 `public/` 資料夾。
