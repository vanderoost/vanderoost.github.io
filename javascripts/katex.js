document$.subscribe(({ body }) => {
  for (const el of body.querySelectorAll(".arithmatex")) {
    renderMathInElement(el, {
      delimiters: [
        { left: "\\(", right: "\\)", display: false },
        { left: "\\[", right: "\\]", display: true },
      ],
      // Taller rows in matrices and aligned equations, whose default spacing
      // crams superscripted terms like w_0^{0,1} together. One value for the
      // whole site; a single row can still be spaced with \\[0.5em].
      macros: { "\\arraystretch": "1.5" },
    });
  }
});
