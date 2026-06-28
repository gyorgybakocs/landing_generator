(function () {
    var accordion = document.querySelector('[data-accordion]');
    if (!accordion) return;

    accordion.addEventListener('click', function (e) {
        var trigger = e.target.closest('.accordion-trigger');
        if (!trigger) return;

        var item = trigger.closest('[data-accordion-item]');
        var body = item.querySelector('.accordion-body');
        var expanded = trigger.getAttribute('aria-expanded') === 'true';

        accordion.querySelectorAll('[data-accordion-item]').forEach(function (el) {
            el.querySelector('.accordion-trigger').setAttribute('aria-expanded', 'false');
            el.querySelector('.accordion-body').hidden = true;
        });

        if (!expanded) {
            trigger.setAttribute('aria-expanded', 'true');
            body.hidden = false;
        }
    });
}());
