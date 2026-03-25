(() => {
  const form = document.getElementById("feedbackForm");
  if (!form) return;

  form.addEventListener("submit", (e) => {
    const name = form.querySelector('input[name="name"]')?.value?.trim();
    const email = form.querySelector('input[name="email"]')?.value?.trim();
    const rating = form.querySelector('select[name="rating"]')?.value?.trim();
    const comments = form.querySelector('textarea[name="comments"]')?.value?.trim();

    if (!name || !email || !rating || !comments) {
      e.preventDefault();
      alert("Please complete all fields before submitting.");
      return;
    }

    const r = Number(rating);
    if (!Number.isInteger(r) || r < 1 || r > 5) {
      e.preventDefault();
      alert("Rating must be between 1 and 5.");
    }
  });
})();

