(function () {
    var container = document.querySelector('[data-pricing-toggle]');
    if (!container) return;

    var switchBtn = container.querySelector('.toggle-switch');
    if (!switchBtn) return;

    switchBtn.addEventListener('click', function () {
        var annual = this.getAttribute('aria-checked') === 'true';
        this.setAttribute('aria-checked', String(!annual));
        document.querySelectorAll('[data-price-monthly]').forEach(function (el) {
            el.hidden = !annual;
        });
        document.querySelectorAll('[data-price-annual]').forEach(function (el) {
            el.hidden = annual;
        });
    });
}());
