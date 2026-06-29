(function () {
    var gallery = document.querySelector('[data-gallery]');
    if (!gallery) return;

    var items = gallery.querySelectorAll('.gallery-item img');
    if (!items.length) return;

    var overlay = document.createElement('div');
    overlay.className = 'gallery-overlay';
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('role', 'dialog');
    overlay.hidden = true;

    var img = document.createElement('img');
    img.className = 'gallery-overlay-img';

    var closeBtn = document.createElement('button');
    closeBtn.className = 'gallery-overlay-close';
    closeBtn.setAttribute('aria-label', 'Bezárás');
    closeBtn.textContent = '×';

    overlay.appendChild(closeBtn);
    overlay.appendChild(img);
    document.body.appendChild(overlay);

    function open(src, alt) {
        img.src = src;
        img.alt = alt || '';
        overlay.hidden = false;
        document.body.style.overflow = 'hidden';
        closeBtn.focus();
    }

    function close() {
        overlay.hidden = true;
        document.body.style.overflow = '';
    }

    items.forEach(function (item) {
        item.style.cursor = 'zoom-in';
        item.addEventListener('click', function () {
            open(this.src, this.alt);
        });
    });

    closeBtn.addEventListener('click', close);
    overlay.addEventListener('click', function (e) {
        if (e.target === overlay) close();
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && !overlay.hidden) close();
    });
}());
