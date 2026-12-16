 /*
 $.ajax({
            url: '/site-settings',
            method: 'GET',
            dataType: 'json',
            success: (data) => {
                console.log(data)
               
            },
            error: (xhr) => {
                console.error(xhr.responseText)
            }
        })
*/
//**************navbar***************//

const navbars = [
    {
        title: "預購專區",
        link: "preOrder.html"
    },
    {
        title: "一般商品",
        link: "normal.html"
    },
    {
        title: "日本一番賞",
        link: "japan.html"
    },
    {
        title: "GK一番賞",
        link: "gk.html"
    },
    // {
    //     title: "購買代幣",
    //     link: "member_coin.html"
    // },
];
const navbar_img = "logo.png";
const navbarSection = {
    template: `
    <section id="menu">
        <nav class="navbar  navbar-expand-lg  px-4 fixed-top bg-light border-bottom"><!--透明模糊 blur-box -->
            <div class="d-block ms-5"></div>

            <a class="navbar-brand " href="index.html">
                <img class="img-fluid  navbar-h" :src="\`/public/img/\${navbar_img}\`" >
            </a>

            <button class="navbar-toggler " style="color:white;background: rgba(0,0,0,0.5); margin-right: 3%;"
                type="button" data-bs-toggle="offcanvas" data-bs-target="#navbarOffcanvasLg"
                aria-controls="navbarOffcanvasLg" aria-label="Toggle navigation">
                <i class="fa-solid fa-bars"></i>
            </button>
            <div class="offcanvas offcanvas-end " tabindex="-1" id="navbarOffcanvasLg"
                aria-labelledby="navbarOffcanvasLgLabel">
                <div class="offcanvas-header bg-dark text-light">
                    <h2 class="offcanvas-title" id="offcanvasNavbarLabel">選單</h2>
                    <button type="button" class="btn-close btn-close-white" data-bs-dismiss="offcanvas"
                        aria-label="Close"></button>
                </div>

                <div class="row mt-5">

                    <div class="col-lg-6">
                        <ul class="navbar-nav  flex-grow-1 pe-3">

                            <li  v-for="item in navbars" class="nav-item  mx-3">
                                <a class="nav-link2 " :href="item.link" :title="item.title"  rel="noopener noreferrer">
                                    {{item.title}}
                                </a>
                            </li>
                           
                        </ul>
                    </div>

                    
                    <div v-if="isLogin" class="col-lg-6">
                        <ul class="navbar-nav  justify-content-end flex-grow-1 pe-3">
                        
                            <li class="nav-item position-relative mx-3 bubble-father">
                                <a class="nav-link2 " href="member_manager.html" title="您好" target="" rel="noopener noreferrer">
                                    <i class="fa-regular fa-user"></i>
                                    您好,
                                    <span class="color_1">{{user.name}}</span>
                                </a>
                                
                                
                                <div class="bubble-down " >
                                    <div class="arrow "></div>
                                    <ul class="navbar-nav  d-block text-center font-20 bubble-menu" >
                                        <li v-for="(item,key) in menu_list" :class="key!=0?'mt-3':''" class="nav-item">
                                            <a class="nav-link3" :href="item.link">{{item.title}}</a>
                                        </li>
                                        
                                    </ul>  
                                </div>
                                
                            </li>
                             <li v-for="(item,key) in menu_list" class="nav-item ms-5 d-block d-md-none">
                                <a class="nav-link2" :href="item.link"  rel="noopener noreferrer">
                                   
                                    {{item.title}}
                                    
                                </a>
                            </li>
                            

                            <li class="nav-item mx-3">
                                <a class="nav-link2" href="member_coin.html" title="代幣" target="" rel="noopener noreferrer">
                                    <i class="fa-solid fa-coins"></i>
                                    <span class="color_1">{{user.coin}}</span>
                                    代幣
                                </a>
                            </li>
                            
                            <li class="nav-item  mx-3">
                                <a class="nav-link2" href="cart.html" title="購物車" target="" rel="noopener noreferrer">
                                    <i class="bi bi-cart"></i>
                                    <div class="text-light  p-1 font-18 text-center cart-pill">{{cart_num}}</div>
                                    購物車
                                </a>
                            </li>
                            <a class="btn btn-danger ms-3 " href="javascript:void(0)" @click="logout">登出</a>
                        </ul>
                    </div>

                    <div v-else class="col-lg-6">
                        <ul class="navbar-nav  justify-content-end flex-grow-1 pe-3">
                            <li class="nav-item   border-end border-dark ">
                                <a class="nav-link2" href="login.html" title="會員登入" target="" rel="noopener noreferrer" @click="login()">
                                    <i class="fa-regular fa-user"></i>
                                    <span>會員登入</span>
                                </a>
                            </li>

                            <li class="nav-item ms-1 ">
                            <a class="nav-link2" href="register.html" title="註冊" target="" rel="noopener noreferrer">
                                 註冊
                            </a>

                            </li>
                            <li class="nav-item  ms-5 ">
                                <a class="nav-link2" href="cart.html" title="購物車" target="" rel="noopener noreferrer">
                                    <i class="bi bi-cart"></i>
                                    購物車
                                </a>
                            </li>
                         </ul>
                    </div>

                </div>

            </div>
            </div>
        </nav>
    </section>
           
                
            `,


    data() {
        return {
            navbars: navbars,
            navbar_img: navbar_img,
            isLogin: false,
            user: { name: '', coin:'' },
            cart_num: 0,
            menu_list:menu_list //來自 vue_member.js
        }
    },
    methods: {
        getCookie: window.getCookie,
        deleteCookie:window.deleteCookie,
        logout(){
            this.isLogin = false;
            this.deleteCookie("login");
            this.deleteCookie("u_id");
            window.location.href="index.html";
        },
    },
    mounted() {
    // ✅ 一進頁面檢查 cookie 決定登入狀態
    const loginStatus = window.getCookie("login");
    const vm=this;
    if (loginStatus == "1") {
     
       $.ajax({
            url: 'users/'+window.getCookie("u_id")+'/',
            method: 'GET',
            contentType: 'application/json',  // 送 JSON
            dataType: 'json',
            success: function (data) {
                
                if(data.message=='User found'){
                    vm.isLogin = true;
                    vm.user.name = data.data.last_name+data.data.first_name;
                    vm.user.coin = data.data.point;   
                    let uid=window.getCookie("u_id");
                    const cart_id = `cart_${uid}`;
                    let cart = JSON.parse(localStorage.getItem(cart_id)).items
                    vm.cart_num=cart.length;
                }
            },
            error: function (xhr, status, err) {
                console.error('錯誤：', xhr.responseText);
               
            }
        });     
    }
  }

}
//**************banner***************//

const BannerSection = {
    template: `
            <section id="banner" style="margin-top: 110px;">
        <div id="carouselExampleIndicators" class="carousel slide">
            <div class="carousel-indicators">
                <button v-for="(item,key) in banner" type="button" data-bs-target="#carouselExampleIndicators" :data-bs-slide-to="\`\${key}\`" :class="{'active':key==0}"
                    aria-current="true" aria-label="Slide 1"></button>
                
            </div>
            <div class="carousel-inner "><!--圓角 border-0 rounded-2-->
                <div v-for="(item,key) in banner" class="carousel-item " :class="{'active':key==0}">
                     <img :src="item" class="d-block w-100" alt="...">
                </div>
               
            </div>
            <button class="banner-btn-prev" type="button" data-bs-target="#carouselExampleIndicators"
                data-bs-slide="prev">
                <span aria-hidden="true">
                    <div class="circle-blue">
                        <i class="carousel-control-prev-icon p-center" aria-hidden="true"></i>
                    </div>

                </span>
                <span class="visually-hidden">Previous</span>
            </button>

            <button class="banner-btn-next" type="button" data-bs-target="#carouselExampleIndicators"
                data-bs-slide="next">


                <span aria-hidden="true">
                    <div class="circle-blue ">
                        <i class="carousel-control-next-icon p-center" aria-hidden="true"></i>
                    </div>

                </span>
                <span class="visually-hidden">Next</span>
            </button>
        </div>
    </section>
                
            `,


    data() {
        return {
            banner: []
        }
    },
    mounted() {
        $.ajax({
            url: '/site-settings',
            method: 'GET',
            dataType: 'json',
            success: (data) => { //function(data)會改變this的指向，改指ajax物件，而非vue
                data.data.banners.forEach(img => {
                    if(img!=null){
                        this.banner.push(img)
                    }    
                });
                console.log(this.banner)
               
            },
            error: (xhr) => {
                console.error(xhr.responseText)
            }
        })
    }

}

//**************fixed***************//
const fixeds = [
    // {
    //     img: "btn_charge.png",
    //     link: "member_coin.html"
    // },
]
const goTop_img = "btn_gototop.png"
const FixedSection = {
    template:
        `
    <div class="fixed-icon">
        <a v-for="(item,key) in fixeds" :href="\`\${item.link}\`">
            <img :src="\`/public/img/\${item.img}\`" >
        </a>
        
        <a href="javascript:void(0)" onclick="GoTop()">
            <img :src="\`/public/img/\${goTop_img}\`" >
        </a>

    </div>
                
     `,


    data() {
        return {
            fixeds: fixeds,
            goTop_img : "btn_gototop.png"

        }
    },
    mounted() {
        $.ajax({
            url: '/site-settings',
            method: 'GET',
            dataType: 'json',
            success: (data) => { //function(data)會改變this的指向，改指ajax物件，而非vue
                this.fixeds.push(
                    {
                        img: "btn_line.png",
                        link: "https://line.me/R/ti/p/@"+data.data.line_id
                    }
                )
            },
            error: (xhr) => {
                console.error(xhr.responseText)
            }
        })
    }

}

//**************路徑***************//


//**************carasol***************//






const app = Vue.createApp({})
app.component('navbar-section', navbarSection)
app.component('banner-section', BannerSection)
app.component('fixed-section', FixedSection)
app.mount('#common')
