function toggleTimeFormat() {
  const toggle = document.getElementById("timeToggle");
  const cells = document.querySelectorAll(".hour-cell");

  cells.forEach(cell => {
    const hour = parseInt(cell.dataset.hour);
    if (toggle.checked) {
      // 12-hour format
      const suffix = hour >= 12 ? "PM" : "AM";
      const displayHour = ((hour + 11) % 12 + 1);
      cell.textContent = `${displayHour} ${suffix}`;
    } else {
      // 24-hour format
      cell.textContent = `${hour}:00`;
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  // initial data-hour is already set in HTML
});
