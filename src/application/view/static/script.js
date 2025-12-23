async function searchCities() {
  const query = document.getElementById("cityInput").value;
  const list = document.getElementById("suggestions");
  list.innerHTML = "";

  if (query.length < 2) return;

  try {
    const response = await fetch(`/autocomplete?q=${encodeURIComponent(query)}`);
    const data = await response.json();

    data.forEach(item => {
      const div = document.createElement("div");
      div.innerText = `${item.city}, ${item.country}`;
      div.onclick = () => selectCity(item.city, item.country);
      list.appendChild(div);
    });
  } catch (err) {
    console.error("Autocomplete failed:", err);
  }
}

function selectCity(city, country) {
  document.getElementById("cityInput").value = `${city}, ${country}`;
  document.getElementById("countryInput").value = country;
  document.getElementById("suggestions").innerHTML = "";
}

function submitForm() {
  const input = document.getElementById("cityInput").value;
  const parts = input.split(", ");
  const city = parts[0];
  const country = parts[1] || document.getElementById("countryInput").value;

  if (!city || !country) {
    alert("Please select a city from the list.");
    return;
  }

  window.location.href = `/weather?city=${encodeURIComponent(city)}&country=${encodeURIComponent(country)}`;
}
