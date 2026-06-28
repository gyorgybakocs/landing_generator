(function () {
    var navToggle = document.querySelector('[data-nav-toggle]');
    if (!navToggle) return;

    navToggle.addEventListener('click', function () {
        var expanded = this.getAttribute('aria-expanded') === 'true';
        var navbar = this.closest('.navbar');

        this.setAttribute('aria-expanded', String(!expanded));

        if (navbar) {
            if (expanded) {
                navbar.removeAttribute('data-open');
            } else {
                navbar.setAttribute('data-open', '');
            }
        }
    });
}());
