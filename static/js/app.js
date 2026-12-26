document.querySelectorAll(".alert").forEach((item) => {
  setTimeout(() => {
    item.classList.add("fade");
  }, 4500);
});
