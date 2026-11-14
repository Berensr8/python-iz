// Terminal colour codes (ANSI SGR, e.g. "\x1b[1;34m") in program output, as a terminal would show them.
// Only bold, underline and the 16 foreground colours are drawn; other escape sequences are swallowed
// the way a terminal swallows them, and a style that is never reset stays on until the output ends.

export type AnsiStyle = { bold: boolean; underline: boolean; color: string | null };
export type AnsiSegment = AnsiStyle & { text: string };

const COLORS: Record<number, string> = {
  30: "#64748b", 31: "#f87171", 32: "#4ade80", 33: "#facc15", 34: "#60a5fa", 35: "#e879f9", 36: "#22d3ee", 37: "#e2e8f0",
  90: "#94a3b8", 91: "#fca5a5", 92: "#86efac", 93: "#fde047", 94: "#93c5fd", 95: "#f0abfc", 96: "#67e8f9", 97: "#ffffff",
};

const PLAIN: AnsiStyle = { bold: false, underline: false, color: null };

function applyCodes(style: AnsiStyle, params: string): AnsiStyle {
  let next = { ...style };
  for (const part of params === "" ? ["0"] : params.split(";")) {
    const code = Number(part === "" ? 0 : part);
    if (code === 0) next = { ...PLAIN };
    else if (code === 1) next.bold = true;
    else if (code === 22) next.bold = false;
    else if (code === 4) next.underline = true;
    else if (code === 24) next.underline = false;
    else if (code === 39) next.color = null;
    else if (COLORS[code]) next.color = COLORS[code];
  }
  return next;
}

export function hasAnsi(text: string) {
  return text.includes("\x1b");
}

export function parseAnsi(text: string): AnsiSegment[] {
  const segments: AnsiSegment[] = [];
  let style = { ...PLAIN };
  let buffer = "";
  const flush = () => { if (buffer) segments.push({ ...style, text: buffer }); buffer = ""; };
  for (let i = 0; i < text.length; i++) {
    if (text[i] !== "\x1b") { buffer += text[i]; continue; }
    flush();
    if (text[i + 1] === "[") {
      // CSI: ESC [ parameters final-byte. Only "m" (style) changes anything.
      let end = i + 2;
      while (end < text.length && !/[@-~]/.test(text[end])) end++;
      if (text[end] === "m") style = applyCodes(style, text.slice(i + 2, end));
      i = end;
    } else {
      // Other escapes: ESC, any intermediate bytes (space to "/"), then one final byte ("0" to "~").
      // A terminal swallows the whole sequence, so in "\033,a" both the comma and the "a" vanish;
      // a new ESC cuts the sequence short and starts its own.
      let end = i + 1;
      while (end < text.length && text[end] >= " " && text[end] <= "/") end++;
      if (end < text.length && text[end] >= "0" && text[end] <= "~") i = end;
      else i = end - 1;
    }
  }
  flush();
  return segments;
}

/** Output text with the escape characters removed, as it reads on screen. */
export function stripAnsi(text: string) {
  return parseAnsi(text).map(segment => segment.text).join("");
}
