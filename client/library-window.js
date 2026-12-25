/* library-window.js: the library in a window of its own (package 33d; `library.html`), started. A
 * file and not a script in the page: the pages' own rule lets no script written in a page run
 * (`page_rule`, freesail/ui/guard.py). */
(function () {
  "use strict";
  var pane = new window.LibraryPane(document.getElementById("library-panel"), { popped: true });
  pane.openHash(location.hash);
  window.addEventListener("hashchange", function () {
    pane.openHash(location.hash);
  });
})();
