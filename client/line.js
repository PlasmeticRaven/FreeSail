/* line.js: the page's line to the game, read apart from its drawing (carried fault 256).
 *
 * The page takes in and draws on one thread. While it draws nothing is read, and a browser hands a
 * page that draws without a pause its messages one or two at a time between the pictures, however
 * many have come. So a page slower to draw than the game to send fell further behind the longer
 * the clock ran, and showed the past.
 *
 * So the socket is read here, in a worker, a thread of its own that no drawing holds up. It keeps
 * what comes, in its order, and gives the page all of it at once when the page asks for more, which
 * the page does before it draws and after (`app.js`, `connect`). Nothing is left out here: what a
 * page may let go is the page's to say.
 *
 * The one file is both ends: in the page it gives `Line.open`, in the worker it is the reader. The
 * page to the worker: {url}, open the line; {ask: n}, give me what has come. The worker to the page:
 * {open: true}; {come: [the messages' text, oldest first], to: n}, at once when asked, with none in
 * it where none has come, and then as soon as one does; and {closed: true}, the last, when all that
 * came before it has been given. `n` numbers the asks, so that an answer given before a long
 * drawing and read after it is not taken for the answer to the ask made since. */
(function (root) {
  "use strict";

  /** The line read, on whichever thread this runs: `tell` is given each message to the page. */
  function reader(url, tell) {
    var ws = new WebSocket(url), come = [], ask = 0, given = false, closed = false;
    function give() {
      if (given) return; // the page has some in hand, and asks again when it has taken it in
      if (!come.length) {
        if (closed) tell({ closed: true });
        return;
      }
      var all = come;
      come = [];
      given = true;
      tell({ come: all, to: ask });
    }
    ws.onopen = function () {
      tell({ open: true });
    };
    ws.onclose = function () {
      closed = true;
      give();
    };
    ws.onmessage = function (m) {
      come.push(m.data);
      give();
    };
    return {
      ask: function (n) {
        ask = n;
        given = false;
        if (come.length || closed) give();
        else tell({ come: [], to: n });
      },
    };
  }

  if (typeof document === "undefined") {
    // the worker: one line, for as long as it holds
    var line = null;
    root.onmessage = function (m) {
      if (m.data.url) line = reader(m.data.url, root.postMessage.bind(root));
      else if (line) line.ask(m.data.ask);
    };
    return;
  }

  /** The line opened to `url`, its messages given to `heard` as above; returns {ask}. A worker
   *  that fails is a line closed: with the server down its own file does not load, and the page is
   *  to try again as it does for a line that will not open. */
  function open(url, heard) {
    var worker = new Worker("/client/line.js"), over = false;
    function closed() {
      if (over) return;
      over = true;
      worker.terminate();
      heard({ closed: true });
    }
    worker.onmessage = function (m) {
      if (m.data.closed) closed();
      else heard(m.data);
    };
    worker.onerror = closed;
    worker.postMessage({ url: url });
    return {
      ask: function (n) {
        worker.postMessage({ ask: n });
      },
    };
  }

  root.Line = { open: open };
})(typeof self !== "undefined" ? self : this);
