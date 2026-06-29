(function () {
    document.querySelectorAll('[data-accordion]').forEach(function (accordion) {
        accordion.addEventListener('click', function (e) {
            var trigger = e.target.closest('.accordion-trigger');
            if (!trigger) return;

            var item = trigger.closest('[data-accordion-item]');
            if (!item) return;

            var body = item.querySelector('.accordion-body');
            var expanded = trigger.getAttribute('aria-expanded') === 'true';

            accordion.querySelectorAll('.accordion-trigger').forEach(function (t) {
                t.setAttribute('aria-expanded', 'false');
            });
            accordion.querySelectorAll('.accordion-body').forEach(function (b) {
                b.hidden = true;
            });

            if (!expanded) {
                trigger.setAttribute('aria-expanded', 'true');
                body.hidden = false;
            }
        });
    });
}());
