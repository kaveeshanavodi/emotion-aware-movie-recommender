const API_BASE = "http://127.0.0.1:8000";

const movieInput = document.getElementById("movie");
const movieList = document.getElementById("movie-list");
const moodSelect = document.getElementById("mood");
const topNInput = document.getElementById("topN");
const recommendBtn = document.getElementById("recommendBtn");
const resultsContainer = document.getElementById("resultsContainer");
const statusText = document.getElementById("statusText");

async function loadMovies() {
  try {
    statusText.textContent = "Loading movie titles...";
    const response = await fetch(`${API_BASE}/movies`);
    const data = await response.json();

    movieList.innerHTML = "";
    data.movies.forEach(title => {
      const option = document.createElement("option");
      option.value = title;
      movieList.appendChild(option);
    });

    statusText.textContent = "Movie titles loaded.";
  } catch (error) {
    statusText.textContent = "Failed to load movie titles.";
    console.error(error);
  }
}

function renderResults(results) {
  resultsContainer.innerHTML = "";

  if (!results || results.length === 0) {
    resultsContainer.innerHTML = `<div class="error">No recommendations found.</div>`;
    return;
  }

  results.forEach(movie => {
    const card = document.createElement("div");
    card.className = "card";

    card.innerHTML = `
      <h3>${movie.title}</h3>
      <div class="meta">
        ⭐ Rating: ${movie.vote_average} |
        ⏱ Runtime: ${movie.runtime ?? "N/A"} min |
        📅 Release: ${movie.release_date ?? "N/A"}
      </div>
      <div class="reason"><strong>Why recommended:</strong> ${movie.reason}</div>
    `;

    resultsContainer.appendChild(card);
  });
}

async function getRecommendations() {
  const title = movieInput.value.trim();
  const mood = moodSelect.value;
  const topN = topNInput.value;

  if (!title) {
    resultsContainer.innerHTML = `<div class="error">Please enter a movie title.</div>`;
    return;
  }

  try {
    statusText.textContent = "Getting recommendations...";
    resultsContainer.innerHTML = "";

    const url = `${API_BASE}/recommend?title=${encodeURIComponent(title)}&mood=${encodeURIComponent(mood)}&top_n=${encodeURIComponent(topN)}`;

    const response = await fetch(url);
    const data = await response.json();

    if (data.error) {
      resultsContainer.innerHTML = `<div class="error">${data.error}</div>`;
      statusText.textContent = "Request completed with an error.";
      return;
    }

    renderResults(data.results);
    statusText.textContent = `Showing recommendations for "${title}" (${mood}).`;
  } catch (error) {
    resultsContainer.innerHTML = `<div class="error">Failed to fetch recommendations.</div>`;
    statusText.textContent = "Request failed.";
    console.error(error);
  }
}

recommendBtn.addEventListener("click", getRecommendations);

loadMovies();