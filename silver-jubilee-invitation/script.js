const scenes = [...document.querySelectorAll(".scene")];
const dots = [...document.querySelectorAll(".nav-dot")];
const progressBar = document.getElementById("progressBar");

function setActive(index) {
  scenes.forEach((scene, i) => scene.classList.toggle("active", i === index));
  dots.forEach((dot, i) => dot.classList.toggle("selected", i === index));
  progressBar.style.width = `${((index + 1) / scenes.length) * 100}%`;
}
const observer = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) setActive(scenes.indexOf(entry.target));
  });
}, { threshold: 0.55 });
scenes.forEach(scene => observer.observe(scene));

dots.forEach(dot => dot.addEventListener("click", () => {
  document.getElementById(dot.dataset.target).scrollIntoView({ behavior: "smooth" });
}));
document.getElementById("replayButton").addEventListener("click", () => {
  document.getElementById("scene-1").scrollIntoView({ behavior: "smooth" });
});

// Sound is intentionally off by default. The toggle communicates that no audio file
// has been supplied; add a licensed instrumental file before enabling playback.
const soundToggle = document.getElementById("soundToggle");
soundToggle.addEventListener("click", () => {
  soundToggle.title = "No music file has been added yet";
  soundToggle.querySelector("span").textContent = "No audio";
});

setActive(0);
