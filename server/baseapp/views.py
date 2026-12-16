from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import SiteSettings, FAQ

@csrf_exempt
@require_http_methods(["GET"])
def get_site_settings(request):
    """
    取得網站全局設定
    GET /site-settings/
    """
    try:
        settings = SiteSettings.load()

        data = {
            "site_name": settings.site_name,
            "site_name_en": settings.site_name_en,
            "url": settings.url,
            "site_logo": settings.site_logo.url if settings.site_logo else None,
            "site_logo_footer": settings.site_logo_footer.url if settings.site_logo_footer else None,
            "site_description": settings.site_description,
            "contact_phone": settings.contact_phone,
            "contact_email": settings.contact_email,
            "contact_address": settings.contact_address,
            "business_hours": settings.business_hours,
            "company_name": settings.company_name,
            "company_tax_id": settings.company_tax_id,
            "line_id": settings.line_id,
            "instagram_handle": settings.instagram_handle,
            "facebook_page": settings.facebook_page,
            "service_terms": settings.service_terms,
            "private_policy": settings.private_policy,
            "trade_intro": settings.trade_intro,
            "banners": [
                settings.banner_1.url if settings.banner_1 else None,
                settings.banner_2.url if settings.banner_2 else None,
                settings.banner_3.url if settings.banner_3 else None,
                settings.banner_4.url if settings.banner_4 else None,
                settings.banner_5.url if settings.banner_5 else None,
            ],
            "announcement": settings.announcement,
            "g_shipping_fee": str(settings.g_shipping_fee) if settings.g_shipping_fee else None,
            

            # 預購商品設定
            "po_things_to_notes": settings.po_things_to_notes,
            "po_things_to_notes_img": settings.po_things_to_notes_img.url if settings.po_things_to_notes_img else None,
            "po_order_ins_img": settings.po_order_ins_img.url if settings.po_order_ins_img else None,
            
            # 一般商品設定
            "g_things_to_notes": settings.g_things_to_notes,
            "g_things_to_notes_img": settings.g_things_to_notes_img.url if settings.g_things_to_notes_img else None,
            "g_order_ins_img": settings.g_order_ins_img.url if settings.g_order_ins_img else None,
            
            # 日本一番賞設定
            "jp_things_to_notes": settings.jp_things_to_notes,
            "jp_order_ins": settings.jp_order_ins,
            
            # GK商品設定
            "gk_things_to_notes": settings.gk_things_to_notes,
            "gk_order_ins": settings.gk_order_ins,
            
            "created_at": settings.created_at.isoformat() if settings.created_at else None,
            "updated_at": settings.updated_at.isoformat() if settings.updated_at else None,
        }

        return JsonResponse({
            "success": True,
            "message": "Site settings retrieved successfully",
            "data": data
        }, status=200)

    except Exception as e:
        return JsonResponse({
            "error": f"Failed to retrieve site settings: {str(e)}"
        }, status=500)

@csrf_exempt
@require_http_methods(["GET"])
def get_faqs(request):
    """
    取得常見問題列表
    GET /faqs/
    
    Response:
    {
        "success": True,
        "message": "FAQs retrieved successfully",
        "count": 10,
        "data": [
            {
                "id": 1,
                "question": "付款方式有哪些？",
                "answer": "我們提供信用卡、ATM轉帳等付款方式...",
                "order": 1,
                "is_active": true,
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        ]
    }
    """
    try:
        # 查詢所有啟用的 FAQ，按照 order 排序
        faqs = FAQ.objects.filter(is_active=True).order_by('order', '-created_at')
        
        # 準備回傳資料
        faqs_list = []
        for faq in faqs:
            faqs_list.append({
                "id": faq.id,
                "question": faq.question,
                "answer": faq.answer,
                "order": faq.order,
                "is_active": faq.is_active,
                "created_at": faq.created_at.isoformat() if faq.created_at else None,
                "updated_at": faq.updated_at.isoformat() if faq.updated_at else None,
            })
        
        return JsonResponse({
            "success": True,
            "message": "FAQs retrieved successfully",
            "count": len(faqs_list),
            "data": faqs_list
        }, status=200)
    
    except Exception as e:
        return JsonResponse({
            "error": f"Failed to retrieve FAQs: {str(e)}"
        }, status=500)
