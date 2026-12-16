"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from baseapp.views import get_site_settings, get_faqs
from userapp.views import user_login, user_logout, user_register, get_user, update_user, get_user_lottery_records, redeem_code, get_user_topup_records, get_user_coin_consumption_records
from productapp.views import get_product, get_products, create_product, update_product, delete_product, draw_lottery, redeem_lottery
from orderapp.views import create_order, get_user_orders, get_order
from paymentapp.views import create_payment, payment_callback, payment_return, get_payment_status, list_payments, create_coin_topup, create_order_payment

from django.views.generic import TemplateView

urlpatterns = [
    # 靜態頁面
    path("", TemplateView.as_view(template_name="index.html"), name="home"),
    path("index.html", TemplateView.as_view(template_name="index.html"), name="home"),
    path("login.html", TemplateView.as_view(template_name="login.html"), name="login"),
    path("register.html", TemplateView.as_view(template_name="register.html"), name="register"),
    path("member_manager.html", TemplateView.as_view(template_name="member_manager.html"), name="member_manager"),
    path("member_coin.html", TemplateView.as_view(template_name="member_coin.html"), name="member_coin"),
    path("member_consume.html", TemplateView.as_view(template_name="member_consume.html"), name="member_consume"),
    path("member_order.html", TemplateView.as_view(template_name="member_order.html"), name="member_order"),
    path("member_change.html", TemplateView.as_view(template_name="member_change.html"), name="member_change"),
    path("member_lottery.html", TemplateView.as_view(template_name="member_lottery.html"), name="member_change"),
    path("change_pwd.html", TemplateView.as_view(template_name="change_pwd.html"), name="change_pwd"),
    path("cart.html", TemplateView.as_view(template_name="cart.html"), name="cart"),
    path("cart2.html", TemplateView.as_view(template_name="cart2.html"), name="cart"),
    path("cart3.html", TemplateView.as_view(template_name="cart3.html"), name="cart"),
    path("japan.html", TemplateView.as_view(template_name="japan.html"), name="japan"),
    path("jp_detail.html", TemplateView.as_view(template_name="jp_detail.html"), name="jp_detail"),
    path("preOrder.html", TemplateView.as_view(template_name="preOrder.html"), name="preOrder"),
    path("normal.html", TemplateView.as_view(template_name="normal.html"), name="normal"),
    path("normal_detail.html", TemplateView.as_view(template_name="normal_detail.html"), name="normal_detail"),
    path("gk.html", TemplateView.as_view(template_name="gk.html"), name="gk"),
    path("pd_detail.html", TemplateView.as_view(template_name="pd_detail.html"), name="pd_detail"),
    path("deal.html", TemplateView.as_view(template_name="deal.html"), name="deal"),
    path("qa.html", TemplateView.as_view(template_name="qa.html"), name="qa"),
    path("contact.html", TemplateView.as_view(template_name="contact.html"), name="contact"),
    path("service.html", TemplateView.as_view(template_name="service.html"), name="service"),
    path("privacy.html", TemplateView.as_view(template_name="privacy.html"), name="privacy"),
    path("payment_demo.html", TemplateView.as_view(template_name="payment_demo.html"), name="payment_demo"),
    path("gk_detail.html", TemplateView.as_view(template_name="gk_detail.html"), name="gk_detail"),
    
    # Admin URLs
    path("cp/", admin.site.urls),
    # Base App URLs (網站全局設定)
    path("site-settings/", get_site_settings, name="site_settings"),
    path("faqs/", get_faqs, name="get_faqs"),
    # User URLs
    path("users/login/", user_login, name="user_login"),
    # -path("users/logout/", user_logout, name="user_logout"),
    path("users/register/", user_register, name="user_register"),
    path("users/<int:user_id>/", get_user, name="get_user"),
    path("users/<int:user_id>/update/", update_user, name="update_user"),
    path("users/<int:user_id>/lottery-records/", get_user_lottery_records, name="get_user_lottery_records"),
    path("users/redeem-lottery/", redeem_lottery, name="redeem_lottery"),
    path("users/redeem-code/", redeem_code, name="redeem_code"),
    path("users/<int:user_id>/topup-records/", get_user_topup_records, name="get_user_topup_records"),
    path("users/<int:user_id>/coin-consumption/", get_user_coin_consumption_records, name="get_user_coin_consumption_records"),
    # Product URLs
    path("products/<int:product_id>/", get_product, name="get_product"),
    path("products/", get_products, name="get_products"),
    path("products/draw_lottery/", draw_lottery, name="draw_lottery"),
    # -path("products/create/", create_product, name="create_product"),
    # -path("products/<int:product_id>/", update_product, name="update_product"),
    # -path("products/<int:product_id>/", delete_product, name="delete_product"),
    # Order URLs
    path("orders/create/", create_order, name="create_order"),
    path("orders/user/<int:user_id>/", get_user_orders, name="get_user_orders"),
    path("orders/<int:order_id>/", get_order, name="get_order"),
    # Payment URLs
    path("payment/create/", create_payment, name="create_payment"),
    path("payment/topup/", create_coin_topup, name="create_coin_topup"),  # 新增
    path("payment/callback/", payment_callback, name="payment_callback"),
    path("payment/return/", payment_return, name="payment_return"),
    path("payment/<str:order_id>/status/", get_payment_status, name="get_payment_status"),
    path("payment/list/", list_payments, name="list_payments"),
    path("payment/order/", create_order_payment, name="create_order_payment"),  # 新增
]

# 加入這一段，讓開發伺服器可以服務上傳的媒體檔案
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static('/client/', document_root=settings.BASE_DIR.parent / 'client')
