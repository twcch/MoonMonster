
//**************member menu***************//
const img = "boy.jpg";
const menu_list = [
    {
        title: "購買代幣",
        link: "member_coin.html"
    },
    {
        title: "會員管理",
        link: "member_manager.html"
    },
    {
        title: "消費紀錄",
        link: "member_consume.html"
    },
    {
        title: "訂單紀錄",
        link: "member_order.html"
    },
    {
        title: "序號兌換",
        link: "member_change.html"
    },
    {
        title: "獲獎紀錄",
        link: "member_lottery.html"
    },
]
const menu = {
    template:
        `
    <div class="row">
            <div class="col-12 d-flex justify-content-center mb-5">
                <div class="border position-relative member-box" >
                    <div class="border position-absolute member-head" style="background-image: url('/public/img/`+ img + `');"></div >
                                
                        <div class="position-absolute text-center member-body">
                            <h2>{{name}}</h2>
                            <div class="font-bold-black font-24 mt-3">
                                <i class="fa-solid fa-coins"></i>
                                <span class="color_1">{{coin}}</span>
                                <span>代幣</span>
                            </div>
                        </div>
                           
                    </div>
                </div>
                    
                <div v-for="(item,key) in menu_list" class="col-12  text-center py-3">
                    <a :class="current_member_page==key?'color_1':'blue-light-hover'" class="a-none  font-bold-black font-20 " :href="item.link">{{item.title}}</a>
                </div>
            </div>  
        </div>
                
     `,


    data() {
        return {
            name: "",
            coin: 0,
            img: img,
            menu_list: menu_list,
            current_member_page:current_member_page
        }
    },
    methods: {
        getCookie: window.getCookie,
    }, mounted() {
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
                    vm.name = data.data.last_name+data.data.first_name;
                    vm.coin = data.data.point;   
                }
            },
            error: function (xhr, status, err) {
                console.error('錯誤：', xhr.responseText);
               
            }
        });     
    }
    }

}

const member_app = Vue.createApp({})
member_app.component('menu-section', menu)
member_app.mount('#member')
