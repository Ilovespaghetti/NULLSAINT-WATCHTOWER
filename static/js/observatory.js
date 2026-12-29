"use strict";

const $ = id => document.getElementById(id);

let previewMode = "static";
let previewRevision = null;
let started = null;
let journalRevision = null;

function text(id, value) {
    $(id).textContent = value ?? "---";
}

function status(id, value, style) {
    const element = $(id);
    element.textContent = value;
    element.className = `status ${style}`;
}

function pad(value, digits = 2) {
    return String(value).padStart(digits, "0");
}

function updateClock() {
    text("clock", new Date().toLocaleTimeString());

    if (started === null) {
        text("uptime", "--:--:--");
        return;
    }

    const seconds = Math.max(
        0, Math.floor(Date.now() / 1000 - started)
    );

    text("uptime", [
        pad(Math.floor(seconds / 3600)),
        pad(Math.floor(seconds / 60) % 60),
        pad(seconds % 60)
    ].join(":"));
}

function refreshPreview() {
    const image = $("display-preview");

    const endpoint = previewMode === "animated"
        ? "/api/animation"
        : "/api/preview";

    image.onload = () => {
        image.hidden = false;
        $("preview-placeholder").hidden = true;
    };

    image.onerror = () => {
        image.hidden = true;
        $("preview-placeholder").hidden = false;
        text("preview-placeholder", "PREVIEW UNAVAILABLE");
    };

    image.src = `${endpoint}?t=${Date.now()}`;
}

function selectPreview(mode) {
    previewMode = mode;

    $("static-button").classList.toggle(
        "active", mode === "static"
    );

    $("animation-button").classList.toggle(
        "active", mode === "animated"
    );

    refreshPreview();
}

function updateJournal(entries) {
    const revision = JSON.stringify(entries);

    if (revision === journalRevision) return;

    journalRevision = revision;

    const output = $("journal-output");
    output.replaceChildren();

    text("event-count", `${pad(entries.length, 3)} EVENTS`);

    for (const entry of [...entries].reverse()) {
        const row = document.createElement("div");
        row.className = "log-line";

        const timestamp = document.createElement("span");
        timestamp.className = "log-time";

        timestamp.textContent = "[" +
            new Date(entry.time).toLocaleTimeString() + "]";

        const message = document.createElement("span");
        message.textContent = entry.message;

        if (/ERROR|FAILED|TIMEOUT/i.test(entry.message)) {
            message.className = "log-error";
        } else if (/RETRY|RECOVERY/i.test(entry.message)) {
            message.className = "log-warning";
        }

        row.append(timestamp, message);
        output.append(row);
    }
}

function unavailable(message) {
    started = null;
    status("system-status", message, "offline");
    status("sniffer-status", "UNKNOWN", "unknown");
    status("display-status", "UNKNOWN", "unknown");
    status("controller-status", "UNKNOWN", "unknown");

    for (const id of [
        "signatures", "tiers", "mode", "state-age"
    ]) {
        text(id, "---");
    }
}

async function poll() {
    try {
        const response = await fetch("/api/status", {
            cache: "no-store",
            signal: AbortSignal.timeout(4000)
        });

        if (!response.ok) {
            throw new Error("API unavailable");
        }

        const state = await response.json();
        const runtime = state.runtime ?? {};

        if (runtime.stale || !state.sniffer) {
            unavailable("STATE UNAVAILABLE");
            return;
        }

        const sniffer = state.sniffer;
        const display = state.display ?? {};
        const running = state.controller === "RUNNING";

        started = running ? runtime.started : null;

        status(
            "system-status",
            running ? "OPERATIONAL" : state.controller,
            running ? "online" : "offline"
        );

        text("signatures", pad(sniffer.signatures, 3));
        text("tiers", pad(sniffer.tiers));
        text("mode", sniffer.mode);

        status(
            "sniffer-status",
            running ? (sniffer.online ? "ONLINE" : "OFFLINE")
                    : "UNKNOWN",
            running ? (sniffer.online ? "online" : "offline")
                    : "unknown"
        );

        status(
            "controller-status",
            state.controller,
            running ? "online" : "offline"
        );

        const health = {
            TRANSFERRED: ["TRANSFER OK", "online"],
            TRANSMITTING: ["CONNECTING", "pending"],
            RETRYING: ["UNREACHABLE", "offline"],
            UNKNOWN: ["UNKNOWN", "unknown"]
        };

        const [label, style] = running
            ? (health[display.status] ?? health.UNKNOWN)
            : health.UNKNOWN;

        status("display-status", label, style);

        text("version", state.version);

        text(
            "state-age",
            `${runtime.age_seconds ?? "---"}s`
        );

        text(
            "last-transfer",
            display.last_transfer
                ? new Date(display.last_transfer)
                    .toLocaleTimeString()
                : "---"
        );

        updateJournal(state.journal ?? []);

        if (display.last_transfer !== previewRevision) {
            previewRevision = display.last_transfer;
            refreshPreview();
        }

    } catch (error) {
        unavailable("API DISCONNECTED");
    } finally {
        setTimeout(poll, 2000);
    }
}

$("static-button").addEventListener(
    "click", () => selectPreview("static")
);

$("animation-button").addEventListener(
    "click", () => selectPreview("animated")
);

$("refresh-button").addEventListener(
    "click", refreshPreview
);

setInterval(updateClock, 1000);
updateClock();
selectPreview("static");
poll();

// M6.3.3 // THE DIMMER

const brightnessSlider = $("brightness-slider");
const brightnessApply = $("apply-brightness");
const brightnessPresets =
    document.querySelectorAll("[data-brightness]");

function setBrightnessSelection(value) {
    brightnessSlider.value = value;
    text("brightness-value", `${value}%`);

    brightnessPresets.forEach(button => {
        button.classList.toggle(
            "active",
            Number(button.dataset.brightness) === Number(value)
        );
    });
}

function commandFeedback(message, style = "") {
    const feedback = $("command-feedback");
    feedback.textContent = message;
    feedback.className = `command-feedback ${style}`;
}

brightnessSlider.addEventListener("input", () => {
    setBrightnessSelection(brightnessSlider.value);
});

brightnessPresets.forEach(button => {
    button.addEventListener("click", () => {
        setBrightnessSelection(button.dataset.brightness);
    });
});

async function applyBrightness() {
    const value = Number(brightnessSlider.value);

    brightnessApply.disabled = true;
    brightnessSlider.disabled = true;
    brightnessPresets.forEach(b => b.disabled = true);

    commandFeedback("TRANSMITTING COMMAND...", "pending");

    try {
        const response = await fetch("/api/commands", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                action: "brightness",
                value
            }),
            signal: AbortSignal.timeout(5000)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Command rejected");
        }

        const deadline = Date.now() + 150000;

        while (Date.now() < deadline) {
            await new Promise(resolve =>
                setTimeout(resolve, 1000)
            );

            const result = await fetch("/api/commands", {
                cache: "no-store",
                signal: AbortSignal.timeout(5000)
            });

            if (!result.ok) {
                throw new Error("Command status unavailable");
            }

            const commands = await result.json();
            const command = commands.find(c => c.id === data.id);

            if (!command) continue;

            if (command.status === "SENT") {
                commandFeedback(
                    `COMMAND #${data.id} // ${value}% SENT`,
                    "success"
                );
                return;
            }

            if (["FAILED", "EXPIRED", "INTERRUPTED"]
                .includes(command.status)) {
                throw new Error(command.status);
            }

            commandFeedback(
                `COMMAND #${data.id} // ${command.status}`,
                "pending"
            );
        }

        throw new Error("Confirmation timeout");

    } catch (error) {
        commandFeedback(
            `COMMAND STATUS // ${error.message}`,
            "error"
        );

    } finally {
        brightnessApply.disabled = false;
        brightnessSlider.disabled = false;
        brightnessPresets.forEach(b => b.disabled = false);
    }
}

brightnessApply.addEventListener("click", applyBrightness);
setBrightnessSelection(brightnessSlider.value);
