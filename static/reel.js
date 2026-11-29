(function () {
  var reel = document.querySelector(".reel");
  var track = document.querySelector(".reel-track");
  if (!reel || !track) return;
  var slides = Array.prototype.slice.call(track.children);
  var dots = Array.prototype.slice.call(document.querySelectorAll(".reel-dot"));
  var prev = document.querySelector(".reel-prev");
  var next = document.querySelector(".reel-next");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var delay = 6000;
  var locked = false;
  var accumulated = 0;
  var timer = 0;

  function index() {
    var width = track.clientWidth || 1;
    return Math.max(0, Math.min(slides.length - 1, Math.round(track.scrollLeft / width)));
  }

  function go(i) {
    var nextIndex = (i + slides.length) % slides.length;
    track.scrollTo({
      left: nextIndex * track.clientWidth,
      behavior: reduce ? "auto" : "smooth",
    });
  }

  function paint() {
    var current = index();
    dots.forEach(function (dot, n) {
      if (n === current) dot.setAttribute("aria-current", "true");
      else dot.removeAttribute("aria-current");
    });
  }

  function holding() {
    return document.hidden;
  }

  function arm() {
    clearTimeout(timer);
    if (reduce || holding()) return;
    timer = setTimeout(function () {
      go(index() + 1);
      arm();
    }, delay);
  }

  prev.addEventListener("click", function () { go(index() - 1); arm(); });
  next.addEventListener("click", function () { go(index() + 1); arm(); });
  dots.forEach(function (dot, n) {
    dot.addEventListener("click", function () { go(n); arm(); });
  });
  track.addEventListener("scroll", function () { window.requestAnimationFrame(paint); }, { passive: true });
  track.addEventListener("keydown", function (event) {
    if (event.key === "ArrowRight") { event.preventDefault(); go(index() + 1); arm(); }
    if (event.key === "ArrowLeft") { event.preventDefault(); go(index() - 1); arm(); }
  });

  reel.addEventListener("wheel", function (event) {
    var delta = Math.abs(event.deltaY) >= Math.abs(event.deltaX) ? event.deltaY : event.deltaX;
    if (!delta) return;
    var dir = delta > 0 ? 1 : -1;
    var target = index() + dir;
    if (target < 0 || target >= slides.length) return;
    event.preventDefault();
    if (locked) return;
    accumulated += delta;
    if (Math.abs(accumulated) < 40) return;
    accumulated = 0;
    locked = true;
    var left = target * track.clientWidth;
    window.setTimeout(function () {
      track.scrollTo({ left: left, behavior: "instant" });
    }, 40);
    arm();
    setTimeout(function () { locked = false; accumulated = 0; }, 700);
  }, { passive: false });

  document.addEventListener("visibilitychange", arm);
  paint();
  arm();
})();
