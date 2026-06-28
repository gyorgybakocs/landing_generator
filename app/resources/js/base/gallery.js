(function () {
    var gallery = document.querySelector('[data-gallery].gallery__slider');
    if (!gallery) return;

    var items = gallery.querySelectorAll('.gallery__item');
    var current = 0;

    function show(index) {
        items.forEach(function (el, i) { el.hidden = i !== index; });
    }

    var prev = document.createElement('button');
    prev.textContent = '‹';
    prev.className = 'gallery__prev';
    prev.addEventListener('click', function () {
        current = (current - 1 + items.length) % items.length;
        show(current);
    });

    var next = document.createElement('button');
    next.textContent = '›';
    next.className = 'gallery__next';
    next.addEventListener('click', function () {
        current = (current + 1) % items.length;
        show(current);
    });

    gallery.appendChild(prev);
    gallery.appendChild(next);
    show(0);
}());
