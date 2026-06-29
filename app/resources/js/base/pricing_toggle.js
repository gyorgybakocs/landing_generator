(function () {
    document.querySelectorAll('[data-pricing-toggle]').forEach(function (container) {
        var switchBtn = container.querySelector('.toggle-switch');
        if (!switchBtn) return;

        var section = container.closest('section') || document.body;

        switchBtn.addEventListener('click', function () {
            var toAnnual = this.getAttribute('aria-checked') !== 'true';
            this.setAttribute('aria-checked', String(toAnnual));

            section.querySelectorAll('.pricing-amount[data-price-monthly]').forEach(function (el) {
                el.textContent = el.getAttribute(toAnnual ? 'data-price-annual' : 'data-price-monthly');
            });

            section.querySelectorAll('.pricing-period[data-period-monthly]').forEach(function (el) {
                el.textContent = el.getAttribute(toAnnual ? 'data-period-annual' : 'data-period-monthly');
            });

            section.querySelectorAll('.pricing-note[data-note-monthly]').forEach(function (el) {
                el.textContent = el.getAttribute(toAnnual ? 'data-note-annual' : 'data-note-monthly');
            });

            section.querySelectorAll('.pricing-original[data-original-price-annual]').forEach(function (el) {
                if (!el.getAttribute('data-original-price-monthly')) {
                    el.setAttribute('data-original-price-monthly', el.textContent);
                }
                el.textContent = el.getAttribute(toAnnual ? 'data-original-price-annual' : 'data-original-price-monthly');
            });
        });
    });
}());
