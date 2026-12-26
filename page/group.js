// Code colors and formulas for the group pages. Without this file the text still reads.
document.querySelectorAll("pre code[class*=language-]").forEach(c => {
  const l = c.className.match(/language-(\S+)/)[1];
  if (window.hljs && hljs.getLanguage(l)) c.innerHTML = hljs.highlight(c.textContent, {language: l}).value;
});
document.querySelectorAll(".tex").forEach(s => {
  if (window.katex) katex.render(s.textContent, s, {displayMode: s.dataset.block === "1", throwOnError: false});
});
