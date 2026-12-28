(() => {
    "use strict";

    const get = id => document.getElementById(id);

    const buttons = [
        get("static-button"),
        get("animation-button"),
        get("apply-display-mode"),
        get("restore-display")
    ];

    const feedback = get("display-command-feedback");

    let busy = false;

    function report(message, style = "") {
        feedback.textContent = message;
        feedback.className = `command-feedback ${style}`;
    }

    async function api(path, options = {}) {
        const response = await fetch(path, {
            cache: "no-store",
            signal: AbortSignal.timeout(5000),
            ...options
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || `HTTP ${response.status}`);
        }

        return data;
    }

    async function execute(action, value) {
        if (busy) return;

        busy = true;
        buttons.forEach(b => b.disabled = true);

        report("SUBMITTING COMMAND", "pending");

        try {
            const command = await api("/api/commands", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({action, value})
            });

            const deadline = Date.now() + 240000;

            while (Date.now() < deadline) {
                const history = await api("/api/commands");
                const entry = history.find(c => c.id === command.id);

                if (entry) {
                    report(
                        `COMMAND #${entry.id}: ${entry.status}`,
                        "pending"
                    );

                    if (entry.status === "SENT") {
                        report("DISPLAY TRANSFERRED", "success");
                        return;
                    }

                    if (["FAILED", "EXPIRED", "INTERRUPTED"]
                        .includes(entry.status)) {
                        throw new Error(entry.result || entry.status);
                    }
                }

                await new Promise(r => setTimeout(r, 1000));
            }

            throw new Error("Command confirmation timeout");

        } catch (error) {
            report(error.message, "error");
        } finally {
            busy = false;
            buttons.forEach(b => b.disabled = false);
        }
    }

    let selected = 0;
    let touched = false;
    let initialized = false;

    buttons.forEach(button => {
        button.type = "button";
        button.disabled = false;
    });

    function select(value) {
        selected = value;
        touched = true;
        report((value ? "ANIMATED" : "STATIC") + " SELECTED // APPLY MODE");
    }

    buttons[0].addEventListener("click", () => select(0));
    buttons[1].addEventListener("click", () => select(1));
    buttons[2].onclick = () => execute("animation", selected);
    buttons[3].onclick = () => execute("restore", 1);

    async function poll() {
        try {
            const display = await api("/api/display");
            get("physical-mode").textContent = display.playback || "UNKNOWN";

            if (!initialized) {
                initialized = true;
                if (!touched && !busy) {
                    buttons[display.animation ? 1 : 0].click();
                    report("CONTROLS READY", "success");
                }
            }
        } catch {
            get("physical-mode").textContent = "UNKNOWN";
        } finally {
            setTimeout(poll, 2000);
        }
    }

    poll();
})();
