(function () {
    var accordion = document.querySelector('[data-accordion]');
    if (!accordion) return;

    accordion.addEventListener('click', function (e) {
        var trigger = e.target.closest('[data-accordion-item] .accordion-item__trigger');
        if (!trigger) return;

        var item = trigger.closest('[data-accordion-item]');
        var body = item.querySelector('.accordion-item__body');
        var expanded = trigger.getAttribute('aria-expanded') === 'true';

        accordion.querySelectorAll('[data-accordion-item]').forEach(function (el) {
            el.querySelector('.accordion-item__trigger').setAttribute('aria-expanded', 'false');
            el.querySelector('.accordion-item__body').hidden = true;
        });

        if (!expanded) {
            trigger.setAttribute('aria-expanded', 'true');
            body.hidden = false;
        }
    });
}());
