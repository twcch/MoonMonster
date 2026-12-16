window.getCookie = function (cname) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${cname}=`);
    if (parts.length === 2) return parts.pop().split(";").shift();
};
window.setCookie = function (cname,cvalue) {
    const day = 7;
    //document.cookie = "login=1; path=/; max-age=" + 86400 * day; // 1 天
    //document.cookie = cname + "=" + cvalue + ";" + expires + ";path=/";
    document.cookie = cname+"=" + cvalue + "; path=/; max-age=" + 86400 * day;
};
window.deleteCookie = function (name) {
    document.cookie = `${name}=; path=/; max-age=0`;
};

window.test = function (name) {
    alert(name);
};
