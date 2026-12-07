// US-13: pressing a problem's time button moves the video to that moment.
const player = document.getElementById("player");

for (const button of document.querySelectorAll("[data-start-ms]")) {
  button.addEventListener("click", () => {
    player.currentTime = Number(button.dataset.startMs) / 1000;
    player.focus();
  });
}