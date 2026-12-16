
//**************footer***************//
//const footer_logo="footer_logo.png";
const footer_items=[
    {
        title:"交易說明",
        link:"deal.html"
    },
    {
        title:"常見問題",
        link:"qa.html"
    },
    {
        title:"聯絡我們",
        link:"contact.html"
    },
    {
        title:"服務條款",
        link:"service.html"
    },
    {
        title:"隱私權政策",
        link:"privacy.html"
    },
]
const footer={
    template: 
    `
    <section id="contact" class="mt-5 bg-gray " style="margin-top: 40px;">

        <div class="row d-flex justify-content-center">
            <div class="col-10">
                <div class="row ">
                    <div class="col-lg-2">
                        <img class="img-fluid" :src="footer_logo">
                    </div>
                    <div class="col-lg-8 mb-5">
                        <div class="row h-50 d-flex align-items-end font-bold-black ">
                            <div v-for="(item,key) in footer_items" class="col-12 col-lg-2  text-center " :class="key !=0?'border-lg-start':''">
                                <a class="nav-link2" :href=\`\${item.link}\`>{{item.title}}</a> 
                            </div>
                        </div>
                        <div class="row h-50 mt-4 d-flex align-items-end ">
                            <div v-for="item in contacts" class="col-lg-6">
                                {{item}}
                            </div>
                        </div>

                    </div>
                    <div class="col-lg-2 d-flex align-items-center justify-content-center ">
                        <a :href="facebook_page">
                            <div class="position-relative black-cirlce-80">
                                <i class="fa-brands fa-facebook-f display-5 p-center text-light"></i>
                            </div>
                        </a>
                        <a :href="instagram_handle">
                            <div class="position-relative black-cirlce-80 ms-5">
                                <i class="bi bi-instagram display-5 p-center text-light"></i>
                            </div>
                        </a>
                    </div>
                </div>
            </div>

        </div>
    </section>
                
     `,
  
            
    data() {
        return {
                footer_logo:"",
                footer_items:footer_items,
                contacts:[],
                facebook_page:"",
                instagram_handle:"",

            }
    },
    mounted() {
        $.ajax({
            url: '/site-settings',
            method: 'GET',
            dataType: 'json',
            success: (data) => { //function(data)會改變this的指向，改指ajax物件，而非vue
                this.footer_logo=data.data.site_logo_footer;
                this.contacts=[
                    "公司名稱:"+data.data.company_name,
                    "客服電話:"+data.data.contact_phone,
                    "營業時間:"+data.data.business_hours,
                    "統一編號:"+data.data.company_tax_id,
                    "客服信箱:"+data.data.contact_email,
                    "公司地址:"+data.data.contact_address
                ]
                this.facebook_page=data.data.facebook_page
                this.instagram_handle=data.data.instagram_handle
               
            },
            error: (xhr) => {
                console.error(xhr.responseText)
            }
        })
    }
        
}

const footer_app = Vue.createApp({})
footer_app.component('footer-section', footer)
footer_app.mount('#footer')