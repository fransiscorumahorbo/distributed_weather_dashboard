function toggleTimeFormat() {
  const toggle = document.getElementById("timeToggle");
  const cells = document.querySelectorAll(".hour-cell");

  cells.forEach(cell => {
    const hour = parseInt(cell.dataset.hour);
    if (toggle.checked) {
      // Zeitformat: 12-Stunden-Darstellung.
      const suffix = hour >= 12 ? "PM" : "AM";
      const displayHour = ((hour + 11) % 12 + 1);
      cell.textContent = `${displayHour} ${suffix}`;
    } else {
      // Zeitformat: 24-Stunden-Darstellung.
      cell.textContent = `${hour}:00`;
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  //Die anfängliche Stundenangabe ist bereits im HTML gesetzt.
});
