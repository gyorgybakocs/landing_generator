(function () {
    var el = document.querySelector('[data-countdown]');
    if (!el) return;

    var deadline = new Date(el.getAttribute('data-countdown')).getTime();
    var days    = el.querySelector('[data-countdown-days]');
    var hours   = el.querySelector('[data-countdown-hours]');
    var minutes = el.querySelector('[data-countdown-minutes]');
    var seconds = el.querySelector('[data-countdown-seconds]');

    function pad(n) { return n < 10 ? '0' + n : String(n); }

    function tick() {
        var diff = deadline - Date.now();
        if (diff <= 0) {
            days.textContent = hours.textContent = minutes.textContent = seconds.textContent = '00';
            return;
        }
        days.textContent    = pad(Math.floor(diff / 86400000));
        hours.textContent   = pad(Math.floor((diff % 86400000) / 3600000));
        minutes.textContent = pad(Math.floor((diff % 3600000) / 60000));
        seconds.textContent = pad(Math.floor((diff % 60000) / 1000));
    }

    tick();
    setInterval(tick, 1000);
}());
