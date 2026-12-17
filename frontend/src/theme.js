export const savedTheme = () => localStorage.getItem("theme") || "dark";

export function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("theme", theme);
}

applyTheme(savedTheme());
