"""The mascot: a plump grain of rice with a sprout, a screen for a face, and small hands and feet."""
FACE_PARTS = ('<g class="limb"><ellipse cx="31" cy="106" rx="8" ry="5"/><ellipse cx="53" cy="106" rx="8" ry="5"/><ellipse class="hand l" cx="7" cy="73" rx="5" ry="8.5" transform="rotate(28 7 73)"/><ellipse class="hand r" cx="77" cy="73" rx="5" ry="8.5" transform="rotate(-28 77 73)"/></g>'
  '<g class="leaf"><path class="stem" d="M39 20C39 14 40 11 42 8"/><path d="M42 9C44 1 53-3 61 0C59 8 50 13 42 9Z"/><path d="M41 11C37 4 30 2 24 5C26 12 34 15 41 11Z"/></g>'
  '<path class="body" d="M43 16C62 16 76 38 76 65C76 90 62 105 42 105C22 105 8 90 8 65C8 47 14 32 24 23C28 25 32 23 33 18C36 17 39 16 43 16Z"/>'
  '<path class="shine" d="M17 57C18 47 21 40 25 35"/>'
  '<rect class="visor" x="16" y="49" width="52" height="36" rx="17"/>'
  '<g class="eyes"><ellipse cx="30" cy="64" rx="5.6" ry="7.4"/><ellipse cx="54" cy="64" rx="5.6" ry="7.4"/><g class="spark"><circle cx="32" cy="61" r="2"/><circle cx="56" cy="61" r="2"/></g></g>'
  '<g class="cheek"><ellipse cx="23.5" cy="75" rx="4" ry="2.4"/><ellipse cx="60.5" cy="75" rx="4" ry="2.4"/></g>'
  '<path class="smile" d="M37.5 73.5Q42 78.5 46.5 73.5"/><ellipse class="mouth" cx="42" cy="75.5" rx="4.6" ry="4"/>')
FACE = '<svg viewBox="0 -4 84 116" aria-hidden="true">' + FACE_PARTS + '</svg>'
FACE_STYLE = '.body{fill:#fff}.limb{fill:#e9efe9}.leaf{fill:#8fd16a}.stem{fill:none;stroke:#8fd16a;stroke-width:3;stroke-linecap:round}.shine{fill:none;stroke:#dfe9e2;stroke-width:3.5;stroke-linecap:round}.visor{fill:#12251b}.eyes{fill:#6ff2b8}.spark{fill:#fff}.cheek{fill:#ff9fb0}.smile{fill:none;stroke:#6ff2b8;stroke-width:2.4;stroke-linecap:round}.mouth{fill:#6ff2b8}'
