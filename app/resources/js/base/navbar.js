(function () {
    var navToggle = document.querySelector('[data-nav-toggle]');
    if (!navToggle) return;

    var navbar = navToggle.closest('.navbar');

    navToggle.addEventListener('click', function () {
        var expanded = this.getAttribute('aria-expanded') === 'true';
        this.setAttribute('aria-expanded', String(!expanded));
        if (navbar) navbar.toggleAttribute('data-open');
    });

    document.addEventListener('click', function (e) {
        if (navbar && navbar.hasAttribute('data-open') && !navbar.contains(e.target)) {
            navbar.removeAttribute('data-open');
            navToggle.setAttribute('aria-expanded', 'false');
        }
    });
}());
