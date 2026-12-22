// Keep the map canvas mounted. Its camera, cutaway and comparison stay intact.
const link = document.getElementById('roster');
const root = document.getElementById('character-panel').shadowRoot;

// Older browsers and modified clicks still follow the standalone link.
if (root) {
    const panel = root.querySelector('dialog');
    const back = root.getElementById('return');
    // Loading a pose can disable the focused control. Keep shortcuts away
    // from the map's window handler even when focus falls back to the body.
    document.addEventListener('keydown', event => {
        if (panel.open) event.stopPropagation();
    });
    function syncPanel() {
        const place = history.state?.roster;
        if (!place) return panel.close();
        back.textContent = `‹ ${place}`;
        panel.showModal();
        import('./viewer.js').catch(error => {
            root.querySelector('output').textContent = 'Could not open the roster. Reload to try again.';
            console.error(error);
        });
    }

    link.setAttribute('aria-haspopup', 'dialog');
    link.onclick = e => {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        if (!history.state?.roster) {
            const place = document.getElementById('name')?.textContent || 'Mega-Primus';
            history.pushState({...history.state, roster: place}, '');
        }
        syncPanel();
    };
    back.onclick = () => panel.close();
    panel.onclose = () => {
        // A browser Back already left the roster entry. Only dismissals inside
        // the page (return button, Escape or backdrop) need to traverse it.
        if (!panel.open && history.state?.roster) history.back();
    };
    window.addEventListener('popstate', syncPanel);
    // Forward can reopen an older roster entry after Ground replaced its map hash.
    window.addEventListener('hashchange', event => {
        const place = document.getElementById('name')?.textContent;
        if (!history.state?.roster || !place) return;
        history.replaceState({...history.state, roster: place}, '', event.oldURL);
        back.textContent = `‹ ${place}`;
    });
    syncPanel();
}
