(function () {
    var navToggle = document.querySelector('[data-nav-toggle]');
    if (!navToggle) return;
    navToggle.addEventListener('click', function () {
        var expanded = this.getAttribute('aria-expanded') === 'true';
        this.setAttribute('aria-expanded', String(!expanded));
    });
}());
