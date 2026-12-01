/* ============================================================
   2RTK 内容页语言切换（与首页共用同一份语言偏好）

   约定
   ----
   - 每个内容页成对存在：/rtk-base/ 与 /rtk-base/en/
   - <html> 上带 data-lang="zh|en" 与 data-alt-path="对侧语言路径"
   - 偏好写进 localStorage['2rtk-lang']，与首页 index.html 用的是同一个键，
     因此在任何一页切换，首页与其余内容页都会跟着走
   - 尚未翻译的页面 data-alt-path 为空：按钮改为回首页（首页支持双语），
     并对英文读者显示一条「本页暂无英文版」的提示，避免把人卡在中文页里

   页面 <head> 里还有一段内联脚本负责首次进入时的跳转，
   那一步必须在渲染前完成，不能等到这里的 defer 脚本
   ============================================================ */
(function () {
  'use strict';

  var STORE_KEY = '2rtk-lang';
  var root = document.documentElement;
  var lang = root.getAttribute('data-lang') === 'en' ? 'en' : 'zh';
  var altPath = root.getAttribute('data-alt-path') || '';

  /* site.js 里的目录、复制按钮、灯箱提示按当前语言取词 */
  window.__2rtkStrings = lang === 'en'
    ? {
        toc: 'On this page',
        copy: 'Copy',
        copied: 'Copied',
        copyFail: 'Copy failed',
        lightboxTip: 'Click anywhere to close'
      }
    : {
        toc: '本页目录',
        copy: '复制',
        copied: '已复制',
        copyFail: '复制失败',
        lightboxTip: '点击任意位置关闭'
      };

  window.__2rtkLang = lang;

  function save(next) {
    try { localStorage.setItem(STORE_KEY, next); } catch (e) { /* 隐私模式忽略 */ }
  }

  function stored() {
    try { return localStorage.getItem(STORE_KEY); } catch (e) { return null; }
  }

  var btn = document.getElementById('langSwitch');
  if (!btn) return;

  btn.textContent = lang === 'en' ? '中文' : 'EN';
  btn.setAttribute('aria-label', lang === 'en' ? 'Switch to Chinese' : 'Switch to English');
  btn.setAttribute('title', lang === 'en' ? 'Switch to Chinese' : 'Switch to English');

  btn.addEventListener('click', function () {
    var next = lang === 'en' ? 'zh' : 'en';
    save(next);
    /* 对侧页面不存在（尚未翻译）：回首页，首页两种语言都支持 */
    var target = altPath || '/';
    window.location.href = target + (altPath ? window.location.hash : '');
  });

  /* 英文读者落在未翻译页面时给一条提示，并说明按钮作用 */
  if (!altPath && (lang === 'zh')) {
    var pref = stored();
    var browserZh = (navigator.language || 'en').toLowerCase().indexOf('zh') === 0;
    var wantsEnglish = pref === 'en' || (!pref && !browserZh);
    if (wantsEnglish) {
      var bar = document.createElement('div');
      bar.className = 'lang-notice';
      bar.innerHTML = 'This page is not translated yet. The rest of the site is available in English — '
        + 'use the <b>EN</b> button above to go to the English home page.';
      var main = document.querySelector('main');
      if (main) main.insertBefore(bar, main.firstChild);
    }
  }
})();
