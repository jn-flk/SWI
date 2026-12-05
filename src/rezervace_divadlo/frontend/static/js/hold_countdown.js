(function () {
  const element = document.querySelector("[data-hold-until]");
  if (!element) return;
  const time = element.querySelector(".hold__time");
  const remainingAtLoad = Number(element.dataset.holdUntil) - Number(element.dataset.now);
  const loadedAt = Date.now();

  function tick() {
    const left = Math.max(0, Math.round(remainingAtLoad - (Date.now() - loadedAt) / 1000));
    if (left === 0) {
      // On the reservation steps the hold is gone, so go back to seat selection;
      // anywhere else just drop the timer and the resume button.
      if (element.dataset.onExpiry === "redirect") {
        window.location.replace(element.dataset.expiredUrl);
      } else {
        (element.closest(".hold-bar") || element).remove();
      }
      return;
    }
    time.textContent = Math.ceil(left / 60);
    setTimeout(tick, 1000);
  }
  tick();
})();
